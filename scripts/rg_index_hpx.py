#!/usr/bin/env python3
"""Map object ids to DR23 light-curve row groups by _healpix_29 (rows are ordered by HEALPix;
objectid min/max ranges overlap, see DEVIATIONS D11). Uses each object's own position from
the objects table. usage: rg_index_hpx.py OIDS.csv OUT.csv   (OIDS: star_id, oid[, tier])"""
import glob, json, os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lc_s3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "_work", "rg_stats_hpx.json")
m = pd.read_csv(sys.argv[1])
pos = pd.concat([pd.read_parquet(f, columns=["oid", "ra", "dec"]) for sub in ("stageA_parts", "stageA_loose")
                 for f in glob.glob(os.path.join(ROOT, "_work", sub, "*.parquet"))]).drop_duplicates("oid").set_index("oid")
m = m.join(pos, on="oid")
m["h29"] = [lc_s3.hp29(r, d) for r, d in zip(m.ra, m.dec)]
m["part"] = [lc_s3.part_for(h) for h in m.h29]
stats = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def meta(p):
    md = pq.ParquetFile(p, filesystem=lc_s3.FS).metadata
    i = md.schema.to_arrow_schema().get_field_index("_healpix_29")
    return p, [(md.row_group(k).column(i).statistics.min, md.row_group(k).column(i).statistics.max) for k in range(md.num_row_groups)]
with ThreadPoolExecutor(32) as ex:
    for p, s in ex.map(meta, sorted(set(m.part) - set(stats))): stats[p] = s
json.dump(stats, open(CACHE, "w"))
W = 1 << 26   # ~0.1" at order 29: tolerance for float rounding of the position
rows = []
for r in m.itertuples():
    for k, (a, b) in enumerate(stats[r.part]):
        if a - W <= r.h29 <= b + W:
            rows.append((r.star_id, r.oid, r.part, k))
q = pd.DataFrame(rows, columns=["star_id", "oid", "part", "rg"]).merge(m[["oid"] + (["tier"] if "tier" in m else [])].drop_duplicates("oid"), on="oid")
q.to_csv(sys.argv[2], index=False)
g = q.groupby(["part", "rg"]).oid.nunique()
print(len(m), "oids;", q.groupby("oid").size().describe().to_dict(), ";", len(g), "row groups")
