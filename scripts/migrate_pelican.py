#!/usr/bin/env python3
"""One-off migration: Pelican content/blog -> Astro src/content/posts.

Reads the old Pelican Markdown (mixed YAML / Pelican-style metadata),
writes unified YAML frontmatter, copies local images to public/images,
and emits src/data/redirects.json + docs/url-map.md for legacy URLs.
Legacy article URLs on the live site are /{old-slug}.html (verified
2026-12-20 against zhihai.me homepage article links).
"""
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "content", "blog")
DST = os.path.join(ROOT, "src", "content", "posts")

# filename -> (column, new_slug, old_slug_override_or_None)
# column: ai=AI 进家门 family=家庭账房 dad=奶爸实验室 None=只进旧档案
MAP = {
    "2025-02-15-sql-to-csv-converter.md": ("ai", "sql-to-csv-converter",
        "sql-to-csv-converterwei-chan-pin-huo-yun-ying-ren-yuan-da-zao-de-shu-ju-ge-shi-zhuan-huan-li-qi"),
    "2026-02-13-termux-frpc-openclaw-service-keepalive.md": ("ai", "termux-frpc-openclaw-auto-restart", None),
    "2026-03-25-openclaw-multi-agent-tutorial.md": ("ai", "openclaw-multi-agent-tutorial", None),
    "2026-04-23-hermes-agent-picoclaw-upgrade-guide.md": ("ai", "hermes-agent-picoclaw-upgrade-guide", None),
    "2026-04-23-openclaw-hermes-agent-web-scraping.md": ("ai", "openclaw-hermes-agent-web-scraping", None),
    "2026-04-23-termux-hermes-agent-install-guide.md": ("ai", "termux-hermes-agent-install-guide", None),
    "2026-04-24-openrouter-free-model-monitor.md": ("ai", "openrouter-free-model-monitor", None),
    "2026-04-29-openclaw-yijiangnan-bathroom.md": ("dad", "openclaw-yijiangnan-bathroom", None),
    "2026-04-30-hermes-agent-execution-success-verification.md": ("ai", "hermes-agent-execution-success-verification", None),
    "2026-05-01-openclaw-anki.md": ("ai", "openclaw-anki", None),
    "Prevent OpenClaw from Filling Up Your Disk.md": ("ai", "prevent-openclaw-from-filling-up-your-disk", None),
    "Termux 环境下 frpc 和 OpenClaw 服务保活方案.md": ("ai", "termux-frpc-openclaw-service-survival", None),
    "Vercel 环境无法正常请求带中文字符URL的问题排查.md": (None, "fix-chinese-characters-included-url-bug-in-vercel", None),
    "control-wifi-to-raise-productivity.md": (None, "control-wifi-to-raise-productivity", None),
    "deploy-pelican-automatically.md": ("ai", "automated-pelican-publishment", None),
    "e843.md": ("dad", "e843", None),
    "ibpy-tutorial.md": ("family", "ibpy-tutorial", None),
    "n8n Cron Trigger 使用 UTC 时区的坑：一次完整排查与解决记录.md": ("ai", "n8n-cron-trigger-utc-timezone-issue", None),
    "openclaw-duan-yong-ping-status.md": ("ai", "openclaw-duan-yong-ping-monitor", None),
    "pelican.md": (None, "publish-pelican-to-ghp", None),
    "randomly-show-a-word-on-ios-lockscreen.md": ("dad", "randomly-show-a-word-on-ios-lockscreen", None),
    "send-random-memo-to-telegram-with-cron.md": ("ai", "abandon-flomo-with-a-script", None),
    "产品设计之列表设计要点.md": (None, "product-list-design-points", None),
    "今日参考盈亏该如何计算.md": ("family", "daily-reference-profit-loss", None),
    "利用类Slack软件背单词.md": ("dad", "learn-words-with-slack-like-app", None),
    "基于古诗词名言名篇应用需求分析.md": ("dad", "poem-app-requirements",
        "ji-yu-gu-shi-ci-ming-yan-ming-pian-ying-yong-xu-qiu-fen-xi"),
    "天猫精灵智能音箱新闻收听体验报告.md": (None, "tmall-genie-news-experience", None),
    "如何实现微信接收龙岩学院讲座提醒.md": ("ai", "wechat-longyan-lecture-reminder", None),
    "如何将网站的内容发送到微信群.md": ("ai", "send-website-content-to-wechat-group", None),
    "如何训练你的大脑用英语思考.md": ("dad", "how-to-practice-thinking-in-english", None),
    "如何通过IB模拟账号体验程序化交易.md": ("family", "ib-paper-trading-programmatic", None),
    "开通工银亚洲账户的经历.md": ("family", "icbc-asia-account-experience", None),
    "我是如何复习迎考 Series 65 的.md": ("family", "series-65-exam-review", None),
    "我理解的「离钱近」.md": ("family", "close-to-the-money", None),
    "我用AI写了一个脚本，让旧手机免费运行 OpenClaw.md": ("ai", "install-openclaw-on-old-phone-with-termux", None),
    "旧电脑安装 Ubuntu 折腾记.md": (None, "old-computer-ubuntu-notes", None),
    # Not linked from the live homepage; old slug inferred from Pelican's
    # pinyin slugify rule (verified on the two other slug-less posts).
    "每周五天英语学习法.md": ("dad", "five-day-english-learning-plan",
        "mei-zhou-wu-tian-ying-yu-xue-xi-fa"),
    "玩转四方sybian s60v3体验报告.md": (None, "symbian-s60v3-experience", None),
    "财报牛牛「个股群」入群指南.md": ("family", "guide-for-joining-cbnn-group", None),
    "财报牛牛能为你做什么.md": ("family", "what-is-cai-bao-niu-niu", None),
    "部署Flask项目到手机上 并供外网访问.md": (None, "deploy-flask-project-on-android", None),
    "阿里云函数版 RSS 过滤器上线.md": ("ai", "rssfilter-on-aliyun-cf", None),
}


def parse(path):
    text = open(path, encoding="utf-8").read()
    meta, body = {}, text
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
        head, body = lines[1:end], "\n".join(lines[end + 1:])
    else:  # Pelican style: Key: value lines until first blank line
        head, i = [], 0
        while i < len(lines) and re.match(r"^[A-Za-z]+:\s", lines[i]):
            head.append(lines[i]); i += 1
        body = "\n".join(lines[i:])
    key = None
    for line in head:
        m = re.match(r"^([A-Za-z]+):\s*(.*)$", line)
        if m:
            key = m.group(1).lower()
            meta[key] = m.group(2).strip().strip("'\"")
        elif re.match(r"^\s+-\s+", line) and key:
            item = re.sub(r"^\s+-\s+", "", line).strip()
            meta[key] = (meta.get(key, "") + "," + item).strip(",")
    return meta, body.strip() + "\n"


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def main():
    files = sorted(os.listdir(SRC))
    missing = [f for f in files if f not in MAP]
    extra = [f for f in MAP if f not in files]
    if missing or extra:
        sys.exit(f"MAP mismatch missing={missing} extra={extra}")
    os.makedirs(DST, exist_ok=True)
    redirects, rows, counts = [], [], {}
    for fn in files:
        column, new_slug, old_override = MAP[fn]
        meta, body = parse(os.path.join(SRC, fn))
        old_slug = old_override or meta.get("slug") or new_slug
        title = meta["title"]
        date = re.search(r"\d{4}-\d{1,2}-\d{1,2}", meta["date"]).group(0)
        y, m, d = date.split("-")
        date = f"{y}-{int(m):02d}-{int(d):02d}"
        updated = meta.get("modified", "")
        um = re.search(r"\d{4}-\d{1,2}-\d{1,2}", updated)
        updated = ""
        if um:
            y, m, d = um.group(0).split("-")
            updated = f"{y}-{int(m):02d}-{int(d):02d}"
        tags = [t.strip() for t in re.split(r"[,，]", meta.get("tags", "")) if t.strip()]
        if not tags:
            tags = [t.strip() for t in re.split(r"[,，]", meta.get("categories", meta.get("category", "")))
                    if t.strip() and t.strip() not in ("blog", "AI", "Tech")]
        desc = meta.get("description") or meta.get("summary") or ""
        if not desc:
            plain = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)
            plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
            plain = re.sub(r"[#>*`\-]+", " ", plain)
            desc = re.sub(r"\s+", " ", plain).strip()[:120]
        body = body.replace("../images/", "/images/").replace("{static}/images/", "/images/")
        fm = ["---", f"title: {yaml_str(title)}", f"date: {date}"]
        if updated and updated != date:
            fm.append(f"updated: {updated}")
        fm.append(f"description: {yaml_str(desc)}")
        fm.append("tags: [" + ", ".join(yaml_str(t) for t in tags) + "]")
        if column:
            fm.append(f"column: {column}")
        fm.append(f"legacySlug: {yaml_str(old_slug)}")
        fm.append("---\n")
        with open(os.path.join(DST, new_slug + ".md"), "w", encoding="utf-8") as f:
            f.write("\n".join(fm) + body)
        counts[column or "archive"] = counts.get(column or "archive", 0) + 1
        redirects.append({"from": f"/{old_slug}.html", "to": f"/posts/{new_slug}/", "title": title})
        rows.append((date, title, column or "旧档案", f"/{old_slug}.html", f"/posts/{new_slug}/"))
    # local images
    img_src, img_dst = os.path.join(ROOT, "content", "images"), os.path.join(ROOT, "public", "images")
    os.makedirs(img_dst, exist_ok=True)
    for fn in os.listdir(img_src):
        shutil.copy2(os.path.join(img_src, fn), os.path.join(img_dst, fn))
    redirects.sort(key=lambda r: r["from"])
    with open(os.path.join(ROOT, "src", "data", "redirects.json"), "w", encoding="utf-8") as f:
        json.dump(redirects, f, ensure_ascii=False, indent=2)
    rows.sort(reverse=True)
    with open(os.path.join(ROOT, "docs", "url-map.md"), "w", encoding="utf-8") as f:
        f.write("# 旧 URL → 新 URL 对照表\n\n旧站（Pelican）文章地址为 `/{slug}.html`，新站为 `/posts/{slug}/`。"
                "每个旧地址在构建时生成 meta refresh + canonical 跳转页（GitHub Pages 无真 301）。\n\n"
                "| 日期 | 标题 | 栏目 | 旧 URL | 新 URL |\n|---|---|---|---|---|\n")
        for date, title, col, old, new in rows:
            f.write(f"| {date} | {title} | {col} | `{old}` | `{new}` |\n")
    print("migrated", len(files), counts)


if __name__ == "__main__":
    main()
