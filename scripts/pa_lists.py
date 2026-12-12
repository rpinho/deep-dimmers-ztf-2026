#!/usr/bin/env python3
"""Coordinates of objects in the ground-survey dipper papers (arXiv e-print sources, fetched to
_work/pa_cache/arxiv/<id>/x). Writes _work/pa_lists.csv: source, name, ra, dec, tol_arcsec.
Tzanidakis+2025: the full 81-row machine-readable table (IOP, apjadf5bbt2_mrt.txt), plus the TeX
positions and ZTF names resolved through the ALeRCE API (fail-closed: unresolved names are written with NaN
coordinates and counted in the report as a search limit)."""
import os, re, glob, requests
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "_work", "pa_cache", "arxiv")
rows = []
row_re = re.compile(r"^\s*(\S+)\s*&\s*([0-9]{1,3}\.[0-9]{3,})\s*&\s*\$?([-+]?[0-9]{1,2}\.[0-9]{3,})")
def tex_rows(path, src, tol):
    t = open(path, errors="ignore").read().replace("$-$", "-").replace("$+$", "+")
    for line in t.splitlines():
        m = row_re.match(line)
        if m: rows.append((src, m.group(1), float(m.group(2)), float(m.group(3)), tol))
    return t
t = tex_rows(f"{A}/2508.03964/x/sample631.tex", "Tzanidakis2025", 2.0)
for line in t.splitlines():  # deluxetable of contaminants: "ra & $+dec$ &"
    m = re.match(r"^\s*([0-9]{1,3}\.[0-9]{3,})\s*&\s*\$?([-+]?[0-9]{1,2}\.[0-9]{3,})", line)
    if m: rows.append(("Tzanidakis2025", "contam_tab", float(m.group(1)), float(m.group(2)), 2.0))
for z in sorted(set(re.findall(r"ZTF[12][0-9][a-z]{7}", t))):
    try:
        j = requests.get(f"https://api.alerce.online/ztf/v1/objects/{z}", timeout=60).json()
        rows.append(("Tzanidakis2025", z, j["meanra"], j["meandec"], 2.0))
    except Exception as e:
        rows.append(("Tzanidakis2025", z + " UNRESOLVED", float("nan"), float("nan"), 2.0))
# full machine-readable Table 2 of Tzanidakis+2025 (ApJ 991, 118), all 81 stars
for line in open(os.path.join(ROOT, "_work", "pa_cache", "tz_revision1_t2.txt")):
    m = re.match(r"^\s*(\d{15,19})\s+([0-9.]+)\s+([-+]?[0-9.]+)\s", line)
    if m: rows.append(("Tzanidakis2025_MRT", m.group(1), float(m.group(2)), float(m.group(3)), 2.0))
tex_rows(f"{A}/2507.19594/x/main.tex", "JoHantgen2026", 2.0)
for n in sorted(set(re.findall(r"2MJ\d{8}\$?[+-]\$?\d{7}", open(f"{A}/2507.07174/x/anc/Candidates.csv").read()))):
    s = n.replace("$", "").replace("2MJ", "")
    m = re.match(r"(\d{2})(\d{2})(\d{2}\.?\d*)([+-])(\d{2})(\d{2})(\d{2}\.?\d*)", s)
    if not m: continue
    ra = (int(m[1]) + int(m[2]) / 60 + float(m[3][:2] + "." + m[3][2:]) / 3600) * 15
    dec = (int(m[5]) + int(m[6]) / 60 + float(m[7][:2] + "." + m[7][2:]) / 3600) * (1 if m[4] == "+" else -1)
    rows.append(("Petz2025_Candidates", n.replace("$", ""), ra, dec, 2.0))
t = open(f"{A}/2601.16828/x/main_latest.tex", errors="ignore").read()
ras = re.findall(r"\$(\d{2})\^\{\\rm h\}(\d{2})\^\{\\rm m\}(\d{2})\\fs(\d+)\$", t)
decs = re.findall(r"\$([+-]\d{2})\\arcdeg(\d{2})\\arcmin(\d{2})\\farcs(\d)\$", t)
for k, (r, d) in enumerate(zip(ras, decs)):
    sc = SkyCoord(f"{r[0]}h{r[1]}m{r[2]}.{r[3]}s", f"{d[0]}d{d[1]}m{d[2]}.{d[3]}s")
    rows.append(("Hu2026_ZTF-CBO", f"ZTF-CBO-{k+1}", sc.ra.deg, sc.dec.deg, 2.0))
o = pd.DataFrame(rows, columns=["source", "name", "ra", "dec", "tol_arcsec"])
o.to_csv(os.path.join(ROOT, "_work", "pa_lists.csv"), index=False)
print(o.groupby("source").size(), o.ra.isna().sum(), "unresolved")
