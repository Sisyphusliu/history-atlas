"""生成《文明摇篮地中海》的场景索引 scenes/med/index.json 和对照表 docs/coverage-med.md。
期号只在本节目里算（页面 med.html?ep=期号），和《史记》的 ?ep= 互不相干。加了场景或改了期号后重跑。"""
import json
from lib import R, MED_EPS

# (场景 id, 标题, 起, 止)
S = [
    ("stage", "舞台与航线：从尼罗河到撒丁岛", 1, 3),
    ("sources", "文献和遗址出土地：我们怎么知道的", 4, 6),
    ("dna", "古DNA：地中海人从哪里来", 7, 7),
    ("cedar-ebla-akkad", "雪松、驴与第一批外交：比布鲁斯、埃勃拉、阿卡德", 8, 10),
    ("collapse-2200", "前2200：第一次大崩溃", 11, 11),
    ("mari-kanesh", "马里与卡内什：兄弟国王的家事", 12, 12),
    ("prelude-1177", "前1177序曲：拉美西斯三世第八年", 13, 13),
]
idx = {"default": "stage", "scenes": [], "episodes": {}}
head = ["# 《文明摇篮地中海》节目与地图场景对照", "",
        "页面：`med.html`，网址参数 `?ep=期号` 或 `?scene=场景id`。每个场景对应一组期，每期是场景里的一组书签。", "",
        "| 场景 | 期号 | 事件数 | 不配图的期 |", "|---|---|---|---|"]
rows = []
for sid, title, a, b in S:
    sc = json.load(open(f"{R}/scenes/med/{sid}.json"))
    evs = json.load(open(R + "/" + sc["events"]))["events"]
    tagged = {int(n) for e in evs for n in e["episodes"]}
    rng = range(a, b + 1)
    idx["scenes"].append({"id": sid, "title": title, "range": f"{a:03d}—{b:03d}", "ready": True})
    for n in rng:
        if n in tagged:
            idx["episodes"][f"{n:03d}"] = sid
        rows.append(f"| {n} | {MED_EPS.get(n, '')} | {sid if n in tagged else '（不配图）'} |")
    head.append(f"| {title}（`{sid}`） | {a:03d}—{b:03d} | {len(evs)} | {'、'.join(str(n) for n in rng if n not in tagged) or '—'} |")
with open(R + "/scenes/med/index.json", "w") as f:
    json.dump(idx, f, ensure_ascii=False, indent=1)
open(R + "/docs/coverage-med.md", "w").write("\n".join(head + ["", "## 逐期", "", "| 期 | 标题 | 场景 |", "|---|---|---|"] + rows) + "\n")
print(len(S), "个场景；", len(idx["episodes"]), "期有书签；共", S[-1][3], "期")
