#!/usr/bin/env python3
"""FREEZE Stage B periodic-eclipse check for survivors: Box Least Squares on the zr light curve
(catflags==0) over 0.2-30 d, plus a long-period scan 30-1500 d reported for review only.
For each, the fraction of dip points (>=1 mag below baseline) that fall within the best box
(phase-folded). FLAG_PERIODIC_SHORT if fraction >= 0.8 at P < 30 d with SDE >= 10.
usage: periodicity.py IN.csv OUT.csv   (IN: star_id)"""
import os, sys
import numpy as np, pandas as pd
from astropy.timeseries import BoxLeastSquares
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def scan(t, y, pmin, pmax, n=20000):
    bls = BoxLeastSquares(t, y)
    periods = np.exp(np.linspace(np.log(pmin), np.log(pmax), n))
    durs = [d for d in (0.05, 0.1, 0.2, 0.5, 1.0, 3.0, 10.0) if d < pmin * 0.5] or [pmin * 0.2]
    r = bls.power(periods, durs, objective="snr")
    p = r.power; sde = (p.max() - p.mean()) / p.std()
    i = int(np.argmax(p))
    return periods[i], r.duration[i], r.transit_time[i], sde


def frac_in_box(t, dip, P, dur, t0):
    ph = ((t - t0) / P + 0.5) % 1 - 0.5
    inbox = np.abs(ph * P) <= dur
    return float(inbox[dip].mean()) if dip.any() else np.nan


if __name__ == "__main__":
    ids = pd.read_csv(sys.argv[1]).star_id.tolist()
    lc_all = pd.read_parquet(os.path.join(ROOT, "_work", "stageB_all_lc.parquet"))
    lc_all = lc_all[lc_all.star_id.isin(ids) & (lc_all.catflags == 0) & lc_all.mag.notna()]
    rows = []
    for sid, lc in lc_all.groupby("star_id"):
        x = lc[lc.filtercode == "zr"].sort_values("mjd")
        t, m = x.mjd.values, x.mag.values
        base = np.median(m); y = -(m - base); dip = m >= base + 1.0
        o = {"star_id": sid}
        if len(t) >= 30:
            P, d, t0, sde = scan(t, y, 0.2, 30.0)
            o.update(P_short=P, sde_short=sde, frac_dip_in_box_short=frac_in_box(t, dip, P, d, t0))
            P2, d2, t02, sde2 = scan(t, y, 30.0, 1500.0, 6000)
            o.update(P_long=P2, sde_long=sde2, frac_dip_in_box_long=frac_in_box(t, dip, P2, d2, t02))
            o["FLAG_PERIODIC_SHORT"] = bool(sde >= 10 and o["frac_dip_in_box_short"] >= 0.8)
        rows.append(o)
    pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
    print(pd.DataFrame(rows).to_string())
