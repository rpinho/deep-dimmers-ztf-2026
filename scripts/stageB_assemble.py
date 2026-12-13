#!/usr/bin/env python3
"""Assemble per-star light curves from _work/lc_rg/*.parquet and apply evaluate() (frozen and
relaxed tiers). usage: stageB_assemble.py PLAN.csv TARGETS.csv OUT.csv"""
import glob, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stageB_lightcurves import evaluate
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def ev(args):
    sid, lc = args
    o = {"star_id": sid, "n_rows": len(lc)}
    if len(lc): o.update(evaluate(lc))
    return o

def build(o2s, plan):
    lc = pd.concat([pd.read_parquet(f) for f in glob.glob(os.path.join(ROOT, "_work", os.environ.get("LCDIR", "lc_rg"), "*.parquet"))], ignore_index=True)
    lc = lc[lc.oid.isin(o2s)]
    # DEVIATIONS D9: object ids fetched from IRSA (sparse row groups), cut at the last DR23 epoch
    dr23_end = float(lc.mjd.max())
    have0 = set(lc.oid.unique())
    irsa_dir = os.path.join(ROOT, "_work", "lc_irsa")
    extra = []
    for o in set(o2s) - have0:
        p = os.path.join(irsa_dir, f"{o}.parquet")
        if os.path.exists(p):
            x = pd.read_parquet(p)
            for c in ("field", "ccdid", "qid"):  # IRSA sometimes writes these as hex strings
                x[c] = [int(str(v), 0) if isinstance(v, str) else int(v) for v in x[c]]
            extra.append(x[x.mjd <= dr23_end])
    if extra:
        lc = pd.concat([lc] + extra, ignore_index=True)
    print("DR23 last epoch MJD", dr23_end, "; IRSA ids used", len(extra))
    have = set(lc.oid.unique()) | {o for o in set(o2s) - have0 if os.path.exists(os.path.join(irsa_dir, f"{o}.parquet"))}
    m = plan[plan.oid.isin(have)][["oid", "star_id"]]
    lc = lc.merge(m, on="oid")
    lc.to_parquet(os.path.join(ROOT, "_work", "stageB_all_lc.parquet"))
    return lc, have

if __name__ == "__main__":
    plan = pd.read_csv(sys.argv[1]); tg = pd.read_csv(sys.argv[2])
    o2s = plan.groupby("oid").star_id.apply(list).to_dict()
    if os.environ.get("REUSE_LC"):  # memory-light rerun: reuse the merged file a previous run wrote (same rows)
        lc = pd.read_parquet(os.path.join(ROOT, "_work", "stageB_all_lc.parquet"))
        irsa_dir = os.path.join(ROOT, "_work", "lc_irsa")
        dr23_end = float(lc.mjd.max())  # every row in the file is already cut at the DR23 end
        seen = set(lc.oid.unique()); extra = []
        for o in set(o2s) - seen:  # ids fetched since that run: same cut and hex fix as build()
            p = os.path.join(irsa_dir, f"{o}.parquet")
            if os.path.exists(p):
                x = pd.read_parquet(p)
                for c in ("field", "ccdid", "qid"):
                    x[c] = [int(str(v), 0) if isinstance(v, str) else int(v) for v in x[c]]
                extra.append(x[x.mjd <= dr23_end])
        if extra:
            new = pd.concat(extra, ignore_index=True)
            new = new.merge(plan[plan.oid.isin(set(new.oid))][["oid", "star_id"]], on="oid")
            lc = pd.concat([lc, new[lc.columns]], ignore_index=True)
            lc.to_parquet(os.path.join(ROOT, "_work", "stageB_all_lc.parquet"))
        print("reuse: DR23 end", dr23_end, "; ids appended", len(extra))
        have = set(lc.oid.unique()) | {o for o in o2s if os.path.exists(os.path.join(irsa_dir, f"{o}.parquet"))}
    else:
        lc, have = build(o2s, plan)
    with ProcessPoolExecutor(int(os.environ.get("NPROC", 10))) as ex:
        res = list(ex.map(ev, ((s, g.drop(columns="star_id")) for s, g in lc.groupby("star_id")), chunksize=200))
    r = pd.DataFrame(res).merge(tg[["star_id", "ra", "dec", "b", "tier", "n_oids"]], on="star_id", how="right")
    pl = plan.assign(h=plan.oid.isin(have))
    r["fetched_all_oids"] = r.star_id.map(pl.groupby("star_id").h.all())
    r["n_oids_fetched"] = r.star_id.map(pl.groupby("star_id").h.sum())
    bands = lc.groupby("star_id").filtercode.agg(lambda x: set(x))
    r["has_g"] = r.star_id.map(bands.apply(lambda s: "zg" in s)).fillna(False)
    r["has_r"] = r.star_id.map(bands.apply(lambda s: "zr" in s)).fillna(False)
    r["evaluated"] = r.has_g & r.has_r
    r.to_csv(sys.argv[3], index=False)
    print(len(r), "stars;", r.fetched_all_oids.sum(), "complete")
    for c in ["pass_dip_2band", "pass_stageB", "pass_dip_2band_relaxed", "pass_stageB_relaxed"]:
        print(c, int((r[c] == True).sum()))
