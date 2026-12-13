#!/usr/bin/env python3
"""Memory-light Stage B update (v1.1): re-evaluate only the stars that gained object ids since
_work/stageB_all_lc.parquet was written. New rows go to a side file (_work/stageB_add_lc.parquet);
same DR23 cut, hex fix and evaluate() as stageB_assemble.py. usage: stageB_update.py PLAN.csv INTERIM.csv"""
import os, sys
import pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stageB_lightcurves import evaluate
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda *a: os.path.join(ROOT, "_work", *a)
plan = pd.read_csv(sys.argv[1], usecols=["oid", "star_id"])
main = W("stageB_all_lc.parquet"); side = W("stageB_add_lc.parquet")
seen = set(pq.read_table(main, columns=["oid"]).column("oid").to_pylist())
dr23_end = float(pq.read_table(main, columns=["mjd"]).column("mjd").to_pandas().max())  # rows already cut at the DR23 end
old_side = pd.read_parquet(side) if os.path.exists(side) else None
if old_side is not None: seen |= set(old_side.oid)
extra = []
for o in set(plan.oid) - seen:
    p = W("lc_irsa", f"{o}.parquet")
    if os.path.exists(p):
        x = pd.read_parquet(p)
        for c in ("field", "ccdid", "qid"):
            x[c] = [int(str(v), 0) if isinstance(v, str) else int(v) for v in x[c]]
        extra.append(x[x.mjd <= dr23_end])
new = pd.concat(extra, ignore_index=True).merge(plan, on="oid") if extra else None
if new is None or not len(new):
    print("nothing new"); sys.exit(0)
cols = pq.read_schema(main).names
add = new[cols] if old_side is None else pd.concat([old_side, new[cols]], ignore_index=True)
add.to_parquet(side)
stars = set(new.star_id)
lc = pd.concat([pd.read_parquet(main, filters=[("star_id", "in", list(stars))]), add[add.star_id.isin(stars)]], ignore_index=True)
irsa_have = {o for o in plan.oid if os.path.exists(W("lc_irsa", f"{o}.parquet"))}
have = seen | set(add.oid) | irsa_have
r = pd.read_csv(sys.argv[2], low_memory=False).set_index("star_id")
pl = plan[plan.star_id.isin(stars)].assign(h=lambda d: d.oid.isin(have))
for sid, g in lc.groupby("star_id"):
    o = {"n_rows": len(g)}; o.update(evaluate(g.drop(columns="star_id")))
    for k, v in o.items():
        if k not in r.columns: r[k] = pd.NA
        r.at[sid, k] = v
    b = set(g.filtercode)
    r.at[sid, "has_g"] = "zg" in b; r.at[sid, "has_r"] = "zr" in b; r.at[sid, "evaluated"] = ("zg" in b) and ("zr" in b)
r.loc[list(stars), "fetched_all_oids"] = pl.groupby("star_id").h.all()
r.loc[list(stars), "n_oids_fetched"] = pl.groupby("star_id").h.sum()
r.reset_index().to_csv(sys.argv[2], index=False)
print("ids appended", len(extra), "; stars re-evaluated", len(stars), "; DR23 end", dr23_end)
for c in ["pass_dip_2band", "pass_stageB", "pass_dip_2band_relaxed", "pass_stageB_relaxed"]:
    print(c, int((r[c] == True).sum()))
