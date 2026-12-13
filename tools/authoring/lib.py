"""场景生成工具：每个场景一个脚本（s_*.py），写 data/places、data/events、data/polities、data/control、scenes。

引文校验要用《史记》《左传》等本地原文，位置由环境变量 HISTORY_KB 指定（默认是作者本机的知识库目录）；
找不到原文时只跳过校验，不影响生成。
"""
import json, os, re, glob

R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
KB = os.environ.get("HISTORY_KB", "/home/liuhong/Claude/sysadmin/中国史-kb")
try:
    EPS = {e['no']: e['title'] for e in json.load(open(KB + "/episodes.json"))['episodes']}
except Exception:
    EPS = {}
BASEMAP = ["basemap/coastline.geojson", "basemap/rivers.geojson", "basemap/lakes.geojson"]

# ---------- 第二个节目：《文明摇篮地中海：希罗多德不知道的一千年》（series="med"） ----------
# 讲稿和资料在 MED_KB（默认是作者本机的节目目录）。引文只核对讲稿（讲稿/*.md）和资料（资料/*.md）两处。
MED_KB = os.environ.get("MED_KB", "/home/liuhong/Claude/sysadmin/world history")
MED_BASEMAP = ["basemap/med/coastline.geojson", "basemap/med/rivers.geojson", "basemap/med/lakes.geojson"]


def _med_eps():
    """从 资料/08_节目计划.md 的逐回目录表取期号和题目。"""
    eps = {}
    try:
        for line in open(MED_KB + "/资料/08_节目计划.md", encoding="utf-8"):
            m = re.match(r"^\| (\d+) \| ([^|]+?) \|", line)
            if m:
                eps[int(m.group(1))] = m.group(2).strip()
    except Exception:
        pass
    return eps


MED_EPS = _med_eps()

# ---------- 引文校验 ----------
_CORPUS = None
VAR = str.maketrans({"於": "于", "爲": "为", "與": "与", "餘": "余", "後": "后", "裏": "里", "彊": "强",
                     "脩": "修", "併": "并", "閒": "间", "間": "间", "嚮": "向", "鄉": "乡", "雠": "仇", "讎": "仇", "歳": "岁"})


def norm(s):
    s = re.sub(r"[\s，。、；：！？“”‘’「」『』（）()《》〈〉…—·．,.;:!?\"'\-]", "", s)
    return s.translate(VAR)


def corpus():
    global _CORPUS
    if _CORPUS is None:
        txt = []
        for p in glob.glob(KB + "/原典/史记/*.txt") + [KB + "/原典/左传/春秋左传.txt", KB + "/原典/国语/国语.txt",
                                                    KB + "/原典/参考/系年_wikisource.raw"] \
                + glob.glob(KB + "/原典/参考/战国策/*.txt") + glob.glob(KB + "/原典/史记_楚汉/*.txt") + glob.glob(KB + "/原典/史记_战国/*.txt"):
            try:
                txt.append(open(p, encoding="utf-8").read())
            except Exception:
                pass
        _CORPUS = norm("".join(txt))
    return _CORPUS


_MED_CORPUS = None


def corpus_med():
    """地中海节目的引文语料：讲稿和读书笔记里的中文译文（去掉 Markdown 加粗记号）。"""
    global _MED_CORPUS
    if _MED_CORPUS is None:
        txt = []
        for p in sorted(glob.glob(MED_KB + "/讲稿/*.md")) + sorted(glob.glob(MED_KB + "/资料/*.md")):
            try:
                txt.append(open(p, encoding="utf-8").read())
            except Exception:
                pass
        _MED_CORPUS = norm("".join(txt).replace("*", ""))
    return _MED_CORPUS


def check_quotes(events, label, series=None):
    if series == "med":
        if not corpus_med():
            print(f"[{label}] 没有本地讲稿，跳过引文校验")
            return []
        bad = [(e["id"], s["quote"]) for e in events for s in e["sources"] if s.get("quote") and norm(s["quote"].replace("*", "")) not in corpus_med()]
        if bad:
            print(f"[{label}] 引文未在讲稿和资料里找到：")
            for b in bad:
                print("   ", b)
        return bad
    if not corpus():
        print(f"[{label}] 没有本地原文，跳过引文校验")
        return []
    bad = [(e["id"], s["quote"]) for e in events for s in e["sources"] if s.get("quote") and norm(s["quote"]) not in corpus()]
    if bad:
        print(f"[{label}] 引文未在本地原文找到：")
        for b in bad:
            print("   ", b)
    return bad


# ---------- 构造 ----------
def D(bce=None, month=None, day=None, season=None, text=None, approx=False, calendar=None):
    d = {}
    for k, v in (("bce", bce), ("month", month), ("day", day), ("season", season), ("text", text), ("calendar", calendar)):
        if v is not None and v != "":
            d[k] = v
    if approx:
        d["approx"] = True
    return d


def place(pid, name, typ, lon, lat, cert="approx", rad=15, modern="", basis="", category=None, period=None, alt=None, area=False):
    pr = {"title": name, "types": [typ], "names": [{"toponym": name}], "modern": modern, "certainty": cert,
          "uncertainty_km": rad, "basis": basis, "links": {"wikidata": None, "chgis": None}}
    if category:
        pr["category"] = category
    if period:
        pr["period"] = period
    if alt:
        pr["alternatives"] = [{"label": a, "coordinates": [x, y]} for a, x, y in alt]
    if area:
        pr["area"] = True
    return {"type": "Feature", "id": pid, "properties": pr, "geometry": {"type": "Point", "coordinates": [lon, lat]}}


def ev(eid, date, title, places, summary, sources, episodes, parties=(), route=None):
    e = {"id": eid, "date": date, "title": title, "places": list(places), "parties": list(parties), "summary": summary,
         "sources": [{"text": a, "quote": b} for a, b in sources], "episodes": [f"{int(n):03d}" for n in episodes]}
    if route:
        e["route"] = route
    return e


def dump(p, o):
    p = os.path.join(R, p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
        f.write("\n")


def src_of(e):
    s = e["sources"][0]
    return s["text"] + ("：" + s["quote"] if s.get("quote") else "")


def build(sid, title, short, desc, time, view, places, events, episodes, polities=None, home=None, changes=None, related=None,
          series=None, categories=None):
    """home: {place_id: polity_id} 场景内的默认归属；changes: [(place, polity, event_id)] 由事件引起的归属变化。
    按期跳转的索引由 index.py（地中海节目是 index_med.py）统一生成。
    series="med"：地中海节目。文件写到 data/*/med/、scenes/med/，底图用 basemap/med/，期号题目取自节目计划，引文对讲稿和资料核对。
    categories：场景自定的地点类别颜色 {类别: [颜色, 图例名]}。"""
    sub = "med/" if series == "med" else ""
    eps_title = MED_EPS if series == "med" else EPS
    ids = {f["id"] for f in places}
    for e in events:
        for p in e["places"] + e.get("route", []):
            assert p in ids, (sid, e["id"], p)
    if time.get("mode") != "sequence":
        for e in events:
            assert "bce" in e["date"], (sid, e["id"], "年份缺失")
    bad = check_quotes(events, sid, series)
    if series == "med" and bad:
        raise SystemExit(f"[{sid}] 有引文对不上讲稿，先改正")
    dump(f"data/places/{sub}{sid}.geojson", {"type": "FeatureCollection", "name": title,
                                         "note": "坐标为今地近似（WGS84）。certainty: good 今地明确 / approx 大致 / disputed 有争议。", "features": places})
    dump(f"data/events/{sub}{sid}.json", {"note": "事件。日期为原书纪年折算的公元前年份，月份不换算。" if not sub else
                                          "事件。日期为公元前年份，青铜时代多为约数（approx），所用年表与节目讲稿一致。引文出自节目讲稿或读书笔记里的译文。", "events": events})
    sc = {"id": sid, "title": title, "short": short, "description": desc, "time": time, "view": view,
          "places": f"data/places/{sub}{sid}.geojson", "events": f"data/events/{sub}{sid}.json",
          "polities": None, "control": None, "basemap": MED_BASEMAP if sub else BASEMAP,
          "episodes": [{"no": f"{n:03d}", "title": eps_title.get(n, "") if sub else eps_title.get(n, "").split("：", 1)[-1]} for n in episodes],
          "related": related or {}}
    if categories:
        sc["categories"] = categories
    if polities:
        dump(f"data/polities/{sub}{sid}.json", {"note": "颜色只用于显示。", "polities": [{"id": i, "name": n, "color": c} for i, n, c in polities]})
        sc["polities"] = f"data/polities/{sub}{sid}.json"
        pol_ids = {p[0] for p in polities}
        evids = {e["id"]: e for e in events}
        A = []
        chg_by_place = {}
        for p, po, eid in changes or []:
            assert p in ids and po in pol_ids and eid in evids, (sid, p, po, eid)
            chg_by_place.setdefault(p, []).append((po, eid))
        for p, po in (home or {}).items():
            assert p in ids and po in pol_ids, (sid, p, po)
            cur_po, cur_from = po, None
            for npo, eid in chg_by_place.get(p, []) + [(None, None)]:
                a = {"place": p, "polity": cur_po, "from": {"bce": 9999} if cur_from is None else evids[cur_from]["date"],
                     "to": evids[eid]["date"] if eid else None,
                     "source": "—" if cur_from is None else src_of(evids[cur_from]),
                     "certainty": "background" if cur_from is None else "stated"}
                if eid:
                    a["to_event"] = eid
                if cur_from:
                    a["from_event"] = cur_from
                A.append(a)
                cur_po, cur_from = npo, eid
        dump(f"data/control/{sub}{sid}.json", {"note": "归属断言。background 为场景内的默认归属（背景常识）；stated 由事件引起，出处见事件。", "assertions": A})
        sc["control"] = f"data/control/{sub}{sid}.json"
    dump(f"scenes/{sub}{sid}.json", sc)
    print(f"[{sid}] 地点 {len(places)}，事件 {len(events)}")


def qin_order(e):
    """秦、汉初历法十月岁首：同一年内按 十、十一、十二、正……九 排序。"""
    m = e["date"].get("month")
    return (-e["date"]["bce"], ((m - 10) % 12) if m else 6)
