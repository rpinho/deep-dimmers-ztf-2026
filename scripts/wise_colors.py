#!/usr/bin/env python3
"""AllWISE (II/328) W1..W4 for survivors via the VizieR CfA mirror (fail-closed).
FREEZE YSO test: W1-W2 > 0.5 with |b| < 15 deg -> YSO-like. Status OK, NO_SOURCE (empty, with a passing control
query on the same mirror) or UNVERIFIED (error, or a row without W1/W2).  usage: wise_colors.py IN.csv OUT.csv"""
import sys, time
import pandas as pd, requests
S = requests.Session(); S.headers["User-Agent"] = "deep-dimmers-ground/0.1 (open science)"
def q(ra, dec):
    for att in range(4):
        try:
            r = S.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": "II/328/allwise", "-c": f"{ra:.6f} {dec:+.6f}",
                      "-c.rs": "3", "-out": "AllWISE,W1mag,W2mag,W3mag,W4mag,ccf,qph", "-out.max": "1"}, timeout=40)
            if r.status_code == 200 and "#RESOURCE=" in r.text:
                L = [l for l in r.text.split("#RESOURCE=", 1)[1].splitlines() if l and not l.startswith(("#", "-")) and "\t" in l]
                if len(L) >= 3:
                    f = dict(zip([h.strip() for h in L[0].split("\t")], [v.strip() for v in L[2].split("\t")]))
                    return "OK", f
                return "NO_SOURCE", {}
            if r.status_code == 200 and "#RESOURCE=" not in r.text and "Error" not in r.text:
                return "NO_SOURCE", {}
        except Exception:
            pass
        time.sleep(2 * (att + 1))
    return "ERR", {}
df = pd.read_csv(sys.argv[1]); rows = []
for r in df.itertuples():
    st, f = q(r.ra, r.dec)
    o = {"star_id": r.star_id, "wise_status": st, "wise_id": f.get("AllWISE")}
    for k in ("W1mag", "W2mag", "W3mag", "W4mag"):
        try: o[k] = float(f.get(k, ""))
        except ValueError: o[k] = float("nan")
    if st == "NO_SOURCE":  # an empty answer is only believed if the same mirror returns a known AllWISE source now
        cst, cf = q(313.117344, 24.631854)
        if not cf.get("AllWISE"): st = "UNVERIFIED"
    if st == "OK" and pd.isna(o["W1mag"]): st = "UNVERIFIED"
    o["wise_status"] = st
    o["w1_w2"] = o["W1mag"] - o["W2mag"]; o["wise_ccf"] = f.get("ccf"); o["wise_qph"] = f.get("qph")
    rows.append(o)
pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
