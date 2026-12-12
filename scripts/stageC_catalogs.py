#!/usr/bin/env python3
"""Stage C (FREEZE.txt; DEVIATIONS D3): fail-closed catalogue vetting of Stage-B survivors with
per-star VizieR cones on the CfA mirror and SIMBAD CfA TAP. Each catalogue is first checked
with a positive-control cone that must return rows; if the control fails, every star reads
UNVERIFIED for that catalogue.
usage: stageC_catalogs.py IN.csv OUT.csv   (IN: star_id, ra, dec)"""
import io, os, sys, time
import pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor

S = requests.Session(); S.headers["User-Agent"] = "deep-dimmers-ground/0.1 (open science)"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
# label, vizier source, radius arcsec, positive-control cone (ra, dec, radius arcsec)
CATS = [
    ("VSX", "B/vsx/vsx", 5, (301.564315, 44.456837, 10)),                 # Boyajian's star
    ("ZTF_var_Chen2020", "J/ApJS/249/18", 3, (292.0, 63.0, 1800)),
    ("ASASSN_var", "II/366/catv2021", 5, (148.2917, 33.8979, 30)),
    ("ATLAS_var_Heinze2018", "J/AJ/156/241", 3, (316.1, -22.3, 1800)),
    ("GaiaDR3_vclass", "I/358/vclassre", 2, (280.0, -5.0, 300)),
    ("SPICY_YSO", "J/ApJS/254/33", 3, (274.7, -13.8, 600)),
    ("Marton2016_WISE_YSO", "J/MNRAS/458/3479", 3, (83.8220, -5.3910, 300)),
    ("Hillenbrand2022_NAP", "J/AJ/163/263", 3, (314.5, 44.2, 3600)),
    ("Bredall2020_dippers", "J/MNRAS/496/3257", 5, (240.0, -38.0, 36000)),
    ("Capistrant2022_dippers", "J/ApJS/263/14", 3, (240.0, -25.0, 18000)),
    ("Nardiello2020_dippers", "J/MNRAS/498/5972", 3, (219.66184945, -26.17038922, 5)),
    ("Rodriguez2017_KELT", "J/ApJ/848/97", 5, (68.0, 24.0, 36000)),
    ("Tisserand2020_RCB", "J/A+A/635/A14", 5, (265.0, -29.0, 18000)),
    ("Tisserand2012_RCB", "J/A+A/539/A51", 5, (265.0, -29.0, 18000)),
    ("Karambelkar2022_RCB", "J/A+A/667/A84", 5, (265.0, -29.0, 36000)),
    ("Karambelkar2024_RCB", "J/PASP/136/H4201", 5, (265.0, -29.0, 36000)),
    ("Milliquas_v8", "VII/294", 3, (187.27791, 2.05238, 5)),                 # 3C 273
    ("GaiaDR3_QSOcand", "I/356/qsocand", 2, (187.27791, 2.05238, 5)),
    ("Park2021_NEOWISE_YSO", "J/ApJ/920/132", 3, (83.8, -5.4, 3600)),
]


def viz(src, ra, dec, rs):
    for att in range(4):
        try:
            time.sleep(0.3 + 0.7 * att)
            r = S.get(VIZ, params={"-source": src, "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": str(rs),
                                   "-out.max": "5", "-out.add": "_r"}, timeout=40)
            if r.status_code != 200 or "QUERY_STATUS=ERROR" in r.text or "STDB_ERR" in r.text:
                continue
            if "#RESOURCE=" not in r.text:
                return "OK", []
            lines = [ln for ln in r.text.split("#RESOURCE=", 1)[1].splitlines()
                     if ln.strip() and not ln.startswith(("#", "-")) and "\t" in ln]
            out, hdr = [], None
            for ln in lines:  # header line, unit line, then data per table
                f = ln.split("\t")
                if f[0] == "_r":
                    hdr = f; continue
                if hdr and f[0].replace(".", "", 1).strip().isdigit():
                    out.append(dict(zip(hdr, f)))
            return "OK", out
        except Exception:
            pass
    return "ERR", []


def simbad(ra, dec, rs=5):
    q = (f"SELECT main_id, otype, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra:.6f},{dec:.6f}))*3600 AS sep "
         f"FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rs/3600:.6f}))=1")
    for att in range(3):
        try:
            r = S.post("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",
                       data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=40)
            if r.status_code == 200 and r.text.startswith("main_id"):
                return "OK", pd.read_csv(io.StringIO(r.text))
        except Exception:
            pass
        time.sleep(2 * (att + 1))
    return "ERR", pd.DataFrame()


def main(inp, outp):
    df = pd.read_csv(inp)[["star_id", "ra", "dec"]]
    ctrl = {}
    for lab, src, _, (cra, cdec, crs) in CATS:
        st, rows = viz(src, cra, cdec, crs)
        ctrl[lab] = st == "OK" and len(rows) > 0
        print("control", lab, st, len(rows), flush=True)
    sst, sdf = simbad(301.564315, 44.456837, 10)
    ctrl["SIMBAD"] = sst == "OK" and len(sdf) > 0

    def one(r):
        o = {"star_id": r.star_id, "ra": r.ra, "dec": r.dec}
        for lab, src, rad, _ in CATS:
            if not ctrl[lab]:
                o[lab] = "UNVERIFIED:control_failed"; continue
            st, rows = viz(src, r.ra, r.dec, rad)
            if st != "OK":
                o[lab] = "UNVERIFIED:query_failed"
            elif rows:
                x = rows[0]
                o[lab] = "HIT " + "; ".join(f"{k}={v.strip()}" for k, v in list(x.items())[:7])
            else:
                o[lab] = "CLEAR"
        if not ctrl["SIMBAD"]:
            o["SIMBAD"] = "UNVERIFIED:control_failed"
        else:
            st, sd = simbad(r.ra, r.dec, 5)
            o["SIMBAD"] = ("UNVERIFIED:query_failed" if st != "OK" else
                           "CLEAR" if sd.empty else
                           "HIT " + "; ".join(f"{a} [{b}] {c:.1f}\"" for a, b, c in sd.sort_values("sep")[["main_id", "otype", "sep"]].values[:3]))
        return o

    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(one, df.itertuples()))
    pd.DataFrame(rows).to_csv(outp, index=False)
    print("controls", ctrl)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
