#!/usr/bin/env python3
"""ASAS-SN V3 light curves (public, asassn-v3.ifa.hawaii.edu) for a list of stars.
Reports per band: n, baseline median, points >= 1 mag below baseline (detections only),
and the time span of those points. Bright-star check, independent of ZTF.
usage: vet_asassn_v3.py IN.csv OUT.csv   (IN: star_id, ra, dec)"""
import io, os, sys, time
import numpy as np, pandas as pd, requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "_work", "asassn_cache"); os.makedirs(CACHE, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "deep-dimmers-ground/0.1 (open science)"
API = "https://asassn-v3.ifa.hawaii.edu/v3/stars"


def get(sid, ra, dec):
    p = os.path.join(CACHE, f"{sid}.csv")
    if os.path.exists(p):
        return "OK", (pd.read_csv(p, comment="#") if os.path.getsize(p) > 5 else pd.DataFrame())
    for att in range(4):
        try:
            j = S.get(f"{API}/cone", params={"ra": ra, "dec": dec, "r": 5, "limit": 3, "format": "json"}, timeout=40).json()
            rows = j.get("rows", [])
            if not rows:
                open(p, "w").write(""); return "OK", pd.DataFrame()
            star = rows[0]["star_id"]
            r = S.get(f"{API}/{star}/lc", params={"aperture": "default", "band": "all", "cols": "lean",
                      "coverage": "available", "error_model": "legacy", "exclude_quality": "0",
                      "fields": "all", "format": "csv", "rows": "all"}, timeout=90)
            if r.status_code == 200:
                open(p, "w").write(r.text)
                return "OK", pd.read_csv(io.StringIO(r.text), comment="#")
        except Exception:
            time.sleep(3 * (att + 1))
    return "ERR", None


def summarize(d):
    """V3 columns: bjd, mag, mag_err, limit, flux, quality, detected, band. Uses detections with
    quality==0 (if present) for the baseline; also counts non-detections whose limit is
    >= 1 mag fainter than baseline would be undetectable... so reports dips among detections and
    'deep upper limits' (limit fainter than baseline+1 while undetected) separately."""
    out = {}
    if d is None or not len(d):
        return out
    for b, x in d.groupby("band"):
        det = x[(x["detected"] == 1) & (x["mag_err"] < 1)]
        if "quality" in x:
            det = det[det["quality"] == 0] if (det["quality"] == 0).sum() >= 10 else det
        if len(det) < 10:
            continue
        m = det["mag"].astype(float).values; tt = det["bjd"].astype(float).values - 2400000.5
        base = float(np.median(m)); dip = m >= base + 1.0
        nd = x[(x["detected"] == 0) & (x["limit"] > base + 1.0)]
        out.update({f"as_{b}_n": len(m), f"as_{b}_base": round(base, 3), f"as_{b}_ndip": int(dip.sum()),
                    f"as_{b}_dip_mjd0": float(tt[dip].min()) if dip.any() else np.nan,
                    f"as_{b}_dip_mjd1": float(tt[dip].max()) if dip.any() else np.nan,
                    f"as_{b}_n_deep_nondet": int(len(nd))})
    return out


if __name__ == "__main__":
    df = pd.read_csv(sys.argv[1])
    rows = []
    for r in df.itertuples():
        st, d = get(r.star_id, r.ra, r.dec)
        o = {"star_id": r.star_id, "asassn_status": st}
        o.update(summarize(d)); rows.append(o)
        print(r.star_id, st, flush=True)
    pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
