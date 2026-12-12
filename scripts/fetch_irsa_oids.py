#!/usr/bin/env python3
"""Fetch a list of object ids from the IRSA light-curve service into _work/lc_irsa (DEVIATIONS D9)."""
import os, sys, time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stageB_irsa import get_oid
oids = list(dict.fromkeys(pd.read_csv(sys.argv[1]).oid.astype("int64")))  # file order = priority
with ThreadPoolExecutor(int(os.environ.get("NTHREAD", 12))) as ex:
    for k, f in enumerate(as_completed([ex.submit(get_oid, o) for o in oids])):
        if f.result() is None: print("FAIL", flush=True)
        if k % 500 == 0: print(k, len(oids), time.strftime("%H:%M:%S"), flush=True)
print("ALLDONE", flush=True)
