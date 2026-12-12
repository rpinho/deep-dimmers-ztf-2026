#!/usr/bin/env python3
"""Stage B coverage at |b|>=10 (DEVIATIONS D8, D12): per star, COMPLETE (every object id fetched and
evaluated), DECIDED_FAIL (every id of one band fetched and that band has no qualifying episode, so the
star fails both tiers whatever its other ids hold), or PENDING. Writes data/stageB_coverage.csv and prints counts."""
import os, glob
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda f: os.path.join(ROOT, "_work", f)
plan = pd.read_csv(W("rgplan_all.csv"), usecols=["oid", "star_id"])
tg = pd.read_csv(os.path.join(ROOT, "data", "stageB_targets.csv.gz"), usecols=["star_id", "ra", "dec", "b", "tier"])
r = pd.read_csv(W("stageB_interim.csv"), low_memory=False).set_index("star_id")
have = set(pd.read_parquet(W("stageB_all_lc.parquet"), columns=["oid"]).oid.unique())
have |= {int(os.path.basename(f)[:-8]) for f in glob.glob(W("lc_irsa/*.parquet"))}
plan["band"] = plan.oid.astype(str).str[-12].map({"1": "zg", "2": "zr", "3": "zi"})
plan = plan[plan.band.isin(["zg", "zr"])].merge(tg, on="star_id"); plan = plan[plan.b.abs() >= 10]
plan["h"] = plan.oid.isin(have)
rows = []
for sid, g in plan.groupby("star_id"):
    miss = {bd: int(((g.band == bd) & ~g.h).sum()) for bd in ("zg", "zr")}
    if not miss["zg"] and not miss["zr"]: st = "COMPLETE"
    else:
        comp = [bd for bd in ("zg", "zr") if not miss[bd] and (g.band == bd).any()]
        st = "DECIDED_FAIL" if sid in r.index and any(str(r.at[sid, f"{bd}_pass_band"]) != "True" for bd in comp) else "PENDING"
    rows.append((sid, g.tier.iloc[0], st))
c = pd.DataFrame(rows, columns=["star_id", "tier", "status"])
c.to_csv(os.path.join(ROOT, "data", "stageB_coverage.csv"), index=False)
print(pd.crosstab(c.tier, c.status, margins=True))
