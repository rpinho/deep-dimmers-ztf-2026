#!/usr/bin/env python3
"""Plot cached ZTF DR23 (and ASAS-SN V3 if cached) light curves for a list of stars.
usage: plot_lcs.py IN.csv OUTDIR   (IN: star_id[, label])"""
import os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COL = {"zg": "#2a7f62", "zr": "#c0392b", "zi": "#7d3c98"}


def plot(sid, label, outdir):
    global ALL
    if "ALL" not in globals():
        ALL = pd.read_parquet(os.path.join(ROOT, "_work", "stageB_all_lc.parquet"))
    lc = ALL[ALL.star_id == sid]
    if not len(lc):
        return False
    lc = lc[(lc.catflags == 0) & lc.mag.notna()]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for b, x in lc.groupby("filtercode"):
        ax.errorbar(x.mjd, x.mag, x.magerr, fmt=".", ms=3, lw=0.5, color=COL.get(b, "k"), label=f"ZTF {b[1]}")
    a = os.path.join(ROOT, "_work", "asassn_cache", f"{sid}.csv")
    if os.path.exists(a) and os.path.getsize(a) > 5:
        d = pd.read_csv(a, comment="#")
        d = d[(d.detected == 1) & (d.mag_err < 1) & (d.band == "g")]
        if len(d):
            ax.plot(d.bjd - 2400000.5, d.mag, ".", ms=2, color="0.6", alpha=0.5, label="ASAS-SN g", zorder=0)
    ax.invert_yaxis(); ax.set_xlabel("MJD"); ax.set_ylabel("mag")
    ax.set_title(f"{label}  (ZTF star_id {sid})", fontsize=9); ax.legend(fontsize=7, markerscale=2)
    fig.tight_layout(); fig.savefig(os.path.join(outdir, f"{label}_{sid}.png".replace(" ", "_").replace("/", "-")), dpi=110)
    plt.close(fig)
    return True


if __name__ == "__main__":
    df = pd.read_csv(sys.argv[1]); os.makedirs(sys.argv[2], exist_ok=True)
    for r in df.itertuples():
        plot(r.star_id, getattr(r, "label", "cand"), sys.argv[2])
