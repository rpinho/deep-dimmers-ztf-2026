# Prior-art sources for the ZTF deep-dimmer search (compiled 2026-12-11)

VizieR (CfA mirror) cone-searchable: J/AJ/163/263 (Hillenbrand+2022 NAP YSOs), J/MNRAS/496/3257 (Bredall+2020 Lupus dippers),
J/ApJS/263/14 (Capistrant+2022 dippers), J/MNRAS/498/5972 (Nardiello 2020), J/ApJ/848/97 (Rodriguez+2017 KELT),
J/ApJ/955/69 (Gaia17bpp), J/A+A/635/A14 (Tisserand+2020 RCB), J/A+A/539/A51 (Tisserand 2012 RCB), J/A+A/667/A84
(Karambelkar+2022), J/PASP/136/H4201 (Karambelkar+2024 RCB census II), J/AJ/159/61 (Lee+2020), J/ApJ/920/132 (Park+2021 NEOWISE YSO),
J/ApJ/912/125 (Guidry+2021 WD), plus B/vsx, J/ApJS/249/18 (Chen+2020 ZTF variables), II/366 (ASAS-SN vars), J/AJ/156/241 (ATLAS vars),
I/358 (Gaia DR3 vari), J/ApJS/254/33 (SPICY), J/MNRAS/487/2522 (Marton+2019).

Tables in paper only (check survivors by coordinates/name by hand):
- Tzanidakis+2025 arXiv:2508.03964 — 81 ZTF main-sequence dipper candidates (most important)
- JoHantgen+2026 arXiv:2507.19594 — ASAS-SN Big Dippers
- Petz & Kochanek 2025 arXiv:2501.14058; Petz+2025 arXiv:2507.07174 (Candidates.csv ancillary)
- Hu+2026 arXiv:2601.16828 (ZTF-CBO-1..6); Zhu+2022 arXiv:2206.00813 (Bernhard-1/2)
- van Roestel+2026 arXiv:2609.08923 (WD obscuration); Schmidt 2019 ApJL 880 L7, Schmidt 2021 arXiv:2111.01208
- Shappee+2019 arXiv:1809.04075; Karambelkar+2021 arXiv:2012.11629
- Single objects: ASASSN-21qj, ASASSN-24fw (arXiv:2507.03080); Wikipedia list of stars with unusual dimming periods
Gaia DR4 community catalogs per FREEZE: Zenodo 24943347, 25037381, 25029512, 25082061, 24912343, 25104243, 25104247; Skydex.

## Best existing method and baseline (rules step 0)
- Closest public systematic ZTF search: Tzanidakis et al. 2025 (arXiv:2508.03964), ZTF + Gaia eDR3, 63M FGK
  main-sequence stars, 81 new dipper candidates (typical depth ~35%, 3–2000 d). Our search differs:
  all ZTF DR23 objects (no stellar-type preselection), ≥ 1 mag (≥ 60%) fades in two bands, ≥ 10 d.
- ASAS-SN: JoHantgen+2026 "Big Dippers" (arXiv:2507.19594), 5.1M stars 13<g<14; Petz & Kochanek 2025a,b.
- Gaia DR4 community: our own On/Off Stars (github.com/rpinho/on-off-stars-2026) + the Zenodo catalogs in FREEZE.txt.
- Baseline reproduced: our pipeline recovers the known deep dimmers that ZTF DR23 samples densely enough
  (728670 and 420785, relaxed tier) and re-finds known deep-dip classes (VY Scl nova-likes Gaia20cdd and
  ZTF22aanygxe, eclipsing binaries, a YSO), see the report.
