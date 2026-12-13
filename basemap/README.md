# 底图文件与授权

| 文件 | 内容 | 来源与授权 |
|---|---|---|
| `coastline.geojson`、`rivers.geojson`、`lakes.geojson` | 今日海岸线、河流、湖泊（裁剪到东经92—127°、北纬20—45°） | [Natural Earth](https://www.naturalearthdata.com/) v5.1.2，公有领域；`tools/build_basemap.py` 生成 |
| `modern.pmtiles` | 今地对照底图（0—8 级矢量瓦片，东经93—126°、北纬22—43°） | [Protomaps](https://protomaps.com) 底图 build 20261129，数据 © OpenStreetMap 贡献者，[ODbL](https://opendatacommons.org/licenses/odbl/)；`tools/build_modern.sh` 生成 |
| `modern-cities.geojson` | 地级以上城市点（291 个，含港澳台） | 由 `modern.pmtiles` 第8级取出（`tools/extract_cities.py`），© OpenStreetMap 贡献者，ODbL |

## 《文明摇篮地中海》底图（`basemap/med/`，页面 `med.html` 使用）

| 文件 | 内容 | 来源与授权 |
|---|---|---|
| `med/coastline.geojson`、`med/rivers.geojson`、`med/lakes.geojson` | 今日海岸线、河流、湖泊（裁剪到西经12°—东经78°、北纬18—56°，含不列颠南部和黑海北岸草原） | Natural Earth v5.1.2，公有领域；`python3 tools/build_basemap.py <目录> -12 18 78 56 basemap/med` |
| `med/modern.pmtiles` | 今地对照底图（0—8 级矢量瓦片，西经10°—东经75°、北纬20—48°，西到伊比利亚、东到印度河），约 88 MB | Protomaps 底图 build 20261212，© OpenStreetMap 贡献者，ODbL；`tools/build_modern.sh 20261212 -10,20,75,48 8 basemap/med/modern.pmtiles` |
| `med/modern-cities.geojson` | 国家首都和人口等级 12 以上、有中文名的大城市（103 个） | 由 `med/modern.pmtiles` 第8级取出（`tools/extract_cities.py ... world -10,20,75,48`），© OpenStreetMap 贡献者，ODbL |

注意：这是今天的海岸线和河道。波斯湾北岸、尼罗河三角洲、特洛伊海湾等处古今差别很大，第一版不画古海岸线。

这些文件只用于显示，不并入 `data/`。本项目自制数据（`data/`、`scenes/`）为 CC BY-SA 4.0，与 ODbL 分开存放、分别授权。
