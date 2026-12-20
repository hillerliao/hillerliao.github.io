#!/usr/bin/env bash
set -e

# Obsidian 写作目录
OBSIDIAN_BLOG_DIR="/mnt/d/Documents/jianguoyun/obsidian/zhihai.me"

# Astro 文章目录（新文章 Markdown 放这里，frontmatter 模板见 README）
ASTRO_POSTS_DIR="./src/content/posts"

command -v rsync >/dev/null 2>&1 || { echo "❌ rsync not found, try again in linux machine"; exit 1; }

echo "==> Sync markdown from Obsidian to Astro posts..."
mkdir -p "$ASTRO_POSTS_DIR"

rsync -av --delete \
  --exclude ".obsidian/" \
  --exclude ".trash/" \
  --exclude ".DS_Store" \
  --exclude "Thumbs.db" \
  --include "*/" \
  --include "*.md" \
  --exclude "*" \
  "$OBSIDIAN_BLOG_DIR/" \
  "$ASTRO_POSTS_DIR/"

# 图片：Obsidian 目录下有 images/ 时同步到 public/images（不删旧图）
if [ -d "$OBSIDIAN_BLOG_DIR/images" ]; then
  echo "==> Sync images to public/images..."
  mkdir -p ./public/images
  rsync -av "$OBSIDIAN_BLOG_DIR/images/" ./public/images/
fi

echo "==> Done."
