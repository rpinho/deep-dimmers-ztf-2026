#!/usr/bin/env python3
"""Gaia DR4 match for survivors (ESA TAP): nearest source within 2", its astrometry/photometry,
neighbours within 5" (blend flag: a neighbour brighter than G_target + 1.5), and DR4 variability
classification rows (fail-closed).
usage: gaia_match.py IN.csv OUT.csv  (IN: star_id, ra, dec)"""
import io, sys, time
import numpy as np, pandas as pd, requests
S = requests.Session(); S.headers["User-Agent"] = "deep-dimmers-ground/0.1 (open science)"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

def tap(q):
    for att in range(4):
        try:
            r = S.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=120)
            if r.status_code == 200 and "\n" in r.text:
                return "OK", pd.read_csv(io.StringIO(r.text))
        except Exception:
            pass
        time.sleep(3 * (att + 1))
    return "ERR", pd.DataFrame()

def one(r):
    q = (f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, ruwe, pmra, pmdec, "
         f"phot_variable_flag, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{r.ra},{r.dec}))*3600 AS sep "
         f"FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{5/3600}))=1")
    st, d = tap(q)
    o = {"star_id": r.star_id, "gaia_status": st}
    if st != "OK" or d.empty:
        return o
    d = d.sort_values("sep"); t = d.iloc[0]
    sid0 = int(d.source_id.iloc[0])  # read from the int64 column: a row Series is cast to float and loses digits
    if t.sep > 2.0:
        o["gaia_status"] = "NO_MATCH_2as"; return o
    o.update({f"gaia_{k}": t[k] for k in ["source_id", "phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "ruwe",
                                         "pmra", "pmdec", "phot_variable_flag", "sep"]})
    o["gaia_source_id"] = str(sid0)
    nb = d.iloc[1:]
    o["n_nb_5as"] = len(nb)
    o["nb_brightest_dG"] = float(nb.phot_g_mean_mag.min() - t.phot_g_mean_mag) if len(nb) else np.nan
    o["nb_min_sep"] = float(nb.sep.min()) if len(nb) else np.nan
    o["FLAG_BLEND"] = bool(len(nb) and (nb.phot_g_mean_mag < t.phot_g_mean_mag + 1.5).any())
    return o


VARI = ["vari_classifier_result", "vari_eclipsing_binary", "vari_long_period_variable", "vari_rrlyrae",
        "vari_cepheid", "vari_short_timescale", "vari_rotation_modulation"]


if __name__ == "__main__":
    df = pd.read_csv(sys.argv[1])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        out = pd.DataFrame(list(ex.map(one, df.itertuples())))
    if "gaia_source_id" in out: out["gaia_source_id"] = out.gaia_source_id.astype("Int64")
    ids = [int(x) for x in out.get("gaia_source_id", pd.Series(dtype="Int64")).dropna()]
    out["gaia_dr4_vari"] = ""
    for tbl in VARI:
        st, v = (tap(f"SELECT * FROM gaiadr4.{tbl} WHERE source_id IN ({','.join(map(str, ids))})") if ids else ("OK", pd.DataFrame()))
        for i, r in out.iterrows():
            if pd.isna(r.get("gaia_source_id")): continue
            sid = int(r.gaia_source_id)
            if st != "OK":
                out.at[i, "gaia_dr4_vari"] += f"{tbl}:UNVERIFIED;"
            elif len(v) and (v.source_id == sid).any():
                vv = v[v.source_id == sid]; extra = ""
                if "classifier_best_class_name" in vv:
                    extra = "=" + ",".join(str(x) for x in vv.classifier_best_class_name.dropna().unique())
                out.at[i, "gaia_dr4_vari"] += f"{tbl}{extra};"
    out.to_csv(sys.argv[2], index=False)
    print(out.to_string()[:4000])
