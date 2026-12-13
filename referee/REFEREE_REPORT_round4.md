# Referee report, round 4 (v1.1 update): "Deep dimmers from the ground: a search of ZTF DR23, and a star fading since 2021 (v1.1)"

Referee: independent blind referee, 2026-12-12/13. I ran every check myself in the foreground, with `python3` (venv in
`./_referee_audit/venv`) and `curl`/`requests`. I used no subagents. Scripts, downloads and the HTTP log
(`_referee_audit/http_log.csv`) are in `./_referee_audit/`. I read nothing outside `./`. The one exception is that
`reproduce_candidate.sh` writes its own `mktemp` copy, by design. I re-ran the same scripts inside
`_referee_audit/repro` to compare the figure.

**HTTP log.** 120 logged requests, plus one batch of ESA CDN range reads for Gaia epoch photometry, which succeeded.

| Status | Count | What it was |
|---|---|---|
| 200 | 106 | IRSA ZTF ×6; Gaia DR4 TAP ×5; Zenodo API and files (records ×21, files ×18, searches ×10); Skydex tarball and GitHub API; arXiv ×4; TNS ×3; ALeRCE ×4; SIMBAD CfA ×5; VizieR CfA ×13; VSX ×4 |
| 400 | 1 | my own ADQL error (the `science_alerts` cone); not re-run |
| 401 | 4 | GitHub code search ×3; ADS API (no key) → **UNVERIFIED** |
| 404 | 5 | CDS SIMBAD TAP (page unavailable); the CfA mirror was used instead |
| 429 | 1 | TNS rate limit on the control; the retry returned 200 |
| 500 | 1 | Gaia data-server DataLink epoch photometry; the ESA CDN route worked |
| 0 | 2 | DataLink connection reset; `gsaweb.ast.cam.ac.uk` connect timeout → Gaia Science Alerts **UNVERIFIED** |

---

## 1. Executive assessment

**The v1.1 update is sound and the central claim still holds.**

**Coverage and funnel.** Every v1.1 funnel and coverage number in the prose recomputes exactly from the bundled tables:

- 45,722 targets at |b| ≥ 10°: strict 4,707 COMPLETE + 8,078 DECIDED_FAIL; relaxed-only 9,934 + 23,003; 0 PENDING.
- 14,641 complete stars, and the set of COMPLETE stars equals the set of evaluated stars exactly.
- Frozen two-band dip 2,894; frozen Stage B pass 42; relaxed dip 3,633.
- Pass 2: 404 eligible = 369 OK + 35 NOT_NEEDED, 0 FAIL, 104 pass. I recomputed the pass-2 decision from the bundled
  columns and it matches all 404 rows.
- Survivors: 104 = the 42 frozen passers ∪ the 104 pass-2 passers. Every frozen passer also passes pass 2.

**The 73 v1 survivors are unchanged.** They are all still present, 35 of them frozen passers (31 strict + 4
relaxed-only). The one diagnostic-flag change that D20 discloses (394110400000672, NaN pre-pass-2 magerr, pass-2 OK)
is exactly as described.

**The 31 new survivors.** All are relaxed-only stars. Every one has a disposition, and **I verified each live**:

- 24 have a QSO-catalogue flag, 22 of them also a Gaia DR4 AGN/BLAZAR class with p ≥ 0.9998 (the other two, Gaia
  BLAZAR p 0.991 and 0.987, are flagged by QSO and periodic only). All have parallax and proper motion consistent
  with zero.
- One more is Gaia AGN (p 0.999998) without a QSO flag.
- One is Gaia LPV (p 0.99996). Its light curve shows a textbook Mira (IRAS 17159-1737, OGLE-BLG-LPV-236297).
- One is Gaia ECL (p 0.9987). ZTF shows short eclipses in 2020 and 2023 on a flat baseline.
- One blend-only reject, 1448201400013447. Live Gaia DR4 shows a **high-proper-motion M dwarf** (G = 16.97,
  BP−RP 4.74, ϖ = 33 mas, μ = 829 mas/yr) 4.5″ away in 2016, moving through the target position. The live IRSA light
  curve brightens from r 19.65 (2018–19) to 18.5 (2020–24) and fades back to 19.65 (2025). The "dip" is the passing
  neighbour, so the rejection is correct. **But no written justification is given** (issue m1).
- Three by-eye rows, each checked:
  - 470203200002624 is PMN J1052+0209. It is actually a ~1.5-mag *brightening* (21.0 → 19.45 in 2021–22), so it is
    not a fade under any reading.
  - 695311400041898 is [JPN2003] V176 in M31. Its noisy ZTF light curve shows no coherent fade. It is a catalogued M31
    variable, so "not a star" is the wrong label (m2).
  - 434216400040981 is VSX VSSP J175100.41-003444.5, type YSO, range 18.1–20.2: r. ZTF shows a real fade since 2023,
    and the VSX range already records it. The VSX discoverers (Xu et al., Xingming Observatory / KATS team) are not
    named in the credits (m3).

**No new survivor is wrongly dismissed.**

**The memory-light code** (`stageB_update.py`, `REUSE_LC` in `stageB_assemble.py`) applies the same `evaluate()`, the
same DR23 cut and the same hex fix, and it updates `fetched_all_oids`. `coverage.py` recomputes the fetched set
independently from the files on disk. The DR23 cut holds in the bundled table: maximum `tmax` is 60613.547. I found
no logic error that could add or drop a survivor.

**The candidate is unchanged and re-verified live.**

- The IRSA ZTF light curve is byte-identical to the bundled copy.
- Gaia DR4 epoch photometry has 95 epochs, with max |ΔG| = 0.000.
- I recomputed the baseline, seasons, maximum fades (g 2.423, r 2.813, i 1.170), per-field shifts, onset, and colour
  (209 pairs; OLS 1.526, through the origin 1.845, median ratio 1.943). All match.
- ALeRCE reports 555/555 negative alerts.
- `reproduce_candidate.sh` runs offline in about 20 s and gives 4/4 tables plus the figure byte-identical. The bundle
  MD5s are unchanged afterwards.

**Novelty.** The only public listings of the star I found are the authors' own: GitHub repo
`rpinho/deep-dimmers-ztf-2026` (created 2026-12-12T22:10Z), Skydex PR #927 and finding
`gaia-dr4-1842873159934811136.md` (22:14Z, discoverer R. Pinho), and Zenodo 25137508. Every other source I could
reach is clear, each with a positive control: SIMBAD, VSX, VizieR, TNS, ALeRCE, Zenodo search, 8 community deposits
grepped in full, Skydex `main`, GitHub, and arXiv. Gaia Science Alerts, ADS and Goyal's restricted list remain
unverified, and the bundle discloses this.

**Remaining issues are documentation slips that change no claim.** Some v1 tables (prior-art survivors, WISE) were
not extended to the 31 new survivors, one blend reject lacks a written reason, and there are a few stale counts and
labels. I recommend acceptance with the minor edits below.

---

## 2. Detailed audit by verification axis

### 2.1 v1.1 changes: coverage, funnel, pass 2, D20

| Claim (where) | Data file | Recomputed | Status |
|---|---|---|---|
| Both tiers 100% of fetch list (REPORT §3.1, Summary, §5, README, LAUNCH_FACTS) | `stageB_coverage.csv.gz` | strict 4,707 C + 8,078 DF; relaxed-only 9,934 C + 23,003 DF; 0 PENDING; total 45,722 = targets at \|b\| ≥ 10 | ✔ |
| `hib_complete` 14,641 | evaluated table | 14,641 rows, all `fetched_all_oids`; equal to the COMPLETE set | ✔ |
| Frozen dip 2,894 / frozen pass 42 / relaxed dip 3,633 | `funnel.json` vs evaluated table | identical | ✔ |
| "Complete stars passing the frozen Stage B: 42" | evaluated table | 31 strict + 11 relaxed-only. The frozen tier proper (strict A + frozen B) is 31 | ✔, but ambiguous (m6) |
| Pass 2: 404 reached, 369 OK, 35 NOT_NEEDED, 0 failed, 104 pass (§5) | `stageB_pass2.csv` | identical; decision rule recomputed on all 404 rows | ✔ |
| 104 survivors = frozen ∪ pass-2 | survivors table | exact set equality | ✔ |
| 73 v1 survivors unchanged | `prior_art_survivors.csv` (73 v1 ids) | all 73 present; 35 frozen passers; pre-p2 relaxed flag True for 55 (round 3 found 56; the difference is the one D20 star) | ✔ |
| 394110400000672 (D20) | evaluated table + pass 2 | NaN magerr, pre-p2 False, pass 2 OK with magerr 0.076 / 0.078, sig 0.141 → passes | ✔, as disclosed |
| 92 rejected + 12 dispositioned = 104; table in §3.3 (52 / 28 [18 ECL, 6 AGN, 2 YSO, 2 LPV] / 6 / 5 / 1 / 3 / 2 / 2 / 2 / 1 / 1 / 1) | survivors table | reproduced (the 2 blend + HIGH_PM stars are counted as blends) | ✔ |
| D20 "re-evaluating all **10,570** stars that were complete in v1" | — | v1 had 4,707 + 5,732 = **10,439** complete at \|b\| ≥ 10 (round-3 report). It cannot be checked from the bundle | ✘ (m5) |
| D20 "28 rejected (24 quasars/AGN)" | — | 24 have a QSO flag, plus 1 Gaia AGN with no QSO flag, so 25 AGN in all | nit |
| D20 row counts (17,000,239 + 459,143), 2,143 re-evaluated stars | `_work/` (unbundled) | not verifiable | disclosed as unbundled |

**Pass-2 caching (MINOR m7).** 16 v1 survivors have `p2_fetch = OK` even though both bands now meet σ ≤ 0.10, which
the current code would mark NOT_NEEDED. So their pass-2 rows were written when their light curves differed:
`pass2_magerr.py` never re-runs a star already in the output. For these 16 the outcome cannot change, because they
pass at the fixed limit anyway. In general, though, a cached `magerr_base_irsa` may come from a smaller set of ids
than the final one.

**Code review: `stageB_update.py` and `REUSE_LC`.**

- It uses the same `evaluate()`, the same hex-to-int fix and the same DR23 cut. The cut is the maximum MJD of the
  already-cut merged file, 60613.547, which matches the stated value.
- `fetched_all_oids` and `n_oids_fetched` are recomputed for the re-evaluated stars.
- A star whose new ids returned no rows after the cut is not re-evaluated, which is harmless because there is no new
  data. Its stale `fetched_all_oids` would only keep it out of COMPLETE, and that does not happen here: the coverage
  and evaluated sets agree exactly.
- `coverage.py` decides DECIDED_FAIL only from a fully fetched band's `pass_band`, which is the D12 logic. The
  pruning is exact, because both tiers need a qualifying episode in both zg and zr.
- I found no silent default-True. A star never evaluated has `pass_band` NaN, which is read as fail. That is correct
  only when the band is complete, and that is the only case in which it is used.

### 2.2 The 31 new survivors (all checked)

I queried live Gaia DR4 `gaia_source` + `vari_classifier_result` for all 31. For the 6 non-QSO rows I also fetched
the IRSA light curves and ran SIMBAD (CfA), VSX and AllWISE.

| Group | n | Live check | Verdict |
|---|---|---|---|
| QSO flag (+ Gaia AGN/BLAZAR; some also periodic, YSO_lowb or blend) | 24 | AGN 0.99978–0.999999 for 22 stars; BLAZAR 0.991 and 0.987 for the 2 flagged by QSO only; all with \|μ\| < 0.4 mas/yr and ϖ consistent with 0 | Rejection correct |
| Gaia AGN, no QSO flag (724209100022677) | 1 | AGN 0.999998; DR3 QSO candidate PQSO ≈ 1 | Correct |
| Gaia LPV (331208100033290) | 1 | LPV 0.99996; VSX OGLE-BLG-LPV-236297; SIMBAD Mi*; light curve is a large-amplitude Mira | Correct. Side note: a Mira passed the relaxed stability test, which shows the test is permissive |
| Gaia ECL (593209300008178) | 1 | ECL 0.9987; ZTF r flat at 19.45 with sparse eclipse points to ~21 in 2020 and 2023; episodes only 14 d / 10 d | Correct |
| Blend only (1448201400013447) | 1 | HPM M dwarf at 4.5″ (μ 829 mas/yr, ϖ 33 mas, G 16.97). r 19.65 → 18.5 → 19.65 as it passes through; a MASTER OT 7″ away is probably its flare | Correct, but not documented (m1) |
| By eye: 470203200002624 | 1 | SIMBAD PMN J1052+0209 (Rad, 0.05″); no Gaia class; ZTF g/r **brightening** 21.0 → 19.45 (2021–22) | Dismissal correct; the reason should say "brightening" (m2) |
| By eye: 695311400041898 | 1 | SIMBAD [JPN2003] V176 (V*, 0.64″) and an HII region 0.67″ away; Gaia ϖ 0.42 ± 0.25 and μ ≈ 0.27, consistent with M31; light curve noisy, median steady 19.6 (r), no coherent fade | It is an M31 variable, **not "not a star"** (m2) |
| By eye: 434216400040981 | 1 | VSX OID 2389945, YSO, 18.1–20.2: r; discoverers Xu et al. (Xingming Obs.) / KATS team. ZTF r flat at 18.11 (2018–22), then 2023 median 18.87, 2024 19.25, max 20.86; g 19.6 → 20.5. Gaia ϖ 0.60 ± 0.09; no AllWISE within 5″ (control returns its source) | "Known" is correct by the frozen VSX rule. The discoverers are not credited (m3) |

For community credit I grepped the 8 Zenodo deposits (24943347, 25015554, 25107130, 25104247, 25029512, 25037381,
25093655, 24761297; zips, tarball and PDF strings) and the full current Skydex `main` (pushed 2026-12-13T03:19Z,
775 findings). I searched for all 31 new Gaia ids, the 31 ZTF ids, and the names PMN J1052, VSSP J1751, V176 and
IRAS 17159. There were **0 hits**. The bundle itself did not run this check for the new 31: `prior_art_survivors.csv`
and `surv_wise_allwise.csv` still have the v1 rows only (m4).

### 2.3 Novelty and credit

| Check (live) | HTTP | Candidate | Control | Status |
|---|---|---|---|---|
| SIMBAD (CfA TAP), 60″ | 200 (CDS 404) | nearest TYC 2175-75-1 at 42″ | PMN, V176 returned at the other positions | CLEAR |
| VSX API, 1′ | 200 | 0 objects | Gaia20cdd NL/VY returned | CLEAR |
| VizieR CfA: B/vsx, J/ApJS/249/18, II/366, J/AJ/156/241, I/358 vclassre, J/A+A/635/A14 (10″) | 200 | 0 rows each | VSX returns Gaia20cdd | CLEAR |
| TNS 10″ and 60″ | 200 | header only, 0 rows | AT 2020jem / Gaia20cdd returned (after one 429) | CLEAR |
| ALeRCE | 200 | only ZTF21aatsofn; 555 detections, all negative; MJD 59313.45–61095.56; `stellar: false`; classifiers CV/Nova, Stochastic, stamp AGN/VS | — | Broker listing, as disclosed |
| Zenodo search (alert name, Gaia id, ZTF id, AllWISE name, "313.1173") | 200 | only 25137508 (the authors' own) | "728670…" → 3 records | CLEAR apart from self |
| Zenodo "newest" sweeps (4 queries) | 200 | no dimming record about this star | — | CLEAR |
| 8 deposits plus Skydex, full content grep | 200 | only Skydex `findings/gaia-dr4-1842873159934811136.md`: **the authors' own post** (discoverer R. Pinho, 2026-12-12T22:14:47Z, PR #927) | 728670 found widely in round 3 | CLEAR (self-post) |
| GitHub repository and issue search | 200 | `rpinho/deep-dimmers-ztf-2026` and Skydex PR #927, both the authors' own | — | CLEAR apart from self |
| GitHub code search | 401 | — | — | UNVERIFIED |
| arXiv API (alert name, Gaia id, AllWISE name) | 200 | 0 each | "KH 15D" → 46 | CLEAR (metadata only) |
| ADS API | 401 | — | — | UNVERIFIED (disclosed) |
| Gaia Science Alerts (`gsaweb`) | 0 (timeout) | — | — | UNVERIFIED (disclosed) |
| Goyal, Zenodo 24118801 | 200 | 0 public files | — | UNVERIFIED (disclosed) |

The bundle predates its own Skydex post, which is consistent with its "Skydex (2026-12-12)" clear. A nit: README and
REPORT could mention that the authors posted to Skydex after the check.

**Survivor credits.** The v1 credit list (Frostbyrne 24943347, Jiménez Alba 25015554, Mathur 25104243 / 25104247 /
25107130, Patel 25029512, Chawla, Bulutoglulari, Xu/Ryze-ai, JoHantgen+2026, Wolk on Skydex, Tzanidakis+2025 with no
overlap) is unchanged. My re-grep of the same deposits finds nothing new for the 31 additions. The only credit gaps
are naming the VSX discoverers of VSSP J175100.41-003444.5 and the SIMBAD references for PMN J1052+0209 and
[JPN2003] V176 (m3). No object other than the candidate is called new.

### 2.4 Candidate physics (brief re-check)

| Quantity | Bundle | Referee (live data) |
|---|---|---|
| Gaia G baseline | 18.84, rms 0.026, 95 epochs, to 2020-01-16 | median 18.842, σ 0.0257, range 18.709–18.889, last MJD 58864.9 |
| ZTF baselines (pre 2021-03-14) | g 19.361, r 18.797 | g 19.361 (robust σ 0.061), r 18.797 (0.040), i 18.577 (0.027) |
| Seasonal Δg 2021–25 | 0.65 / 0.98 / 1.30 / 1.00 / 0.56 | 0.645 / 0.983 / 1.299 / 1.004 / 0.556 |
| Seasonal Δr 2021–25 | 0.17 / 0.40 / 0.73 / 0.81 / 0.36 | 0.174 / 0.395 / 0.729 / 0.813 / 0.361 |
| Maximum fade | g 2.42, r 2.81 | g 2.423, r 2.813, i 1.170 |
| Onset | between 2021-03-03 and 2021-04-09 | last pre-gap r point 2021-03-03 (MJD 59276.55); r already +0.1–0.26 mag in 2021-03-17…04-05; first > 0.3 mag in g and r on 2021-04-09 |
| Field/CCD/quadrant shifts (post − pre) | fade in all 3 sets | g 642: +0.84, 1638: +1.20, 1639: +0.88. r: +0.43 / +0.63 / +0.53. i (1638, 1639): +0.32 / +0.27 |
| Colour Δg/Δr | 1.53 / 1.84 / 1.94; bins 2.59 → 1.67 | 209 pairs: 1.526 / 1.845 / 1.943; bins reproduced by the script |

- **Artefact tests.** The neighbour, comparison-star and alert-sign tests were done in round 3 and are unchanged:
  the 30″ raw file and the neighbour CSV are identical, and 555/555 alerts are negative, which I re-checked live.
- **Distance, extinction, M_G.** Unchanged since round 3, and the GSP-Phot vs full-column extinction caveat (round-3
  m5) is now in §3.4.
- **Alternatives.** Dust, a fading blue component or CV, RCB, YSO and AGN are each given fairly, with evidence on
  both sides.
- **Wording.** "Candidate, nature undetermined, needs a spectrum" is correct. "Favour dust" does not appear: dust is
  "one reading, not a result".

### 2.5 Controls and injection–recovery

- `controls_recovery.csv` reproduces byte-identically.
- Every cell of both injection tables in REPORT §3.5 reproduces from `injection_recovery.csv`, as do the
  magnitude-bin figures (0.66 / 0.51 / 0.10 / 0.03).
- The scope is stated honestly: grey trapezoids, well-sampled hosts, approximate Stage A, and 10-d fades never
  recovered. The injection host pool was drawn from v1-complete stars and was not re-drawn for v1.1. That is
  harmless and does not need restating.

### 2.6 Frozen method and deviations

- Stage A and Stage B are as frozen. The relaxed tier (D2) is reported separately, and the candidate passes the
  frozen tier.
- D20 is disclosed and justified as engineering only. I agree: the code path applies the same rules.
- D18 lists the Stage C differences, but it still says "two survivors are rejected by the blend rule alone". With
  1448201400013447 it is now three (m1).
- REPORT §5 says "differs from FREEZE.txt in three rules", while D18 says four. REPORT §2 still says "D1–D19" (m5).

### 2.7 Provenance, figures, leaks

- **Generating scripts.** Every v1.1 table has its script (`coverage.py`, `summarize.py`, `pass2_magerr.py`). The
  pass-2 table is now bundled, which resolves round-3 m4.
- **Hand-compiled files.** `by_eye_dispositions.csv` is hand-compiled and declared so.
- **`fig_stageB_survivors.png`.** 35 rows × 3 panels give 104 panels with dispositions. I inspected the v1.1 rows
  visually; for example the 1448 panel shows the step brightening, the Mira is obvious, and the M31 panel is noisy.
- **`fig_candidate.png`.** Correct and byte-reproducible.
- **Path leaks.** No `/Users`, `/Volumes` or `/home` paths and no tokens in the docs, scripts or data. D20 names the
  author's machine ("the Mini"), which is harmless (nit).
- **Round-3 minor items.** m1–m5 and the nits are all applied: D16 lists three sources; "non-stellar"; "13,414
  listed / 11,015 content-searched / 0 errors"; the pass-2 table is bundled; the extinction sentence is added; the
  DSC joint label, neighbour wording, onset and |z| are fixed; the MRT is bundled.

---

## 3. Target-by-target verdict table

| Target | Bundle disposition | Referee check (live unless noted) | Verdict |
|---|---|---|---|
| **642208400017548 = Gaia DR4 1842873159934811136 (ZTF21aatsofn)** | new candidate, nature undetermined | Byte-identical ZTF and Gaia re-fetch; all numbers reproduce; frozen pass; every reachable source clear except the authors' own posts | **Confirmed new candidate** (Gaia Alerts after 2020, ADS and Goyal's list UNVERIFIED, as disclosed) |
| 1448201400013447 (Gaia 3250289726145671040) | rejected: blend | HPM M dwarf (829 mas/yr) passing through; ZTF step brightening 2020–24 | Correct; needs a written reason |
| 470203200002624 (PMN J1052+0209) | known: blazar/AGN | Radio source; no Gaia class; monotonic brightening, not a fade | Correct; re-word |
| 695311400041898 ([JPN2003] V176) | not_a_star | M31 variable; noisy light curve, no coherent fade | Dismissal correct; label "known M31 variable" |
| 434216400040981 (VSSP J175100.41-003444.5) | known: VSX YSO | VSX YSO 18.1–20.2: r (Xu et al. / KATS); real fade since 2023 | Correct (known); credit the discoverers |
| 331208100033290 (IRAS 17159-1737) | Gaia LPV | LPV 0.99996; Mira | Correct |
| 593209300008178 | Gaia ECL | ECL 0.9987; short eclipses | Correct |
| 724209100022677 | Gaia AGN | AGN 0.999998 | Correct |
| 23 others: 815205100005704, 848209200003620, 599314200002353, 1643211400011680, 650209400007370, 613205100025851, 1550203300005843, 1709202200021413, 747207100001217, 583316200007427, 580205200006075, 653104100004543, 722210200002451, 717103100003939, 715202300004021, 846213100002016, 820213400002625, 1688206100003264, 1734215400008917, 771206200038785, 683213200013103, 765209100014169, 710215100008173 | Gaia AGN + QSO (710215100008173: QSO only, Gaia BLAZAR) | AGN or BLAZAR at p ≥ 0.99; astrometry consistent with zero | Correct |
| 715315400017710 | periodic + QSO | Gaia BLAZAR 0.987 | Correct |
| 73 v1 survivors (incl. control 728670, Gaia20cdd, ES Dra, ZTF22aanygxe, 2 artefacts, 294215100010890) | unchanged | Flags identical in the v1.1 tables; round-3 live checks stand; credits unchanged and re-grepped | Correct |
| Controls 728670102601913728, 420785642573832576 | recovered (relaxed) | `controls_recovery.csv` reproduced | Correct |

---

## 4. Issues

### FATAL
None.

### MAJOR
None.

### MINOR (make these edits before release; none changes a claim)

**m1. The new blend-only reject is not justified in writing, and D18's count is stale.**
- Problem: 1448201400013447 is rejected by the blend flag alone. D18 still says two blend-only rejects and justifies
  only those two.
- Fix: in D18 change "Two survivors" to "Three survivors" and add: "1448201400013447 (G = 19.72): a
  high-proper-motion M dwarf (Gaia DR4 3250289726147347968, G = 16.97, ϖ = 33 mas, μ = 829 mas/yr) lay 4.5″ away
  in 2016 and passes through the target position. The ZTF light curve brightens from r = 19.65 to 18.5 in 2020–24
  and returns in 2025, so the 'dip' is the neighbour leaving."
- Fix: put the same sentence in the survivors table, or in `by_eye_dispositions.csv` as a note.

**m2. Two by-eye reasons are mislabelled.**
- Problem: 695311400041898 is called "not_a_star" and counted among "2 non-stellar sources". It is a catalogued
  variable in M31.
- Fix: change it to "known: M31 variable [JPN2003] V176 (Gaia astrometry consistent with M31); crowded-field ZTF
  light curve with no coherent fade". Update the REPORT Summary and §3.3, README and LAUNCH_FACTS ("1 non-stellar
  source, 1 known M31 variable").
- Problem: the reason for 470203200002624 omits that the ZTF light curve is a ~1.5-mag brightening (21.0 → 19.45 in
  2021–22), with the "dip" being the early faint state.
- Fix: say so, since it is the decisive point. "Blazar/AGN" is an inference (radio source plus WISE colour), as Gaia
  DR4 gives no class.

**m3. Credit for the v1.1 known objects.**
- Fix: in REPORT §4 add "434216400040981 = VSX VSSP J175100.41-003444.5 (YSO, 18.1–20.2: r; discovered by J. Xu et
  al., Xingming Observatory / KATS team). The ZTF fade since 2023 is already recorded in its VSX range."
- Fix: cite SIMBAD's references for PMN J1052+0209 (the PMN survey) and for [JPN2003] V176.

**m4. The prior-art and WISE tables were not extended to the 31 new survivors.**
- Problem: `prior_art_survivors.csv` and `surv_wise_allwise.csv` have the 73 v1 rows only, and CHANGES does not
  mention them.
- Fix: re-run `prior_art_survivors.py`, `archive_scan.py` and `wise_colors.py` on all 104 survivors. Alternatively,
  state in REPORT §4 and §5 that the community-archive credit scan covers the v1 survivors only.
- My own grep of 8 deposits plus Skydex found no hit for the 31. 434216400040981 has no AllWISE source within 5″ (the
  control returns its source).

**m5. Stale counts and references.**
- REPORT §2: "D1–D19" should be "D1–D20".
- REPORT §5: "three rules (D18)" should be "four rules".
- D20 says "10,570 stars that were complete in v1", but v1 had 10,439 complete at |b| ≥ 10. State what the 10,570
  covers, for example whether it includes |b| < 10 stars, or correct it.
- D20 "24 quasars/AGN" should be "25 quasars/AGN (24 with a QSO flag)".
- README "three rounds of blind AI referee review" should be updated.
- LAUNCH_FACTS header "v1" and the CITATION title "(v1)" should read v1.1, to match `version: 1.1.0`.

**m6. "Frozen" pass count.**
- Problem: the §3.1 row "Complete stars passing the frozen Stage B: 42" mixes tiers. 31 are strict-tier stars, which
  is the frozen method proper (strict A + frozen B), and 11 are relaxed-only.
- Fix: give "42 (31 strict-tier = frozen method end to end; 11 relaxed-only)".

**m7. Pass-2 cache staleness.**
- Problem: `pass2_magerr.py` never recomputes a star already in its output. 16 v1 survivors carry OK rows written
  when their light curves differed. Their outcome is unaffected, because they pass the fixed 0.10 limit.
- Fix: either re-run pass 2 for stars whose id set changed after their cached row, or add one sentence to D13/D20
  saying that cached magerr values may come from an earlier id set and cannot turn a fail into a pass except through
  the noise term.

**Nits.**
- D20 names the author's machine ("the Mini"); "a local machine" is enough.
- Mention that the authors posted the candidate to Skydex (PR #927) after the prior-art check, so later readers do
  not mistake it for prior art.
- A Mira (331208100033290) passed the relaxed stability test. It is caught by Gaia, but this is worth one line as a
  known leak of the relaxed tier.

---

**Recommendation.**

- The v1.1 update does what it says. It finishes the relaxed tier with exact, reproducible bookkeeping, and it adds
  31 survivors, every one of which I confirmed as a quasar, a catalogued variable, an eclipsing binary, a Mira, a
  moving-neighbour artefact or a brightening.
- It leaves the candidate and the 73 v1 survivors unchanged.
- The one new candidate remains real, astrophysical and unreported in every source I could reach, and the unreachable
  sources are named in the claim.
- The remaining items are documentation and credit edits that do not change any claim.

VERDICT: ACCEPT
