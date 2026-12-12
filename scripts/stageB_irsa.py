#!/usr/bin/env python3
"""Stage B via the IRSA ZTF light-curve service (current public DR), one request per object id
(best zg and best zr oid per star, from pick_oids.py). Applies the same evaluate() as
stageB_lightcurves.py. Resumable: light curves cached in _work/lc_irsa/.
usage: stageB_irsa.py TARGETS.csv OUT.csv [tier]"""
import io, os, sys, time
import pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stageB_lightcurves import evaluate
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "_work", "lc_irsa"); os.makedirs(CACHE, exist_ok=True)
URL = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
S = requests.Session(); S.headers["User-Agent"] = "deep-dimmers-ground/0.1 (open science)"
S.mount("https://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=96))  # one connection per thread
COLS = ["oid", "mjd", "mag", "magerr", "catflags", "filtercode", "field", "ccdid", "qid"]

def get_oid(oid):
    p = os.path.join(CACHE, f"{oid}.parquet")
    if os.path.exists(p):
        return pd.read_parquet(p)
    for att in range(6):
        try:
            r = S.get(URL, params={"ID": str(oid), "FORMAT": "csv"}, timeout=400)
            if r.status_code == 200 and r.text.startswith("oid"):
                d = pd.read_csv(io.StringIO(r.text))[COLS]
                d.to_parquet(p); return d
        except Exception:
            pass
        time.sleep(2 * (att + 1))
    return None

def one(row):
    parts = [get_oid(int(o)) for o in str(row.oids).split(";")]
    o = {"star_id": row.star_id, "ra": row.ra, "dec": row.dec, "tier": row.tier}
    if any(p is None for p in parts):
        o["fetch"] = "FAIL"; return o
    lc = pd.concat(parts, ignore_index=True)
    o["fetch"] = "OK"; o["n_rows"] = len(lc)
    if len(lc): o.update(evaluate(lc))
    return o

if __name__ == "__main__":
    t = pd.read_csv(sys.argv[1])
    if len(sys.argv) > 3: t = t[t.tier == sys.argv[3]]
    out, rows = sys.argv[2], []
    with ThreadPoolExecutor(int(os.environ.get("NTHREAD", 10))) as ex:
        futs = [ex.submit(one, r) for r in t.itertuples()]
        for k, f in enumerate(as_completed(futs)):
            rows.append(f.result())
            if k % 1000 == 0:
                print(k, len(t), time.strftime("%H:%M:%S"), flush=True); pd.DataFrame(rows).to_csv(out + ".partial", index=False)
    pd.DataFrame(rows).to_csv(out, index=False); print("done", len(rows), flush=True)
