import { product } from '../data/product';

export function GET() {
  return new Response(`User-agent: *\nAllow: /\nSitemap: ${new URL('sitemap.xml', product.website).href}\n`, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
}
