#!/usr/bin/env python3
"""Neighbour test for the candidate: every ZTF object within 30" in the same field/CCD/quadrant as the candidate,
median magnitude after 2021-03-14 minus before (catflags = 0, >= 10 points on each side). A calibration or
reference-image problem in those quadrants would shift the neighbours too.
Input: data/raw/ztf_irsa_30arcsec_642208400017548.csv (IRSA nph_light_curves, POS CIRCLE 30", fetched by this script
with --fetch). Output: data/candidate_neighbours.csv."""
import io, os, sys
import numpy as np, pandas as pd, requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "ztf_irsa_30arcsec_642208400017548.csv")
RA, DEC, T0 = 313.117348, 24.631827, 59280.0
if "--fetch" in sys.argv:
    r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves",
                     params={"POS": f"CIRCLE {RA} {DEC} 0.008333", "BANDNAME": "g,r", "FORMAT": "csv"}, timeout=900)
    r.raise_for_status(); open(RAW, "w").write(r.text)
d = pd.read_csv(RAW)
for k in ("field", "ccdid", "qid"): d[k] = [int(str(v), 0) for v in d[k]]
d = d[(d.catflags == 0) & d.mag.notna()]
sep = 3600 * np.hypot((d.ra - RA) * np.cos(np.radians(DEC)), d.dec - DEC)
d["sep"] = sep
cand = d.groupby("oid").sep.median() < 1.5
quads = set(map(tuple, d[d.oid.isin(cand[cand].index)][["field", "ccdid", "qid"]].drop_duplicates().values))
rows = []
for oid, x in d.groupby("oid"):
    if (x.field.iat[0], x.ccdid.iat[0], x.qid.iat[0]) not in quads: continue
    pre, post = x[x.mjd < T0], x[x.mjd >= T0]
    if len(pre) < 10 or len(post) < 10: continue
    rows.append(dict(oid=oid, is_candidate=bool(cand.get(oid, False)), sep_arcsec=round(float(x.sep.median()), 2),
                     filter=x.filtercode.iat[0], field=x.field.iat[0], ccdid=x.ccdid.iat[0], qid=x.qid.iat[0],
                     median_pre=round(float(pre.mag.median()), 3), n_pre=len(pre), n_post=len(post),
                     shift_post_minus_pre=round(float(post.mag.median() - pre.mag.median()), 3)))
o = pd.DataFrame(rows).sort_values(["is_candidate", "sep_arcsec"], ascending=[False, True])
o.to_csv(os.path.join(ROOT, "data", "candidate_neighbours.csv"), index=False)
nb = o[~o.is_candidate]
print(o[o.is_candidate].to_string(index=False))
print(f"neighbours: {len(nb)} light curves of {nb.oid.nunique()} objects; shift range {nb.shift_post_minus_pre.min():+.3f} to {nb.shift_post_minus_pre.max():+.3f} mag; |shift| > 0.1: {(nb.shift_post_minus_pre.abs() > 0.1).sum()}")
