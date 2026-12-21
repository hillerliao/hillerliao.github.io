import type { APIRoute } from 'astro';
import redirects from '../data/redirects.json';
import { redirectHtml } from '../lib/redirectPage';

// Legacy Pelican article URLs: /{old-slug}.html -> /posts/{new-slug}/
// Full table: docs/url-map.md
export function getStaticPaths() {
  return redirects.map((r) => ({
    params: { legacy: r.from.replace(/^\//, '').replace(/\.html$/, '') },
    props: { to: r.to, title: r.title },
  }));
}

export const GET: APIRoute = ({ props }) =>
  new Response(redirectHtml(props.to as string, props.title as string), {
    headers: { 'Content-Type': 'text/html; charset=utf-8' },
  });
