#!/usr/bin/env python3
"""Pass 2 (DEVIATIONS D6/D7): for stars that pass the relaxed two-band dip test with <= 2% bright
points, get the baseline photometric error (median magerr of points within 0.5 mag of the
baseline, per band) from the IRSA light-curve service for the same object ids, then apply the
noise-aware stability rule to the DR23 baseline scatter.
usage: pass2_magerr.py STAGEB.csv TARGETS.csv OUT.csv"""
import os, sys
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stageB_irsa import CACHE as IRSA_CACHE, get_oid
import lc_s3, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
SIG_MAX, BRIGHT = 0.10, 0.02
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_RG = None

def get_err(oid):
    """magerr for one object id: the IRSA cache if present, else the DR23 Parquet row group the id was
    read from (rgplan_all.csv; same DR23 data as the S3 light curves), else a failure."""
    global _RG
    if os.path.exists(os.path.join(IRSA_CACHE, f"{oid}.parquet")): return get_oid(oid)
    if _RG is None:
        _RG = pd.read_csv(os.path.join(ROOT, "_work", "rgplan_all.csv")).set_index("oid")
    if oid in _RG.index:
        r = _RG.loc[[oid]].iloc[0]
        for att in range(4):
            try:
                t = pq.ParquetFile(r.part, filesystem=lc_s3.FS, pre_buffer=True).read_row_group(int(r.rg),
                        columns=["objectid", "filterid", "lightcurve.mag", "lightcurve.magerr", "lightcurve.catflags"])
                t = t.filter(pc.equal(t["objectid"], pa.scalar(int(oid), pa.int64())))
                if t.num_rows == 1:
                    lc = t["lightcurve"][0].as_py()
                    return pd.DataFrame({"mag": lc["mag"], "magerr": lc["magerr"], "catflags": lc["catflags"],
                                         "filtercode": {1: "zg", 2: "zr", 3: "zi"}[int(t["filterid"][0].as_py())]})
                break
            except Exception:
                pass
    return None  # not fetched: the star is reported as a pass-2 fetch failure, never as passing

def one(r):
    if r.zg_sig_base <= SIG_MAX and r.zr_sig_base <= SIG_MAX:
        # stable under the fixed limit already; magerr can only raise the limit, so it cannot change the result
        return {"star_id": r.star_id, "p2_fetch": "NOT_NEEDED"}
    parts = [get_err(int(o)) for o in str(r.oids).split(";")]
    if any(p is None for p in parts):
        return {"star_id": r.star_id, "p2_fetch": "FAIL"}
    lc = pd.concat(parts); lc = lc[(lc.catflags == 0) & lc.mag.notna()]
    o = {"star_id": r.star_id, "p2_fetch": "OK"}
    for b in ("zg", "zr"):
        x = lc[lc.filtercode == b]
        if len(x) < 10:
            o[f"{b}_magerr_base_irsa"] = np.nan; continue
        base = x.mag.median(); near = x[(x.mag - base).abs() < 0.5]
        o[f"{b}_magerr_base_irsa"] = float(near.magerr.median())
    return o

if __name__ == "__main__":
    d = pd.read_csv(sys.argv[1], low_memory=False); t = pd.read_csv(sys.argv[2])[["star_id", "oids"]]
    e = d[(d.pass_dip_2band_relaxed == True) & (d.zg_bright_frac <= BRIGHT) & (d.zr_bright_frac <= BRIGHT)]
    e = e.merge(t, on="star_id")
    prev = pd.read_csv(sys.argv[3]) if os.path.exists(sys.argv[3]) else pd.DataFrame(columns=["star_id"])
    todo = e[~e.star_id.isin(prev.star_id)]
    with ThreadPoolExecutor(8) as ex:
        res = pd.DataFrame(list(ex.map(one, todo.itertuples())))
    allr = pd.concat([prev, res], ignore_index=True)
    allr = allr.merge(d[["star_id", "zg_sig_base", "zr_sig_base", "zg_bright_frac", "zr_bright_frac"]], on="star_id", how="left",
                      suffixes=("_old", ""))
    allr = allr[[c for c in allr.columns if not c.endswith("_old")]]
    ok = np.ones(len(allr), bool)
    for b in ("zg", "zr"):
        lim = np.maximum(SIG_MAX, 2 * allr[f"{b}_magerr_base_irsa"].fillna(0))
        ok &= (allr[f"{b}_sig_base"] <= lim) & (allr[f"{b}_bright_frac"] <= BRIGHT)
    allr["pass_stageB_relaxed_p2"] = ok & allr.p2_fetch.isin(["OK", "NOT_NEEDED"])
    allr.to_csv(sys.argv[3], index=False)
    print(len(e), "eligible;", len(todo), "new;", int(allr.pass_stageB_relaxed_p2.sum()), "pass relaxed Stage B")
