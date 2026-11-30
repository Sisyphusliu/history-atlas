#!/usr/bin/env bash
# 生成自托管今地底图 basemap/modern.pmtiles（Protomaps 底图，OpenStreetMap 数据）。
#
# 需要 pmtiles 命令行工具：https://github.com/protomaps/go-pmtiles/releases
# 用法：tools/build_modern.sh [日期 YYYYMMDD] [范围 西,南,东,北] [最大缩放]
#   默认：最新可用构建、93,22,126,43（河西到辽东、滇到燕北）、8 级（约 24 MB，仓库与 GitHub Pages 用这个）
#   9 级约 41 MB，10 级约 92 MB（自行部署时可用；同时把 web/app.js 里的 maxDataZoom 改成相同级别）。
#
# 构建列表：https://build-metadata.protomaps.dev/builds.json
# 底图数据为 ODbL（© OpenStreetMap 贡献者），本项目只作显示，不把其中数据并入 data/。
set -euo pipefail
cd "$(dirname "$0")/.."

DATE="${1:-}"
BBOX="${2:-93,22,126,43}"
MAXZ="${3:-8}"

if [ -z "$DATE" ]; then
  DATE=$(curl -s https://build-metadata.protomaps.dev/builds.json \
    | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['key'].split('.')[0])")
fi

echo "build ${DATE}, bbox ${BBOX}, maxzoom ${MAXZ}"
pmtiles extract "https://build.protomaps.com/${DATE}.pmtiles" basemap/modern.pmtiles \
  --bbox="${BBOX}" --maxzoom="${MAXZ}"
pmtiles show basemap/modern.pmtiles | head -8
