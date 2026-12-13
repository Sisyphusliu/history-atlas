# 历史地图（history-atlas）

为历史节目配动态历史地图。目前有两个节目，各有一个页面，期号各自独立：

| 节目 | 在线地图 | 已做 | 对照表 |
|---|---|---|---|
| 《史记》 | <https://sisyphusliu.github.io/history-atlas/> | 第1—248期，30 个场景 | [docs/coverage.md](docs/coverage.md) |
| 《文明摇篮地中海：希罗多德不知道的一千年》 | <https://sisyphusliu.github.io/history-atlas/med.html> | 第1—13期，7 个场景 | [docs/coverage-med.md](docs/coverage-med.md) |

**地名和事件分开存**：地名库变化慢，城邑归属随事件变化快；讲一篇，只需补事件、写一个场景。

## 《史记》

场景按节目专题划分，每期节目是场景里的一组书签。第1—248期共 30 个场景（有 25 期以文献、年代讨论为主，不配图）：

- 五帝与夏：传说地名和考古遗址（第1—15期，`wudi-xia`）
- 商：从亳到殷（第16—25期，`shang`）
- 周：从周原到洛邑，西周与东周（第26—40期，`western-zhou`）
- 秦本纪：从西垂到函谷（第41—52期，`qin-benji`）
- 秦始皇：灭六国、郡县、巡游（第53—64期，`qin-shihuang`）
- 春秋·郑庄公（第65—69期，`zheng-zhuang`）
- 春秋·礼崩乐坏（第70—76期，`libeng`）
- 春秋·齐桓公（第77—85期，`qi-huan`）
- 春秋·晋文公（含重耳流亡路线）（第86—96期，`jin-wen`）
- 春秋·楚国（第97—105期，`chu`）
- 春秋·晋楚争霸（第106—114期，`jin-chu`）
- 春秋·子产与季札（含季札出使路线）（第115—119期，`zichan-jizha`）
- 春秋·晋国内斗（第120—130期，`jin-neidou`）
- 春秋·伍子胥与吴入郢（第131—136期，`wu-chu-529-506`）
- 春秋·句践与夫差（第137—144期，`goujian-fuchai`）
- 孔子（含周游列国路线）（第145—154期，`kongzi`）
- 田氏代齐（第155—159期，`tianqi`）
- 战国·开场（第160—161期，`zhanguo-open`）
- 战国·魏国（第162—167期，`wei`）
- 战国·楚国与南方（第168—170期，`chu-south`）
- 战国·韩国（第171—172期，`han`）
- 战国·齐与燕（第173—183期，`qi-yan`）
- 战国·秦楚之间（第184—191期，`qin-chu`）
- 战国·赵国（第192—200期，`zhao`）
- 战国·六国末路（第201—207期，`liuguo-molu`）
- 地下的先秦（出土文献）（第208—214期，`dixia`）
- 楚汉·张楚（第215—219期，`chuhan-1`）
- 楚汉·项氏、入关与分封（第220—228期，`chuhan-2`）
- 楚汉·楚汉相争与垓下（第229—237期，`chuhan-3`）
- 楚汉·高祖一朝（第238—248期，`gaozu`）

多数场景按事件先后走；郑庄公、礼崩乐坏、齐桓公、晋文公、晋楚争霸、秦始皇按年走；吴楚之争按月走（《左传》鲁历）。重耳流亡、季札出使、孔子周游列国、子贡出使等有路线。

网址参数：`?scene=场景id`，或 `?ep=期号` 直接跳到那一期讲的事件，例如 <https://sisyphusliu.github.io/history-atlas/?ep=228>。

## 《文明摇篮地中海：希罗多德不知道的一千年》

在线地图：<https://sisyphusliu.github.io/history-atlas/med.html>，例如第12期 <https://sisyphusliu.github.io/history-atlas/med.html?ep=12>。

单独一个页面，期号自成一套（`med.html?ep=7` 是地中海节目第7期，`index.html?ep=7` 仍是《史记》第7期）。场景在 `scenes/med/`，数据在 `data/*/med/`，底图在 `basemap/med/`，对照表见 [docs/coverage-med.md](docs/coverage-med.md)。第1—13期（卷一 开场白）共 7 个场景：

- 舞台与航线：从尼罗河到撒丁岛（第1—3期，`stage`）
- 文献和遗址出土地：我们怎么知道的（第4—6期，`sources`）
- 古DNA：地中海人从哪里来（第7期，`dna`）
- 雪松、驴与第一批外交：比布鲁斯、埃勃拉、阿卡德（第8—10期，`cedar-ebla-akkad`）
- 前2200：第一次大崩溃（第11期，`collapse-2200`）
- 马里与卡内什：兄弟国王的家事（第12期，`mari-kanesh`）
- 前1177序曲：拉美西斯三世第八年（第13期，`prelude-1177`）

古地名用讲稿里的中文译名，说明里附今名和所在国；坐标是遗址的实际位置，拿不准的标 `disputed`；迪尔蒙、马干、麦鲁哈等地区用大圈表示大致范围。青铜时代年份多为约数（`approx`），年表与讲稿一致，场景都按讲稿顺序走（sequence）。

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
  - 简洁（默认推荐）：自托管 Protomaps 底图 `basemap/modern.pmtiles`，由 `tools/build_modern.sh` 从 Protomaps 每日构建中截取，只画陆地和水体，地名只留居民点和水体名，不画国界省界和道路。数据 © OpenStreetMap 贡献者（ODbL）。范围东经93—126°、北纬22—43°（覆盖本项目所有地点），仓库里放的是 8 级版本（约 24 MB），GitHub Pages 可直接使用；要更细可用 `tools/build_modern.sh` 生成 9 级自行部署。
  - 城市名：只显示地级以上的市，不显示省名，浅黑普通字体（古地名为黑粗体）。点位存在 `basemap/modern-cities.geojson`（291 个城市，含港澳台，由 `tools/extract_cities.py` 从 modern.pmtiles 第8级取出），因为 Protomaps 小比例尺会抽稀地名（如第6级没有合肥）。此文件为 ODbL，只作显示。
  - 详细：OpenStreetMap 标准图转灰度，第三方瓦片，只适合少量访问。
  - 地中海节目用自己的一套：`basemap/med/`（Protomaps 今地底图西经10°—东经75°、北纬20—48°，0—8 级约 88 MB；首都和大城市点；Natural Earth 海岸河湖），授权同上，详见 [basemap/README.md](basemap/README.md)。
  - OSM 数据为 ODbL，与本项目 CC BY-SA 不兼容，所以只显示不抄。网址参数 `&modern=clean|detail`。
- **不收录**：谭其骧《中国历史地图集》的图形或数据；CHGIS（中国历史地理信息系统）的数据。CHGIS 条款只许学术使用、不许再分发，本项目只在 `links.chgis` 里存编号，供对照。
- 地点坐标由本项目依据注疏和通行考订整理，属自制数据。

## 怎么加场景

地中海节目：场景脚本是 `tools/authoring/s_med_*.py`，地名库在 `tools/authoring/med_places.py`，`build(..., series="med")` 会把引文和本机节目目录（环境变量 `MED_KB`）里的讲稿、资料逐条核对，对不上就停下；讲稿里没有的原始史料原句不编，引文留空、在说明里写出处。加完场景运行 `python3 tools/authoring/index_med.py`。

每个场景由 `tools/authoring/` 里的一个脚本（`s_*.py`）生成：列地点、列事件（每条附原文引文），运行后写出 `data/` 和 `scenes/` 下的文件，并用本地《史记》《左传》原文逐条校验引文（原文目录由环境变量 `HISTORY_KB` 指定，没有就跳过校验）。加完场景或改了期号，运行 `python3 tools/authoring/index.py` 重建按期跳转索引和对照表。早期场景的生成脚本没有保存，直接改 `data/` 里的 JSON 即可。

## 路线

1. 地名库与 Linked Places Format 对齐，以后可提交 World Historical Gazetteer。
2. 第249期以后的场景（诸吕之乱）。
3. 古河道、古湖泊层；人物行迹层。
4. 由归属点推算大致疆域。
