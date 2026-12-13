# Deep dimmers from the ground: a search of ZTF DR23, and a star fading since 2021 (v1.1)

Ricardo Pinho (ORCID 0009-0006-2744-2599), 2026-12-12. Companion to On/Off Stars (Gaia DR4,
https://github.com/rpinho/on-off-stars-2026). AI agents did the analysis under the author's direction
(section 8). Checked by blind AI referee review, not peer-reviewed.

v1.1 (2026-12-12) finishes the 13,661 relaxed-tier stars that v1 left pending at |b| ≥ 10° (D20). It adds
31 survivors, all explained, and no new candidate; nothing about the candidate changes.

## Summary

- **New: yes, as far as we can tell. One candidate.** ZTF DR23 star `642208400017548` = Gaia DR4
  `1842873159934811136` (ZTF alert name ZTF21aatsofn; AllWISE J205228.18+243754.7), RA 313.117348°,
  Dec +24.631827° (l = 69.38°, b = −12.57°).
  - It was flat from 2014 to 2020: Gaia DR4 G = 18.84, rms 0.026 mag, 95 epochs to 2020-01-16; ZTF
    2018–2020 rms 0.04–0.06 mag.
  - From spring 2021 it fades in deep, structured episodes every season. Yearly median g is 0.56 to
    1.30 mag below the old baseline. Single points reach 2.4 mag (g) and 2.8 mag (r) below it.
  - In 2025 it is still 0.56 mag faint in g. Every one of its 555 ZTF alerts (2021-04 to 2026-02) is
    a negative difference, i.e. fainter than the reference image.
  - It is redder when fainter, and more so than interstellar dust: Δg/Δr is 1.5–1.9 depending on the
    estimator (ISM: 1.40), and the ratio falls with depth, from about 2.6 in shallow fades to 1.7 in
    the deepest.
  - The star is a G/K star (Gaia DR4 GSP-Phot Teff 5220 K). Its luminosity and distance are
    uncertain. Gaia DR4 GSP-Phot fits a slightly metal-poor subgiant (log g 3.6, [M/H] −0.43) at about
    13 kpc, 2–3 kpc below the plane. The Bailer-Jones distances, which lean on a Galaxy prior, put it at
    4–6 kpc. The parallax (0.03 ± 0.14 mas) cannot separate the two.
  - No prior report found (section 4). The Gaia Science Alerts index (alerts after early 2020), ADS
    full text and one restricted community candidate list (Zenodo 24118801) could not be checked (D16).
  - It passes the frozen method end to end: strict two-band Stage A, then frozen Stage B.
- **Everything else is explained.** All 104 Stage B survivors at |b| ≥ 10° have a written disposition:
  - 92 rejected by the frozen rules: Gaia DR4 AGN/ECL/YSO/LPV classes, QSOs, periodic eclipses,
    blends, high proper motion;
  - 3 known CVs not caught by those rules (a fourth, rejected by its Gaia DR4 class, is also a VSX
    CV), plus a VSX YSO and a catalogued variable in M31;
  - 2 ZTF artefacts, both refuted with simultaneous Gaia DR4 epoch photometry;
  - 1 non-stellar source (no Gaia DR4 counterpart);
  - 2 slow brightenings (one is a compact radio source, likely an AGN);
  - 1 positive control (728670102601913728).
- **Scope.**
  - Stage A covered the whole ZTF DR23 objects table: 7,568,652,529 rows.
  - Stage B covers |b| ≥ 10°. There the frozen (strict) tier is complete with respect to its fetch
    list (the ZTF object ids with a ≥ 1-mag objects-table row): 12,785 of 12,785 stars are evaluated or
    decided.
  - The relaxed tier is now complete too (v1.1): 32,937 of 32,937 stars evaluated or decided. v1 had
    left 13,661 of them pending; finishing them added 31 survivors, all explained, and no candidate.
  - The Galactic plane (|b| < 10°) is not searched.
- **Completeness.** For grey fades that the ZTF cadence actually samples, the pipeline recovers 92–98%
  (relaxed tier) and 77–95% (frozen tier) of injected fades of 1.5–3 mag lasting 30–300 days
  (section 3.5). Overall completeness is set by sampling and the ZTF depth: about 50–65% for hosts
  brighter than r = 18, and under 10% for fainter hosts.

## 1. Data

- **Selection.** ZTF DR23 objects table: the HATS Parquet copy on AWS
  (`s3://ipac-irsa-ztf/contributed/dr23/objects/hats/`), all 7,568,652,529 per-band rows. Read
  anonymously, with no sign-in.
- **Light curves.**
  - ZTF DR23 light-curve HATS Parquet (`.../dr23/lc/hats/`) for the row groups we could locate.
  - The IRSA ZTF light-curve service, one object id per request, for the rest. Points were cut at the
    last DR23 epoch (MJD 60613.547) so all light curves are DR23.
- **Vetting.**
  - Gaia DR4 (`gaiadr4.gaia_source`, `vari_*` tables, epoch photometry from the ESA CDN).
  - ASAS-SN V3 (`asassn-v3.ifa.hawaii.edu`; Sky Patrol v2 was retired on 2026-12-01).
  - AllWISE.
  - VizieR (CfA mirror) and SIMBAD (CfA TAP).
  - ALeRCE and TNS for the candidate.
  - ATLAS forced photometry needs an account and was not used.

## 2. Method

The method was frozen in `FREEZE.txt` before any candidate-level data was read. Changes made
afterwards are numbered in `DEVIATIONS.md` (D1–D20), each with its reason.

- **Stage A (objects table, per band row).**
  - Cuts: ngoodobs ≥ 30; 12.5 ≤ median ≤ 19.5; max − median ≥ 1.0; mean − median ≥ 0.02;
    skewness ≥ 1.0.
  - Strict tier: a zg and a zr row within 1.5″ both pass.
  - Relaxed tier (D2, D5): one band passes, and both bands have a looser row (ngoodobs ≥ 20,
    median ≤ 20.5, max − median ≥ 1.0).
- **Stage B (light curves, catflags = 0).**
  - Baseline = median.
  - A dip point is ≥ 1.0 mag fainter than the baseline.
  - An episode is dip points not interrupted by a baseline point.
  - A band passes with an episode of ≥ 3 points on ≥ 2 nights spanning ≥ 10 d.
  - Frozen tier: zg and zr episodes overlap within 30 d, and the baseline is stable (scatter ≤ 0.10 mag
    and ≤ 2% of points brighter than baseline − 0.5).
  - Relaxed tier (D2): each band has a qualifying episode at any time, and the scatter limit is
    max(0.10, 2 × median magerr).
  - Periodic-eclipse check: BLS, P < 30 d.
- **Stage C.** Reject:
  - known variable classes (VSX, Gaia DR3/DR4 vari classes);
  - QSOs (Milliquas; Gaia DR3 QSO candidates with class AGN);
  - YSO-like stars at |b| < 15°;
  - blends (a Gaia source within 5″ brighter than G + 1.5);
  - high proper motion over 150 mas/yr (D10).

  As run, Stage C also rejects extragalactic sources and turns the periodic-eclipse and blend flags into
  rejects; catalogue variable classes other than Gaia's are left to inspection (D18).

  Every survivor left after that was inspected by eye, and the reason is written in
  `data/by_eye_dispositions.csv` (D15).
- **Coverage bookkeeping (D12, D13).** A star counts only when it is COMPLETE (every object id within
  1.5″ fetched) or DECIDED_FAIL. A star is DECIDED_FAIL when every id of one band is fetched and that
  band has no qualifying episode. Both tiers need both bands, so such a star cannot pass. This pruning
  drops no star that could pass.

Deviations that matter most for reading the result:
- **D2.** The frozen rules recovered 0 of 3 ZTF-covered controls, so a relaxed tier was added. The
  candidate passes the frozen tier.
- **D8.** v1 is scoped to |b| ≥ 10°.
- **D11–D13.** IRSA fallback, exact pruning, and only complete stars going downstream.
- **D14.** A float64 precision bug in Gaia source_ids was found and fixed before release. With correct
  ids, 37 of the first 57 survivors carried a Gaia DR4 vari class, against 12 before.

## 3. Results

### 3.1 Funnel

| Step | Count |
|---|---|
| ZTF DR23 objects rows scanned | 7,568,652,529 |
| Rows passing the per-band prefilter | 792,635 |
| Stars (rows grouped within 1.5″) | 714,937 |
| Strict two-band Stage A / relaxed Stage A (all sky) | 31,913 / 101,259 |
| Stage B targets at \|b\| ≥ 10° (strict / relaxed-only) | 45,722 (12,785 / 32,937) |
| Strict tier: complete + decided (of its fetch list) | 4,707 + 8,078 = 12,785 (100%) |
| Relaxed-only tier: complete + decided (of its fetch list) | 9,934 + 23,003 = 32,937 (100%) |
| Complete stars passing the frozen Stage B | 42 (31 strict-tier, i.e. the frozen method end to end; 11 relaxed-only) |
| Stage B survivors (frozen or relaxed, after pass 2) | 104 |
| Left after Stage C and inspection (`candidates_after_inspection`) | 1 (the candidate) |

Files:
- `data/funnel.json`, `data/stageB_coverage.csv.gz`;
- `data/stageB_evaluated_hib.csv.gz`, with per-band metrics for every complete star;
- `data/stageB_survivors_dispositions.csv`.

### 3.2 Controls

`data/controls_recovery.csv`. Light curves are IRSA DR23, 1.5″, cut at the DR23 end.

| Control | ZTF coverage | Stage A | Stage B | Note |
|---|---|---|---|---|
| 728670102601913728 (Frostbyrne; Jiménez Alba; Mathur) | 2,150 d | strict | relaxed pass (frozen fails: g and r episodes months apart) | recovered; also a survivor of the main run |
| 420785642573832576 (Wolk on Skydex; Frostbyrne) | 2,366 d | relaxed | relaxed pass | recovered in the control run; at b = −6°, outside the v1 scope |
| On/Off Rank 1, 2241990009599974656 | 2,413 d | no row passes | dips in both bands, fails stability (scatter 0.22/0.39 mag) | missed: a two-state star, not a stable-baseline dimmer |
| On/Off Rank 2, 6808071240643214976 | 80 d (2022 only) | — | dips shorter than 10 d | not recoverable from ZTF; ASAS-SN V3 shows 363 g-band dip points |
| On/Off Rank 4, 5362426995896831104 | none (dec −48°) | — | — | outside ZTF; ASAS-SN V3 shows no ≥ 1 mag dip, as in On/Off |
| 6847340813826419200 (Sullivan; Apples) | 7 points | — | — | not covered |
| Boyajian's star | none (saturated) | — | — | shallow tier: dips ≤ 22%, below the 1-mag cut by design |

The search recovers both controls whose dimming fits its definition and ZTF coverage. The misses are
explained by coverage or by a different kind of variability.

### 3.3 The 104 Stage B survivors

| Disposition | n | Examples |
|---|---|---|
| Gaia DR4 class AGN or blazar, plus QSO catalogues | 52 | SDSS quasars, Milliquas, Gaia DR3 QSO candidates |
| Gaia DR4 class, no QSO-catalogue flag | 28 | 18 ECL, 6 AGN, 2 YSO, 2 LPV. Includes a VSX nova-like CV, 416104300000571 (Gaia DR4 ECL), and a Gaia DR4 YSO 3.4′ from the λ Ori South group (458113400003185, 3.2-mag dip in 2020) |
| High proper motion (> 150 mas/yr) artefacts | 6 | moving stars leaving the 1.5″ match |
| Blends | 5 | includes 1448201400013447, where a high-proper-motion star passes the position around 2021 (D18) |
| YSO at \|b\| < 15° | 1 | |
| Known CVs (VSX), not caught by the rules above | 3 | Gaia20cdd (NL/VY), ZTF22aanygxe (NL/VY), ES Dra (UGZ+VY) |
| Other known objects, not caught by the rules above | 2 | VSSP J175100.41-003444.5 (VSX YSO), [JPN2003] V176 (a variable in M31, 695311400041898) |
| ZTF artefacts | 2 | 537102200005891 (2018 faint state; Gaia G flat at 18.07 ± 0.01 then), 1509101100022260 (2019 dip in one sparse field; Gaia flat at 15.17, ASAS-SN 2,918 points without a dip) |
| Not a star | 1 | 294215100010890, no Gaia or Pan-STARRS point source; ALeRCE non-stellar |
| Not a fade | 2 | 415106300006718, slow 1.5-mag brightening at G = 20.7; 470203200002624, a 1.5-mag brightening in 2021–22 of PMN J1052+0209, a compact radio source in ICRF3 (likely an AGN) |
| Control | 1 | 728670102601913728 |
| **Candidate** | **1** | **642208400017548** |

The two artefacts show why ground-only searches need an independent check. In both cases Gaia DR4
observed the star during the ZTF "dip" and saw nothing.

### 3.4 The candidate: Gaia DR4 1842873159934811136

Figure: `figures/fig_candidate.png`. Data: `data/candidate_lightcurve_ztf.csv` (IRSA, current public
release, to MJD 60948), `data/candidate_seasons.csv`, `data/candidate_summary.json`; raw inputs in
`data/raw/` (`scripts/candidate.py`, `scripts/candidate_fetch_gaia_ap.py`).

| Year | g median | r median | g median − baseline | r median − baseline | g faintest | n (g, r) |
|---|---|---|---|---|---|---|
| 2018 | 19.35 | 18.80 | −0.01 | 0.00 | 19.51 | 70, 107 |
| 2019 | 19.36 | 18.80 | 0.00 | 0.01 | 19.59 | 106, 663 |
| 2020 | 19.37 | 18.78 | 0.01 | −0.02 | 19.59 | 137, 115 |
| 2021 | 20.01 | 18.97 | 0.65 | 0.17 | 21.20 | 63, 123 |
| 2022 | 20.34 | 19.19 | 0.98 | 0.40 | 21.78 | 69, 94 |
| 2023 | 20.66 | 19.53 | 1.30 | 0.73 | 21.75 | 41, 98 |
| 2024 | 20.37 | 19.61 | 1.00 | 0.81 | 21.51 | 38, 71 |
| 2025 | 19.92 | 19.16 | 0.56 | 0.36 | 20.88 | 46, 76 |

Baselines are the medians before 2021-03-14: g 19.361, r 18.797. ZTF sees the field from about March
to December, so each year is one observing season. g-band points fainter than about 21.5 are lost at
the ZTF limit, so the g medians in the deepest years are biased bright.

- **Onset.** Between 2021-03-03 (the last point before the gap at the start of the 2021 season) and
  2021-04-09 (the first points more than 0.3 mag faint in g and r). The first ZTF alert is MJD 59313.45
  (2021-04-09).
- **Baseline.** Gaia DR4 saw 95 epochs from 2014.9 to 2020-01-16, all within 18.71–18.89. The DR4
  `phot_variable_flag` is NON_VARIABLE, and the star is in no DR4 vari table. Within that flat state
  there is a slow drift of about 0.03 mag (Gaia yearly medians 18.828 to 18.857 over 2014–2019; ZTF g
  19.349 to 19.369 over 2018–2020). It is within the scatter, but it could be the start of the event. The fade starts about a
  year after the last Gaia DR4 epoch, so Gaia DR4 searches could not have found it.
- **The fade is real.**
  - It shows in all three ZTF field/CCD/quadrant sets that cover the star (fields 642, 1638 and 1639),
    in i band, and in 555 of 555 difference-image alerts.
  - On the 11 nights with two fields, they agree to a median of 0.12 mag.
  - No Gaia source lies within 5″, and the proper motion is 4.9 mas/yr.
  - The 29 per-band ZTF light curves of the other sources within 30″ in the same three quadrants are
    flat: their median after 2021-03
    minus before is −0.050 to +0.029 mag, against +0.43 to +0.84 for the candidate's own four light
    curves (`scripts/candidate_neighbours.py`, `data/candidate_neighbours.csv`).
- **Colour.** Over 209 nights with both g and r after the onset:

  | Estimator | Δg/Δr |
  |---|---|
  | least squares, free intercept | 1.53 (bootstrap 68%: 1.47–1.59) |
  | orthogonal regression, free intercept | 1.75 |
  | least squares through the origin | 1.84 |
  | median of Δg/Δr for Δr > 0.3 | 1.94 |
  | median Δg/Δr in Δr bins 0.1–0.3 / 0.3–0.6 / 0.6–1.0 / 1.0–2.0 | 2.59 / 2.00 / 1.90 / 1.67 |
  | interstellar dust, R_V = 3.1 (PS1 g, r) | 1.40 |

  The star is redder when fainter and more chromatic than interstellar dust, and the ratio falls with
  depth. The fall is partly the g-band limit (deep g points are missing), but it is already there
  between the shallow bins, where both bands are well measured. A single dust law at fixed covering
  does not give a falling ratio. Very small grains, a screen that only partly covers the star, or a
  fading blue component on top of a steady redder one can.
- **Star.** Gaia DR4 (`data/raw/gaia_dr4_*_1842873159934811136.csv`):

  | Quantity | Value |
  |---|---|
  | G, BP−RP, RUWE | 18.84, 1.04, 0.98 |
  | parallax | 0.03 ± 0.14 mas |
  | GSP-Phot Teff, log g, [M/H] | 5220 K (5100–5350), 3.60 (3.40–3.79), −0.43 |
  | GSP-Phot distance, A_G, E(BP−RP) | 12.9 kpc (9.9–15.4), 0.20, 0.10 |
  | `ap_class` DSC star probability; DSC joint label; UCA label | 1.0; unclassified; STAR_K_EARLY |
  | Bailer-Jones (EDR3) geometric / photogeometric distance | 4.3 kpc (2.9–6.7) / 5.7 kpc (4.5–6.8) |
  | Full-sight-line E(B−V) (Schlafly & Finkbeiner 2011) | 0.195 |

  Two readings fit the data. With GSP-Phot, it is a slightly metal-poor subgiant (M_G ≈ 3.1) about
  13 kpc away, 2.2–3.4 kpc below the plane, in the thick disc or halo. With the Bailer-Jones distances,
  whose Galaxy prior favours nearer disc stars, it is a G/K dwarf or turn-off star (M_G ≈ 4.5–5) at 4–6
  kpc, 0.9–1.3 kpc below the plane. The parallax cannot choose between them; a spectrum can. Gaia DR4's
  classifiers call it a star with probability 1.0, which argues against an AGN.
  GSP-Phot's A_G = 0.20 is below the full-column value of about 0.5 that a star this far from the plane
  should see. With the larger value, (BP−RP)₀ ≈ 0.78, an early-G star, so the GSP-Phot parameters should
  be read with caution.
- **What it could be.**
  - *Dust passing in front of the star* (clumps, a disk around a companion, or debris), as in other
    long main-sequence and subgiant dimmers. It would explain a deep, irregular, multi-year fade from a
    quiet star. The colour behaviour needs small grains or partial covering. This is one reading, not a
    result.
  - *A cataclysmic variable or another accreting binary whose blue light is fading.* A fading blue
    component also fits the colours. Against it: the 2014–2020 baseline was steady to 0.03 mag; the
    star has the XP spectrum and colours of a G/K star; there is no 4XMM X-ray source (2SXPS, ROSAT and
    GALEX UV are unverified: their control queries returned nothing). ALeRCE's automatic classifiers call it CV/Nova or AGN-like, and its stamp
    classifier favours AGN. We note that and do not rely on it.
  - *An R CrB star.* Unlikely: with M_G ≈ 3–5 it is about 6–10 mag fainter than RCB stars
    (M_V ≈ −2.5 to −5). AllWISE (2010) gives W1 = 16.92 and W2 = 17.39 (W1 − W2 = −0.47), but both
    bands are flagged for a diffraction spike (`ccf = dD00`) and W2 has S/N about 2, so the mid-infrared
    gives no usable constraint on warm dust.
  - *A young star.* Unlikely 1–3 kpc from the plane, and it is not in any YSO catalogue we checked.
- **What would decide it.**
  - A spectrum, faint and bright: spectral type and luminosity class, lithium, emission lines, extra
    absorption.
  - Near-infrared photometry during a dip, to measure the extinction law.
  - Continued monitoring. ZTF still observes it.

### 3.5 Completeness (injection–recovery)

`scripts/injection.py`, `data/injection_recovery.csv`.

Method:
- Hosts: 400 random complete |b| ≥ 10° stars with at least 100 r and 60 g points whose two bands pass
  the relaxed stability test. Points ≥ 0.5 mag fainter than the median were first removed.
- Fade shape: a grey trapezoid (15% ingress and egress) of depth D and duration T at a random time.
  Points fainter than 20.5 mag are dropped. Real chromatic fades are deeper in g and so easier to
  select in g, harder to measure there near the limit.
- Stage A is recomputed approximately from the light curve. Stage B is the real code.

Recovered, relaxed tier (Stage A strict or relaxed, then relaxed Stage B), all / observable:

| D \ T | 10 d | 30 d | 100 d | 300 d |
|---|---|---|---|---|
| 1.0 mag | 0 / 0 | 0.09 / 0.34 | 0.44 / 0.78 | 0.72 / 0.84 |
| 1.5 mag | 0 / 0 | 0.31 / 0.92 | 0.53 / 0.93 | 0.79 / 0.94 |
| 2.0 mag | 0 / 0 | 0.29 / 0.95 | 0.50 / 0.95 | 0.77 / 0.96 |
| 3.0 mag | 0 / 0 | 0.23 / 0.98 | 0.42 / 0.97 | 0.70 / 0.95 |

Recovered, frozen tier (strict Stage A, then frozen Stage B), all / observable:

| D \ T | 10 d | 30 d | 100 d | 300 d |
|---|---|---|---|---|
| 1.0 mag | 0 / 0 | 0.08 / 0.29 | 0.41 / 0.71 | 0.69 / 0.80 |
| 1.5 mag | 0 / 0 | 0.26 / 0.77 | 0.50 / 0.88 | 0.75 / 0.89 |
| 2.0 mag | 0 / 0 | 0.25 / 0.83 | 0.47 / 0.90 | 0.74 / 0.92 |
| 3.0 mag | 0 / 0 | 0.21 / 0.91 | 0.41 / 0.95 | 0.66 / 0.91 |

"Observable" means ZTF has at least 3 points on 2 nights inside the ≥ 1-mag part of the fade, in both
bands.

- The 10-day fades are never selected: with the ramps, their ≥ 1-mag part is shorter than the
  required 10-d dip-point span.
- For fades the cadence samples, the relaxed code recovers 92–98% at D ≥ 1.5 mag and T ≥ 30 d, and the
  frozen code 77–95%.
- The losses are seasonal gaps and the depth limit. For D ≥ 2 mag and T ≥ 30 d the relaxed-tier
  recovery is 0.66 (hosts r ≤ 16), 0.51 (16–18), 0.10 (18–19) and 0.03 (19–20).
- The candidate (r = 18.8) is in the low-completeness range. Similar stars at that brightness are
  mostly missed: a deep fade drops a faint star below ZTF's single-epoch limit.
- The injections test hosts with good sampling; stars with fewer points are recovered less often.

## 4. Prior art

`PRIOR_ART.md` lists the field.

**Closest work.**
- Tzanidakis et al. 2025 (ApJ 991, 118) is the closest systematic search: 81 ZTF main-sequence dipper
  candidates.
- Tim Lantin's public ZTF DR24 search of open-cluster members on Skydex
  (`ztf-cluster-dimming-1843141341993171968`, 2026-12-09) is a comparable public ZTF dimming search,
  with a candidate in Alessi 12 about 2° from ours. It is a different star.
- Dev D. Goyal (Zenodo 24118801, 2026-11-10) searched public time-domain survey data for long-quiet
  stars that then faded, and reports a 2025 grey dimming of a star in the Galactic plane (a different
  star from ours). The record's further candidate list is restricted, so we could not check it
  (UNVERIFIED; D16).
- Others: JoHantgen et al. 2026 (ASAS-SN Big Dippers), Petz & Kochanek 2025, Hu et al. 2026 (ZTF
  circumbinary-disk occultations), and the Gaia DR4 community catalogues listed in FREEZE.txt.

**The candidate** (`data/prior_art_candidate.csv`, `data/prior_art_candidate_catalogs.csv`).
Every check below found nothing. Where a check could find nothing whatever the truth, it is marked
UNVERIFIED rather than clear.
- No entry in SIMBAD (5″), VSX (10″), or the ZTF, ATLAS, ASAS-SN and Gaia DR3 variable catalogues.
  Each query was checked with a control star that it does find.
- No entry in the Gaia DR4 vari tables or the Gaia DR4 `science_alerts` table (10,856 alerts, Gaia15aaf
  to Gaia20axw, i.e. up to early 2020).
- TNS: none within 10″; the same query finds Gaia20cdd/AT 2020jem.
- No hit in the 29 Gaia DR4 community Zenodo records and cached GitHub repos, Skydex (2026-12-12), or
  Mathur 2026 (Zenodo 25104243, 25104247, 25107130). 13,414 files were listed and 11,015 of them
  content-searched (the rest are images, archives whose members were searched, and binary files), with
  0 read errors (`data/archive_scan_members.csv.gz`).
- No match in all 81 Tzanidakis+2025 stars (from the journal's machine-readable table, bundled as
  `data/raw/tzanidakis2025_table2_mrt.txt`), the
  JoHantgen+2026, Petz & Kochanek and Hu+2026 lists, or a web search for its names.
- ALeRCE lists the alert object ZTF21aatsofn with automatic classifications. That is a broker listing,
  not a report.
- **Not checked (D16):**
  - The Gaia Science Alerts index for alerts after early 2020 (`gsaweb.ast.cam.ac.uk` did not answer on
    2026-12-12; Gaia alerts are also posted to TNS, which is clear).
  - ADS full text (needs a key).
  - The restricted candidate list in Goyal (Zenodo 24118801).

  FREEZE.txt says a star with an unchecked catalogue is "UNVERIFIED", not "new". D16 records why we
  still call it new with these three caveats.

"We did not find" is not proof that nobody has. Corrections are welcome.

**Credits for the survivors** (`data/prior_art_survivors.csv`, from `scripts/prior_art_survivors.py`).
- 728670102601913728: Frostbyrne (Gaia DR4 Fading Stars, Zenodo 24943347), David J. Alba (Jiménez Alba
  2026, Zenodo 25015554), the community repo `Belzedar94/gaia-dr4-728670102601913728`, V. Mathur
  (Zenodo 25104243, 25104247, 25107130), Patel 2026 (Zenodo 25029512) and Skydex.
- Gaia20cdd (824103100008607, VSX NL/VY): also in Frostbyrne, Patel, Xu / Ryze-ai (Zenodo 25037381),
  Bulutoglulari (Zenodo 24761297) and Mathur (Zenodo 25107130).
- ZTF22aanygxe (446116200003841, VSX NL/VY): also in Chawla 2026 (Zenodo 25093655).
- ES Dra (823107100000189, VSX UGZ+VY): also in Frostbyrne (Zenodo 24943347) and Patel 2026.
- 416104300000571 (VSX NL/VY 2MASS J09180875−0537333): in Patel 2026.
- 485102400005338 (VSX EA/RS): in JoHantgen+2026 and Skydex.
- 408106100000763 (Gaia DR4 YSO; VSX YSO/DIP): in Frostbyrne's tables and Mathur (Zenodo 25107130).
- 458113400003185 (Gaia DR4 YSO near λ Ori): in Mathur (Zenodo 25107130).
- 343114100019603 and 426106200003626: in Frostbyrne's tables.
- Control 420785642573832576: first reported by Joshua Wolk on Skydex (2026-12-02), also highlighted
  by Frostbyrne.
- Control 6808071240643214976 (On/Off Rank 2): Patel 2026 (Zenodo 25029512).
- v1.1 survivors: 434216400040981 is VSX VSSP J175100.41-003444.5 (YSO, r 18.1–20.2); its ZTF fade since
  2023 is already within that VSX range. 470203200002624 is PMN J1052+0209 (Parkes-MIT-NRAO survey), in
  ICRF3 (Charlot et al. 2020). 695311400041898 is [JPN2003] V176 (Joshi et al. 2003, A&A 402, 113). None
  of the 31 v1.1 survivors appears in the community archives.
- The candidate itself was posted to Skydex by us after this prior-art check
  (https://github.com/macrogrants/skydex/pull/927); that entry is not prior art.

## 5. Limitations

- **Coverage.**
  - |b| < 10° is not searched.
  - At |b| ≥ 10°, both tiers are complete with respect to their fetch lists (ids with a ≥ 1-mag
    objects-table row); `data/stageB_coverage.csv.gz`. v1 left 13,661 relaxed-only stars pending;
    v1.1 finished them (D20).
- **One candidate is one star.** We have no spectrum, and nothing beyond ZTF sees the fade: ASAS-SN
  is too shallow at G = 18.8, and ATLAS needs an account. The ZTF evidence is strong because three
  detector sets, the neighbours and the alert stream agree, but it is one survey.
- **Distance and luminosity.** Two Gaia-based readings disagree (13 kpc subgiant vs 4–6 kpc dwarf);
  see section 3.4. The fade does not depend on which is right.
- **Stage A is approximate.** It uses objects-table statistics, so a fade that ZTF's per-row skewness
  hides is lost before Stage B. Stage A completeness in section 3.5 is approximate.
- **Pass 2.** The relaxed tier uses DR23 Parquet light curves without magerr. Pass 2 takes magerr from
  IRSA or from the same Parquet row group (D13). Of 404 stars that reached it, 369 got magerr, 35 did
  not need it, and none failed; 104 pass (`data/stageB_pass2.csv`). The `pass_stageB_relaxed` column in
  `stageB_evaluated_hib.csv.gz` is the pre-pass-2 flag and is not used for selection; where a star's
  light curve mixes ids with and without magerr it can read False for a star that passes pass 2 (D20).
- **Catalogue gaps.** The Marton et al. WISE YSO catalogue failed its own control, so it is UNVERIFIED
  for all stars. The AllWISE colour test was re-run after a parser fix (D17); no disposition changed.
  The community-archive id match was re-run after a second precision fix (D19); it added one credit
  (ES Dra in Frostbyrne). The community cache was downloaded on 2026-12-10/11 (Skydex on 12-12).
- **Stage C as run differs from FREEZE.txt in four rules** (D18); no outcome depends on them.
- **Hand-compiled files.** `data/by_eye_dispositions.csv`, `data/prior_art_candidate.csv`,
  `data/candidates_ranked.csv`, `data/raw/controls/ctrl_asassn.csv` and `data/controls.csv` were written
  by hand from the checks they cite.
- **Not re-runnable from the bundle.** The `_work/` intermediates (light-curve caches, about 1.8 GB) are
  not bundled, so `summarize.py`, `coverage.py`, `prune_plan.py`, `review_table.py` and `injection.py`
  need a full run. Their outputs are bundled.
- **Process.** The pipeline was built over two days with several restarts (D4–D13); every restart is
  recorded. The code has not been reviewed by a human expert.

## 6. Files

- `FREEZE.txt` and `DEVIATIONS.md`: the method and every change to it.
- `PRIOR_ART.md`.
- `data/`: funnel, coverage, evaluated stars, survivors and dispositions, controls, injection,
  candidate data and prior-art checks.
- `figures/`: the candidate and all Stage B survivors.
- `scripts/`:
  - `stageA_scan.py` → `pick_oids.py` → `fetch_irsa_oids.py` / `stageB_s3oid.py` → `prune_plan.py`
    → `downstream.sh`;
  - `downstream.sh` runs `stageB_assemble.py`, `pass2_magerr.py`, `periodicity.py`, `gaia_match.py`,
    `stageC_catalogs.py`, `vet_asassn_v3.py`, `wise_colors.py` and `simbad_refs.py`;
  - then `review_table.py`, `coverage.py`, `summarize.py`, `controls.py`, `injection.py`;
  - candidate: `candidate_fetch_gaia_ap.py`, `candidate.py`, `candidate_neighbours.py`, `candidate_catalogs.py`;
  - prior art: `pa_lists.py`, `archive_scan.py` (its community cache is the set of public Zenodo
    records and GitHub repos listed in `data/archive_scan_members.csv.gz`) and `prior_art_survivors.py`.

## 7. Reproduce

The full run reads about 7.6 billion rows from AWS and fetches about 60,000 light curves from IRSA,
which takes days. `scripts/reproduce_candidate.sh` re-derives the candidate numbers, season table and
figure, and the control table, from the bundled data in seconds. It works on a copy in a temporary
folder and compares the results with the bundled files, so it changes nothing in the bundle. Run
`PYTHON=/path/to/python sh scripts/reproduce_candidate.sh` (numpy, pandas, scipy, matplotlib). Section 6
lists the full chain.

## 8. AI assistance and credit

The search, code, analysis and text were produced by AI agents (Anthropic Claude models) working under
the author's direction. The numbers come from the bundled scripts, and a blind AI referee reviewed the
report. Not peer-reviewed.

Data: ZTF (Caltech/IPAC; NSF), Gaia (ESA/DPAC), ASAS-SN, WISE/NEOWISE, Pan-STARRS, GALEX, SIMBAD and
VizieR (CDS), ALeRCE, and TNS. ZTF data were read from the IRSA public AWS bucket and the IRSA
light-curve service.
