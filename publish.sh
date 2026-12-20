#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

./sync_from_obsidian.sh

# 发布前先构建一遍，frontmatter 写错会在这里报错，不会推上去
echo "==> Build check..."
npm run build

git add .
git commit -m "publish: $(date '+%Y-%m-%d %H:%M')" || echo "No changes"
# 推当前分支；只有 main 分支推送会触发 GitHub Actions 部署
git push origin HEAD
