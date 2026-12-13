#!/usr/bin/env python3
"""Final tables and numbers for the report: funnel counts, controls, survivor dispositions,
and figures (light curves of every Stage-B survivor + controls). Writes data/ and figures/."""
import glob, json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda f: os.path.join(ROOT, "_work", f)
D = lambda f: os.path.join(ROOT, "data", f)
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)

stars = pd.read_csv(D("stageA_stars.csv.gz"))
tg = pd.read_csv(D("stageB_targets.csv.gz"))
b = pd.read_csv(W("stageB_interim.csv"), low_memory=False)
rev = pd.read_csv(W("review.csv"), dtype={"gaia_source_id": "Int64"})
cov = pd.read_csv(D("stageB_coverage.csv") if os.path.exists(D("stageB_coverage.csv")) else D("stageB_coverage.csv.gz"))
eye = pd.read_csv(D("by_eye_dispositions.csv"))
hib = b[b.b.abs() >= 10]
ev = hib[hib.fetched_all_oids == True]
log = [l.split("\t") for l in open(W("stageA_parts/_rows.log"))]
n = {
    "stageA_rows_scanned": int(sum(int(x[1]) for x in log)),
    "stageA_rows_kept": int(sum(int(x[2]) for x in log)),
    "stageA_stars": int(len(stars)),
    "stageA_strict_two_band": int(stars.tier_strict_A.sum()),
    "stageA_relaxed": int(stars.tier_relaxed_A.sum()),
    "hib_targets": int(len(hib)),
    "hib_targets_strict": int((hib.tier == "strict").sum()),
    "hib_complete": int(len(ev)),
    "hib_complete_strict": int((ev.tier == "strict").sum()),
    "coverage": {f"{t}|{s}": int(n) for (t, s), n in cov.groupby(["tier", "status"]).size().items()},
    "pass_dip_2band_frozen": int((ev.pass_dip_2band == True).sum()),
    "pass_stageB_frozen": int((ev.pass_stageB == True).sum()),
    "pass_dip_2band_relaxed": int((ev.pass_dip_2band_relaxed == True).sum()),
    "stageB_survivors": int(len(rev)),
}
eyed = eye.set_index("star_id")
def disp(r):
    if r.REJECT and str(r.REJECT) != "nan": return "rejected: " + str(r.REJECT).strip(";")
    if r.star_id in eyed.index: return f"{eyed.at[r.star_id, 'disposition']}: {eyed.at[r.star_id, 'reason']}"
    return "UNEXPLAINED"
rev["disposition"] = rev.apply(disp, axis=1)
n["unexplained_no_disposition"] = int((rev.disposition == "UNEXPLAINED").sum())
n["candidates_after_inspection"] = int(rev.disposition.astype(str).str.startswith("CANDIDATE").sum())
json.dump(n, open(D("funnel.json"), "w"), indent=1)
keep = ["star_id", "ra", "dec", "b", "tier", "gaia_source_id", "gaia_phot_g_mean_mag", "gaia_parallax", "zr_base", "zr_ep_depth",
        "zr_ep_dur", "zg_ep_depth", "zg_ep_dur", "w1_w2", "gaia_dr4_vari", "simbad_main", "simbad_otype", "REJECT", "cat_hits", "disposition"]
rev[[c for c in keep if c in rev]].to_csv(D("stageB_survivors_dispositions.csv"), index=False)
ev[[c for c in ev.columns if not c.startswith("Unnamed")]].to_csv(D("stageB_evaluated_hib.csv.gz"), index=False)
print(json.dumps(n, indent=1)); print(rev.disposition.str.split(":").str[0].value_counts())

# figure: every survivor, one panel each
lc = pd.read_parquet(W("stageB_all_lc.parquet"), filters=[("star_id", "in", rev.star_id.tolist())])  # survivors only (memory)
ids = rev.star_id.tolist()
k = len(ids); ncol = 3; nrow = int(np.ceil(k / ncol))
fig, axs = plt.subplots(nrow, ncol, figsize=(15, 2.6 * nrow), squeeze=False)
for ax, (_, r) in zip(axs.flat, rev.iterrows()):
    x = lc[(lc.star_id == r.star_id) & (lc.catflags == 0)]
    for bnd, c in (("zg", "#2a7f62"), ("zr", "#c0392b")):
        y = x[x.filtercode == bnd]; ax.plot(y.mjd, y.mag, ".", ms=2, color=c)
    ax.invert_yaxis()
    gid = "" if pd.isna(r.get("gaia_source_id")) else f"Gaia DR4 {int(r.gaia_source_id)}"
    ax.set_title(f"{gid}  b={r.b:.0f}\n{r.disposition[:60]}", fontsize=7)
    ax.tick_params(labelsize=6)
for ax in list(axs.flat)[k:]: ax.axis("off")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig_stageB_survivors.png"), dpi=110)
print("figure written")
