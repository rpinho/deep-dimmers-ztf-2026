# Response to the round-2 referee report

m1: D18 records the four Stage C differences from FREEZE.txt (extragalactic rejects; periodic and blend flags used as
rejects; non-Gaia catalogue classes left to inspection), with the outcome for each. The two blend-only rejections were
inspected and the reason is in D18. REPORT section 2 points to D18.

m2: you were right about ES Dra. The cause was a real bug: archive_scan.py read the star list's Gaia ids as float64
(two rows without an id), which corrupts 19-digit ids, so id matches failed for most stars. Fixed (D19) and re-run on
the same cache: one credit added (ES Dra in Frostbyrne). The candidate still has none. Credits updated in REPORT 4,
by_eye_dispositions.csv and prior_art_survivors.csv. 408106100000763 now carries VSX YSO/DIP.

m3: Goyal (Zenodo 24118801) is cited in REPORT 4 and README, and its restricted list is UNVERIFIED in README, REPORT,
D16, prior_art_candidate.csv and the CSV "new" field. The PS1 wording for 294215100010890 is corrected.

m4: the AllWISE ccf = dD00 flag is stated, and the mid-infrared is described as no usable constraint.

m5: RCB gap is now "about 6-10 mag" with the magnitudes used.

m6: scripts/candidate_neighbours.py and data/candidate_neighbours.csv (29 same-quadrant neighbours, shifts -0.050 to
+0.029 mag; raw IRSA file bundled). REPORT cites them instead of the referee.

m7: the 0.03-mag pre-onset drift is stated in REPORT 3.4.

m8: reproduce_candidate.sh works in a temp copy and prints its path (we do not delete folders from scripts);
stageB_lightcurves.py creates its cache only when writing; summarize.py reads the .csv.gz; LAUNCH_FACTS credit line
completed; CITATION keyword is now "stellar dimming".
