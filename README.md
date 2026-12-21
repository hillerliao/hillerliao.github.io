# 廖智海 · 折腾 AI 的奶爸

个人博客 zhihai.me。把 AI 用进真实生活——管钱、带娃、过日子。

三条栏目线：

1. **AI 进家门**（`column: ai`）：Agent 实战、自动化、踩坑。
2. **家庭账房**（`column: family`）：理财、记账、资产配置复盘。
3. **奶爸实验室**（`column: dad`）：育儿、英语启蒙、陪孩子读历史。

归不进三条线的旧文只进「旧档案」（不写 `column`）。

## 技术栈

Astro 静态站 + Pagefind 站内搜索，本地构建后直部署到 `gh-pages` 分支，
GitHub Pages 托管。不走 GitHub Actions。
2026-12 从 Pelican 迁过来，旧文章 URL 全部保留跳转，见 `docs/url-map.md`。

## 本地开发

```bash
npm install
npm run dev        # 本地预览 http://localhost:4321
npm run build      # 构建到 dist/（含 Pagefind 搜索索引）
npm run preview    # 预览构建产物
```

搜索页依赖构建时生成的 Pagefind 索引，`npm run dev` 下没有索引属正常，
用 `npm run build && npm run preview` 看完整效果。

## 写新文章

在 Obsidian 里写 Markdown，文件名用英文 slug（如 `my-new-post.md`，
它就是文章 URL `/posts/my-new-post/`），frontmatter 模板：

```markdown
---
title: "文章标题"
date: 2026-12-20
description: "一句话摘要，显示在列表和 RSS 里"
tags: ["OpenClaw", "自动化"]
column: ai
---

正文……
```

字段说明：

1. `title` / `date` 必填；`updated` 可选（更新日期）。
2. `column` 三选一：`ai` / `family` / `dad`；不写则只进旧档案。
3. `draft: true` 可先存草稿，不发布。
4. 图片放 Obsidian 目录的 `images/` 下，正文里用 `/images/文件名` 引用，
   同步脚本会带到 `public/images/`。

## 发布流程（直部署，不走 GitHub Actions）

在 `main` 分支上运行一条命令：

```bash
./publish.sh
```

它会依次：

1. 从 Obsidian 同步文章和图片（Obsidian 目录不在本机时跳过同步，
   直接构建仓库现有内容）。
2. `npm run build` 构建，并自检产物里有 `index.html`、`CNAME`、
   `.nojekyll`、`rss.xml`，缺任何一个就停下不发布。
3. 提交并推送当前源码分支。
4. 把 `dist/` 部署到 `gh-pages` 分支（orphan 提交 force push，
   含 `CNAME` 与 `.nojekyll`）。GitHub Pages 从 `gh-pages` 发布，
   生效可能需要几分钟。

说明：

1. 旧 Pelican 的 GitHub Actions workflow（`pelican.yml`）已于
   2026-12-21 手动禁用，不会再自动部署；仓库里保留该文件只是留档，
   不要重新启用，否则它会试图用已删除的 Pelican 内容构建。
2. `docs/astro-workflow.yml` 是早先准备的 Actions 部署方案，仅留档，
   当前发布不依赖它。以后若想切回 Actions 部署，再把它移到
   `.github/workflows/` 并删 `pelican.yml`（需要带 `workflow` scope
   的 GitHub 授权）。
3. `public/.nojekyll` 不要删：Astro 的 `_astro/` 资源目录在
   GitHub Pages 上需要它才不会被 Jekyll 处理掉。
4. 回滚：`gh-pages` 每次部署都是新提交，旧站提交号记在发布记录里；
   需要回滚时把 `gh-pages` 分支 force push 回旧提交即可。

## 目录

1. `src/content/posts/`：全部文章 Markdown。
2. `src/pages/`：首页、栏目、文章、旧档案、关于、搜索、RSS、旧链接跳转。
3. `src/data/redirects.json` + `docs/url-map.md`：旧 → 新 URL 对照。
4. `scripts/migrate_pelican.py`：一次性迁移脚本（留档，一般不用再跑）。
5. `public/images/`：本地图片；`public/CNAME`：自定义域名；
   `public/.nojekyll`：让 GitHub Pages 原样发布 Astro 产物。
