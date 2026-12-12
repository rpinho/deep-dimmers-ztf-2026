#!/usr/bin/env python3
"""Fail-closed catalogue cones around the candidate and around a positive control for each catalogue.
A catalogue counts as CLEAR for the candidate only if the query returns without error AND the
control position returns >= 1 row. Output: data/prior_art_candidate_catalogs.csv"""
import io, os, requests, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
CAND = (313.117344, 24.631854)
# (catalogue, radius arcsec, control ra, dec, what it tests)
CATS = [("B/vsx", 10, 245.22408, 59.43958, "VSX (control Gaia20cdd)"),
        ("J/ApJS/249/18", 5, 245.22401, 59.43956, "ZTF periodic variables, Chen+2020 (control Gaia20cdd)"),
        ("J/AJ/156/241", 5, 245.22403, 59.43955, "ATLAS variables, Heinze+2018 (control Gaia20cdd)"),
        ("II/366", 10, 184.5397, -5.90327, "ASAS-SN variables (control ASASSN-V J121809.62-055411.8)"),
        ("I/358", 5, 184.54000539557, -5.90328274008, "Gaia DR3 variability classes (control same EB)"),
        ("II/335", 5, 245.22408, 59.43958, "GALEX GUVcat AIS (UV; control Gaia20cdd, a CV)"),
        ("IX/58", 30, 245.22408, 59.43958, "Swift 2SXPS X-ray (control Gaia20cdd; may be empty)"),
        ("IX/69", 15, 83.63308, 22.0145, "XMM 4XMM-DR13 (control Crab)"),
        ("J/A+A/588/A103", 60, 83.63308, 22.0145, "ROSAT 2RXS (control Crab)"),
        ("II/328/allwise", 5, 245.22408, 59.43958, "AllWISE"),
        ("II/365/catwise", 5, 245.22408, 59.43958, "CatWISE2020"),
        ("J/ApJS/254/33", 5, 280.0, 0.0, "SPICY YSO candidates (control: none chosen, informative only)")]
def q(src, ra, dec, r):
    t = requests.get(V, params={"-source": src, "-c": f"{ra} {dec}", "-c.rs": r, "-out.max": 50}, timeout=180).text
    if "#INFO\tError" in t or "Error=" in t: return "ERROR", 0
    body = [l for l in t.splitlines() if l and not l.startswith("#")]
    # each table block: header, units, dashes, rows
    n, k = 0, 0
    for l in body:
        if l.startswith("---"): k = 1; continue
        if k and not l.startswith("_") and l.strip(): n += 1
    return "OK", n
rows = []
for src, r, cra, cdec, what in CATS:
    s1, n1 = q(src, *CAND, r); s2, n2 = q(src, cra, cdec, r)
    status = "HIT" if s1 == "OK" and n1 else ("CLEAR" if s1 == "OK" and n2 else "UNVERIFIED")
    rows.append(dict(catalogue=src, radius_arcsec=r, what=what, candidate_rows=n1, control_rows=n2, status=status))
d = pd.DataFrame(rows); d.to_csv(os.path.join(ROOT, "data", "prior_art_candidate_catalogs.csv"), index=False); print(d.to_string())
