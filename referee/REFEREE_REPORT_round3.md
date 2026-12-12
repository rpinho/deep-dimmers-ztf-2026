# Referee report, round 3: "Deep dimmers from the ground: a search of ZTF DR23, and a star fading since 2021 (v1)"

Referee: independent blind referee, 2026-12-12. I ran every check myself, in the foreground, with `python3` (a venv in
`./_referee_audit/venv`) and `curl`. Scripts, downloads and the HTTP log (`_referee_audit/http_log.csv`, 175 logged
requests) are in `./_referee_audit/`.

HTTP status counts:

| Status | Count | What it was |
|---|---|---|
| 200 | 151 | |
| 400 | 5 | my own ADQL errors, re-run correctly |
| 401 | 5 | GitHub code search ×4; ADS API (no key) |
| 403 | 1 | VizieR full-table dump of J/ApJ/991/118 |
| 404 | 3 | CDS SIMBAD TAP ×2; one IOP MRT path (the other path returned 200) |
| 408 | 2 | Gaia `vari_summary` timeout |
| 429 | 2 | TNS rate limit; re-run successfully |
| 000 | 4 | `gsaweb.ast.cam.ac.uk` (Gaia Science Alerts) connect timeout |

There were also 2 ESA CDN range reads, which succeeded.

---

## 1. Executive assessment

**The central claim holds, and it is now worded honestly.** ZTF DR23 `642208400017548` = Gaia DR4
`1842873159934811136` (ZTF21aatsofn, RA 313.117348, Dec +24.631827) is a real, deep, chromatic two-band fade. The
star was flat from 2014 to 2020, and every source I could reach has no earlier report of it.

I re-fetched every primary dataset live, and each is identical to the bundled copy:

- IRSA ZTF light curves, at both 1.5″ and 30″, are byte-identical.
- Gaia DR4 epoch photometry: 95 epochs, max |ΔG| = 0.000.
- Gaia DR4 `ap_xp`: all 132 columns are identical.
- ALeRCE: 555 detections, all with `isdiffpos = −1`.

Every number in the candidate section that I recomputed reproduces. This covers the baseline, the onset, all eight
season rows, the maximum fades, the four colour estimators, the depth bins, the neighbour test, the alerts, the
distances and M_G.

**Prior credit is complete.** I grepped the full contents of 12 community Zenodo deposits and of the current Skydex
`main` (11,449 files). I also parsed the Tzanidakis+2025 machine-readable table (81 stars), which I fetched live from
IOP. The set of survivors that appear in prior work is exactly the set the bundle credits.

**All round-2 issues (m1–m8) are addressed.** The required fixes were made: D18, the ES Dra credit with the D19 bug
fix, the Goyal citation, the PS1 wording, the AllWISE flag, the RCB gap, the bundled neighbour script, the
pre-onset drift and the housekeeping items.

`scripts/reproduce_candidate.sh` runs offline in about 10 s. It reproduces `candidate_summary.json`,
`candidate_seasons.csv`, `candidate_lightcurve_ztf.csv`, `controls_recovery.csv` and `fig_candidate.png`
byte-for-byte. The bundle's MD5s are unchanged afterwards.

**What remains is minor.** A few bookkeeping and wording slips are left:

- D16 still says "two" unchecked sources, while the text lists three.
- The REPORT summary calls the "not a star" row "extragalactic".
- "13,414 files scanned" counts some file types the scanner skips.
- The pass-2 table is not bundled.
- There is an unremarked tension between the GSP-Phot extinction and the full-sight-line extinction.

None of them changes the candidate, its novelty, the credit, or the "candidate, nature undetermined" wording. Every
limit that matters is disclosed. I recommend acceptance, with the minor edits below made before release.

---

## 2. Detailed audit by verification axis

### 2.1 Round-2 issues

| Round-2 item | Status | Evidence |
|---|---|---|
| m1 unfrozen Stage C rules | **Fixed** | D18 lists the extragalactic rejects (33, which I confirm: 32 Gaia AGN plus 1 QSO-only), periodic used as a reject (6, all with a Gaia class, confirmed), blend used as a reject (2 blend-only, confirmed live: G = 14.13 at 3.63″ and G = 12.38 at 2.91″), and KNOWN_VAR not applied. |
| m2 credit gaps | **Fixed** | ES Dra (1616427198302006144) is now credited to Frostbyrne and Patel; I find it in Frostbyrne `candidates_pathwayA.txt` and in the Patel bundle. 408106100000763 now carries VSX YSO/DIP in REPORT §4. The D19 float64 bug is described and fixed (`archive_scan.py` compares exact digit strings). |
| m3a Goyal | **Fixed in substance** | Cited in REPORT §4, README, LAUNCH_FACTS, `prior_art_candidate.csv` (UNVERIFIED) and the CSV `new` field. **But D16 itself was not updated** (see m1 below). |
| m3b PS1 wording | **Fixed** | Live MAST PS1 DR2 within 3″ has 3 objects with nDetections 2, 2 and 3 (r = 20.2, g = 21.0, r = 21.4) and no stack detection. The new wording ("only faint objects detected in 2–3 epochs each") is correct. |
| m4 AllWISE flag | **Fixed** | Live AllWISE: W1 16.924, W2 17.391 ± 0.482, `ccf = dD00`. The text now says "no usable constraint". |
| m5 RCB gap | **Fixed** | "about 6–10 mag" is consistent with M_G = 2.7–6.3 (my range over both distance scales and both A_G values) against RCB M_V ≈ −2.5 to −5. |
| m6 neighbour script | **Fixed** | `candidate_neighbours.py` and its CSV are bundled. My independent re-implementation on the live 30″ pull finds 38 neighbour light curves with ≥ 5 points on each side. Their shifts are −0.096 to +0.063 mag, and none exceeds 0.1. |
| m7 pre-onset drift | **Fixed** | Stated. Gaia yearly medians are 18.828 → 18.857 and ZTF g is 19.349 → 19.369; I reproduce both. |
| m8 housekeeping | **Fixed** | The script runs in a temp copy and prints its path; `summarize.py` reads `.csv.gz`; LAUNCH_FACTS credits are complete; the CITATION keyword is changed. |

The round-1 MAJOR items (M1–M4) remain fixed:

- "Sun-like" appears only in a LAUNCH_FACTS "do not say" line.
- The season table is script-generated.
- The four colour estimators are reported.
- D16 exists.

### 2.2 Novelty and credit (central question)

| Check (live, 2026-12-12) | HTTP | Candidate | Positive control | Status |
|---|---|---|---|---|
| SIMBAD CfA TAP, 60″ and 5′ | 200 | Nearest is TYC 2175-75-1 at 42″; then an EB* at 135″ | Objects returned near Gaia20cdd | CLEAR |
| SIMBAD CDS TAP | 404 | — | — | unreachable; CfA mirror used |
| VSX native API, 1′ | 200 | 0 objects (nearest VSX is an EB at 2.2′) | Gaia20cdd NL/VY returned | **CLEAR** (it returned 403 in round 2) |
| VizieR CfA: B/vsx, B/gcvs, I/358 vclassre, J/ApJS/249/18, II/366, J/AJ/156/241, J/PASP/136/H4201, J/A+A/635/A14, VII/294, J/ApJS/254/33 | 200 | 0 rows each | Chen+2020 and ATLAS return Gaia20cdd | CLEAR |
| TNS, 10″ and 60″ | 200 (after two 429s) | 0 | AT 2020jem returned at 60″ and by name | CLEAR |
| Gaia DR4 `science_alerts` | 200 | 0 rows; table covers 10,856 alerts, Gaia15aaf–Gaia20axw | — | CLEAR to early 2020, as stated |
| Gaia Science Alerts site (`gsaweb`) | 000 ×4 | — | — | **UNVERIFIED** (disclosed) |
| Gaia DR4 `vari_classifier_result`, `vari_short_timescale` | 200 | 0 rows; `phot_variable_flag` NON_VARIABLE | 63 survivors return classes | CLEAR |
| ALeRCE object, light curve, probabilities, 30″ cone | 200 | ZTF21aatsofn only; 555 detections, all negative; first MJD 59313.453, last 61095.556; `stellar: false`; top classes Stochastic / CV-Nova / AGN (stamp) | — | broker listing only, as disclosed |
| Zenodo search (alert name, Gaia id, ZTF id, AllWISE name, "313.1173") | 200 | 0 each | "728670102601913728" → 4 records | CLEAR |
| Zenodo "newest" sweep (6 queries, records since 2026-11-01) | 200 | No dimming record about this star | — | CLEAR |
| Contents of 12 deposits downloaded and grepped (24943347, 25015554, 25104243, 25104247, 25107130, 25029512, 25037381, 25082061, 24912343, 25093655, 24761297, 25062458) | 200 | No id, alert name or coordinate hit | 728670 hit 302 times | CLEAR (PDFs only via raw bytes) |
| Zenodo 24118801 (Goyal) | 200 | Metadata only: 0 public files. Main star is in the Galactic plane, ~6 kpc, fade from 2025-07. Further list ("single eclipse-like dips and long fades in 2024–2026") is restricted | — | **UNVERIFIED** (disclosed). This star has deep fades in 2024–2025, so it could be on that list; the bundle correctly says it could not check. |
| Skydex `macrogrants/skydex` main (pushed 2026-12-12T21:41Z), full tarball, 11,449 files | 200 | 0 hits for Gaia id, ZTF id, alert name, AllWISE name or RA/Dec pair; the 2 "Vulpecula" files are other stars (RA 298° and 306°) | 728670 in 187 places; Lantin's finding present | CLEAR |
| GitHub repository and issue search (4 identifiers) | 200 | 0 | — | CLEAR |
| GitHub code search | 401 | — | — | UNVERIFIED |
| arXiv API (alert name, Gaia id, AllWISE name) | 200 | 0 each | "KH 15D" → 46 | CLEAR (metadata only) |
| ADS API | 401 | — | — | **UNVERIFIED** (disclosed) |
| Tzanidakis+2025 MRT (IOP, `.../991/1/118/revision1/apjadf5bbt2_mrt.txt`) | 200 | 81 rows parsed; nearest is 5.3° from the candidate; 0 id or 2″ matches to any of the 73 survivors | Table parsed (81/81) | CLEAR |

**Verdict on novelty.** The claim is "no prior report found", with Gaia Science Alerts after early 2020, ADS full text
and Goyal's restricted list named as unchecked. It is supported and honestly qualified. The fade began about a year
after Gaia DR4's last epoch, so Gaia DR4-based community catalogues could not have selected it.

**Survivor credits.** My grep finds survivor Gaia ids in prior work exactly as `prior_art_survivors.csv` and REPORT §4
state:

| Survivor | Gaia DR4 id | Where I find it | Bundle credit |
|---|---|---|---|
| 1665101200003268 | 728670102601913728 | Frostbyrne, Jiménez Alba, Mathur (×3), Patel, Skydex | Complete |
| 824103100008607 (Gaia20cdd) | 1624711296862985472 | Frostbyrne, Patel, Ryze-ai/Xu, Bulutoglulari, Mathur 25107130 | Complete |
| 823107100000189 (ES Dra) | 1616427198302006144 | Frostbyrne `candidates_pathwayA.txt`, Patel | Complete |
| 408106100000763 | 3024092730883023232 | Frostbyrne, Mathur 25107130; VSX YSO/DIP | Complete |
| 416104300000571 | 5758451391790679168 | Patel | Complete |
| 343114100019603, 426106200003626 | 2411728182287010816, 3646106421722520576 | Frostbyrne halo wide-binary tables | Credited ("Frostbyrne's tables") |
| 485102400005338 | 4467981772823265024 | Skydex hit is a copy of the JoHantgen list (`johantgen2025_asassn.csv`, 269.00800, +1.52629) in Lantin's folder, which confirms the JoHantgen credit | Complete |
| 446116200003841 (ZTF22aanygxe) | — | Chawla 25093655 (credited by the bundle; I did not re-grep its WD-specific id) | Credited |

No survivor other than the candidate is called new.

### 2.3 Candidate physics

**Data identity.** All four primary datasets match the bundled copies (§1).

**Detector sets.** The star has three field/CCD/quadrant sets: 642/8/4, 1638/13/4 and 1639/16/3. Median shifts, post
minus pre:

| Band | 642 | 1638 | 1639 |
|---|---|---|---|
| g | +0.84 | +1.20 | +0.88 |
| r | +0.43 | +0.63 | +0.53 |
| i | — | +0.32 | +0.27 |

The fade is present in every set and every band. Fields 1638 and 1639 have only 2–14 post-onset points per band, but
they agree.

**Baseline.**

| Data | Baseline | Scatter | Notes |
|---|---|---|---|
| Gaia G | 18.842 | σ 0.0257 | range 18.709–18.889; MJD 56989.35–58864.91, i.e. 2014-11-30 to 2020-01-16 |
| ZTF g, pre 2021-03-14 | 19.361 | robust 0.061 | |
| ZTF r, pre 2021-03-14 | 18.797 | robust 0.040 | |
| ZTF i, pre 2021-03-14 | 18.577 | robust 0.027 | |

There is a 0.03-mag slow drift before the onset; it is disclosed.

**Onset.** The last 2020 points are at baseline (g and r to MJD 59189, 2020-12-08). The first 2021 point is
MJD 59307.5 (2021-04-03), g +0.22. The first ≥ 0.3-mag points are on MJD 59313.45–59313.49 (2021-04-09), in both g
and r.

**Seasons.** All eight rows of `candidate_seasons.csv` reproduce to 0.001 mag:

- g: +0.645, +0.983, +1.299, +1.004 and +0.556 for 2021–2025;
- r: +0.174, +0.395, +0.729, +0.813 and +0.361 for 2021–2025.

The maximum fades are g 2.423 and r 2.813; i reaches 1.170.

**Artefact tests.**

- *Neighbours.* There are 59 ZTF objects within 30″ in the same three quadrants, and every non-candidate light curve
  is flat (|shift| < 0.1).
- *Comparison stars.* The bright comparison stars are flat: G = 18.07 at 12.8″ (shift −0.017 to +0.005) and G = 17.89
  at 15.0″ (−0.008 to +0.010). So is the r = 15.5 star at 29″.
- *Blends.* No Gaia DR4 source lies within 12.8″, so there is no blend. The proper motion is 4.90 mas/yr.
- *Alerts.* All 555 alerts are negative against a pre-fade reference.
- *Stamps.* I inspected one stamp triplet (candid 2679447323115010035). It is consistent, but not decisive at PNG
  scale; the `isdiffpos` sign is the quantitative evidence.
- *Conclusion.* The fade is not a calibration, blend, reference-image or detector artefact.

**Colour.** My independent nightly pairing gives:

| Estimator | Value |
|---|---|
| Pairs | 206 (bundle: 209; the night definition differs) |
| OLS, free intercept | 1.535 |
| Through the origin | 1.850 |
| Median ratio, Δr > 0.3 | 1.943 |
| Depth bins | 2.57 / 2.01 / 1.90 / 1.67 |

All of these match the bundle. 23% of post-onset g points lie within 0.3 mag of `limitmag`, as the censoring caveat
says. "Redder when fainter, more chromatic than ISM dust (1.40), ratio falls with depth" is supported.

**Distance, extinction, M_G.**

- Live Gaia `ap_xp`: Teff 5219.7 K (5099–5354), log g 3.604, [M/H] −0.430, d 12.94 kpc (9.91–15.40), A_G 0.204. This
  matches REPORT §3.4.
- Live Bailer-Jones (I/352): r_geo 4311 pc (2925–6659) and r_pgeo 5665 pc (4532–6812). This matches.
- M_G is 3.08 for GSP-Phot (2.70–3.66) and 4.9–5.5 for Bailer-Jones at A_G = 0.20, or 4.6–5.2 at A_G = 0.5.
- |z| is 2.2–3.4 kpc for GSP-Phot and 0.94–1.23 kpc for Bailer-Jones (0.64 at the geometric lower bound).
- "1–3 kpc below the plane" is fair, with a slight rounding at the low end.
- *New observation (m5 below).* The live IRSA dust service gives Schlafly & Finkbeiner E(B−V) = 0.195 (SFD 0.227).
  That implies a full-column A_G ≈ 0.5 and E(BP−RP) ≈ 0.26. Under either distance the star is ≥ 0.6 kpc off the
  plane, so it should sit behind almost all of that dust. GSP-Phot's A_G = 0.20 and E(BP−RP) = 0.10 are therefore
  probably too low. That would bias the GSP-Phot Teff cool: (BP−RP)₀ ≈ 0.78 points to an early G star. The REPORT
  lists the SFD value but does not draw the comparison. It does not change "G/K star", nor the conclusion that the
  distance is unresolved.
- `ap_class`: the DSC probabilities are star = 1.0 in every module, as stated. But `classlabel_dsc_joint` =
  "unclassified" (flags 10x00x0x2), which the REPORT does not mention. This is a nit.

**Alternatives.** Each is treated fairly:

- *Dust occultation:* presented as "one reading, not a result".
- *Fading blue component / CV:* given with the evidence against it and ALeRCE's CV label.
- *RCB:* the corrected magnitude gap, plus the flagged AllWISE photometry.
- *YSO:* its height above the plane is noted.
- *AGN:* DSC star probability 1.0, proper motion 4.9 mas/yr, and a steady 6-yr baseline.

**Wording.** "Candidate, nature undetermined, needs a spectrum" is right. "Favour dust" is gone from every document; I
grepped them all. "Dust passing in front of the star" is offered only as one of two readings.

### 2.4 Search, controls and statistics

- **Funnel.** Every number in REPORT §3.1 and `funnel.json` recomputes from the bundled tables:
  - 714,937 stars;
  - 31,913 strict and 101,259 relaxed;
  - 45,722 targets at |b| ≥ 10°;
  - strict 4,707 COMPLETE + 8,078 DECIDED_FAIL + 0 PENDING;
  - relaxed-only 5,732 + 13,544 + 13,661;
  - evaluated 10,439;
  - frozen two-band dip 1,303, frozen pass 35, relaxed dip 1,551.

  The candidate is in the strict tier, passes the frozen Stage B (zg depth 2.33, 655 d; zr depth 2.79, 220 d; zg σ
  0.072, zr σ 0.052; 0% bright) and has n_fieldccdq = 3. The row count of 7.57 × 10⁹ comes from an unbundled log, as
  disclosed.
- **Pruning (D12).** Sound. Both tiers need both bands, and `pass_band` is per band, so a fully fetched failing band
  decides the star. "Complete with respect to its fetch list" is the right qualifier.
- **Pass 2 (new MINOR m4).**
  - The 73 survivors are the 35 frozen passers plus the relaxed passers after the pass-2 magerr test.
  - In the bundled `stageB_evaluated_hib.csv.gz`, `pass_stageB_relaxed` is True for only 56 stars. 17 survivors have
    it False there, because their pass-2 result is not in the bundle.
  - Of 282 stars eligible for pass 2, 44 did not need it, and all 44 survive. 238 needed magerr, and 29 of them
    survive.
  - The other 209 fail either on stability or because the pass-2 fetch failed, which D13 treats as "never a pass".
    The split between the two is not reported, so the size of this loss in the relaxed tier is unknown.
  - The frozen tier, and therefore the candidate, is unaffected.
- **Frozen method.** Stage A and Stage B match FREEZE.txt. The Stage C differences are all in D18.
- **Dispositions.** I checked all 71 Gaia-matched survivors against live Gaia DR4 `gaia_source` +
  `vari_classifier_result`, and all agree:
  - every `GaiaDR4_class` reject has the stated class (AGN 1.000 ×~30; ECL 0.97–1.00; YSO 0.999 / 0.930; LPV 0.722);
  - every HIGH_PM reject has a proper motion of 386–1293 mas/yr;
  - the two blends are confirmed by a live cone search;
  - the artefacts, the not-a-star row and others are in §3.
- **Controls.** `controls_recovery.csv` reproduces byte-identically.
  - 728670 and 420785 pass the relaxed tier, and the frozen fail reasons are as stated.
  - Rank 1 fails the stability test; Rank 2 has 80 d of coverage; Rank 4, Apples and Boyajian have no usable ZTF data.
  - The frozen tier recovers 0 of 3 ZTF-covered controls, and D2 discloses this.
- **Injection–recovery.** Every cell of both REPORT §3.5 tables reproduces from `injection_recovery.csv`, as do the
  magnitude-bin numbers (0.66 / 0.51 / 0.10 / 0.03) and "about half" for r < 18 (0.60 relaxed, 0.56 frozen). The scope
  is stated honestly: grey trapezoid fades, well-sampled hosts, approximate Stage A, and 10-d fades never recovered.

### 2.5 Provenance and consistency

- **`reproduce_candidate.sh`.** Offline (no network calls in `candidate.py` or `controls.py`); 5/5 outputs are
  byte-identical, including the figure; the bundle MD5s are unchanged.
  - Note: `mktemp -d` wrote one temp copy under the system temp folder on my run, as the script says it will.
  - I re-ran the same scripts in `./_referee_audit/repro` to compare the figure.
- **Generating scripts.** Every derived table has a script, or is declared hand-compiled in REPORT §5. The exceptions:
  - the pass-2 output (`_work/...`), which feeds the survivor list (m4);
  - the Tzanidakis MRT input `_work/pa_cache/tz_revision1_t2.txt`, which is unbundled but publicly fetchable (I did);
  - `_work/surv_catalogs.csv`, which `prior_art_candidate.csv` cites.
- **Fail-closed behaviour.** I found no silent CLEAR or default-True fallback in `candidate_catalogs.py`,
  `stageC_catalogs.py`, `simbad_refs.py`, `wise_colors.py` or `gaia_match.py`.
- **`archive_scan.py` (MINOR m3).** It counts every member as "scanned". But it searches content only for `.csv .tsv
  .txt .dat .ecsv .parquet .fits .json .md .tex .html .py .yml .yaml .pdf` (and archives). Members such as `.psv`
  (177), `.jsonl` (19), `.sh` (151), `.log`, `.cff` and `.ipynb` are counted but never read. Its `_errors.csv` count is
  not reported either. My full-text grep of Skydex and the 12 main deposits covers these files and finds no hit, so
  the result stands, but "13,414 files were scanned" overstates.
- **Private data.** There are no `/Users`, `/Volumes`, `/home` paths or tokens in scripts, docs, data or the member
  list.
- **Figures.**
  - `fig_candidate.png` is correct: Gaia flat, ZTF g/r/i, DR23-end marker, and the colour panel with the three lines.
  - `fig_stageB_survivors.png` has 73 panels with their dispositions, including the updated "not_a_star" caption.
- **Prose against data.** Everything I checked matches, except:
  - the "1 extragalactic source" summary line (m2);
  - D16's "two" (m1);
  - "29 other ZTF objects", which are 29 per-band light curves of about 10 stars (nit);
  - "first faint points are in March–April 2021", where the first 2021 data point is 2021-04-03 (nit).

---

## 3. Target-by-target verdict table

| Target | Bundle disposition | Referee check (live unless noted) | Verdict |
|---|---|---|---|
| **642208400017548 = Gaia DR4 1842873159934811136 (ZTF21aatsofn)** | new candidate, nature undetermined | Byte-identical re-fetch. Fade in 3 field/CCD/quadrant sets × g, r, i. Neighbours and comparison stars flat. 555/555 negative alerts. Gaia flat (σ 0.026) to 2020-01-16. Frozen Stage B pass. Every reachable prior-art source clear with controls. | **Confirmed new candidate** (Gaia Alerts after 2020, ADS and Goyal's restricted list are UNVERIFIED, as disclosed) |
| 1665101200003268 = 728670102601913728 | positive control | Relaxed pass reproduced; found in Frostbyrne, Jiménez Alba, Mathur, Patel and Skydex | Correct; credit complete |
| 420785642573832576 | control (relaxed pass) | Reproduced; Skydex (Wolk) | Correct |
| 6808071240643214976 (Rank 2) | control, not recoverable | 80-d ZTF span; Patel credit | Correct |
| 537102200005891 | ZTF artefact | Field 537: g +0.62 / r +0.58 median in MJD 58180–58390. Field 1532 at the same time: −0.02 / −0.03. Gaia G 18.058–18.093 over 9 epochs in the window (median 18.070, σ 0.008) | **Confirmed artefact** |
| 1509101100022260 | ZTF artefact | Field 1509: g +1.02 / r +0.62 in MJD 58780–58900. Fields 463 and 1510 in the same window: −0.01 to 0.00 (n = 68). Gaia 15.163–15.169 over 4 epochs | **Confirmed artefact** |
| 294215100010890 | not a star | No Gaia DR4 source. PS1 DR2 has only 3 objects with 2–3 detections and no stack detection. ALeRCE ZTF19abcejjc `stellar = false`. ZTF r 19.2 (2018) → ~20.5–20.8 later | **Disposition correct**; "extragalactic" in the REPORT summary is unproven (m2) |
| 415106300006718 | not a fade | Gaia VARIABLE, no class; brightening in the figure | Accepted |
| 824103100008607 (Gaia20cdd) | known CV | VSX NL/VY (live); TNS AT 2020jem; credits found | Correct |
| 823107100000189 (ES Dra) | known CV | VSX UGZ+VY+E; Frostbyrne and Patel hits confirmed | Correct; credit now complete |
| 446116200003841 (ZTF22aanygxe) | known CV | Gaia NON_VARIABLE; VSX NL/VY | Correct |
| 416104300000571 | Gaia DR4 ECL 0.992 (VSX NL/VY) | Confirmed live; in the Patel bundle | Correct |
| 408106100000763 | Gaia DR4 YSO 0.999 | Confirmed; Frostbyrne, Mathur; VSX YSO/DIP | Correct |
| 458113400003185 | Gaia DR4 YSO 0.930 | Confirmed | Correct |
| 485102400005338 | Gaia DR4 LPV 0.722 (VSX EA/RS) | Confirmed; position in the JoHantgen list (via Skydex copy) | Correct |
| 695111100062720 | Gaia DR4 ECL 0.971 | Confirmed; SIMBAD says it is M31N 2016-07f (a nova in M31) | Rejection valid (not a fading star) |
| 700111100002849, 594112400010508, 638115400029240, 849109100004383, 679114300003367 | Gaia DR4 ECL (last two also periodic) | ECL 0.997 / 1.000 / 1.000 / 1.000 / 1.000 | Confirmed |
| 291101100001797, 507103400001420, 1736114400005380, 596114400000305 | AGN / QSO | Gaia AGN 1.000 each | Confirmed |
| 844104400012854 | QSO only | No Gaia DR4 id; SDSS QSO in SIMBAD | Confirmed |
| 354114200016681 | blend | G = 14.13 at 3.63″ (target 16.85) | Confirmed |
| 1694104200033631 | blend | G = 12.38 at 2.91″ (target 18.64) | Confirmed |
| 459112100005684 | YSO at \|b\| < 15° | W1−W2 0.73 (bundle), b −11.4° | Confirmed by the frozen rule |
| 257109100010231, 377108200002450, 343114100019603, 854107300023428, 426106200003626, 696203100011492, 280215100031156, 386215300024243 | HIGH_PM | PM 386, 1000, 1293, 386, 931, 462, 860, 712 mas/yr | Confirmed |

---

## 4. Issues

### FATAL
None.

### MAJOR
None.

### MINOR (recommended edits before release; none blocks acceptance)

**m1. D16 still records only two unchecked sources.**
- Problem: D16 says "Two checks could not be run" and lists the Gaia Science Alerts index and ADS. REPORT §4 lists
  three (adding Goyal's restricted list) and then says "D16 records why we still call it new with these two caveats".
  RESPONSE_round2 states that Goyal is UNVERIFIED in D16, which is not so.
- Fix:
  - In D16, add "(3) the restricted further-candidate list of Zenodo 24118801", with the reason it does not block
    "new": the list is restricted and cannot be checked, and the record's main star is a different, Galactic-plane
    star.
  - Change "two" to "three" in the D16 title and in REPORT §4.

**m2. "1 extragalactic source" overstates the "not a star" disposition.**
- Problem: REPORT Summary, line 34, says "1 extragalactic source". The table in §3.3, README and LAUNCH_FACTS say "not
  a star / non-stellar". The evidence (no Gaia source, ALeRCE non-stellar, stamp-AGN 0.93) supports "non-stellar", not
  "extragalactic".
- Fix: replace with "1 non-stellar source (no Gaia DR4 counterpart)".

**m3. The archive-scan coverage is overstated.**
- Problem: `archive_scan.py` counts `.psv`, `.jsonl`, `.sh`, `.log`, `.cff` and similar members as scanned but never
  reads their content. REPORT §4 says "13,414 files were scanned".
- Fix: either add these text extensions to the content scan (text scan plus `pd.read_csv(sep=None)`) and re-run, or
  say "13,414 files listed; N of them content-searched". Also report the `_errors.csv` count. My grep of Skydex and 12
  deposits found no candidate hit, so no conclusion changes.

**m4. The pass-2 results are not bundled, and the bundled relaxed-pass flag disagrees with the survivor list.**
- Problem:
  - `stageB_evaluated_hib.csv.gz` has `pass_stageB_relaxed` True for 56 stars, but the survivor list has 73.
    17 survivors are relaxed passers only through pass 2, whose output is not shipped.
  - The number of pass-2 FETCH failures among the 238 stars that needed magerr is not reported anywhere.
- Fix: bundle the pass-2 table (`star_id`, `p2_fetch`, `magerr_base_irsa`, `pass_stageB_relaxed_p2`). Add
  `pass_stageB_relaxed_final` to the evaluated table, or add a footnote. Report the FAIL count next to the
  relaxed-tier completeness.

**m5. The GSP-Phot extinction is below the full-sight-line value, and this is not remarked.**
- Problem: Schlafly & Finkbeiner E(B−V) = 0.195 gives A_G ≈ 0.5 and E(BP−RP) ≈ 0.26. Under either distance the star is
  ≥ 0.6 kpc off the plane, so it should see nearly the full column. GSP-Phot gives A_G 0.20 and E(BP−RP) 0.10.
- Fix: one sentence in §3.4, for example: "GSP-Phot's A_G = 0.20 is below the full-column ~0.5 expected for a star this
  far from the plane; with the larger value (BP−RP)₀ ≈ 0.78, an early-G star, and the GSP-Phot parameters should be
  treated with caution."

**Nits.**
- Mention `classlabel_dsc_joint = unclassified` next to "DSC star probability 1.0".
- "The 29 other ZTF objects" should read "29 per-band light curves of the ~10 other stars".
- The onset should read "between 2020-12-08 (last baseline point) and 2021-04-03/09 (first faint points)" rather than
  "March–April 2021".
- Write the Bailer-Jones |z| as 0.9–1.3 kpc.
- Bundle, or give the public URL for, the Tzanidakis MRT input
  (`content.cld.iop.org/journals/0004-637X/991/1/118/revision1/apjadf5bbt2_mrt.txt`).

---

**Recommendation.** This is a careful, transparent and reproducible discovery bundle.

- The one new candidate is real and astrophysical. It is unreported in every source I could reach, and the sources I
  could not reach are named in the claim itself.
- The credit for every survivor that was already known is complete and correct.
- The frozen method is honoured for the candidate, and every deviation is recorded and justified.
- The completeness numbers are reproducible, and their scope is stated.

The remaining items are documentation fixes that do not change any claim.

VERDICT: ACCEPT
