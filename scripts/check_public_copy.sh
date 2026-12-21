#!/usr/bin/env bash
# 公网文案检查：内部说明话术、家人名字、未公开项目名、旧定位、占位词，
# 一律不许出现在构建产物里。命中即失败，publish.sh 会停止发布。
# 用法：scripts/check_public_copy.sh [dist目录，默认 dist]
set -uo pipefail

DIR="${1:-dist}"
[ -d "$DIR" ] || { echo "❌ 检查目录 $DIR 不存在，停止发布。" >&2; exit 1; }
PATTERN='文章不删|不按技术分类|先认人|不堆满首页|自己的位置|归不进|第二曲线|互联网产品折腾师|玉儿|李雪|WorkBuddy|投资星图|Lorem ipsum|TODO|FIXME'

if grep -RInE "$PATTERN" "$DIR" --include='*.html' ; then
  echo "❌ 公网文案检查未通过：上面这些内部话术/敏感词不能出现在读者可见页面里，停止发布。" >&2
  exit 1
fi
echo "✅ 公网文案检查通过（$DIR）"
