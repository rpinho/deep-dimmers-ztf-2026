# Deep dimmers from the ground: ZTF DR23 search, v1.1 (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25137508.svg)](https://doi.org/10.5281/zenodo.25137508)

A search of the whole ZTF DR23 objects table (7,568,652,529 rows) for stars that fade by at least 1 mag
in two bands for 10 days or more, with Gaia DR4 vetting, injection tests, controls and a prior-art check.
Companion to [On/Off Stars](https://github.com/rpinho/on-off-stars-2026), which searched Gaia DR4.

## Result

- **One new candidate: ZTF DR23 `642208400017548` = Gaia DR4 `1842873159934811136`** (alert name
  ZTF21aatsofn), RA 313.117348, Dec +24.631827, b = −12.6°.
  - Flat from 2014 to 2020: Gaia DR4 G = 18.84 with 0.026 mag rms over 95 epochs, then ZTF 2018–2020.
  - From spring 2021 it fades in deep episodes every season, up to 2.4 mag in g and 2.8 mag in r. It is
    still faint in 2025.
  - Redder when fainter, more than interstellar dust: Δg/Δr is 1.5–1.9 depending on the estimator
    (dust: 1.40), and the ratio falls with depth.
  - Seen in three ZTF field/CCD sets, in i band and in 555 of 555 alerts; its ZTF neighbours stay flat.
  - A G/K star. Gaia DR4 fits a slightly metal-poor subgiant about 13 kpc away; the Bailer-Jones
    distances say 4–6 kpc. Either way it is about 1–3 kpc below the Galactic plane.
  - No prior report found. Three sources could not be checked: the Gaia Science Alerts index after
    early 2020, ADS full text and one restricted community candidate list (Zenodo 24118801). It is a candidate: its nature is undetermined and needs a spectrum.
- **The other 103 survivors are explained.** 92 were rejected by the frozen rules (mostly quasars, then
  eclipsing binaries, YSOs, blends, moving stars). The rest are 3 known CVs, a VSX YSO and an M31 variable,
  2 ZTF artefacts refuted by Gaia DR4 epoch photometry, 1 non-stellar source, 2 slow brightenings, and 1
  positive control.
- **Controls.** The search recovers both ZTF-covered controls of its kind: 728670102601913728 and
  420785642573832576. The misses are explained by coverage.
- **Completeness.** When ZTF samples a grey fade of 1.5–3 mag lasting 30–300 days, the pipeline recovers
  92–98% (relaxed tier) or 77–95% (frozen tier) of injected fades. Overall it finds about half of them
  for hosts brighter than r = 18, and few for fainter hosts.

## Limitations

- It covers |b| ≥ 10°, where both tiers are complete (v1.1 finished the 13,661 relaxed-tier stars v1
  left pending; they added no candidate). The Galactic plane is not searched.
- The candidate rests on ZTF and Gaia alone. ASAS-SN is too shallow, and ATLAS needs an account.
- The Gaia Science Alerts index was unreachable, ADS full text was not searched, and one community
  candidate list (Goyal, Zenodo 24118801) is restricted. "We did not find" is not proof that nobody has.
- Checked by blind AI referee review (three rounds for v1, one more for v1.1; reports in `referee/`), not peer-reviewed.

## Prior art

- Tzanidakis et al. 2025 (ApJ 991, 118) found 81 ZTF main-sequence dippers; none of them matches.
- Dev D. Goyal (Zenodo 24118801) searched public survey data for long-quiet stars that then faded; its
  further candidate list is restricted.
- Tim Lantin's ZTF DR24 search of open-cluster members on Skydex (2026-12-09) is a comparable public
  search; its candidate is a different star.
- Other surveys of the kind: JoHantgen et al. 2026 (ASAS-SN Big Dippers) and Petz & Kochanek 2025.
- The Gaia DR4 community catalogues and Skydex. Survivors that were already known are credited in
  REPORT.md section 4.

## Contents

- `REPORT.md`: the full write-up.
- `FREEZE.txt` (the method, fixed before results) and `DEVIATIONS.md` (every later change).
- `PRIOR_ART.md`.
- `candidates_ranked.csv`.
- `data/`: funnel, coverage, survivors and their dispositions, controls, injection results, the
  candidate's light curves and prior-art checks.
- `figures/`.
- `scripts/`. `scripts/reproduce_candidate.sh` re-derives the candidate and control numbers from the
  bundled data in seconds, in a temporary copy, and compares them with the bundled files. The full
  pipeline needs the unbundled light-curve caches (REPORT.md section 5).

## AI assistance

AI agents (Anthropic Claude models) did the search, code, analysis and text under my direction.

## License

Code: MIT (`LICENSE`). Text and figures: CC-BY-4.0 (`LICENSE-docs`). Survey data keep their providers'
terms.
