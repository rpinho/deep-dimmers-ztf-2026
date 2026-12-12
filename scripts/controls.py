#!/usr/bin/env python3
"""Control recovery table (FREEZE.txt CONTROLS). Stage A: the control's rows in data/stageA_stars.csv
(within 1.5"). Stage B: evaluate() on the control's IRSA light curve (all ids within 1.5", cut at the last
DR23 epoch MJD 60613.55; IRSA POS query, 1.5", fetched 12-12 into data/raw/controls/<name>.csv), plus the pass-2 noise-aware stability with the light
curve's own magerr. ASAS-SN V3 dip counts from data/raw/controls/ctrl_asassn.csv. Writes data/controls_recovery.csv."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stageB_lightcurves import evaluate
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = pd.read_csv(os.path.join(ROOT, "data", "controls.csv"))
A = pd.read_csv(os.path.join(ROOT, "data", "stageA_stars.csv.gz"))
RAW = os.path.join(ROOT, "data", "raw", "controls")
asn = pd.read_csv(os.path.join(RAW, "ctrl_asassn.csv")).set_index("star_id")
out = []
for r in c.itertuples():
    o = {"name": r.name, "source_id": r.source_id, "ra": r.ra, "dec": r.dec}
    sep = np.hypot((A.ra - r.ra) * np.cos(np.radians(r.dec)), A.dec - r.dec) * 3600
    a = A[sep < 1.5]
    o["stageA_rows"] = len(a); o["stageA_strict_2band"] = bool(a.tier_strict_A.any()) if len(a) else False
    o["stageA_relaxed"] = bool(a.tier_relaxed_A.any()) if len(a) else False
    p = os.path.join(RAW, f"{r.name}.csv")
    lc = pd.read_csv(p) if os.path.exists(p) and os.path.getsize(p) > 0 else pd.DataFrame()
    if len(lc) and "ccdid" in lc:
        for k in ("field", "ccdid", "qid"): lc[k] = [int(str(v), 0) for v in lc[k]]
    if len(lc) and "mjd" in lc:
        lc = lc[lc.mjd <= 60613.54707]
        e = evaluate(lc)
        o.update({k: e.get(k) for k in ["zg_n", "zr_n", "zg_pass_band", "zr_pass_band", "zg_ep_dur", "zr_ep_dur", "zg_ep_depth",
                                        "zr_ep_depth", "zg_sig_base", "zr_sig_base", "zg_magerr_base", "zr_magerr_base",
                                        "zg_stable_relaxed", "zr_stable_relaxed", "pass_dip_2band", "pass_stageB", "pass_dip_2band_relaxed", "pass_stageB_relaxed"]})
        o["ztf_span_d"] = float(lc.mjd.max() - lc.mjd.min())
    else:
        o["zg_n"] = o["zr_n"] = 0
    if r.source_id in asn.index:
        q = asn.loc[r.source_id]
        o.update(asassn_g_n=q.get("as_g_n"), asassn_g_dips=q.get("as_g_ndip"), asassn_V_n=q.get("as_V_n"), asassn_V_dips=q.get("as_V_ndip"))
    out.append(o)
d = pd.DataFrame(out); d.to_csv(os.path.join(ROOT, "data", "controls_recovery.csv"), index=False)
print(d.drop(columns=["ra", "dec"]).to_string())
