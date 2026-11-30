# 底图文件与授权

| 文件 | 内容 | 来源与授权 |
|---|---|---|
| `coastline.geojson`、`rivers.geojson`、`lakes.geojson` | 今日海岸线、河流、湖泊（裁剪到东经92—127°、北纬20—45°） | [Natural Earth](https://www.naturalearthdata.com/) v5.1.2，公有领域；`tools/build_basemap.py` 生成 |
| `modern.pmtiles` | 今地对照底图（0—8 级矢量瓦片，东经93—126°、北纬22—43°） | [Protomaps](https://protomaps.com) 底图 build 20261129，数据 © OpenStreetMap 贡献者，[ODbL](https://opendatacommons.org/licenses/odbl/)；`tools/build_modern.sh` 生成 |
| `modern-cities.geojson` | 地级以上城市点（291 个，含港澳台） | 由 `modern.pmtiles` 第8级取出（`tools/extract_cities.py`），© OpenStreetMap 贡献者，ODbL |

这些文件只用于显示，不并入 `data/`。本项目自制数据（`data/`、`scenes/`）为 CC BY-SA 4.0，与 ODbL 分开存放、分别授权。
