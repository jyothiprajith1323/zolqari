import type { APIRoute } from 'astro';
import { sitePages } from '../data/pages';

export const GET: APIRoute = ({ site }) => {
  const home = new URL(import.meta.env.BASE_URL, site);
  const paths = ['', 'docs/', ...sitePages.map(({ slug }) => slug + '/')];
  const urls = paths.map((path) => `<url><loc>${new URL(path, home).href}</loc></url>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>`, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
};
