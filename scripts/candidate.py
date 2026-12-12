#!/usr/bin/env python3
"""Characterisation of the one unexplained Stage B survivor, ZTF DR23 star 642208400017548 =
Gaia DR4 1842873159934811136 (ZTF alert name ZTF21aatsofn). Inputs (data/raw/, all fetched 2026-12-12):
the IRSA ZTF light curve (current public release, POS 1.5"), Gaia DR4 epoch photometry from the ESA CDN
(G band, MJD = g_obs_time + 55197), and the ALeRCE alert light curve.
Outputs: data/candidate_lightcurve_ztf.csv, data/candidate_summary.json,
figures/fig_candidate.png"""
import os, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda f: os.path.join(ROOT, "data", "raw", f)
SID = 1842873159934811136
lc = pd.read_csv(W("ztf_irsa_642208400017548.csv"))
for k in ("field", "ccdid", "qid"): lc[k] = [int(str(v), 0) for v in lc[k]]
lc = lc[(lc.catflags == 0) & lc.mag.notna()]
lc[["oid", "mjd", "mag", "magerr", "filtercode", "field", "ccdid", "qid", "limitmag"]].to_csv(os.path.join(ROOT, "data", "candidate_lightcurve_ztf.csv"), index=False)
ge = pd.read_csv(W("gaia_dr4_epoch_1842873159934811136.csv")).dropna()
T0 = 59280.0  # 2021-03-14, between the last flat season and the first faded one
out = {"gaia_dr4_source_id": str(SID), "ztf_dr23_star_id": "642208400017548", "alert_name": "ZTF21aatsofn",
       "gaia_G_median_2014_2020": float(ge.G.median()), "gaia_G_rms_2014_2020": float(ge.G.std()), "gaia_n": int(len(ge)),
       "gaia_last_epoch_mjd": float(ge.mjd.max()), "ztf_last_epoch_mjd": float(lc.mjd.max())}
for b in ("zg", "zr", "zi"):
    x = lc[lc.filtercode == b]
    if len(x) < 10: continue
    pre, post = x[x.mjd < T0], x[x.mjd >= T0]
    out[f"{b}_n_pre"] = int(len(pre)); out[f"{b}_n_post"] = int(len(post))
    out[f"{b}_base_pre"] = float(pre.mag.median()); out[f"{b}_rms_pre"] = float(1.4826 * np.median(np.abs(pre.mag - pre.mag.median())))
    out[f"{b}_median_post"] = float(post.mag.median()); out[f"{b}_p95_post"] = float(post.mag.quantile(0.95))
    out[f"{b}_max_fade"] = float(post.mag.max() - pre.mag.median())
    out[f"{b}_frac_post_fainter_1mag"] = float((post.mag > pre.mag.median() + 1).mean())
    out[f"{b}_magerr_post_median"] = float(post.magerr.median())
# colour slope: same-night g and r pairs after T0 (night = floor(mjd)); slope of delta-g vs delta-r
gg = lc[(lc.filtercode == "zg") & (lc.mjd >= T0)].assign(n=lambda d: np.floor(d.mjd)).groupby("n").mag.mean()
rr = lc[(lc.filtercode == "zr") & (lc.mjd >= T0)].assign(n=lambda d: np.floor(d.mjd)).groupby("n").mag.mean()
pair = pd.concat([gg.rename("g"), rr.rename("r")], axis=1).dropna()
dg, dr = pair.g - out["zg_base_pre"], pair.r - out["zr_base_pre"]
A = np.vstack([dr, np.ones_like(dr)]).T
coef, *_ = np.linalg.lstsq(A, dg, rcond=None)
bs = []
rng = np.random.default_rng(0)
for _ in range(2000):
    i = rng.integers(0, len(pair), len(pair)); c, *_ = np.linalg.lstsq(A[i], dg.values[i], rcond=None); bs.append(c[0])
out.update(colour_slope_dg_dr=float(coef[0]), colour_slope_ci68=[float(np.percentile(bs, 16)), float(np.percentile(bs, 84))],
           colour_pairs=int(len(pair)), ism_slope_ps1_rv31=round(3.172 / 2.271, 3))

# per-season table: ZTF sees this field from about March to December, so a season is a calendar year
lc["year"] = pd.to_datetime(lc.mjd - 40587, unit="D").dt.year
seas = []
for y, x in lc[lc.filtercode.isin(["zg", "zr"])].groupby("year"):
    row = {"year": int(y)}
    for b in ("zg", "zr"):
        xb = x[x.filtercode == b]
        row.update({f"{b}_n": int(len(xb)), f"{b}_median": round(float(xb.mag.median()), 3) if len(xb) else None,
                    f"{b}_faintest": round(float(xb.mag.max()), 3) if len(xb) else None,
                    f"{b}_median_minus_base": round(float(xb.mag.median() - out[f"{b}_base_pre"]), 3) if len(xb) else None})
    seas.append(row)
seas = pd.DataFrame(seas); seas.to_csv(os.path.join(ROOT, "data", "candidate_seasons.csv"), index=False)
print(seas.to_string(index=False))
# colour: several estimators, because the answer depends on the estimator
import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)
    from scipy import odr
est = {"ols_free_intercept": float(coef[0]),
       "ols_through_origin": float((dr * dg).sum() / (dr * dr).sum()),
       "orthogonal_free_intercept": float(odr.ODR(odr.RealData(dr.values, dg.values), odr.unilinear).run().beta[0]),
       "median_ratio_dr_gt_0p3": float((dg[dr > 0.3] / dr[dr > 0.3]).median())}
bins = [0.1, 0.3, 0.6, 1.0, 2.0]
loc = []
for lo, hi in zip(bins[:-1], bins[1:]):
    m = (dr > lo) & (dr <= hi)
    loc.append({"dr_lo": lo, "dr_hi": hi, "n": int(m.sum()), "median_dg_over_dr": float((dg[m] / dr[m]).median()) if m.sum() else None})
out.update(colour_estimators=est, colour_ratio_by_depth=loc,
           colour_note="g-band points fainter than ~21 are missing at the deepest r fades (censoring), which biases the deep end low")
print(json.dumps(est, indent=1)); print(pd.DataFrame(loc).to_string(index=False))
# ALeRCE alerts: sign of every difference detection
al = json.load(open(W("alerce_ZTF21aatsofn_lc.json")))["detections"]
sg = [a["isdiffpos"] for a in al]
out.update(alerts_n=len(al), alerts_negative=int(sum(1 for s in sg if s in (-1, "f", "0", 0))),
           alerts_first_mjd=float(min(a["mjd"] for a in al)), alerts_last_mjd=float(max(a["mjd"] for a in al)))
json.dump(out, open(os.path.join(ROOT, "data", "candidate_summary.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
fig, ax = plt.subplots(2, 1, figsize=(11, 7), gridspec_kw={"height_ratios": [2.2, 1]})
ax[0].plot(ge.mjd, ge.G, "s", ms=3, color="0.3", label="Gaia DR4 G")
for b, c, l in (("zg", "#2a7f62", "ZTF g"), ("zr", "#c0392b", "ZTF r"), ("zi", "#7d3c98", "ZTF i")):
    x = lc[lc.filtercode == b]; ax[0].plot(x.mjd, x.mag, ".", ms=2.5, color=c, label=l)
ax[0].axvline(60613.55, color="0.6", ls=":", lw=1); ax[0].text(60620, 18.5, "DR23 end", fontsize=7, color="0.4")
ax[0].invert_yaxis(); ax[0].set_ylabel("mag"); ax[0].legend(fontsize=7, ncol=4, loc="lower left")
ax[0].set_title("ZTF DR23 642208400017548 = Gaia DR4 1842873159934811136 (ZTF21aatsofn)", fontsize=9)
ax[1].plot(dr, dg, ".", ms=3, color="0.2"); xx = np.linspace(min(0, dr.min()), dr.max(), 10)
ax[1].plot(xx, coef[0] * xx + coef[1], "-", color="#c0392b", label=f"least squares, free intercept {coef[0]:.2f}")
ax[1].plot(xx, est["ols_through_origin"] * xx, "-", color="#2a7f62", label=f"least squares through origin {est['ols_through_origin']:.2f}")
ax[1].plot(xx, out["ism_slope_ps1_rv31"] * xx, "--", color="0.5", label=f"ISM (R_V=3.1) {out['ism_slope_ps1_rv31']:.2f}")
ax[1].set_xlabel("Δr (mag, same night, after 2021-03)"); ax[1].set_ylabel("Δg"); ax[1].legend(fontsize=7)
fig.tight_layout(); os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
fig.savefig(os.path.join(ROOT, "figures", "fig_candidate.png"), dpi=130)
