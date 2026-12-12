#!/usr/bin/env python3
"""SIMBAD (CfA mirror TAP) objects within 5" of each star, with main id, type and number of references
(basic.nbref). Fail-closed: a failed query is written as status=UNVERIFIED. usage: simbad_refs.py STARS.csv OUT.csv"""
import sys, io, time, requests, pandas as pd
URL = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
st = pd.read_csv(sys.argv[1]); out = []
for r in st.itertuples():
    q = (f"SELECT main_id, otype, nbref, DISTANCE(POINT('ICRS',ra,dec), POINT('ICRS',{r.ra},{r.dec}))*3600 AS sep "
         f"FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{r.ra},{r.dec},{5/3600}))=1 ORDER BY sep")
    for att in range(4):
        try:
            x = requests.post(URL, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=60)
            if x.status_code == 200:
                d = pd.read_csv(io.StringIO(x.text)); break
        except Exception:
            pass
        time.sleep(3)
    else:
        out.append(dict(star_id=r.star_id, simbad_status="UNVERIFIED")); continue
    out.append(dict(star_id=r.star_id, simbad_status="OK", simbad_n=len(d),
                    simbad_main=";".join(d.main_id.astype(str)), simbad_otype=";".join(d.otype.astype(str)),
                    simbad_nbref=";".join(d.nbref.astype(str)), simbad_maxref=int(d.nbref.max()) if len(d) else 0))
pd.DataFrame(out).to_csv(sys.argv[2], index=False); print("done", len(out))
