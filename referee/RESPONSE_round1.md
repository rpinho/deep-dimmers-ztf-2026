# Response to the round-1 referee report

M1 (stellar characterisation). Gaia DR4 ap_xp and ap_class are now fetched by scripts/candidate_fetch_gaia_ap.py and
tabulated in REPORT 3.4. Both readings are given (GSP-Phot 12.9 kpc metal-poor subgiant; Bailer-Jones 4-6 kpc dwarf or
turn-off). "Sun-like" is removed from the title, summary, README, CITATION and CSV. |z| is now 1-3 kpc.

M2 (season table). candidate.py now writes data/candidate_seasons.csv (calendar years, which are the observing seasons
for this field). The table and the summary numbers (0.56-1.30 mag in g) come from it.

M3 (colour). candidate_summary.json now has four estimators and the ratio in depth bins. REPORT 3.4 gives them all
(1.53-1.94, falling from 2.6 to 1.7 with depth), drops "we favour dust" and "small grains" as a conclusion, and adds a
fading blue component as an alternative in the CV paragraph.

M4 (fail-closed rule). D16 records the two unchecked sources and why we still call it new; the claim carries both
caveats everywhere it appears. Added: the Gaia DR4 science_alerts table check (no entry; it covers alerts to early
2020) and an arXiv API query with a control.

Minor 1: credits rebuilt by scripts/prior_art_survivors.py from a rescan that includes Mathur Zenodo 25107130; Lantin's
Skydex search is cited. ES Dra is matched in Patel 2026, not Frostbyrne, in our scan, and is credited that way.
Minor 2: survivor table relabelled (25-row group listed by class, with the NL/VY CV named). Minor 3: funnel.json now has
unexplained_no_disposition = 0 and candidates_after_inspection = 1, as in REPORT 3.1. Minor 4: the private path is gone;
the cache is a CLI argument and its member list is bundled. Minor 5: AllWISE parser fixed and re-run (D17); no
disposition changed; the candidate has W1-W2 = -0.47. Minor 6: hand-compiled files and non-rerunnable scripts are listed
in REPORT 5. Minor 7: reproduce_candidate.sh now runs in a temporary copy and diffs. Minor 8: frozen-tier injection table,
host criteria and grey shape added. Minor 9: "complete with respect to its fetch list". Minor 10: ap_class star
probability and the weak W2 noted.
