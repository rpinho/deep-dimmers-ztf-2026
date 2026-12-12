#!/usr/bin/env python3
"""Map each (star, oid) to the DR23 light-curve partition and the row group whose objectid range
holds the oid (rows are sorted by objectid within a partition). Writes the plan as CSV."""
import os, sys, json
import pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lc_s3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "_work", "rg_stats.json")
t = pd.read_csv(sys.argv[1]); t = t[eval(sys.argv[3])] if len(sys.argv) > 3 else t
t["part"] = [lc_s3.part_for(lc_s3.hp29(r.ra, r.dec)) for r in t.itertuples()]
stats = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def meta(p):
    if p in stats: return p, stats[p]
    md = pq.ParquetFile(p, filesystem=lc_s3.FS).metadata
    i = md.schema.to_arrow_schema().get_field_index("objectid")
    return p, [(md.row_group(k).column(i).statistics.min, md.row_group(k).column(i).statistics.max) for k in range(md.num_row_groups)]
with ThreadPoolExecutor(32) as ex:
    for p, s in ex.map(meta, sorted(set(t.part) - set(stats))): stats[p] = s
json.dump(stats, open(CACHE, "w"))
rows = []
for r in t.itertuples():
    for o in str(r.oids).split(";"):
        o = int(o); rg = [k for k, (a, b) in enumerate(stats[r.part]) if a <= o <= b]
        rows.append((r.star_id, o, r.part, rg[0] if rg else -1))
plan = pd.DataFrame(rows, columns=["star_id", "oid", "part", "rg"])
plan.to_csv(sys.argv[2], index=False)
print(len(plan), "oids;", (plan.rg < 0).sum(), "not in partition;", plan[plan.rg >= 0].groupby(["part", "rg"]).ngroups, "row groups")
