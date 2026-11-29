# 历史地图（history-atlas）

为中国历史读物配动态历史地图，从《史记》开始，以后不限于《史记》。在线版：<https://sisyphusliu.github.io/history-atlas/>

**地名和事件分开存**：地名库变化慢，城邑归属随事件变化快；讲一篇，只需补事件、写一个场景。

场景按节目专题划分，对照表见 [docs/coverage.md](docs/coverage.md)。已做：

- 五帝与夏：传说地名和考古遗址（第1—15期），按叙述顺序走（传说时代无确年）。
- 吴楚之争：前529年吴灭州来至前506年吴入郢（第131—136期），按月走（《左传》鲁历）。

网址参数：`?scene=场景id`，或 `?ep=期号` 直接跳到那一期讲的事件。

## 运行

纯静态网页，不需要构建：

```bash
python3 tools/serve.py       # 本地预览（支持按字节范围读取；python -m http.server 不支持，今地底图会加载失败）
```

然后打开 <http://localhost:8765/?scene=wu-chu-529-506>。可以部署到任何静态网站或 GitHub Pages。

- 拖动时间轴按月走；"上一事件 / 下一事件"逐个事件走（同一个月里有几件事时，按先后变化）。
- 城邑颜色是当时的归属；白点是战场或地区，不记归属。
- 虚线圈是定位误差，名字后带"？"表示地望有争议。点击地点看依据和归属变化。

## 目录

```
data/places/     地名库（GeoJSON）
data/polities/   政权
data/control/    归属断言：某地某段时间属谁，挂在事件上
data/events/     事件：日期、地点、当事方、出处原文、路线
scenes/          场景：一篇、一期一个
basemap/         Natural Earth 裁剪底图（今日海岸、河道、湖泊）
tools/           build_basemap.py：重新裁剪底图
docs/schema.md   数据规范
index.html, web/ 前端（Leaflet）
```

数据字段见 [docs/schema.md](docs/schema.md)。

## 数据原则

- 每个地点写明今地、定位精度和依据；有争议的给出其他说法。
- 每条归属写明出处；据原文推定的标 `inferred` 并说明理由。
- 每个事件附原文摘句。
- 日期保留原书历法（《左传》鲁历），不换算成公历月日。
- 底图是今天的海岸和河道，不是古代的；古河道以后单独做。

## 外部数据与授权

- **代码**：MIT，见 [LICENSE](LICENSE)。
- **本项目自制数据**（`data/`、`scenes/`）：CC BY-SA 4.0，见 [LICENSE-DATA](LICENSE-DATA)。
- **底图**：[Natural Earth](https://www.naturalearthdata.com/) v5.1.2，公有领域。
- **今地对照层**（右上角切换，只作显示，不从中提取任何数据进入本项目）：
  - 简洁（默认推荐）：自托管 Protomaps 底图 `basemap/modern.pmtiles`，由 `tools/build_modern.sh` 从 Protomaps 每日构建中截取，只画陆地和水体，地名只留居民点和水体名，不画国界省界和道路。数据 © OpenStreetMap 贡献者（ODbL）。仓库里放的是 8 级版本（约 14 MB），GitHub Pages 可直接使用；要更细可用 `tools/build_modern.sh` 生成 9 级（约 41 MB）自行部署。
  - 城市名：只显示地级以上的市，不显示省名，浅黑普通字体（古地名为黑粗体）。点位存在 `basemap/modern-cities.geojson`（152 个城市，从 modern.pmtiles 第8级取出），因为 Protomaps 小比例尺会抽稀地名（如第6级没有合肥）。此文件为 ODbL，只作显示。
  - 详细：OpenStreetMap 标准图转灰度，第三方瓦片，只适合少量访问。
  - OSM 数据为 ODbL，与本项目 CC BY-SA 不兼容，所以只显示不抄。网址参数 `&modern=clean|detail`。
- **不收录**：谭其骧《中国历史地图集》的图形或数据；CHGIS（中国历史地理信息系统）的数据。CHGIS 条款只许学术使用、不许再分发，本项目只在 `links.chgis` 里存编号，供对照。
- 地点坐标由本项目依据注疏和通行考订整理，属自制数据。

## 路线

1. 地名库与 Linked Places Format 对齐，以后可提交 World Historical Gazetteer。
2. 补各篇场景（下一个：秦楚之际，用《秦楚之际月表》按月驱动）。
3. 古河道、古湖泊层；人物行迹层。
4. 由归属点推算大致疆域。
