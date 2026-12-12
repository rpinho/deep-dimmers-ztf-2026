#!/usr/bin/env python3
"""Stage A: scan every row of the ZTF DR23 objects HATS table (public, AWS) and keep
per-band rows passing the frozen prefilter (FREEZE.txt). One output parquet per partition."""
import os, sys, time
import pyarrow as pa, pyarrow.fs as pfs, pyarrow.parquet as pq, pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor, as_completed
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_work", "stageA_parts"); os.makedirs(OUT, exist_ok=True)
OUT_L = os.path.join(ROOT, "_work", "stageA_loose"); os.makedirs(OUT_L, exist_ok=True)
BASE = "ipac-irsa-ztf/contributed/dr23/objects/hats/ztf_dr23_objects-hats/dataset"
COLS = ["oid","ra","dec","fid","ngoodobs","medianmag","meanmag","maxmag","skewness"]
fs = pfs.S3FileSystem(anonymous=True, region="us-east-1")

def filt(t):
    conds = [pc.greater_equal(t["ngoodobs"], 30),
             pc.greater_equal(t["medianmag"], 12.5), pc.less_equal(t["medianmag"], 19.5),
             pc.greater_equal(pc.subtract(t["maxmag"], t["medianmag"]), 1.0),
             pc.greater_equal(pc.subtract(t["meanmag"], t["medianmag"]), 0.02),
             pc.greater_equal(t["skewness"], 1.0)]
    m = conds[0]
    for c in conds[1:]: m = pc.and_kleene(m, c)
    return t.filter(pc.fill_null(m, False))

def loose(t):
    """Companion rows (DEVIATIONS D2/D5): zg/zr rows with any >=1 mag faint excursion."""
    conds = [pc.greater_equal(t["ngoodobs"], 20), pc.less_equal(t["medianmag"], 20.5),
             pc.greater_equal(t["medianmag"], 12.5), pc.less_equal(t["fid"], 2),
             pc.greater_equal(pc.subtract(t["maxmag"], t["medianmag"]), 1.0)]
    m = conds[0]
    for c in conds[1:]: m = pc.and_kleene(m, c)
    return t.filter(pc.fill_null(m, False))

def one(path):
    tag = path.split("dataset/")[1].replace("/", "_").replace(".snappy.parquet", "")
    dst = os.path.join(OUT, tag + ".parquet")
    dstl = os.path.join(OUT_L, tag + ".parquet")
    if os.path.exists(dst) and os.path.exists(dstl): return tag, -1, -1
    for attempt in range(5):
        try:
            f = pq.ParquetFile(path, filesystem=fs)
            keep, keepl, n = [], [], 0
            for rg in range(f.num_row_groups):
                t = f.read_row_group(rg, columns=COLS); n += t.num_rows
                keep.append(filt(t)); keepl.append(loose(t))
            out = pa.concat_tables(keep)
            pq.write_table(out, dst + ".tmp"); os.replace(dst + ".tmp", dst)
            pq.write_table(pa.concat_tables(keepl), dstl + ".tmp"); os.replace(dstl + ".tmp", dstl)
            with open(os.path.join(OUT, "_rows.log"), "a") as L: L.write(f"{tag}\t{n}\t{out.num_rows}\n")
            return tag, n, out.num_rows
        except Exception as e:
            err = e; time.sleep(5 * (attempt + 1))
    return tag, -2, str(err)

if __name__ == "__main__":
    import csv, urllib.request
    pi = urllib.request.urlopen("https://ipac-irsa-ztf.s3.amazonaws.com/" + BASE.split("/",1)[1].rsplit("/dataset",1)[0] + "/partition_info.csv").read().decode().splitlines()
    files = [f"{BASE}/Norder={r['Norder']}/Dir={r['Dir']}/Npix={r['Npix']}/part0.snappy.parquet" for r in csv.DictReader(pi)]
    if len(sys.argv) > 1: files = files[: int(sys.argv[1])]
    print(len(files), "partition files", flush=True)
    t0 = time.time(); tot = kept = 0
    with ThreadPoolExecutor(int(os.environ.get("NTHREAD", 12))) as ex:
        for k, fut in enumerate(as_completed([ex.submit(one, p) for p in files])):
            tag, n, m = fut.result()
            if isinstance(n, int) and n > 0: tot += n; kept += m
            if n == -2: print("FAIL", tag, m, flush=True)
            if k % 20 == 0: print(f"{k+1}/{len(files)} rows={tot:,} kept={kept:,} {time.time()-t0:.0f}s", flush=True)
    print("DONE rows", tot, "kept", kept, flush=True)
