# 廖智海 · 折腾 AI 的奶爸

个人博客 zhihai.me。把 AI 用进真实生活——管钱、带娃、过日子。

三条栏目线：

1. **AI 进家门**（`column: ai`）：Agent 实战、自动化、踩坑。
2. **家庭账房**（`column: family`）：理财、记账、资产配置复盘。
3. **奶爸实验室**（`column: dad`）：育儿、英语启蒙、陪孩子读历史。

归不进三条线的旧文只进「旧档案」（不写 `column`）。

## 技术栈

Astro 静态站 + Pagefind 站内搜索，GitHub Actions 构建，GitHub Pages 托管。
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

## 发布流程

```bash
./publish.sh
```

它会：从 Obsidian 同步文章 → 本地构建检查 → 提交 → 推送当前分支。
**只有推送到 `main` 才会触发 GitHub Actions 部署到 gh-pages**，
其他分支只做构建检查。

## 正式上线（合并 astro-redesign 时）

1. 把 `astro-redesign` 合并到 `main` 并推送。
2. GitHub Actions 的 `deploy` job 只在 `main` 推送时运行，
   会把构建产物发到 `gh-pages` 分支，CNAME 仍走仓库 secret `DOMAIN_CNAME`，
   域名 zhihai.me 不变，不用改 DNS。
3. 上线后抽查：首页、三栏目、几篇旧文章旧链接（`/{slug}.html` 应跳转到
   `/posts/{slug}/`）、`/rss.xml`、搜索页。
4. 旧 Pelican workflow 已随合并删除，不会再有双部署。

## 目录

1. `src/content/posts/`：全部文章 Markdown。
2. `src/pages/`：首页、栏目、文章、旧档案、关于、搜索、RSS、旧链接跳转。
3. `src/data/redirects.json` + `docs/url-map.md`：旧 → 新 URL 对照。
4. `scripts/migrate_pelican.py`：一次性迁移脚本（留档，一般不用再跑）。
5. `public/images/`：本地图片；`public/CNAME`：自定义域名。

> 注意：`astro-redesign` 分支推送时，推送账号的 OAuth token 缺 `workflow`
> scope，GitHub 拒绝了 workflow 文件变更，所以分支里暂时保留旧的
> `.github/workflows/pelican.yml`（只在 main 触发，分支推送不会部署），
> Astro 的 workflow 全文在 `docs/astro-workflow.yml`。合并前需把
> `docs/astro-workflow.yml` 移到 `.github/workflows/astro.yml` 并删除
> `pelican.yml`（用带 workflow scope 的授权，或在 GitHub 网页上操作），
> 否则合并到 main 后旧 Pelican workflow 会因 content/ 已删除而构建失败。
