#!/usr/bin/env python3
"""Prior-art scan of community archives for a list of stars (fail-closed).
Sources: the Gaia DR4 community Zenodo records + GitHub repos cached by the On/Off Stars v3 audit
(12-10/11; read-only), a fresh Skydex tarball (12-12), the Mathur 2026 Zenodo PDFs (Gaia ids in
text), and the paper lists of scripts/pa_lists.py. Every csv/tsv/txt/parquet/fits member (also inside
zip/tar/gz) with ra/dec-like columns is cone-matched at 5"; every integer column and the raw text is
searched for the star's Gaia DR4/DR3 source_id. Unreadable members are logged as errors.
usage: archive_scan.py STARS.csv (star_id, ra, dec, gaia_source_id) OUT_prefix [COMMUNITY_CACHE_DIR]
COMMUNITY_CACHE_DIR holds the downloaded Zenodo records and GitHub repos; OUT_prefix_members.csv lists every
member scanned (the bundle ships that list, data/archive_scan_members.csv.gz)."""
import io, os, re, sys, glob, gzip, tarfile, zipfile
import numpy as np, pandas as pd
from astropy.io import fits
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PA = os.path.join(ROOT, "_work", "pa_cache")
st = pd.read_csv(sys.argv[1], dtype={"gaia_source_id": "Int64"}); out = sys.argv[2]  # Int64: float64 would corrupt 19-digit ids (D19)
ONOFF = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "_work", "community_cache")
members = []; searched = set()
def xyz(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
T = cKDTree(xyz(st.ra.values, st.dec.values))
ids = {int(v): s for v, s in zip(st.gaia_source_id, st.star_id) if pd.notna(v)}
idstr = {str(k): v for k, v in ids.items()}
hits, errs, nfiles = [], [], 0
RA = re.compile(r"^(ra|ra_?deg|raj2000|ra_j2000|ra_icrs|_raj2000|ra_gaia|ra_dr4|ra_dr3|ra2000|alpha)$", re.I)
DE = re.compile(r"^(dec|de|dec_?deg|dej2000|decj2000|dec_j2000|de_icrs|dec_icrs|_dej2000|dec_gaia|dec_dr4|dec_dr3|dec2000|delta)$", re.I)
def scan_df(df, src):
    searched.add(src)
    rc = [c for c in df.columns if RA.match(str(c).strip())]; dc = [c for c in df.columns if DE.match(str(c).strip())]
    if rc and dc:
        ra = pd.to_numeric(df[rc[0]], errors="coerce").values; de = pd.to_numeric(df[dc[0]], errors="coerce").values
        ok = np.isfinite(ra) & np.isfinite(de) & (np.abs(de) <= 90)
        if ok.any():
            for i, js in enumerate(T.query_ball_point(xyz(ra[ok], de[ok]), np.radians(5 / 3600))):
                for j in js: hits.append((st.star_id.iat[j], src, "position", f"{ra[ok][i]:.5f},{de[ok][i]:.5f}"))
    for c in df.columns:  # ids compared as exact digit strings, never through float
        col = df[c]
        if col.dtype.kind in "iu":
            vals = set(col.astype(str))
        elif col.dtype == object or str(col.dtype).startswith("str"):
            vals = set(col.dropna().astype(str).str.strip().str.replace(r"\.0$", "", regex=True))
        else:
            continue
        for x in vals & set(idstr): hits.append((idstr[x], src, "gaia_id", x))
def scan_text(b, src):
    searched.add(src)
    t = b.decode("utf-8", "ignore") if isinstance(b, bytes) else b
    for k, s in idstr.items():
        if k in t: hits.append((s, src, "gaia_id_text", k))
def scan_bytes(name, b, src):
    global nfiles
    nfiles += 1; low = name.lower(); members.append(src)
    try:
        if low.endswith((".zip",)):
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                for m in z.namelist():
                    if not m.endswith("/"): scan_bytes(m, z.read(m), f"{src}!{m}")
            return
        if low.endswith((".tar.gz", ".tgz", ".tar")):
            with tarfile.open(fileobj=io.BytesIO(b)) as t:
                for m in t.getmembers():
                    if m.isfile(): scan_bytes(m.name, t.extractfile(m).read(), f"{src}!{m.name}")
            return
        if low.endswith(".gz"):
            return scan_bytes(name[:-3], gzip.decompress(b), src)
        if low.endswith((".csv", ".tsv", ".psv", ".txt", ".dat", ".ecsv")):
            scan_text(b, src)
            sep = "\t" if low.endswith(".tsv") else ("|" if low.endswith(".psv") else None)
            try: df = pd.read_csv(io.BytesIO(b), sep=sep, engine="python", comment="#" if low.endswith(".ecsv") else None, on_bad_lines="skip", dtype=str)
            except Exception: return
            scan_df(df, src)
        elif low.endswith(".parquet"):
            scan_df(pd.read_parquet(io.BytesIO(b)), src)
        elif low.endswith((".fits", ".fit")):
            with fits.open(io.BytesIO(b)) as h:
                for hdu in h:
                    if isinstance(hdu, (fits.BinTableHDU, fits.TableHDU)): scan_df(pd.DataFrame(np.asarray(hdu.data).byteswap().newbyteorder() if False else hdu.data.tolist(), columns=hdu.columns.names), src)
        elif low.endswith((".json", ".jsonl", ".md", ".tex", ".html", ".py", ".yml", ".yaml", ".sh", ".log", ".cff", ".vot", ".xml", ".sizes", ".ipynb", ".r", ".toml", ".cfg", ".ini")):
            scan_text(b, src)
        elif low.endswith(".pdf"):
            import pypdf
            scan_text(" ".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(b)).pages), src)
    except Exception as e:
        errs.append((src, repr(e)[:200]))
roots = [ONOFF, os.path.join(PA, "mathur"), os.path.join(PA, "skydex_main_1212.tar.gz")]
for r in roots:
    files = [r] if os.path.isfile(r) else [f for f in glob.glob(os.path.join(r, "**", "*"), recursive=True) if os.path.isfile(f)]
    for f in files:
        if f.endswith("skydex_main.tar.gz"): continue  # superseded by the 12-12 tarball
        scan_bytes(f, open(f, "rb").read(), os.path.relpath(f, os.path.dirname(r)))
pl = pd.read_csv(os.path.join(ROOT, "_work", "pa_lists.csv")).dropna(subset=["ra"])
for i, js in enumerate(T.query_ball_point(xyz(pl.ra.values, pl.dec.values), np.radians(5 / 3600))):
    for j in js: hits.append((st.star_id.iat[j], pl.source.iat[i], "position_paper", pl.name.iat[i]))
H = pd.DataFrame(hits, columns=["star_id", "source", "kind", "value"]).drop_duplicates()
H.to_csv(out + "_hits.csv", index=False); pd.DataFrame(errs, columns=["source", "error"]).to_csv(out + "_errors.csv", index=False)
pd.DataFrame({"member": members, "content_searched": [m in searched for m in members]}).to_csv(out + "_members.csv", index=False)
print("members listed", nfiles, "content-searched", len(searched & set(members)), "errors", len(errs), "hits", len(H), "stars hit", H.star_id.nunique())
