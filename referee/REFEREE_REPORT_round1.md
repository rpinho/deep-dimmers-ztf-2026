# Referee report: "Deep dimmers from the ground: a search of ZTF DR23, and a Sun-like star fading since 2021 (v1)"

Referee: independent blind referee, 2026-12-12. All checks were run directly by the referee. Scripts, downloads and
the HTTP log are in `./_referee_audit/` (`http_log.csv` has 216 logged requests with their statuses).

---

## 1. Executive assessment

The central claim holds up. ZTF DR23 `642208400017548` = Gaia DR4 `1842873159934811136` (ZTF21aatsofn) is a real,
deep, two-band fade that began in March–April 2021 after a flat 2014–2020 baseline, and I found no earlier report of it.
I re-fetched the IRSA ZTF light curve and the Gaia DR4 epoch photometry myself. Both are byte- or value-identical to the
bundled copies. The fade appears independently in all three ZTF fields that cover the star (642, 1638, 1639). Every
neighbour within 30″ in the same quadrants is flat to ≤0.02 mag across 2021–2025. All 555 ALeRCE alerts are negative
differences, and there is no detection history before MJD 59313. Gaia DR4 G is flat (σ = 0.026 mag, 95 epochs) up to
2020-01-16. I ran prior-art checks on SIMBAD, VizieR (VSX, GCVS, Gaia DR3 vari, ZTF/ATLAS/ASAS-SN variables, SPICY,
RCB, CV and QSO catalogues), TNS, Gaia DR4 vari tables, the Gaia DR4 `science_alerts` table, 11 Zenodo community
records (whose contents I downloaded and grepped), the current Skydex `main`, GitHub repo search, arXiv and web search.
None of them reports this star.

The offline reproduction script works. It regenerates `candidate_summary.json`, `controls_recovery.csv`,
`candidate_lightcurve_ztf.csv` and `fig_candidate.png` byte-identically in about 13 s. The funnel counts, the 73-survivor
dispositions, the injection–recovery tables and the control table all agree with the bundled data. The two
"artefact" rejections are confirmed independently.

The bundle is not acceptable as worded, however:

- **The stellar characterisation is selective.** The headline "probably a Sun-like star 4–6 kpc away, about 1 kpc
  below the plane" rests only on a parallax of 0.03 ± 0.14 mas through the Bailer-Jones prior. Gaia DR4's own
  astrophysical parameters for this star go unmentioned:
  - `ap_xp` GSP-Phot gives Teff = 5220 K, log g = 3.60 (3.40–3.79), [M/H] = −0.43, distance 12.9 kpc (9.9–15.4),
    M_G = 3.08 and A_G = 0.20.
  - FLAME gives log g = 3.81.

  That points to a metal-poor subgiant at roughly 10–15 kpc, about 2–3 kpc below the plane, not a dwarf at 4–6 kpc.
- **The seasonal table in REPORT §3.4 is wrong for 2021–2024 and has no generating script.** The medians and counts
  do not match the bundled light curve.
- **The single colour slope is fragile.** The quoted Δg/Δr = 1.53 (1.47–1.59) depends on the estimator: other fits
  give 1.75–1.84, and the local ratio runs from 2.7 for shallow fades to 1.7 for deep ones. That does not support
  "we favour dust" or "about as wavelength-dependent as small dust grains" as stated.
- **The frozen rule on prior art is not followed.** FREEZE.txt says that if a catalogue cannot be queried the star is
  "UNVERIFIED", not "new". The star is still called "new" while the Gaia Science Alerts site and ADS remain
  unverified, and there is no deviation entry for this.

None of these makes the existence or novelty of the fade wrong, so nothing is FATAL. They are MAJOR wording and
provenance problems that must be fixed before the claims, as worded, are supported.

---

## 2. Detailed audit by verification axis

### 2.1 Novelty and credit (central question)

| Check (live, 2026-12-12) | HTTP | Result for candidate | Positive control | Status |
|---|---|---|---|---|
| SIMBAD CDS (`sim-coo`) | 404 (CDS "Page unavailable") | — | — | unreachable; used CfA mirror |
| SIMBAD CfA TAP, 30″ | 200 | 0 objects | Gaia20cdd field returns objects | CLEAR |
| VSX native API | 403 (Cloudflare) | — | — | unreachable; used VizieR B/vsx |
| VizieR CfA: B/vsx, B/gcvs, I/358 vclassre, J/ApJS/249/18, II/366, J/AJ/156/241, J/ApJS/254/33 (SPICY), B/cb, VII/294 (Milliquas), J/A+A/635/A14 (RCB), 15″ | 200 | 0 rows in all | B/vsx and ATLAS find Gaia20cdd | CLEAR |
| VizieR II/335 GALEX GUVcat | 200 | 0 | 0 at the CV control as well | UNVERIFIED (as the bundle says) |
| VizieR II/328 AllWISE | 200 | J205228.18+243754.7, 0.4″, W1 = 16.92 ± 0.10, W2 = 17.39 ± 0.48, W3/W4 upper limits | — | no IR excess at the AllWISE depth |
| TNS web search, 10″ | 200 (after 429 retries) | 0 rows | AT 2020jem (Gaia20cdd) found | CLEAR |
| Gaia DR4 `vari_classifier_result`, `vari_short_timescale`, `vari_unsupervised`, `vari_yso`, `vari_agn`, `vari_eclipsing_binary`, `vari_long_period_variable`, `vari_microlensing` | 200 | 0 rows; `phot_variable_flag` = NON_VARIABLE | — | CLEAR |
| Gaia DR4 `vari_summary` | 408 twice | — | — | UNVERIFIED (the other vari tables are clear) |
| Gaia DR4 `science_alerts` (10,856 rows, last ≈ Gaia20axw, early 2020) | 200 | absent | — | CLEAR, but the table ends before the 2021 onset |
| Gaia Science Alerts site (gsaweb) | 000 (no connection) ×5 | — | — | UNVERIFIED (as the bundle says) |
| ALeRCE | 200 | ZTF21aatsofn: 555 detections, all `isdiffpos = −1`, MJD 59313.45–61095.56, `stellar: false`; top classes CV/Nova (lc), AGN (stamp) | — | broker listing only |
| Zenodo metadata search for "ZTF21aatsofn", the Gaia id, the ZTF id and the AllWISE name | 200 | 0 hits each | "728670102601913728" → 3 records | CLEAR |
| Zenodo file contents: 24943347, 24912343, 25037381, 25029512, 25082061, 25104243, 25104247, 25107130, 25062458, 24845834, 25134781 (all zips, tarballs and CSVs grepped) | 200 | no id, name or coordinate match (the two "J2052" hits are a different star at Dec +48.6°) | 728670 found in 24943347, 25029512 and 25107130 | CLEAR |
| Skydex `macrogrants/skydex` main (pushed 2026-12-12T20:47Z; 12,288 files grepped) | 200 | no id, alert name or coordinate match | 728670 (28 files), 420785 found | CLEAR |
| Skydex `ztf-cluster-dimming-1843141341993171968` (T. Lantin, a ZTF DR24 dimming search, 2026-12-09) | — | its candidate is a different star (RA 311.07, Dec 23.89, about 2° away); the candidate is absent from its event tables | — | CLEAR, but this is relevant prior art for the method and is not cited |
| GitHub repo search | 200 | 0 | — | CLEAR |
| GitHub code search | 401 (needs a token) | — | — | UNVERIFIED |
| arXiv API (all four identifiers) | 200 | 0 | the cited papers 2508.03964, 2507.19594, 2501.14058 and 2601.16828 resolve | CLEAR (metadata only) |
| ADS API | 401 (needs a key) | — | — | UNVERIFIED |
| Web search ("ZTF21aatsofn"; Gaia id / AllWISE name) | — | nothing about this star | — | CLEAR, with low power |

**Verdict on novelty:** "No prior report found" is supported. Every reachable service is clear, with a working
positive control wherever one was possible. The residual risk is the Gaia alert stream between 2021 and 2025, which
TNS mostly mirrors, and the ADS full text.

**Credits for known survivors:**
- 728670102601913728 is correctly credited to Frostbyrne (24943347), Jiménez Alba (25015554 / Belzedar repo) and
  Mathur (25104243). Mathur's companion records 25104247 and 25107130 also mention it, and Skydex lists it under
  Jiménez Alba and Mathur. Those additional entries are not needed for fairness, but would be nice to add.
- 420785642573832576: Wolk (Skydex `gaia-blackout-420`, confirmed) and Frostbyrne. Correct.
- Gaia20cdd, ZTF22aanygxe and ES Dra are confirmed in VSX (NL/VY, NL/VY and UGZ+VY+E). Correct.
- 416104300000571 is confirmed as VSX NL/VY 2MASS J09180875−0537333, and the Patel credit is correct. It is a fourth
  known CV but is counted under "ECL" (see the issues).
- 485102400005338 is VSX **EA/RS** "Gaia DR3 4467981772823265024", and it is in JoHantgen+2026. The "Skydex" credit
  only reflects a copy of the JoHantgen list inside Lantin's Skydex finding. The VSX entry is not credited.
- Missing credits:
  - Gaia20cdd also appears in Patel 25029512, Xu 25037381 and Mathur 25107130.
  - ES Dra appears in Frostbyrne 24943347.
  - 408106100000763 appears in Mathur 25107130.
  - Control 6808071240643214976 is the subject of Patel's 25029512 discovery note.
  - Lantin's public ZTF dimming search on Skydex is directly comparable prior art for the method.

  All of these are MINOR.

### 2.2 Candidate physics

**Data identity.** IRSA (1.5″ cone, HTTP 200) returns 2,058 rows, identical to `data/raw/ztf_irsa_642208400017548.csv`
(last MJD 60948.25). The ESA CDN epoch photometry gives 95 G epochs, identical to the bundled file (maximum
|Δ| = 0.000 mag). DataLink returned HTTP 500 and was not used.

**Baseline.**
- Gaia G median 18.842, σ = 0.0257, range 18.71–18.89, MJD 56989–58864 (to 2020-01-16). This confirms the bundle.
  A comparison star 15″ away has σ = 0.010.
- ZTF before MJD 59280 (robust MAD): g 0.061 mag, r 0.040 mag, i 0.027 mag. Confirmed.

**Onset.** Nightly medians are flat through MJD 59269 (2021-03-05; r −0.04). The first faint g point is MJD 59307
(+0.22) and the first ≥0.5-mag point is MJD 59313. ALeRCE's detection history starts at 59313.45. "March–April 2021"
is confirmed.

**Seasons (April–March, catflags = 0).** These are my numbers from the bundled and the re-fetched light curves, which
agree:

| Season | g median (report) | g median (data) | r median (report) | r median (data) | g faintest | n g,r (report) | n g,r (data) |
|---|---|---|---|---|---|---|---|
| 2018 | 19.35 | 19.35 | 18.80 | 18.80 | 19.51 | 62,101 | 70,107 |
| 2019 | 19.37 | 19.36 | 18.80 | 18.80 | 19.59 | 94,474 | 107,667 |
| 2020 | 19.37 | 19.37 | 18.80 | 18.79 | 19.59 | 136,282 | 136,160 |
| 2021 | **19.78** | **20.01** | **18.89** | **19.02** | 21.20 | 77,136 | 63,88 |
| 2022 | 20.39 | 20.34 | 19.19 | 19.27 | 21.78 | 55,86 | 69,95 |
| 2023 | **20.47** | **20.66** | **19.40** | **19.57** | 21.75 | 56,95 | 41,91 |
| 2024 | **20.65** | **20.37** | **19.69** | **19.40** | 21.51 | 31,80 | 38,84 |
| 2025 | 19.92 | 19.92 | 19.16 | 19.14 | 20.88 | 59,93 | 46,55 |

The "faintest" column reproduces exactly, but the medians for 2021–2024 and all the counts do not. I tried every
season boundary in 5-day steps, field-642-only data and nightly binning; none reproduces them. No script in
`scripts/` produces this table. With the correct numbers, the seasonal g deficit is 0.56–1.30 mag, not "0.4 to 1.3".
The maximum fades (2.42 g, 2.81 r) and "still 0.55 mag faint in g in 2025" are correct.

**Artefact tests.** All passed:
- Per field, the 2023 g medians are 20.66 (642), 20.58 (1638) and 20.25 (1639), from a pre-fade baseline of 19.36 in
  all three. In r the fade shows in all three fields as well.
- On the 11 post-2021 nights with two fields, the field-to-field difference has a median of about 0.10 mag. The
  bundle says 0.12, which is acceptable.
- Every comparison star within 30″ in the same field/CCD/quadrant sets has a post-minus-pre median of −0.02 to +0.06
  mag. For example, the zr neighbours at 12.9″, 15″ and 29″ (r = 17.98, 17.82, 15.51) and the zg neighbours (18.75,
  18.46, 16.52) are all flat at ≤0.01 mag.
- The fade is therefore not a quadrant zero-point, reference-image or field-specific artefact. Because the alerts
  are negative with respect to a pre-2021 reference, the template is not contaminated by the faint state.
- Blending: the nearest Gaia DR4 source is 12.8″ away (G = 18.07); none lies within 5″. A ZTF-only source at 7.2″ has
  r ≈ 21.4 and is flat. The proper motion is 4.9 mas/yr. Confirmed.

**Colour.**
- Δg/Δr = 1.526 reproduces (209 nightly pairs), but it is an OLS fit with a free intercept of **+0.21 mag**.
- Through the origin the slope is 1.84; the inverse regression gives 1.83, the orthogonal fit 1.75, and the
  field-642-only fit 1.53.
- The binned median Δg/Δr is 2.67 (Δr < 0.3), 2.00 (0.3–0.6), 1.90 (0.6–1.0) and 1.67 (> 1.0).
- 23% of the faded g detections are within 0.3 mag of the limiting magnitude, so the deepest g states are censored.
- "Redder when fainter" is robust. But the ratio is not constant and is well above ISM dust (1.40) at shallow depth,
  approaching the Rayleigh limit. The bootstrap interval (1.47–1.59) reflects only statistical scatter around one
  chosen estimator.
- So "the colour slope fits dust" and "we favour this" are not demonstrated. The behaviour could also come from a
  blue component fading first, such as a disk or an intrinsic temperature change.

**Distance, extinction and absolute magnitude.**
- Bailer-Jones EDR3 (VizieR I/352): r_geo 4311 pc (2925–6659), r_pgeo 5665 pc (4532–6812). Confirmed.
- SF11 E(B−V) (IRSA dust service) = 0.1950. Confirmed. The bundle's (BP−RP)₀ ≈ 0.78 and M_G ≈ 4.5–5.1 follow from
  these numbers.
- However, Gaia DR4 `ap_xp` (GSP-Phot) gives Teff 5220 K, log g 3.60, [M/H] −0.43, d = 12.9 kpc, A_G = 0.20,
  E(BP−RP) = 0.10 and M_G = 3.08. FLAME gives log g 3.81 and Teff 5525 K. `ap_class` gives star probability 1.0 and
  UCA label STAR_K_EARLY.
- GSP-Phot distances at G = 18.8 are uncertain and can be biased. But the bundle presents only the interpretation in
  which the star is a dwarf, and it puts that interpretation in the README, REPORT title, summary, CITATION and CSV
  (`dist_kpc_bj_photogeo`).
- The honest statement is: a G8–K0 star of uncertain luminosity class (Gaia DR4 XP favours a metal-poor subgiant at
  about 10–15 kpc; the Bailer-Jones prior favours 4–6 kpc), 1–3 kpc from the plane.

**Alternatives.**
- **YSO:** fairly treated. A metal-poor star 1–3 kpc from the plane is even less likely to be young.
- **RCB:** fairly treated. At either distance M_G ≥ 3, far too faint.
- **AGN:** dismissed by Gaia DR4 `ap_class` (star 1.0), the 4.9 mas/yr proper motion and the flat 2014–2020
  baseline. The bundle should cite the DSC probability explicitly.
- **CV:** treated reasonably, but the colour argument cuts both ways. The steep Δg/Δr at small depth is what one
  expects if a blue component fades first. ALeRCE `stellar: false` and the CV/Nova label should be mentioned.
- "Candidate, nature undetermined" is the right wording. "Favour dust" is not justified as worded and should become
  "consistent with, among others, …".

### 2.3 Search, controls and statistics

**Funnel.** Recomputed from `stageB_coverage.csv.gz`, `stageB_targets.csv.gz`, `stageA_stars.csv.gz` and
`stageB_evaluated_hib.csv.gz`: 714,937 stars; 31,913 strict and 101,259 relaxed; 45,722 at |b| ≥ 10°. Strict:
4,707 COMPLETE + 8,078 DECIDED_FAIL + 0 PENDING. Relaxed-only: 5,732 + 13,544 + 13,661. Evaluated = COMPLETE = 10,439
(no evaluated star is incomplete). Frozen pass = 35, frozen two-band dip = 1,303, relaxed two-band dip = 1,551. All
35 frozen passers are among the 73 survivors. All match. The 7,568,652,529 rows scanned and 792,635 rows kept come
from `_work/stageA_parts/_rows.log`, which is not bundled, so they are unverifiable.

**Pruning logic (`prune_plan.py`, `coverage.py`).** It is sound. `pass_band` depends only on that band's points, both
tiers require both bands to pass, and a band whose object ids are all fetched gives a final result. The caveat is that
"all ids" means all ids that have a ≥1-mag objects-table row (D7), not all ids within 1.5″. Ids from fields where the
star never dipped are not fetched and do not enter the baseline. This is disclosed in D7, but the claim that the
strict tier is "complete" should be qualified as "complete with respect to the D7 fetch list".

**The candidate's frozen-tier pass is verified** (`stageB_evaluated_hib`): zg/zr `pass_band` True, overlapping
episodes, σ_base 0.072/0.052, bright_frac 0, `pass_stageB` True, 6/6 ids fetched, 3 field/CCD/quadrant sets.

**Dispositions.** Category counts add up: 28 + 25 + 6 + 4 + 1 + 3 + 2 + 1 + 1 + 1 + 1 = 73. I spot-checked 15
survivors live (table in §3). Every check agrees with the bundle except for the labelling notes below. The
"ECL/LPV/YSO" group of 25 actually contains five Gaia DR4 AGN-class objects without a QSO flag (507103400001420,
1845106300006662, 347213400006087, 1579201200001645, 651103400002613), and it contains the VSX CV 416104300000571.
`funnel.json` reports `"unexplained": 0`, while REPORT says "Unexplained: 1 (the candidate)". This is only a
bookkeeping difference.

**Controls.** `controls_recovery.csv` reproduces byte-identically. 728670 passes the relaxed tier and fails the
frozen one, because the g and r episodes are months apart. 420785 passes the relaxed tier. Rank 1 fails stability,
Rank 2 is too sparse, and Rank 4 and Boyajian's star are not covered. This matches the report. Frozen-tier recovery of
the ZTF-covered controls is 0/3; D2 discloses this, and the report says so.

**Injection–recovery.** The bundled CSV (6,400 rows, 400 hosts) reproduces every number in REPORT §3.5, including the
r-magnitude breakdown 0.66 / 0.51 / 0.10 / 0.03. Scope caveats that are not stated:
1. The quoted numbers are for the relaxed tier. Frozen-tier completeness given an observable fade is lower: 0.77–0.95
   rather than 0.92–0.98. The candidate came from the frozen tier.
2. Hosts are drawn only from Stage-A-passing stars with zr_n ≥ 100 and zg_n ≥ 60, which favours well-sampled fields.
3. Stage A is emulated on the longest single object id.
4. Fades are grey and magerr is not rescaled.

These are disclosures, not errors.

**Frozen method honoured?** Stage A, Stage B and the Stage C blend and multi-field checks were applied to the
candidate as frozen. Deviations D1–D15 are disclosed and reasonably justified. One rule is not honoured: the frozen
prior-art clause says a star that cannot be checked against a catalogue is "UNVERIFIED", not "new", yet the
candidate is called "new" with the Gaia Science Alerts and ADS checks UNVERIFIED and no D16 entry.

### 2.4 Provenance and consistency

- **Reproduction.** `scripts/reproduce_candidate.sh` runs offline in about 13 s and produces outputs byte-identical to
  `candidate_summary.json`, `controls_recovery.csv`, `candidate_lightcurve_ztf.csv` and `fig_candidate.png`. Caveats:
  it overwrites the bundled files in place, and importing `stageB_lightcurves.py` creates `_work/lc_cache`.
- **Tables with no generating script:**
  - the REPORT §3.4 season table (whose numbers are wrong);
  - `data/prior_art_candidate.csv`;
  - `data/prior_art_survivors.csv` (only `archive_scan.py` writes `*_hits.csv`);
  - `candidates_ranked.csv`;
  - `data/raw/controls/ctrl_asassn.csv` (no writer found).
- **Unbundled intermediates.** `summarize.py`, `coverage.py`, `prune_plan.py` and `injection.py` depend on `_work/*`
  files that are not in the bundle (`stageB_interim.csv`, `review.csv`, `rgplan_all.csv`, `stageB_all_lc.parquet`,
  `stageA_parts/_rows.log`, `surv_catalogs.csv`). The derived tables are internally consistent but cannot be
  regenerated from the bundle.
- **Private-path leak.** `scripts/archive_scan.py:14` contains
  `ONOFF = "<local cache path, redacted>"`. That is a local path,
  and the cache it points to is private, so the community-archive scan cannot be reproduced.
- **Silent pass in `wise_colors.py`.** A 200 response with an unparsed body returns "OK" with W1−W2 = NaN, and NaN
  never triggers the YSO rule. As a result, the candidate's `w1_w2` is NaN even though AllWISE has a 0.4″ match, and 8
  of the 18 survivors at |b| < 15° lack W1−W2. For the candidate this is harmless (W1−W2 = −0.47 ± 0.49), but it is a
  default-pass fallback.
- **Fail-closed logic is otherwise correct.** `candidate_catalogs.py` gives CLEAR only when the candidate query
  succeeds and the control returns rows. `stageC_catalogs.py`, `gaia_match.py` and `simbad_refs.py` write UNVERIFIED
  on failure. I found no default-True CLEAR elsewhere.
- **Prose matching the data:**
  - Correct: the Gaia numbers, maximum fades, alert counts, colour-slope value, distances, E(B−V), funnel, controls
    and injection numbers.
  - Incorrect: the season medians and counts for 2021–2024, and "0.4 to 1.3 mag".
  - Inconsistent: `funnel.json` "unexplained" (0) versus REPORT (1).

---

## 3. Target-by-target verdict table

| Target | Bundle disposition | Referee check (live unless noted) | Verdict |
|---|---|---|---|
| **642208400017548 = Gaia DR4 1842873159934811136 (ZTF21aatsofn)** | new candidate, nature undetermined | Fade real in 3 fields, neighbours flat, 555/555 negative alerts, Gaia flat to 2020-01; no prior report anywhere reachable; Gaia DR4 AP suggests a subgiant at ~13 kpc (undisclosed); colour slope estimator-dependent | **Confirmed as a new candidate (with ADS and the Gaia alerts site unverified)**; stellar characterisation and "favour dust" need rewording |
| 1665101200003268 = 728670102601913728 | positive control | VSX none; Zenodo 24943347/25015554/25104243/25107130 and Skydex contain it | Correct; credit complete (could add Mathur 25107130 and Skydex) |
| 420785642573832576 (control, b = −6°) | recovered, relaxed tier | Skydex `gaia-blackout-420` (Wolk) present | Correct credit |
| 6808071240643214976 (control) | not recoverable | Subject of Patel 25029512 discovery note | Correct physics; credit to Patel missing (MINOR) |
| 537102200005891 | ZTF artefact | Gaia DR4 G flat 18.08 ± 0.01 during the ZTF 2018 dip (3 epochs); dip only in field 537 | **Confirmed artefact** |
| 1509101100022260 | ZTF artefact | Gaia G 15.16–15.18 during the dip (4–6 epochs); fields 463/1510 at baseline (n = 13 g, 33 r) during the field-1509 dip | **Confirmed artefact** |
| 294215100010890 | not a star | No Gaia DR4 source within 3″, no PS1 within 3″, no Milliquas | Confirmed |
| 415106300006718 | not a fade | Gaia DR4 UCA "OUTLIER"; no VSX; monotonic trend visible in fig | Plausible; accepted |
| 824103100008607 (Gaia20cdd) | known CV | VSX NL/VY at 0.14″; TNS AT 2020jem | Confirmed; add Patel/Xu/Mathur |
| 446116200003841 (ZTF22aanygxe) | known CV | VSX NL/VY at 0.35″ | Confirmed |
| 823107100000189 (ES Dra) | known CV | VSX UGZ+VY+E at 0.40″; also in Frostbyrne 24943347 | Confirmed; add Frostbyrne |
| 416104300000571 | rejected, Gaia DR4 ECL | Gaia DR4 Ovr best class ECL (0.99); VSX NL/VY 2MASS J09180875−0537333 | Rejection valid; it is a known CV, so recount it |
| 485102400005338 | rejected, Gaia DR4 LPV | Gaia DR4 LPV (p = 0.72); VSX EA/RS "Gaia DR3 4467981772823265024"; JoHantgen list | Rejection valid; credit VSX |
| 458113400003185 | rejected, Gaia DR4 YSO | Gaia DR4 Ovr YSO (0.93); id correct after D14 fix | Confirmed |
| 408106100000763 | rejected, Gaia DR4 YSO | Gaia DR4 YSO (0.999); also in Frostbyrne and Mathur 25107130 | Confirmed |
| 291101100001797 | rejected AGN/QSO | Gaia DR4 AGN (0.99999); DR3 QSO candidate | Confirmed |
| 844104400012854 | rejected QSO (no Gaia) | Milliquas SDSS J124711.97+655456.7, z = 0.646, 0.16″ | Confirmed |
| 257109100010231, 377108200002450, 343114100019603, 426106200003626, 696203100011492, 386215300024243, 280215100031156, 854107300023428 | HIGH_PM artefact | Gaia DR4 total PM 386, 1000, 1293, 931, 462, 712, 860, 387 mas/yr (all > 150) | Confirmed |
| 3584681895400307072, 2037290356453400704 | rejected ECL | Gaia DR4 Ovr ECL ≥ 0.9998 | Confirmed |
| 1103413519665588096, 1781858893183544960 | rejected AGN | Gaia DR4 Ovr AGN ≥ 0.99999 | Confirmed |

---

## 4. Issues

### FATAL
None. The central claim, that the search finds one previously unreported two-band deep fader whose nature is
undetermined, is supported by the data and by every prior-art check I could make.

### MAJOR

**M1. The stellar characterisation ignores Gaia DR4's own astrophysical parameters.**

- Problem: README, REPORT title and summary, CITATION and `candidates_ranked.csv` present "a Sun-like star 4–6 kpc
  away, 1 kpc below the plane". That rests only on a parallax of 0.03 ± 0.14 mas through the Bailer-Jones prior.
  Gaia DR4 `ap_xp` gives Teff 5220 K, log g 3.60, [M/H] −0.43, d = 12.9 (9.9–15.4) kpc and M_G 3.08, and FLAME gives
  log g 3.81. Together these indicate a metal-poor subgiant about 2–3 kpc from the plane.
- Fix: in REPORT §3.4, query and tabulate `gaiadr4.ap_xp` and `ap_class`. State that the luminosity class and
  distance are uncertain, give both readings (BJ prior 4–6 kpc dwarf or turn-off; DR4 GSP-Phot about 13 kpc
  subgiant). Remove "Sun-like" and "probably … 4–6 kpc" from the title, README, CITATION and CSV, or qualify them.
  Re-derive |z| as 1–3 kpc.

**M2. The seasonal table (REPORT §3.4) has wrong numbers and no generating script.**

- Problem: the g and r medians for 2021–2024 and every n(g, r) disagree with `data/candidate_lightcurve_ztf.csv`.
  For example, 2021 g is 20.01, not 19.78; 2023 g is 20.66, not 20.47; 2024 g is 20.37, not 20.65. Consequently the
  summary line "0.4 to 1.3 mag" should read 0.56–1.30.
- Fix: add the season table to `candidate.py`, writing it to `data/candidate_seasons.csv`. Regenerate the table and
  the summary text from that file.

**M3. The colour slope is over-interpreted.**

- Problem: 1.53 (1.47–1.59) is an OLS fit with a free +0.21 mag intercept. Other estimators give 1.75–1.84, and the
  local Δg/Δr falls from 2.7 to 1.7 with depth. g-band censoring near the limit also affects the deep end.
- Fix:
  - Report the depth-dependent ratio and several estimators: through the origin, orthogonal, and errors-in-variables
    with censoring.
  - Widen the stated interval to cover the systematic spread.
  - Replace "We favour this", "the colour slope fits" and "about as wavelength-dependent as small dust grains" with
    "redder when fainter, more chromatic than ISM dust; consistent with very small grains or with a fading blue
    component".
  - Discuss in the CV paragraph that a fading blue component also fits the data, and mention ALeRCE `stellar: false`.

**M4. The frozen fail-closed prior-art rule is not applied, and no deviation is recorded.**

- Problem: FREEZE.txt says "if a catalogue cannot be queried, the star is 'UNVERIFIED', not 'new'". The Gaia Science
  Alerts site and ADS full text were unreachable (I confirmed both: connection failure and HTTP 401), yet the
  candidate is labelled `new = yes`.
- Fix: either complete those checks (Gaia alerts CSV; ADS with a key), or add a D16 deviation explaining why TNS
  mirroring plus the arXiv and web checks are judged sufficient. In either case, word the claim as "new (no prior
  report found; Gaia Alerts and ADS full text unverified)" in README, REPORT and `candidates_ranked.csv`.

### MINOR

1. **Credit completeness.** Add:
   - Skydex `ztf-cluster-dimming-1843141341993171968` (T. Lantin, 2026-12-09) as comparable public ZTF-search prior
     art;
   - VSX EA/RS for 485102400005338;
   - Patel 25029512 for control 6808071240643214976;
   - Patel, Xu and Mathur 25107130 for Gaia20cdd;
   - Frostbyrne for ES Dra;
   - Mathur 25107130 for 408106100000763;
   - Skydex and Mathur 25104247/25107130 for 728670.

   Regenerate `prior_art_survivors.csv` with a script against the current archives, not a private cache.
2. **Survivor categories.** Count 416104300000571 among the known CVs (4, not 3) and relabel the "ECL/LPV/YSO (25)"
   group, which includes five Gaia DR4 AGN-class objects.
3. **`funnel.json` against REPORT.** Make `funnel.json` "unexplained" agree with REPORT §3.1 (both 0 with one
   CANDIDATE, or both 1).
4. **Private-path leak.** Remove the absolute path in `scripts/archive_scan.py:14`; make it a CLI argument and
   document the cache contents or publish them.
5. **Silent WISE pass.** In `wise_colors.py`, an unparsed 200 response yields NaN, which silently passes the YSO
   W1−W2 rule (the candidate and 7 other |b| < 15° survivors have NaN). Fix the parser, mark the result UNVERIFIED
   when it fails, and re-run Stage C for those 8 stars.
6. **Scripts for hand-made files.** Add generating scripts, or state that they are hand-compiled, for
   `prior_art_candidate.csv`, `prior_art_survivors.csv`, `candidates_ranked.csv` and
   `data/raw/controls/ctrl_asassn.csv`. Note in README that the `_work/` intermediates are not bundled, so `summarize.py`,
   `coverage.py`, `prune_plan.py` and `injection.py` cannot be re-run from the bundle.
7. **Reproduction script side effects.** `reproduce_candidate.sh` overwrites the bundled data in place and creates
   `_work/lc_cache`. Write to a temporary output directory and diff, or warn in README.
8. **Injection scope.** State that the completeness figures are relaxed-tier and give the frozen-tier numbers too
   (0.77–0.95 given an observable fade). Also state that hosts require zr_n ≥ 100 and zg_n ≥ 60, and that the fades
   are grey.
9. **"Strict tier complete" wording.** Qualify it as "complete with respect to the D7 fetch list (ids with a ≥1-mag
   objects-table row)".
10. **Supporting citations.** Give the Gaia DR4 `ap_class` star probability (1.0) as evidence against an AGN. Note
    that the AllWISE W1/W2 constraint is weak (W2 S/N about 2).

---

**Recommendation.** The discovery itself is credible and well vetted, and the bundle is unusually transparent. Four
MAJOR issues stop acceptance: the selective stellar characterisation, the wrong seasonal numbers, the over-read colour
slope, and the frozen fail-closed rule. They concern how the candidate is described, not whether it exists or is new.
All are fixable with the specific changes above.

VERDICT: REVISE
