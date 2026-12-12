#!/usr/bin/env python3
"""Join Stage B, pass 2, periodicity, Gaia, catalogues and ASAS-SN for survivors, and apply the
Stage C rejections. Writes _work/review.csv and prints a compact view."""
import os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda f: os.path.join(ROOT, "_work", f)
s = pd.read_csv(W("survivors_B.csv"))
b = pd.read_csv(W("stageB_hib_done.csv"), low_memory=False)
keep = ["star_id", "b", "tier", "n_oids", "zg_base", "zr_base", "zg_sig_base", "zr_sig_base", "zg_ep_start", "zr_ep_start",
        "zg_ep_dur", "zr_ep_dur", "zg_ep_depth", "zr_ep_depth", "zg_ep_npts", "zr_ep_npts", "zr_ep_recovered",
        "zg_n_ok_ep", "zr_n_ok_ep", "pass_dip_2band", "pass_stageB"]
r = s.merge(b[[c for c in keep if c in b]], on="star_id", how="left")
for f in ["pass2.csv", "surv_periodicity.csv", "surv_gaia.csv", "surv_catalogs.csv", "surv_asassn.csv", "surv_wise.csv", "surv_simbad.csv"]:
    if os.path.exists(W(f)):
        x = pd.read_csv(W(f), dtype={"gaia_source_id": "Int64"}); x = x.drop(columns=[c for c in ("ra", "dec") if c in x and c in r])
        x = x.drop(columns=[c for c in x.columns if c in r.columns and c != "star_id"])
        r = r.merge(x, on="star_id", how="left")
cats = [c for c in ["VSX", "ZTF_var_Chen2020", "ASASSN_var", "ATLAS_var_Heinze2018", "GaiaDR3_vclass", "SPICY_YSO",
                    "Marton2016_WISE_YSO", "Hillenbrand2022_NAP", "Bredall2020_dippers", "Capistrant2022_dippers",
                    "Nardiello2020_dippers", "Rodriguez2017_KELT", "Tisserand2020_RCB", "Tisserand2012_RCB",
                    "Karambelkar2022_RCB", "Karambelkar2024_RCB", "Milliquas_v8", "GaiaDR3_QSOcand",
                    "Park2021_NEOWISE_YSO", "SIMBAD"] if c in r]
r["cat_hits"] = r[cats].apply(lambda x: " | ".join(f"{k}: {str(v)[4:90]}" for k, v in x.items() if str(v).startswith("HIT")), axis=1)
r["cat_unverified"] = r[cats].apply(lambda x: ",".join(k for k, v in x.items() if str(v).startswith("UNVER")), axis=1)
vari = r.get("gaia_dr4_vari", pd.Series("", index=r.index)).fillna("")
known_class = vari.str.contains("eclipsing_binary|long_period|rrlyrae|cepheid|=ECL|=AGN|=LPV|=RR|=CEP|=YSO|=QSO", regex=True)
r["REJECT"] = ""
r.loc[r.get("FLAG_PERIODIC_SHORT", False) == True, "REJECT"] += "periodic<30d;"
r.loc[known_class, "REJECT"] += "GaiaDR4_class;"
r.loc[r.cat_hits.str.contains("Milliquas|QSOcand[^|]*Class=AGN", regex=True), "REJECT"] += "QSO;"
yso = r.cat_hits.str.contains("SPICY|YSO|NAP") | r.cat_hits.str.contains(r"\[(?:Y\*O|YSO|TT\*|Or\*|Ae\*)", regex=True)
if "w1_w2" in r: yso |= (r.w1_w2 > 0.5)
r.loc[yso & (r.b.abs() < 15), "REJECT"] += "YSO_lowb;"
if "wise_status" in r: r["WISE_YSO_test"] = np.where(r.b.abs() >= 15, "not_applied", np.where(r.wise_status == "UNVERIFIED", "UNVERIFIED", "done"))
r["YSO_like_highb"] = yso & (r.b.abs() >= 15)
r.loc[r.get("FLAG_BLEND", False) == True, "REJECT"] += "blend;"
r.loc[np.hypot(r.get("gaia_pmra", 0), r.get("gaia_pmdec", 0)) > 150, "REJECT"] += "HIGH_PM_artifact;"  # D10
r["KNOWN_VAR"] = r.cat_hits.str.contains("VSX|SIMBAD.*\\[(?!\\*\\])") | r.cat_hits.str.contains("Chen2020|ASASSN_var|ATLAS_var|vclass")
r.to_csv(W("review.csv"), index=False)
cols = ["star_id", "b", "tier", "zr_base", "zr_ep_depth", "zr_ep_dur", "gaia_source_id", "gaia_parallax", "gaia_dr4_vari", "REJECT", "cat_hits"]
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
print(r[[c for c in cols if c in r]].to_string())
