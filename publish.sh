#!/usr/bin/env bash
# 发布 zhihai.me：同步 Obsidian 文章 → 构建 → 推送源码分支 → 直部署 dist/ 到 gh-pages。
# 不走 GitHub Actions（旧 Pelican workflow 已禁用，见 README）。
set -euo pipefail

cd "$(dirname "$0")"

OBSIDIAN_BLOG_DIR="${OBSIDIAN_BLOG_DIR:-/mnt/d/Documents/jianguoyun/obsidian/zhihai.me}"
if [ -d "$OBSIDIAN_BLOG_DIR" ]; then
  ./sync_from_obsidian.sh
else
  echo "==> Obsidian 目录不存在（$OBSIDIAN_BLOG_DIR），跳过同步，直接构建当前仓库内容。"
fi

echo "==> Build..."
npm run build

# 部署前自检：缺任何一个都停下，不要把坏站推上去
for f in dist/index.html dist/CNAME dist/.nojekyll dist/rss.xml; do
  if [ ! -f "$f" ]; then
    echo "❌ 构建产物缺 $f，停止发布。" >&2
    exit 1
  fi
done
grep -qx 'zhihai.me' dist/CNAME || { echo "❌ dist/CNAME 内容不是 zhihai.me，停止发布。" >&2; exit 1; }
./scripts/check_public_copy.sh dist

BRANCH="$(git branch --show-current)"
echo "==> Commit & push source branch: $BRANCH"
git add -A
if git diff --cached --quiet; then
  echo "==> 源码无变更，跳过提交。"
else
  git commit -m "publish: $(date '+%Y-%m-%d %H:%M')"
fi
git push origin "HEAD:$BRANCH"

echo "==> Deploy dist/ to gh-pages..."
REMOTE_URL="$(git remote get-url origin)"
GIT_NAME="$(git config user.name || echo hillerliao)"
GIT_EMAIL="$(git config user.email || echo 'hillerliao@users.noreply.github.com')"
SRC_COMMIT="$(git rev-parse --short HEAD)"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
cp -a dist/. "$TMP_DIR/"
cd "$TMP_DIR"
git init -q -b gh-pages
git config user.name "$GIT_NAME"
git config user.email "$GIT_EMAIL"
git add -A
git commit -q -m "deploy: zhihai.me from $BRANCH@$SRC_COMMIT ($(date '+%Y-%m-%d %H:%M'))"
git push --force "$REMOTE_URL" gh-pages

echo "==> Done. https://zhihai.me/ （GitHub Pages 生效可能需要几分钟）"
