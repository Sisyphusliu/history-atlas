"""生成 scenes/index.json（场景列表与按期跳转）和 docs/coverage.md。
每期跳到的场景 = 本场景期号范围内、有事件标了这一期的场景。改了期号或加了场景后重跑。"""
import json
from lib import R, EPS
# (场景 id, 标题, 起, 止)
S = [
 ("wudi-xia","五帝与夏：传说地名和考古遗址",1,15), ("shang","商：从亳到殷",16,25),
 ("western-zhou","周：从周原到洛邑，西周与东周",26,40), ("qin-benji","秦本纪：从西垂到函谷",41,52),
 ("qin-shihuang","秦始皇：灭六国、郡县、巡游",53,64), ("zheng-zhuang","春秋·郑庄公",65,69),
 ("libeng","春秋·礼崩乐坏",70,76), ("qi-huan","春秋·齐桓公",77,85),
 ("jin-wen","春秋·晋文公（含重耳流亡路线）",86,96), ("chu","春秋·楚国",97,105),
 ("jin-chu","春秋·晋楚争霸",106,114), ("zichan-jizha","春秋·子产与季札（含季札出使路线）",115,119),
 ("jin-neidou","春秋·晋国内斗",120,130), ("wu-chu-529-506","春秋·伍子胥与吴入郢",131,136),
 ("goujian-fuchai","春秋·句践与夫差",137,144), ("kongzi","孔子（含周游列国路线）",145,154),
 ("tianqi","田氏代齐",155,159), ("zhanguo-open","战国·开场",160,161), ("wei","战国·魏国",162,167),
 ("chu-south","战国·楚国与南方",168,170), ("han","战国·韩国",171,172), ("qi-yan","战国·齐与燕",173,183),
 ("qin-chu","战国·秦楚之间",184,191), ("zhao","战国·赵国",192,200), ("liuguo-molu","战国·六国末路",201,207),
 ("dixia","地下的先秦（出土文献）",208,214),
 ("chuhan-1","楚汉·张楚",215,219), ("chuhan-2","楚汉·项氏、入关与分封",220,228),
 ("chuhan-3","楚汉·楚汉相争与垓下",229,237), ("gaozu","楚汉·高祖一朝",238,248),
]
idx = {"default": "wudi-xia", "scenes": [], "episodes": {}}
head = ["# 节目与地图场景对照", "", "每个专题一个场景，每期节目是场景里的一组书签（网址 `?ep=期号`）。\"不配图\"指以文献、年代、世界比较为主的期，在地图上没有对应事件。", "",
        "| 场景 | 期号 | 事件数 | 不配图的期 |", "|---|---|---|---|"]
rows = []
for sid, title, a, b in S:
    sc = json.load(open(f"{R}/scenes/{sid}.json"))
    evs = json.load(open(R + "/" + sc["events"]))["events"]
    tagged = {int(n) for e in evs for n in e["episodes"]}
    rng = range(a, b + 1)
    idx["scenes"].append({"id": sid, "title": title, "range": f"{a:03d}—{b:03d}", "ready": True})
    for n in rng:
        if n in tagged:
            idx["episodes"][f"{n:03d}"] = sid
        rows.append(f"| {n} | {EPS.get(n, '')} | {sid if n in tagged else '（不配图）'} |")
    head.append(f"| {title}（`{sid}`） | {a:03d}—{b:03d} | {len(evs)} | {'、'.join(str(n) for n in rng if n not in tagged) or '—'} |")
with open(R + "/scenes/index.json", "w") as f:
    json.dump(idx, f, ensure_ascii=False, indent=1)
open(R + "/docs/coverage.md", "w").write("\n".join(head + ["", "## 逐期", "", "| 期 | 标题 | 场景 |", "|---|---|---|"] + rows) + "\n")
print(len(S), "个场景；", len(idx["episodes"]), "期有书签；共", S[-1][3], "期")
