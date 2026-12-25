import metadata from '../../../marketplace/metadata.json';
import policy from './generated/policy.json';
import expectations from './generated/expectations.json';

export const product = {
  ...metadata,
  repository: metadata.repositoryUrl,
};
/** Version of the policy exported from this checkout for the browser simulation. */
export const sourceVersion = policy.version;
/** Number of Python planner decisions the browser simulation is tested against. */
export const parityCases = expectations.length;
export const releaseTag = `v${product.publishedRelease}`;
export const releaseUrl = `${product.repository}/releases/tag/${releaseTag}`;
const releaseDownload = (file: string) => `${product.repository}/releases/download/${releaseTag}/${file}`;

/** Assets attached to the immutable published release. Names match the GitHub release exactly. */
export const releaseAssets = [
  { kind: 'full', name: 'Full installation', file: `codex-advisor-full-${product.publishedRelease}.zip`,
    detail: 'Install, update and uninstall scripts, the standalone skill and bin/zolqari. Start here.' },
  { kind: 'skill', name: 'Standalone skill', file: `codex-advisor-skill-${product.publishedRelease}.zip`,
    detail: 'Only the advisor skill folder, to copy yourself.' },
  { kind: 'companion', name: 'Terminal companion', file: `codex-advisor-companion-${product.publishedRelease}.zip`,
    detail: 'Only the terminal planner, without skill activation.' },
  { kind: 'native', name: 'Native plugin (preview)', file: `codex-advisor-native-${product.publishedRelease}.zip`,
    detail: 'Local marketplace archive for Codex clients with native plugin commands. Experimental.' },
  { kind: 'agensi', name: 'Agensi skill (platform testing pending)', file: `zolqari-agensi-${product.publishedRelease}.zip`,
    detail: `One SKILL.md and an optional Python planner. Byte-identical to codex-advisor-agensi-${product.publishedRelease}.zip.` },
].map((asset) => ({ ...asset, href: releaseDownload(asset.file) }));
export const checksumsUrl = releaseDownload('SHA256SUMS');

export interface Step { title: string; type: string; command: string; note?: string; }
export interface InstallVariant {
  id: string; client: 'skill' | 'plugin'; scope: 'user' | 'project' | null; persistent: boolean;
  title: string; summary: string; install: Step[]; verify: Step[]; uninstall: Step[]; update?: Step[];
}

const project = '"/path/to/project"';
const getSource: Step = {
  title: 'Get the reviewed release', type: 'Shell',
  command: `git clone --branch ${releaseTag} ${product.repository}.git\ncd ${product.repositorySlug}`,
  note: 'The same commands work from an extracted full archive, without the git clone.',
};
const planCheck: Step = {
  title: 'Check the planner', type: 'Shell, from the checkout', command: `./bin/${product.cliDisplayName} plan 'Rename a variable'`,
  note: 'Changes nothing and prints JSON. Expect "category": "trivial", "risk": "low" and "effort": "low".',
};
const pickSkill: Step = {
  title: 'Use it in a fresh Codex session', type: 'Codex skill invocation', command: '$advisor plan Rename a variable and verify the affected test',
  note: 'Start codex, then choose $advisor from the $ picker.',
};
const skillVariant = (scope: 'user' | 'project', persistent: boolean): InstallVariant => {
  const target = scope === 'user' ? '--global' : `--project ${project}`;
  const flags = persistent ? (scope === 'user' ? '--persistent --allow-global-instructions' : '--persistent') : '--skill-only';
  const doctor = scope === 'user' ? `./bin/${product.cliDisplayName} doctor` : `./bin/${product.cliDisplayName} --project ${project} doctor`;
  const removeFlags = persistent && scope === 'user' ? `${target} --allow-global-instructions` : target;
  return {
    id: `skill-${scope}${persistent ? '-persistent' : ''}`, client: 'skill', scope, persistent,
    title: `Codex CLI skill · ${scope === 'user' ? 'user-wide' : 'one project'}${persistent ? ' · persistent guidance' : ''}`,
    summary: persistent
      ? (scope === 'user'
        ? 'Installs the skill in ~/.agents/skills/advisor and appends a marked block to the active instruction file in $CODEX_HOME or ~/.codex. Restart Codex afterwards.'
        : 'Installs the skill in the project’s .agents/skills/advisor and appends a marked block to the project instruction file. Restart Codex afterwards.')
      : (scope === 'user' ? 'Installs the skill in ~/.agents/skills/advisor.' : 'Installs the skill in /path/to/project/.agents/skills/advisor.'),
    install: [
      getSource,
      { title: 'Preview the install', type: 'Shell, changes nothing', command: `bash scripts/install.sh ${target} ${flags} --dry-run` },
      { title: 'Install', type: 'Shell', command: `bash scripts/install.sh ${target} ${flags}` },
    ],
    verify: [
      planCheck,
      { title: 'Check the installation', type: 'Shell, from the checkout', command: doctor,
        note: 'Exits with status 1 if the CLI is unsupported, configuration is invalid or no managed installation is found.' },
      pickSkill,
    ],
    update: [{ title: 'Update an existing install', type: 'Shell, from the new reviewed checkout', command: `bash scripts/update.sh ${target}` }],
    uninstall: [{ title: 'Remove the managed installation', type: 'Shell', command: `bash scripts/uninstall.sh ${removeFlags}`,
      note: 'Removes the managed skill and the exact managed instruction block. Settings and backups are kept.' }],
  };
};

export const installVariants: InstallVariant[] = [
  skillVariant('user', false), skillVariant('project', false), skillVariant('user', true), skillVariant('project', true),
  {
    id: 'plugin', client: 'plugin', scope: null, persistent: false,
    title: 'Codex CLI native plugin · preview',
    summary: 'Experimental. Needs a Codex client with native plugin commands. Keep the exported directory for discovery and updates.',
    install: [
      getSource,
      { title: 'Export a local marketplace', type: 'Shell, from the checkout', command: `python3 -B scripts/package_plugin.py ../codex-advisor-marketplace-${product.publishedRelease}` },
      { title: 'Register the local marketplace', type: 'Native Codex command', command: `codex plugin marketplace add ../codex-advisor-marketplace-${product.publishedRelease}` },
      { title: 'Install the plugin', type: 'Native Codex command', command: 'codex plugin add codex-advisor@codex-advisor-local' },
    ],
    verify: [
      { title: 'Check installed and enabled state', type: 'Native Codex command', command: 'codex plugin list --marketplace codex-advisor-local --json' },
      { title: 'Use it in a fresh Codex session', type: 'Codex skill invocation', command: '$codex-advisor:advisor plan Rename a variable',
        note: 'Choose $codex-advisor:advisor from the $ picker.' },
    ],
    uninstall: [
      { title: 'Remove the plugin', type: 'Native Codex command', command: 'codex plugin remove codex-advisor@codex-advisor-local' },
      { title: 'Remove the local marketplace', type: 'Native Codex command', command: 'codex plugin marketplace remove codex-advisor-local' },
    ],
  },
];

export const requirements = 'Bash, Python 3.11 or newer and Codex CLI 0.177.4 or newer. Linux and WSL2 are tested locally; macOS runs in offline CI only.';

export const architecture = [
  { title: 'Task', detail: 'Start with a short objective and anything you have observed, such as a failing check.' },
  { title: 'Classification', detail: 'Category keywords set the category, then complexity and risk floors apply. An explicit category overrides a keyword match.' },
  { title: 'Effort', detail: 'The category and complexity set a suggested reasoning effort. A model is named only if you confirmed one in your own registry.' },
  { title: 'First check', detail: 'Each category has a smallest deciding check. Required integration, security and correctness checks still apply.' },
  { title: 'Execution', detail: 'Your Codex session does the work. The planner and this page only recommend; they make no model calls.' },
  { title: 'Escalation', detail: 'After one correction, the same failure on the same check can qualify for one bounded diagnosis, up to the configured limit.' },
];

/** Support matrix for the published release, from docs/compatibility.md. */
export const compatibility: [string, string, string][] = [
  ['Offline policy, model registry and escalation', 'Released', 'Recommended effort, focused checks and repeat-failure decisions. The planner makes zero model calls.'],
  ['Standalone Codex skill and managed install', 'Released', 'Codex CLI 0.177.4 or newer. User and project scopes, plus opt-in persistent guidance.'],
  ['Linux x86_64 and WSL2', 'Supported', 'Installer and regression tests run on Linux. Local native CLI integration was exercised on WSL.'],
  ['macOS', 'Platform-dependent', 'The portable installer and test matrix target macOS. Live native integration was not exercised there.'],
  ['Economy, Quality and Conservation policies', 'Released', 'Required checks are preserved. A remaining-usage percentage is used only when you supply it.'],
  ['Native plugin and optional specialist roles', 'Experimental', 'The host must expose and authorize native tools and the role, with the required permissions.'],
  ['Agensi ZIP', 'Platform testing pending', 'ZIP structure and the isolated Python entry point are verified locally. Live delivery and review are pending.'],
  ['Windows outside WSL, shared server, scheduling', 'Unsupported', 'There is no shared server, hosted model router or machine-wide job coordinator.'],
  ['Automatic model switching and quota retrieval', 'Unsupported', 'Zolqari recommends settings. You apply model changes in Codex.'],
];

export const faq: [string, string][] = [
  ['Does Zolqari call a model or need an API key?', 'No. The planner and this page make no model calls and need no extra key. Work done in your Codex session uses that session’s limits.'],
  ['Does it switch models for me?', 'No. It suggests an effort, and a model only when you have confirmed one in your registry. You apply changes yourself, for example with /model in Codex.'],
  ['Is the demo on this page the real policy?', `It runs the rules exported from the v${sourceVersion} planner. A test checks the browser result against ${parityCases} decisions from the Python planner. The model tiers it can see are empty, like the default registry.`],
  ['What does “Consequential” do in the demo?', 'It marks the task as security work, the same as running the planner with --category security. The policy then rates it high risk and asks for a trust-boundary check.'],
  ['Does it measure savings?', 'No. Zolqari does not switch models, read account quotas or measure savings, and this site makes no savings claims.'],
  ['Which clients are supported?', 'Codex CLI 0.177.4 or newer, as a skill. The native plugin is an experimental preview, and the Agensi package is waiting on platform testing.'],
  ['Does it collect telemetry?', 'No. The planner sends no telemetry and stores no task history. This page keeps your text in the page and sends nothing.'],
  ['Can I uninstall it safely?', 'Yes. The uninstaller checks ownership, removes the managed skill and the exact instruction block, and keeps surrounding instructions, settings and backups.'],
  ['What happens near a usage limit?', 'If you supply a remaining percentage below 15%, the planner recommends a checkpoint and pausing nonessential work. A provider quota stop blocks escalation.'],
];
