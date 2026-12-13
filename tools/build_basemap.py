#!/usr/bin/env python3
"""从 Natural Earth（公有领域）裁出底图。

用法：
  python3 tools/build_basemap.py <natural-earth-geojson 所在目录> [西 南 东 北] [输出目录]
  地中海节目：python3 tools/build_basemap.py <目录> -12 18 78 56 basemap/med

需要的文件（v5.1.2，https://github.com/nvkelso/natural-earth-vector/tree/master/geojson ）：
  ne_10m_coastline.geojson
  ne_10m_rivers_lake_centerlines.geojson
  ne_10m_lakes.geojson

输出到 basemap/：coastline.geojson、rivers.geojson、lakes.geojson。
只用标准库：线按范围截断，面（湖泊）整块保留与范围相交的。
注意：这是今天的海岸线和河道，不是古代的。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "basemap")


def inside(pt, b):
    return b[0] <= pt[0] <= b[2] and b[1] <= pt[1] <= b[3]


def rnd(pt):
    return [round(pt[0], 3), round(pt[1], 3)]


def clip_line(coords, b):
    """把一条线截成若干段，只保留落在范围内的点（端点多留一个，避免断头）。"""
    segs, cur = [], []
    for i, p in enumerate(coords):
        if inside(p, b):
            if not cur and i > 0:
                cur.append(rnd(coords[i - 1]))
            cur.append(rnd(p))
        elif cur:
            cur.append(rnd(p))
            segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    return [s for s in segs if len(s) >= 2]


def lines_of(geom):
    if geom["type"] == "LineString":
        return [geom["coordinates"]]
    if geom["type"] == "MultiLineString":
        return geom["coordinates"]
    return []


def bbox_of(coords_iter):
    xs, ys = [], []
    for p in coords_iter:
        xs.append(p[0])
        ys.append(p[1])
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def poly_points(geom):
    if geom["type"] == "Polygon":
        for ring in geom["coordinates"]:
            yield from ring
    elif geom["type"] == "MultiPolygon":
        for poly in geom["coordinates"]:
            for ring in poly:
                yield from ring


def round_poly(geom):
    if geom["type"] == "Polygon":
        return {"type": "Polygon", "coordinates": [[rnd(p) for p in r] for r in geom["coordinates"]]}
    return {"type": "MultiPolygon",
            "coordinates": [[[rnd(p) for p in r] for r in poly] for poly in geom["coordinates"]]}


def main():
    src = sys.argv[1]
    global OUT
    b = [float(x) for x in sys.argv[2:6]] if len(sys.argv) >= 6 else [92.0, 20.0, 127.0, 45.0]
    if len(sys.argv) >= 7:
        OUT = sys.argv[6]
    os.makedirs(OUT, exist_ok=True)

    def load(name):
        with open(os.path.join(src, name), encoding="utf-8") as f:
            return json.load(f)

    for name, out, keep in [
        ("ne_10m_coastline.geojson", "coastline.geojson", []),
        ("ne_10m_rivers_lake_centerlines.geojson", "rivers.geojson", ["name", "name_zh", "scalerank"]),
    ]:
        feats = []
        for ft in load(name)["features"]:
            segs = []
            for line in lines_of(ft["geometry"] or {"type": "None"}):
                segs += clip_line(line, b)
            if segs:
                props = {k: ft["properties"].get(k) for k in keep if k in ft["properties"]}
                feats.append({"type": "Feature", "properties": props,
                              "geometry": {"type": "MultiLineString", "coordinates": segs}})
        write(out, feats)

    feats = []
    for ft in load("ne_10m_lakes.geojson")["features"]:
        g = ft["geometry"]
        bb = bbox_of(poly_points(g))
        if bb and not (bb[2] < b[0] or bb[0] > b[2] or bb[3] < b[1] or bb[1] > b[3]):
            props = {k: ft["properties"].get(k) for k in ["name", "name_zh"] if k in ft["properties"]}
            feats.append({"type": "Feature", "properties": props, "geometry": round_poly(g)})
    write("lakes.geojson", feats)


def write(name, feats):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection",
                   "attribution": "Natural Earth (public domain), v5.1.2, clipped",
                   "features": feats}, f, ensure_ascii=False, separators=(",", ":"))
    print(name, len(feats), os.path.getsize(path))


if __name__ == "__main__":
    main()
