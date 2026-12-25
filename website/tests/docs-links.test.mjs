// Checks relative links in README.md and docs/**/*.md, and that "current stable"
// mentions agree with marketplace/metadata.json publishedRelease.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { dirname, join, resolve, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const metadata = JSON.parse(readFileSync(join(root, 'marketplace', 'metadata.json'), 'utf8'));

function markdownFiles(dir) {
  const out = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...markdownFiles(path));
    else if (entry.name.endsWith('.md')) out.push(path);
  }
  return out;
}

const files = [join(root, 'README.md'), ...markdownFiles(join(root, 'docs'))];

function slug(heading) {
  return heading
    .trim()
    .toLowerCase()
    .replace(/[`*_~]/g, '')
    .replace(/[^\p{L}\p{N}\s-]/gu, '')
    .replace(/\s/g, '-');
}

function anchors(file) {
  const text = readFileSync(file, 'utf8').replace(/```[\s\S]*?```/g, '');
  const seen = new Map();
  const result = new Set();
  for (const match of text.matchAll(/^#{1,6}\s+(.+?)\s*#*\s*$/gm)) {
    const base = slug(match[1]);
    const count = seen.get(base) ?? 0;
    seen.set(base, count + 1);
    result.add(count ? `${base}-${count}` : base);
  }
  for (const match of text.matchAll(/<a\s+(?:id|name)="([^"]+)"/g)) result.add(match[1]);
  return result;
}

function links(file) {
  const text = readFileSync(file, 'utf8').replace(/```[\s\S]*?```/g, '').replace(/`[^`\n]*`/g, '');
  return [...text.matchAll(/\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g)].map((m) => m[1]);
}

test('relative documentation links and anchors resolve', () => {
  const broken = [];
  for (const file of files) {
    for (const target of links(file)) {
      if (/^[a-z][a-z0-9+.-]*:/i.test(target) || target.startsWith('//')) continue;
      const [pathPart, anchor] = target.split('#');
      const dest = pathPart ? resolve(dirname(file), decodeURIComponent(pathPart)) : file;
      if (!existsSync(dest)) {
        broken.push(`${relative(root, file)} -> ${target} (missing file)`);
        continue;
      }
      if (anchor && dest.endsWith('.md') && statSync(dest).isFile() && !anchors(dest).has(anchor)) {
        broken.push(`${relative(root, file)} -> ${target} (missing anchor)`);
      }
    }
  }
  assert.deepEqual(broken, []);
});

test('"current stable" mentions match the published release', () => {
  const wrong = [];
  for (const file of files) {
    const text = readFileSync(file, 'utf8');
    for (const match of text.matchAll(/current stable[^\n]{0,60}?v?(\d+\.\d+\.\d+)/gi)) {
      if (match[1] !== metadata.publishedRelease) wrong.push(`${relative(root, file)}: ${match[0]}`);
    }
  }
  assert.deepEqual(wrong, []);
});
