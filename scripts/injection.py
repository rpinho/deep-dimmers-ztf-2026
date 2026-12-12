#!/usr/bin/env python3
"""Injection–recovery test of Stage A (approximate) + Stage B (exact code) on real ZTF light curves.
Hosts: 400 random |b|>=10 evaluated stars whose two bands pass the relaxed stability test; points >=0.5 mag fainter than a band's median are removed first so the
host is quiet. A grey trapezoid fade (depth D in both bands, 15% ingress/egress) of duration T is placed
at a random time inside the light curve. Injected points fainter than 20.5 mag are dropped (ZTF
single-epoch depth). Stage A is re-computed per band on catflags==0 points of the band's longest object
id (median/mean/max/skewness, ngoodobs) — the objects table computes these over its own good
epochs, so this part is approximate. Stage B uses evaluate() unchanged. Output: data/injection_recovery.csv"""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import skew
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stageB_lightcurves import evaluate
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIM = 20.5
def stageA_band(d, strict=True):
    d = d[d.catflags == 0]
    if not len(d): return False
    g = d.groupby("oid").size().idxmax(); m = d[d.oid == g].mag.values
    if strict:
        return bool(len(m) >= 30 and 12.5 <= np.median(m) <= 19.5 and m.max() - np.median(m) >= 1.0
                    and m.mean() - np.median(m) >= 0.02 and skew(m) >= 1.0)
    return bool(len(m) >= 20 and 12.5 <= np.median(m) <= 20.5 and m.max() - np.median(m) >= 1.0)
def one(args):
    sid, lc, seed = args
    rng = np.random.default_rng(seed); out = []
    lc = lc.copy()
    for b in ("zg", "zr"):
        k = lc.filtercode == b; med = lc.loc[k & (lc.catflags == 0), "mag"].median()
        lc = lc[~(k & (lc.mag > med + 0.5))]
    t0, t1 = lc.mjd.min(), lc.mjd.max()
    for D in (1.0, 1.5, 2.0, 3.0):
        for T in (10, 30, 100, 300):
            if t1 - t0 < T + 20: continue
            s = rng.uniform(t0, t1 - T); x = lc.copy(); dt = x.mjd - s; ramp = 0.15 * T
            f = np.clip(np.minimum(dt / ramp, (T - dt) / ramp), 0, 1)
            x["mag"] = x.mag + D * f
            x = x[~((f > 0) & (x.mag > LIM))]
            obs = {}
            for b in ("zg", "zr"):
                y = x[(x.filtercode == b) & (x.catflags == 0) & (x.mjd.between(s, s + T)) & (D * np.clip(np.minimum((x.mjd - s) / ramp, (T - (x.mjd - s)) / ramp), 0, 1) >= 1.0)]
                obs[b] = len(y) >= 3 and y.mjd.round().nunique() >= 2 and np.ptp(y.mjd.values) >= min(10, T - 2 * ramp - 1)
            gA = {b: stageA_band(x[x.filtercode == b]) for b in ("zg", "zr")}
            gL = {b: stageA_band(x[x.filtercode == b], False) for b in ("zg", "zr")}
            A_strict = gA["zg"] and gA["zr"]; A_rel = (gA["zg"] or gA["zr"]) and gL["zg"] and gL["zr"]
            e = evaluate(x)
            out.append(dict(star_id=sid, depth=D, dur=T, A_strict=A_strict, A_relaxed=A_rel,
                            B_frozen=bool(e.get("pass_stageB")), B_relaxed_dip=bool(e.get("pass_dip_2band_relaxed")),
                            B_relaxed=bool(e.get("pass_stageB_relaxed")), observable=bool(obs["zg"] and obs["zr"]),
                            r_base=e.get("zr_base"), g_base=e.get("zg_base")))
    return out
if __name__ == "__main__":
    ev = pd.read_csv(os.path.join(ROOT, "_work", "stageB_interim.csv"), low_memory=False)
    ev = ev[(ev.evaluated == True) & (ev.b.abs() >= 10) & (ev.zr_n >= 100) & (ev.zg_n >= 60)
            & (ev.zg_stable_relaxed == True) & (ev.zr_stable_relaxed == True)]  # quiet hosts: the test measures dip recovery
    hosts = ev.sample(400, random_state=1).star_id
    lc = pd.read_parquet(os.path.join(ROOT, "_work", "stageB_all_lc.parquet"))
    lc = lc[lc.star_id.isin(hosts)]
    with ProcessPoolExecutor(10) as ex:
        res = [r for rr in ex.map(one, ((s, g.drop(columns="star_id"), i) for i, (s, g) in enumerate(lc.groupby("star_id")))) for r in rr]
    r = pd.DataFrame(res); r.to_csv(os.path.join(ROOT, "data", "injection_recovery.csv"), index=False)
    r["A_or"] = r.A_strict | r.A_relaxed
    r["full_relaxed"] = r.A_or & r.B_relaxed; r["full_frozen"] = r.A_strict & r.B_frozen
    print(r.groupby(["depth", "dur"])[["A_strict", "A_or", "B_frozen", "B_relaxed", "full_frozen", "full_relaxed"]].mean().round(2).to_string())
    o = r[r.observable]
    print("observable fraction:"); print(r.groupby(["depth", "dur"]).observable.mean().unstack().round(2))
    print("given observable:"); print(o.groupby(["depth", "dur"])[["A_or", "B_relaxed_dip", "B_relaxed", "full_relaxed"]].mean().round(2).to_string())
    print("by host r baseline (full_relaxed, D>=2, T>=30):")
    q = r[(r.depth >= 2) & (r.dur >= 30)]
    print(q.groupby(pd.cut(q.r_base, [12, 16, 18, 19, 20, 21])).full_relaxed.agg(["mean", "size"]).round(2))
