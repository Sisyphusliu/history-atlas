# 数据规范（草案 v0.1）

目标：**地名和历史事件分开存**。地名变化慢，归属和疆界随事件变化快；讲一篇《史记》，只需要补事件、写一个场景。

```
data/
  places/     地名库（慢）        GeoJSON，借鉴 Linked Places Format
  polities/   政权表              JSON
  control/    归属断言（快）      JSON：某地某段时间属某政权
  events/     事件（快）          JSON：日期、地点、当事方、出处、路线
scenes/       场景                JSON：一期节目、一篇《史记》对应一个
basemap/      自然底图            Natural Earth 裁剪（今日海岸、河道、湖泊）
```

## 1. 日期

```json
{"bce": 506, "month": 11, "day": "庚辰", "season": "冬", "text": "定公四年冬十一月庚辰", "approx": false, "calendar": "鲁历（周正）"}
```

- `bce`：公元前年份（正整数）。以后做公元后的篇章再加 `ce`。
- `month`：原书月份，**不换算**。《左传》用鲁历（周正），和夏历差两个月；《史记》秦与汉初以十月为岁首。`calendar` 写明是哪种历。
- `day`：干支日，原样保存，不换算。
- `season`：只有季节时用（春、夏、秋、冬），前端按 2、5、8、11 月排序。
- `approx`：年、月是推定的。
- 排序：前端换算成 `t = -bce + (月 - 0.5) / 12`，只用于排序和时间轴，不是真实日期。

## 2. 地名库 `data/places/*.geojson`

每个地点一个 Feature，`id` 用拼音短名（同名加后缀，如 `shen_chu` 楚之申、`shen_state` 沈国）。

| 字段 | 说明 |
|---|---|
| `geometry` | 今地经纬度（WGS84）。地区（如豫章、云梦）也先用一个点加大误差半径 |
| `title` | 显示名 |
| `names` | `[{toponym, when}]`，按时期的名称；`when.from`/`to` 是日期，`from_event`/`to_event` 是事件 id |
| `types` | 都城、国都、邑、地、水、关隘、地区 |
| `modern` | 今地说明 |
| `certainty` | `good` 今地明确 / `approx` 大致位置 / `disputed` 有争议 |
| `uncertainty_km` | 定位误差半径（公里），前端画虚线圈 |
| `basis` | 依据（注家、考古、通行说法），待核的写明"待核" |
| `alternatives` | 其他说法：`[{label, coordinates}]` |
| `valid` | 地点本身的存续，如潜邑前511年迁走：`{"to": 日期, "to_event": "511-qianliu"}` |
| `area` | `true` 表示是地区，不是城邑 |
| `links` | 交叉编号：`wikidata`、`chgis`（只存编号，不搬 CHGIS 数据，见 README） |

城邑迁址（潜迁于南冈）处理成：旧地点 `valid.to` 结束，新地点用 `names[].when` 继承旧名。

## 3. 政权 `data/polities/*.json`

`{"id": "chu", "name": "楚", "color": "#b5403a"}`。颜色只用于显示。以后加 `when`（存续时间）、`parent`（附庸）。

## 4. 归属断言 `data/control/*.json`

```json
{"place": "ying", "polity": "wu",
 "from": {"bce": 506, "month": 11, "day": "庚辰"}, "from_event": "506-ying",
 "to": {"bce": 505, "season": "秋"},
 "source": "左传·定公四年：庚辰，吴入郢，以班处宫",
 "certainty": "stated", "note": "吴军占据至前505年秋"}
```

- 一个地点可以有多条，前后相接。`to` 为 `null` 表示在样例范围内一直如此。
- `certainty`：`stated` 原文直说；`inferred` 据原文推定（必须在 `note` 写理由）；`background` 背景常识，暂不逐条出注。
- `from_event` / `to_event`：这次归属变化由哪个事件引起。同一个月里有多件事（如柏举之战、昭王出奔、吴入郢都在定公四年十一月），按事件先后决定什么时候变色。
- **疆界不手画**：前端按城邑归属着色。以后需要面状疆域时，从归属点自动推算，或为少数关键时刻另存手绘轮廓（单独一层，同样带时间和出处）。

## 5. 事件 `data/events/*.json`

| 字段 | 说明 |
|---|---|
| `id` | `年份-拼音`，如 `506-boju` |
| `date` | 见第1节 |
| `title`、`summary` | 标题、提要 |
| `places` | 涉及的地点 id，地图聚焦这些点 |
| `parties` | 当事政权 id |
| `sources` | `[{text, quote}]`：出处（书名·篇名或纪年）和原文摘句 |
| `route` | 可选：地点 id 顺序，画虚线，只表示经过，不表示真实路线 |
| `episodes` | 可选：对应的节目期号或《史记》篇名 |

## 6. 场景 `scenes/*.json`

- `time.mode`：`month` 按月（默认）、`year` 按年、`sequence` 按事件顺序（传说时代等无确年的场景，事件按文件顺序排列）。
- `time.calendar`：月份所用历法，如"鲁历（周正）"。
- `episodes`：本场景涉及的节目 `[{no, title}]`；事件的 `episodes` 字段把事件挂到节目上。
- `polities`、`control` 可为 `null`（如传说时代）；此时地点按 `category` 着色：`archaeology` 考古遗址、`legend` 传说地名、`city` 都邑。地点可加 `period`（年代说明）。
- `scenes/index.json`：全部场景列表（`ready` 表示已做）和期号到场景的对照，用于场景切换和 `?ep=`。

一个场景把上面几层拼起来：时间范围、初始视野、用哪些数据文件、相关篇目。网址 `?scene=<id>&t=<月序号>` 可以直接定位到某个时刻。

## 待定

- 公元后日期、汉代以后历法的表示。
- 古河道、古湖泊（云梦泽、黄河改道）单独一层。
- 与 Linked Places Format 的完整对应，便于提交 World Historical Gazetteer。
- 人物行迹层。
