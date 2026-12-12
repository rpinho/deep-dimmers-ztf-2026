#!/usr/bin/env python3
"""Exact pruning of the IRSA fetch list (DEVIATIONS D12). A star passes Stage B (either tier) only if
BOTH zg and zr carry a qualifying episode (pass_band). pass_band of a band depends only on that band's
points. So once every object id of one band is fetched and that band fails, the star fails whatever
the other band shows, and its remaining ids are not fetched. For stars with both bands incomplete,
the band with fewer missing ids is completed first. usage: prune_plan.py INTERIM.csv OUT_oids.csv"""
import os, sys, glob
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = pd.read_csv(os.path.join(ROOT, "_work", "rgplan_all.csv"), usecols=["oid", "star_id"])
tg = pd.read_csv(os.path.join(ROOT, "data", "stageB_targets.csv.gz"), usecols=["star_id", "b", "tier"])
r = pd.read_csv(sys.argv[1], low_memory=False).set_index("star_id")
have = set(pd.read_parquet(os.path.join(ROOT, "_work", "stageB_all_lc.parquet"), columns=["oid"]).oid.unique())
have |= {int(os.path.basename(f)[:-8]) for f in glob.glob(os.path.join(ROOT, "_work", "lc_irsa", "*.parquet"))}
plan["band"] = plan.oid.astype(str).str[-12].map({"1": "zg", "2": "zr", "3": "zi"})
plan = plan[plan.band.isin(["zg", "zr"])].merge(tg, on="star_id")
plan = plan[plan.b.abs() >= 10]
plan["h"] = plan.oid.isin(have)
out, stat = [], {"done": 0, "pruned": 0, "fetch_other": 0, "fetch_first": 0}
for sid, g in plan.groupby("star_id"):
    miss = {bd: g[(g.band == bd) & ~g.h].oid.tolist() for bd in ("zg", "zr")}
    if not miss["zg"] and not miss["zr"]: stat["done"] += 1; continue
    comp = [bd for bd in ("zg", "zr") if not miss[bd] and (g.band == bd).any()]
    if any(r.at[sid, f"{bd}_pass_band"] is not True and str(r.at[sid, f"{bd}_pass_band"]) != "True" for bd in comp if sid in r.index):
        stat["pruned"] += 1; continue
    if comp: todo = miss["zr" if comp[0] == "zg" else "zg"]; stat["fetch_other"] += 1
    else: todo = min((m for m in miss.values() if m), key=len); stat["fetch_first"] += 1
    t = g.tier.iloc[0]
    out += [(sid, o, t) for o in todo]
o = pd.DataFrame(out, columns=["star_id", "oid", "tier"])
o["k"] = (o.tier != "strict").astype(int); o = o.sort_values(["k", "star_id"]).drop(columns="k")
o.to_csv(sys.argv[2], index=False)
print(stat, "ids to fetch", len(o), "strict", int((o.tier == "strict").sum()))
