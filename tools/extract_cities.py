#!/usr/bin/env python3
# 用法：python3 tools/extract_cities.py basemap/modern.pmtiles basemap/modern-cities.geojson
#       python3 tools/extract_cities.py basemap/med/modern.pmtiles basemap/med/modern-cities.geojson world -10,20,65,48 [人口等级下限]
# 中国（默认）：范围 93,22,126,43，与 build_modern.sh 的默认范围一致；从第8级 places 图层取出 capital=2/4/5 的城市点（地级以上）。
# world：按国家首都（capital=2/yes）和人口等级不低于下限（默认 13，约百万人口）的大城市取，名字优先用简体中文名。只用标准库。
import sys, gzip, json, math, collections
path, out = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else "china"
MINRANK = int(sys.argv[5]) if len(sys.argv) > 5 else 12
# OSM 里部分城市只有繁体中文名：常见字转简体
T2S = str.maketrans("貝魯溫麥納薩爾開凱歐倫蘇達亞傑蘭維馬頓島灣門東圖茲齊羅諾賽瑪敘濟運爾義亞頭葉陽傳區劃縣鎮", "贝鲁温麦纳萨尔开凯欧伦苏达亚杰兰维马顿岛湾门东图兹齐罗诺赛玛叙济运尔义亚头叶阳传区划县镇")
f = open(path, "rb"); H = f.read(127)
u64 = lambda o: int.from_bytes(H[o:o+8], "little")
root_off, root_len, meta_off, meta_len, leaf_off, leaf_len, data_off = (u64(i) for i in (8,16,24,32,40,48,56))
def rd(o, n): f.seek(o); return f.read(n)
def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1; r |= (c & 0x7f) << s; s += 7
        if c < 0x80: return r, i
def directory(b):
    b = gzip.decompress(b); i = 0; n, i = varint(b, i); E = [[0,0,0,0] for _ in range(n)]
    last = 0
    for e in E: d, i = varint(b, i); last += d; e[0] = last
    for e in E: e[1], i = varint(b, i)
    for e in E: e[2], i = varint(b, i)
    for k, e in enumerate(E):
        v, i = varint(b, i); e[3] = E[k-1][3] + E[k-1][2] if (v == 0 and k > 0) else v - 1
    return E  # tile_id, run_length, length, offset
def zxy_to_id(z, x, y):
    acc = sum(4**t for t in range(z)); n = 2**z; d = 0; s = n // 2; rx = ry = 0
    while s > 0:
        rx = 1 if (x & s) else 0; ry = 1 if (y & s) else 0
        d += s * s * ((3 * rx) ^ ry)
        if ry == 0:
            if rx == 1: x = s - 1 - x; y = s - 1 - y
            x, y = y, x
        s //= 2
    return acc + d
def find(tid):
    o, l = root_off, root_len
    for _ in range(4):
        E = directory(rd(o, l))
        lo = None
        for e in E:
            if e[0] <= tid: lo = e
            else: break
        if not lo: return None
        if lo[1] == 0: o, l = leaf_off + lo[3], lo[2]; continue
        if tid < lo[0] + lo[1]: return gzip.decompress(rd(data_off + lo[3], lo[2]))
        return None
def fields(b):
    i = 0
    while i < len(b):
        k, i = varint(b, i); fn, wt = k >> 3, k & 7
        if wt == 0: v, i = varint(b, i)
        elif wt == 2: n, i = varint(b, i); v = b[i:i+n]; i += n
        elif wt == 1: v = b[i:i+8]; i += 8
        elif wt == 5: v = b[i:i+4]; i += 4
        yield fn, wt, v
import struct
def value(b):
    for fn, wt, v in fields(b):
        if fn == 1: return v.decode()
        if fn == 2: return struct.unpack("<f", v)[0]
        if fn == 3: return struct.unpack("<d", v)[0]
        if fn in (4, 5): return v
        if fn == 6: return (v >> 1) ^ -(v & 1)
        if fn == 7: return bool(v)
def packed(b):
    i = 0; r = []
    while i < len(b): v, i = varint(b, i); r.append(v)
    return r
Z = 8; W, Sth, E_, N = (93, 22, 126, 43) if len(sys.argv) <= 4 else tuple(float(v) for v in sys.argv[4].split(","))
def lon2x(l): return int((l + 180) / 360 * 2**Z)
def lat2y(a): r = math.radians(a); return int((1 - math.log(math.tan(r) + 1/math.cos(r)) / math.pi) / 2 * 2**Z)
res = {}
for x in range(lon2x(W), lon2x(E_) + 1):
    for y in range(lat2y(N), lat2y(Sth) + 1):
        t = find(zxy_to_id(Z, x, y))
        if not t: continue
        for fn, wt, layer in fields(t):
            if fn != 3: continue
            L = list(fields(layer)); name = next(v for f_, w, v in L if f_ == 1).decode()
            if name != "places": continue
            keys = [v.decode() for f_, w, v in L if f_ == 3]; vals = [value(v) for f_, w, v in L if f_ == 4]
            ext = next((v for f_, w, v in L if f_ == 5), 4096)
            for f_, w, feat in L:
                if f_ != 2: continue
                tags = geom = None
                for a, b_, v in fields(feat):
                    if a == 2: tags = packed(v)
                    if a == 4: geom = packed(v)
                p = {keys[tags[i]]: vals[tags[i+1]] for i in range(0, len(tags), 2)}
                if MODE == "world":
                    cap = str(p.get("capital", ""))
                    big = p.get("kind") == "locality" and (p.get("population_rank") or 0) >= MINRANK
                    if cap not in ("2", "yes") and not big: continue
                    gx = (geom[1] >> 1) ^ -(geom[1] & 1); gy = (geom[2] >> 1) ^ -(geom[2] & 1)
                    px = (x + gx / ext) / 2**Z; py = (y + gy / ext) / 2**Z
                    lon = px * 360 - 180; lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py))))
                    nm = p.get("name:zh-Hans") or p.get("name:zh") or ""
                    nm = nm.translate(T2S)
                    # 只留有中文名的（没有中文名的多是大城市里的区，或只有本地文字名）
                    if not nm or not all("\u4e00" <= ch <= "\u9fff" or ch in "·-" for ch in nm): continue
                    if not (W <= lon <= E_ and Sth <= lat <= N): continue
                    rank = "首都" if cap in ("2", "yes") else "大城市"
                    if nm not in res or rank == "首都":
                        res[nm] = {"type": "Feature", "properties": {"name": nm, "rank": rank}, "geometry": {"type": "Point", "coordinates": [round(lon, 3), round(lat, 3)]}}
                    continue
                # OSM 里个别地级市只标了政府驻地的区，按驻地补回
                SEAT = {"肃州区": "酒泉市"}
                if p.get("name") in SEAT: p["name"] = p["name:zh-Hans"] = SEAT[p["name"]]; p["capital"] = "5"
                cap = str(p.get("capital", ""))
                if cap == "yes": cap = "2"
                if cap not in ("2", "3", "4", "5"):
                    # 港、台没有 capital 字段：取人口等级 12 以上的城市
                    if p.get("kind_detail") == "city" and (p.get("population_rank") or 0) >= 12: cap = "hktw"
                    else: continue
                gx = (geom[1] >> 1) ^ -(geom[1] & 1); gy = (geom[2] >> 1) ^ -(geom[2] & 1)
                px = (x + gx / ext) / 2**Z; py = (y + gy / ext) / 2**Z
                lon = px * 360 - 180; lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py))))
                nm = p.get("name:zh-Hans") or p.get("name")
                if not any("\u4e00" <= ch <= "\u9fff" for ch in p.get("name", "")) or any("\uac00" <= ch <= "\ud7af" for ch in p.get("name", "")): continue  # 只留本地名为汉字的（去掉外国城市）
                if not nm or not (W <= lon <= E_ and Sth <= lat <= N): continue
                if cap == "hktw":
                    if not ((119.3 <= lon <= 122.1 and 21.8 <= lat <= 25.4) or (113.8 <= lon <= 114.5 and 22.1 <= lat <= 22.6)): continue
                    cap = "5"
                rank = "地级市" if cap == "5" else "省会、直辖市"
                res[nm] = {"type": "Feature", "properties": {"name": nm, "rank": rank}, "geometry": {"type": "Point", "coordinates": [round(lon, 3), round(lat, 3)]}}
print(collections.Counter(v["properties"]["rank"] for v in res.values()), len(res))
if MODE == "world":
    json.dump({"type": "FeatureCollection", "license": "ODbL 1.0 — © OpenStreetMap contributors（经 Protomaps 底图，build 20261212）",
               "note": f"今地对照用的城市点，只用于显示，不并入 data/。由第8级 places 图层取出：国家首都，以及人口等级不低于 {MINRANK} 的城市；名字优先用简体中文名。",
               "features": list(res.values())}, open(out, "w"), ensure_ascii=False)
    sys.exit(0)
json.dump({"type": "FeatureCollection", "license": "ODbL 1.0 — © OpenStreetMap contributors（经 Protomaps 底图，build 20261129）",
           "note": "今地对照用的地级以上城市点，只用于显示，不并入 data/。由 basemap/modern.pmtiles 第8级 places 图层中 capital=2/3/4/5 的居民点取出（港、台按人口等级补入），只保留中文名的中国城市。",
           "features": list(res.values())}, open(out, "w"), ensure_ascii=False)
