#!/usr/bin/env python3
"""Stage B light-curve fetch from the public DR23 light-curve HATS Parquet, reading only the
row groups that hold each needed object id (rows are sorted by objectid in a partition).
Writes one long-format parquet per row group in _work/lc_rg/ (resumable).
usage: stageB_s3oid.py PLAN.csv  (from rg_index.py)"""
import os, sys, time, hashlib
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lc_s3
pa.set_io_thread_count(64)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WITH_ERR = os.environ.get("WITH_ERR", "0") == "1"   # pass 2 (DEVIATIONS D6): include magerr
OUT = os.path.join(ROOT, "_work", "lc_rg_err" if WITH_ERR else "lc_rg"); os.makedirs(OUT, exist_ok=True)

def job(part, rg, oids):
    dst = os.path.join(OUT, hashlib.md5(f"{part}|{rg}".encode()).hexdigest() + ".parquet")
    if os.path.exists(dst): return 0
    for att in range(5):
        try:
            f = pq.ParquetFile(part, filesystem=lc_s3.FS, pre_buffer=True)
            t = f.read_row_group(int(rg), columns=lc_s3.COLS_FULL if WITH_ERR else lc_s3.COLS_LIGHT)
            t = t.filter(pc.is_in(t["objectid"], value_set=pa.array(sorted(oids), pa.int64())))
            dfs = []
            for j in range(t.num_rows):
                lc = t["lightcurve"][j].as_py(); n = len(lc["hmjd"]); rc = int(t["rcid"][j].as_py())
                dfs.append(pd.DataFrame({"oid": int(t["objectid"][j].as_py()), "mjd": np.asarray(lc["hmjd"], float),
                    "mag": np.asarray(lc["mag"], float), "magerr": np.asarray(lc["magerr"], float) if WITH_ERR else np.nan, "catflags": np.asarray(lc["catflags"], int),
                    "filtercode": {1: "zg", 2: "zr", 3: "zi"}[int(t["filterid"][j].as_py())],
                    "field": int(t["fieldid"][j].as_py()), "ccdid": rc // 4 + 1, "qid": rc % 4 + 1}, index=range(n)))
            d = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
            d.to_parquet(dst + ".tmp"); os.replace(dst + ".tmp", dst)
            return len(oids)
        except Exception as e:
            err = e; time.sleep(5 * (att + 1))
    print("FAIL", part, rg, err, flush=True); return -1

if __name__ == "__main__":
    plan = pd.read_csv(sys.argv[1]); plan = plan[plan.rg >= 0]
    pri = plan.groupby(["part", "rg"]).hib.max() if "hib" in plan else None  # |b|>=10 row groups first
    groups = [(p, rg, set(g.oid.astype("int64"))) for (p, rg), g in plan.groupby(["part", "rg"])]
    if pri is not None: groups.sort(key=lambda x: not pri[(x[0], x[1])])
    print(len(groups), "row groups", flush=True); t0 = time.time()
    with ThreadPoolExecutor(int(os.environ.get("NTHREAD", 16))) as ex:
        for k, f in enumerate(as_completed([ex.submit(job, *g) for g in groups])):
            f.result()
            if k % 500 == 0: print(k, len(groups), f"{time.time()-t0:.0f}s", flush=True)
    print("ALLDONE", flush=True)
