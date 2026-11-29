#!/usr/bin/env bash
# 生成自托管今地底图 basemap/modern.pmtiles（Protomaps 底图，OpenStreetMap 数据）。
#
# 需要 pmtiles 命令行工具：https://github.com/protomaps/go-pmtiles/releases
# 用法：tools/build_modern.sh [日期 YYYYMMDD] [范围 西,南,东,北] [最大缩放]
#   默认：最新可用构建、106,25,125,38（江淮到中原）、9 级（约 41 MB）
#   8 级约 14 MB，10 级约 92 MB。前端会把 9 级数据放大显示到更高缩放。
#
# 构建列表：https://build-metadata.protomaps.dev/builds.json
# 底图数据为 ODbL（© OpenStreetMap 贡献者），本项目只作显示，不把其中数据并入 data/。
set -euo pipefail
cd "$(dirname "$0")/.."

DATE="${1:-}"
BBOX="${2:-106,25,125,38}"
MAXZ="${3:-9}"

if [ -z "$DATE" ]; then
  DATE=$(curl -s https://build-metadata.protomaps.dev/builds.json \
    | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['key'].split('.')[0])")
fi

echo "build ${DATE}, bbox ${BBOX}, maxzoom ${MAXZ}"
pmtiles extract "https://build.protomaps.com/${DATE}.pmtiles" basemap/modern.pmtiles \
  --bbox="${BBOX}" --maxzoom="${MAXZ}"
pmtiles show basemap/modern.pmtiles | head -8
