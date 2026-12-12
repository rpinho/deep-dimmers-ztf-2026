#!/usr/bin/env python3
"""Collapse Stage-A rows into unique stars and assign the Stage-A tiers.
 strict (frozen):  a zg row AND a zr row each pass the full Stage A prefilter (within 1.5").
 relaxed (D2/D5):  any band row passes the full prefilter AND zg and zr both have a
                   'loose' row (maxmag-medianmag >= 1, see DEVIATIONS D5) within 1.5".
usage: build_candidates.py OUT.csv"""
import glob, os, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = np.radians(1.5 / 3600)


def xyz(ra, dec):
    ra, de = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)]


def load(sub):
    fs = sorted(glob.glob(os.path.join(ROOT, "_work", sub, "*.parquet")))
    return pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True), {os.path.basename(f) for f in fs}


strict, fs1 = load("stageA_parts")
loose, fs2 = load("stageA_loose")
done = fs1 & fs2
print("partitions with both outputs:", len(done))
# group strict rows into stars (friends-of-friends, 1.5")
P = xyz(strict.ra.values, strict.dec.values)
par = np.arange(len(strict))
def f(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
for i, j in cKDTree(P).query_pairs(R):
    a, b = f(i), f(j)
    if a != b: par[a] = b
strict["grp"] = [f(i) for i in range(len(strict))]
g = strict.groupby("grp")
s = pd.DataFrame({"ra": g.ra.median(), "dec": g.dec.median(), "n_rows": g.size(),
                  "strict_bands": g.fid.apply(lambda x: "".join(sorted({1: "g", 2: "r", 3: "i"}[v] for v in set(x)))),
                  "star_id": g.oid.min().astype("int64"),
                  "max_amp": g.maxmag.max() - g.medianmag.median()}).reset_index(drop=True)
# loose companions
tl = cKDTree(xyz(loose.ra.values, loose.dec.values))
hits = tl.query_ball_point(xyz(s.ra.values, s.dec.values), 2 * np.sin(R / 2))
lf = loose.fid.values
s["loose_g"] = [bool(np.any(lf[h] == 1)) if h else False for h in hits]
s["loose_r"] = [bool(np.any(lf[h] == 2)) if h else False for h in hits]
s["tier_strict_A"] = s.strict_bands.str.contains("g") & s.strict_bands.str.contains("r")
s["tier_relaxed_A"] = s.tier_strict_A | (s.loose_g & s.loose_r)
print(len(strict), "strict rows ->", len(s), "stars; strict-A", int(s.tier_strict_A.sum()),
      "; relaxed-A", int(s.tier_relaxed_A.sum()))
s.to_csv(sys.argv[1], index=False)
s[s.tier_relaxed_A][["star_id", "ra", "dec"]].to_csv(sys.argv[1].replace(".csv", "_stageB_in.csv"), index=False)
