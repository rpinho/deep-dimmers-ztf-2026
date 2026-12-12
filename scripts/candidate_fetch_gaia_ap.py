#!/usr/bin/env python3
"""Fetch the Gaia DR4 astrophysical parameters (ap_xp: GSP-Phot; ap_class: DSC/UCA), the gaia_source row and the
DR4 science_alerts cross-match for the candidate, from the ESA Gaia TAP. Writes data/raw/gaia_dr4_*_1842873159934811136.csv.
Fails loudly on any non-200 answer."""
import io, os, sys, requests, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = "https://gea.esac.esa.int/tap-server/tap/sync"
SID = 1842873159934811136
Q = {"ap_xp": f"SELECT * FROM gaiadr4.ap_xp WHERE source_id={SID}",
     "ap_class": f"SELECT * FROM gaiadr4.ap_class WHERE source_id={SID}",
     "gaia_source": f"SELECT source_id, ra, dec, l, b, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp, phot_variable_flag FROM gaiadr4.gaia_source WHERE source_id={SID}",
     "science_alerts": f"SELECT * FROM gaiadr4.science_alerts WHERE source_id={SID}",
     "science_alerts_coverage": "SELECT COUNT(*) AS n_alerts, MIN(name) AS first_name, MAX(name) AS last_name FROM gaiadr4.science_alerts"}
for k, q in Q.items():
    r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=600)
    if r.status_code != 200: sys.exit(f"{k}: HTTP {r.status_code}")
    d = pd.read_csv(io.StringIO(r.text)); d.to_csv(os.path.join(ROOT, "data", "raw", f"gaia_dr4_{k}_{SID}.csv"), index=False)
    print(k, len(d))
