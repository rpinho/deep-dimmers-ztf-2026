#!/usr/bin/env python3
"""For each Stage-A star, pick the zg and zr object ids with the most good epochs among the
Stage-A (strict) and loose rows within 1.5". Output: star_id, ra, dec, tier, oid_g, oid_r."""
import glob, os, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def xyz(ra, dec):
    ra, de = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)]
rows = pd.concat([pd.read_parquet(f) for sub in ("stageA_parts", "stageA_loose")
                  for f in glob.glob(os.path.join(ROOT, "_work", sub, "*.parquet"))], ignore_index=True)
rows = rows[rows.fid <= 2].drop_duplicates("oid")
s = pd.read_csv(os.path.join(ROOT, "data", "stageA_stars.csv.gz"))
s = s[s.tier_relaxed_A].reset_index(drop=True)
hits = cKDTree(xyz(rows.ra.values, rows.dec.values)).query_ball_point(xyz(s.ra.values, s.dec.values), np.radians(1.5 / 3600))
# every zg/zr object id with a >= 1 mag point (strict or loose row): only these can hold an episode
s["oids"] = [";".join(str(int(o)) for o in rows.oid.values[h]) for h in hits]
s["n_oids"] = [len(h) for h in hits]
s["tier"] = np.where(s.tier_strict_A, "strict", "relaxed_only")
s = s.sort_values("tier", ascending=False)  # strict first
s[["star_id", "ra", "dec", "tier", "n_oids", "oids"]].to_csv(sys.argv[1], index=False)
print(s.tier.value_counts()); print(s.groupby("tier").n_oids.sum())
