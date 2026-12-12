#!/usr/bin/env python3
"""Read ZTF DR23 light curves straight from the public HATS Parquet on AWS
(s3://ipac-irsa-ztf/contributed/dr23/lc/hats/), selecting row groups by _healpix_29.
Returns the same long-format columns the IRSA light-curve service gives
(oid, mjd, mag, magerr, catflags, filtercode, field, ccdid, qid)."""
import csv, os, urllib.request
import numpy as np, pandas as pd, healpy as hp
import pyarrow.fs as pfs, pyarrow.parquet as pq, pyarrow.compute as pc

B = "ipac-irsa-ztf/contributed/dr23/lc/hats/ztf_dr23_lc-hats"
FS = pfs.S3FileSystem(anonymous=True, region="us-east-1")
_PI = None
_META = {}
COLS_LIGHT = ["objectid", "filterid", "fieldid", "rcid", "objra", "objdec",
              "lightcurve.hmjd", "lightcurve.mag", "lightcurve.catflags"]
COLS_FULL = COLS_LIGHT + ["lightcurve.magerr"]


def partitions():
    global _PI
    if _PI is None:
        url = "https://ipac-irsa-ztf.s3.amazonaws.com/" + B.split("/", 1)[1] + "/partition_info.csv"
        rows = list(csv.DictReader(urllib.request.urlopen(url).read().decode().splitlines()))
        _PI = {(int(r["Norder"]), int(r["Npix"])): r for r in rows}
    return _PI


def hp29(ra, dec):
    return int(hp.ang2pix(2 ** 29, ra, dec, nest=True, lonlat=True))


def part_for(h29):
    pi = partitions()
    for k in range(0, 8):
        key = (k, h29 >> (2 * (29 - k)))
        if key in pi:
            r = pi[key]
            return f"{B}/dataset/Norder={r['Norder']}/Dir={r['Dir']}/Npix={r['Npix']}/part0.snappy.parquet"
    return None


def _meta(path):
    if path not in _META:
        f = pq.ParquetFile(path, filesystem=FS, pre_buffer=True)
        md = f.metadata
        icol = md.schema.to_arrow_schema().get_field_index("_healpix_29")
        rgs = []
        for i in range(md.num_row_groups):
            st = md.row_group(i).column(icol).statistics
            rgs.append((st.min, st.max))
        _META[path] = rgs
    return _META[path]


def fetch_group(path, targets, radius_arcsec=1.5, with_err=False):
    """targets: list of (key, ra, dec). Reads each needed row group once. Returns {key: DataFrame}."""
    rgs = _meta(path)
    want = {}
    for key, ra, dec in targets:
        h = hp29(ra, dec)
        # take the order-14 (~13") block containing h as the range
        lo = (h >> 30) << 30; hi = lo + (1 << 30) - 1
        idx = [i for i, (a, b) in enumerate(rgs) if not (b < lo or a > hi)]
        for i in idx:
            want.setdefault(i, []).append((key, ra, dec))
    f = pq.ParquetFile(path, filesystem=FS, pre_buffer=True)
    out = {k: [] for k, _, _ in targets}
    for i, tl in sorted(want.items()):
        t = f.read_row_group(i, columns=COLS_FULL if with_err else COLS_LIGHT)
        ra_a = t["objra"].to_numpy().astype(float); de_a = t["objdec"].to_numpy().astype(float)
        for key, ra, dec in tl:
            d = np.hypot((ra_a - ra) * np.cos(np.radians(dec)), de_a - dec) * 3600
            sel = np.nonzero(d < radius_arcsec)[0]
            for j in sel:
                lc = t["lightcurve"][int(j)].as_py()
                n = len(lc["hmjd"])
                rc = int(t["rcid"][int(j)].as_py())
                out[key].append(pd.DataFrame({
                    "oid": int(t["objectid"][int(j)].as_py()),
                    "mjd": np.asarray(lc["hmjd"], float), "mag": np.asarray(lc["mag"], float),
                    "magerr": np.asarray(lc["magerr"], float) if with_err else np.full(n, np.nan), "catflags": np.asarray(lc["catflags"], int),
                    "filtercode": {1: "zg", 2: "zr", 3: "zi"}[int(t["filterid"][int(j)].as_py())],
                    "field": int(t["fieldid"][int(j)].as_py()), "ccdid": rc // 4 + 1, "qid": rc % 4 + 1,
                    "sep_arcsec": float(d[j])}, index=range(n)))
    return {k: (pd.concat(v, ignore_index=True) if v else pd.DataFrame()) for k, v in out.items()}
