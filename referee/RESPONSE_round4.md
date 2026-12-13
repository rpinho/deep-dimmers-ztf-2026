# Response to the round-4 report (v1.1)

The verdict was ACCEPT with minor issues. All were applied before the v1.1 release.

- m1: D18 now lists three blend-only rejects and explains 1448201400013447 (a high-proper-motion Gaia DR4 star,
  3250289726147347968, 828 mas/yr, passing within about 1.3" around 2021; we re-checked its position, proper motion
  and the ZTF r brightening from 19.65 to 18.5). A note is in by_eye_dispositions.csv and the survivors table.
- m2: 695311400041898 is now "known" (M31 variable [JPN2003] V176). 470203200002624 is now "not a fade" (a 1.5-mag
  brightening, g 21.2 to 19.4 in 2021-22); AGN/blazar is stated as an inference. Summary, 3.3, README and LAUNCH_FACTS
  updated.
- m3: credits added in section 4: the VSX entry for 434216400040981; PMN and ICRF3 (Charlot et al. 2020) for
  PMN J1052+0209; Joshi et al. 2003 for [JPN2003] V176 (references taken from SIMBAD). We did not add the VSX
  discoverer names because we could not open the VSX page to confirm them.
- m4: archive_scan.py, the credit table and the WISE test were re-run on all 104 survivors. The scan hits the same 10
  stars as in v1; none of the 31 new survivors appears. WISE: 83 OK, 21 NO_SOURCE.
- m5: D1-D20; "four rules"; D20 now says 10,570 covers all latitudes (10,439 at |b| >= 10); 25 quasars/AGN (24 with
  a QSO flag); README referee line; LAUNCH_FACTS header and CITATION title now say v1.1.
- m6: the funnel row now reads 42 (31 strict-tier, 11 relaxed-only).
- m7: one sentence added to D20 on the pass-2 cache.
- Nits: the machine is no longer named in D20; section 4 says the Skydex entry (PR 927) was posted by us after the
  prior-art check; the Mira leak of the relaxed tier is noted in D20.
