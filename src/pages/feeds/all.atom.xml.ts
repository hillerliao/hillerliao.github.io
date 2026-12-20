import type { APIRoute } from 'astro';
import { redirectHtml } from '../../lib/redirectPage';

// Legacy Pelican feed path -> new RSS
export const GET: APIRoute = () =>
  new Response(redirectHtml('/rss.xml', 'RSS'), {
    headers: { 'Content-Type': 'text/html; charset=utf-8' },
  });
