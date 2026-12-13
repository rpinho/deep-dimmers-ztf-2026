# LAUNCH_FACTS: deep dimmers from the ground (ZTF DR23), v1.1

Facts for anyone writing about this release (Antigravity included). Every line is checked against
REPORT.md. No X post from this lane. 

- Repo: https://github.com/rpinho/deep-dimmers-ztf-2026
- DOI: 10.5281/zenodo.25142129 (v1.1, https://doi.org/10.5281/zenodo.25142129); all versions: 10.5281/zenodo.25137507
- Companion to On/Off Stars: https://github.com/rpinho/on-off-stars-2026 (DOI 10.5281/zenodo.25106970)

## What it is
- A search of every row of the ZTF DR23 objects table (7,568,652,529 rows) for stars that fade by at
  least 1 mag in two bands for 10 days or more.
- It covers |b| >= 10 deg, where both tiers are now complete (v1.1: 45,722 stars evaluated or
  decided). The Galactic plane is not searched.

## The one new candidate
- ZTF DR23 642208400017548 = Gaia DR4 1842873159934811136, ZTF alert name ZTF21aatsofn.
  RA 313.117348, Dec +24.631827 (in Vulpecula), b = -12.6 deg.
- Flat from 2014 to 2020: Gaia DR4 G = 18.84, rms 0.026 mag over 95 epochs.
- Fading since spring 2021, every season, up to 2.4 mag in g and 2.8 mag in r. Still faint in 2025.
- Redder when fainter, more than interstellar dust: dg/dr is 1.5-1.9 depending on the estimator (dust: 1.40).
- Seen in 3 ZTF field/CCD sets and in i band; all 555 ZTF alerts are fainter than the reference.
- A G/K star. Gaia DR4 fits a slightly metal-poor subgiant about 13 kpc away; the Bailer-Jones distances
  say 4-6 kpc. Either way about 1-3 kpc below the Galactic plane. Do not call it "Sun-like".
- The fade began a year after Gaia DR4's last epoch, so Gaia DR4 searches could not find it.
- Status: candidate. Nature undetermined: dust passing in front of the star, or a fading blue component
  (for example an accreting binary). Needs a spectrum.
- New: we found no earlier report. Not checked: Gaia Science Alerts after early 2020, ADS full text,
  Goyal's restricted list (Zenodo 24118801).
  "We did not find" is not proof.

## Everything else
- 104 stars survived the light-curve stage. 92 were rejected by frozen rules (mostly quasars), 5 are
  other known objects (3 CVs, a YSO, a variable in M31), 2 are ZTF artefacts refuted by Gaia DR4 epoch
  photometry, 1 is not a star, 2 brighten, 1 is a control.
- Controls recovered: 728670102601913728 and 420785642573832576.
- Completeness: 77-98% for 1.5-3 mag fades of 30-300 d when ZTF samples them; about half overall for
  hosts brighter than r = 18, and few for fainter ones.

## Credit
- Tzanidakis et al. 2025 (ApJ 991, 118): the closest ZTF search (81 main-sequence dippers); no overlap.
- Tim Lantin (Skydex, 2026-12-09): a public ZTF DR24 open-cluster dimming search; different star.
- 728670102601913728: Frostbyrne, David J. Alba (Zenodo 25015554), Belzedar94 community repo, V. Mathur,
  Patel (Zenodo 25029512) and Skydex.
- Dev D. Goyal (Zenodo 24118801): a comparable search for long-quiet stars that faded; restricted list.

## Do not say
- "discovered a new type of star", "alien", "megastructure", or that the cause is known.
- That it is peer-reviewed (it is checked by blind AI referee review only).
- That AI is an author. AI agents did the analysis under Ricardo's direction.
