/** Static redirect page (GitHub Pages has no real 301): meta refresh + canonical. */
export function redirectHtml(to: string, title = ''): string {
  const url = `https://zhihai.me${to}`;
  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>${title ? `${title} · ` : ''}廖智海</title>
<link rel="canonical" href="${url}">
<meta http-equiv="refresh" content="0; url=${to}">
<meta name="robots" content="noindex">
</head>
<body>
<p>这一页搬家了，正在跳转到 <a href="${to}">${url}</a>。</p>
<script>location.replace(${JSON.stringify(to)});</script>
</body>
</html>
`;
}
