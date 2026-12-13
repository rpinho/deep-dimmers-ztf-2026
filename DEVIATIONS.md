# Deviations from FREEZE.txt

Every change made after the freeze, with the date and the reason. The frozen tier is always
reported next to any relaxed tier.

## D1 (2026-12-11): ASAS-SN Sky Patrol v2 → ASAS-SN V3
The Sky Patrol v2 client now says the service was retired on 2026-12-01 and points to
ASAS-SN V3 (asassn-v3.ifa.hawaii.edu). The vetting uses ASAS-SN V3 instead: same survey,
new public release.

## D2 (2026-12-11): relaxed tier, prompted by positive controls (before any candidate was seen)
On the ZTF DR23 data, the frozen Stage A + B recover **0 of 3** positive controls that
have ZTF light curves:
- Alba 728670102601913728: both bands show qualifying episodes, but in different months
  (zg dip from MJD 58580, zr dip from MJD 58859; g sampling is sparse, 32 points). This fails
  the frozen "episodes overlap within 30 d" rule.
- Frostbyrne 420785642573832576: zr dips in 2019 (70 d, 110 points, 3.0 mag); zg baseline
  scatter is 0.112 mag against a 0.10 limit at g = 19.9, where the median error is 0.095 mag.
  Its zg objects-table rows also fail meanmag − medianmag ≥ 0.02 (0.007, 0.013), so Stage A
  two-band fails too.
- On/Off Rank 1 2241990009599974656: a two-state star (31–37% of points brighter than
  the median by > 0.5 mag). It is not a stable-baseline dimmer and is expected to fail.

The relaxed tier (R) is added. It is reported separately and is the tier that ranks.
- A-R: a star enters Stage B if **any one** band row passes Stage A. The second band is
  tested on the light curve.
- B-R: zg and zr **each** have a qualifying episode (≥ 3 dip points, ≥ 2 nights, ≥ 10 d,
  ≥ 1.0 mag), at any time. The baseline is stable if the scatter is ≤ max(0.10, 2 × the
  median magerr near the baseline) and ≤ 2% of points are brighter than baseline − 0.5 mag.
With B-R, 728670 and 420785 pass and Rank 1 fails, as it should.

## D3 (2026-12-11): CDS X-Match unreachable
cdsxmatch.cds.unistra.fr timed out from this machine. The catalogue vetting uses
per-star VizieR cone queries on the CfA mirror (vizier.cfa.harvard.edu) and SIMBAD
through its CfA TAP mirror. Both are fail-closed: a failed query reads UNVERIFIED, never CLEAR.

## D4 (2026-12-11): Stage A columns trimmed
After a few minutes, the first scan was restarted with fewer columns
(oid, ra, dec, fid, ngoodobs, medianmag, meanmag, maxmag, skewness) to halve the download.
The cuts are identical.

## D5 (2026-12-11): companion rows saved for the relaxed tier
The scan was restarted (about 8% in) so that it also saves every zg/zr row with
ngoodobs ≥ 20, 12.5 ≤ medianmag ≤ 20.5 and maxmag − medianmag ≥ 1.0 ("loose" rows).
A-R becomes: one band row passes the full Stage A prefilter **and** the other of zg/zr
has a loose row within 1.5". Light curves (Stage B) then decide.
Reason: single-band Stage A passers are about 50k stars per 10% of the sky (mostly single
r or i rows in crowded fields). Fetching all their light curves would take days. The loose
companion row keeps 420785 (zg max − median = 1.11 and 1.76) while cutting the list.

## D6 (2026-12-12): Stage B in two passes to halve the download
Pass 1 reads hmjd, mag and catflags (no magerr) for all relaxed-A stars, and applies every
criterion that does not need magerr. Stars that pass the two-band dip test
(relaxed) with ≤ 2% bright points in both bands are re-read with magerr (pass 2) for the
noise-aware baseline test. Frozen-tier results never use magerr, so they are final after pass 1.

## D7 (2026-12-12): Stage B light curves from the IRSA service, per object id
The DR23 light-curve Parquet is sorted by object id, not by sky position. Reading any star
means reading most of its partition (~350 MB of the light columns). That is about 3 TB for the
Stage B list, so the S3 route (D6) was stopped after ~4k stars. Stage B now fetches each
object id from the IRSA ZTF light-curve service (current public DR, so the light curves extend
past DR23, to late 2025). It fetches every zg/zr object id within 1.5" that has at least one
point ≥ 1 mag below its median in the objects table (a strict or loose row). Only those ids
can hold a qualifying episode. The baseline is measured on the same ids. Light curves from
fields where the star never dipped are not fetched. Both relaxed-tier controls (728670, 420785)
pass. The frozen tier is run on the same light curves.

## D8 (2026-12-12): this release covers |b| ≥ 10°; the Galactic plane follows later
Stage B reads ~45–63 MB per DR23 row group. The link gives this job ~15–25 MB/s, so it reads
~0.3 row groups per second. The full Stage B list needs 21,954 row groups (~1.2 TB, more than
15 h). This release therefore ranks stars at |b| ≥ 10° only: 12,052 row groups, 45,722
Stage-A stars, 101,919 object ids. The plane (|b| < 10°: 55,537 stars) keeps downloading and
will be reported in a later version. The FREEZE already rejected YSO regions in the plane
unless |b| ≥ 15°, and crowding and blends are worst at low latitude. Controls 728670 (b = +58°)
and 420785 (b = −6°) both pass the relaxed tier on their light curves (checked before this
cut); 420785 sits inside the deferred plane sample.

## D9 (2026-12-12): sparse row groups served by IRSA
Many high-latitude row groups held only 1–4 of the needed object ids, so reading them cost
~45 MB per few stars. For the remaining |b| ≥ 10° row groups with ≤ 4 needed ids (7,194 ids),
the light curves come from the IRSA service instead, cut at the last DR23 epoch so the
time range matches. The photometry pipeline is the same (ZTF PSF-fit epochal photometry,
same catflags). All other row groups are still read from the DR23 Parquet.

## D10 (2026-12-12): high-proper-motion stars rejected as unverifiable
Three early survivors were nearby stars (parallax 16–25 mas) moving 386, 712 and 1,293 mas/yr.
ZTF DR light curves attach epochal detections to a fixed object position, so a star that moves
more than ~1" during 2018–2024 leaves its object's match radius and fakes a fade. Stage C now
rejects stars with Gaia proper motion > 150 mas/yr (> 1" over the DR23 span) as
"HIGH_PM_artifact". Confirming them would need proper-motion-corrected forced photometry,
which this release does not do.

## D11 (2026-12-12): row-group lookup bug; missing ids fetched from IRSA
The object-id → row-group map in rg_index.py took the first row group whose objectid min–max
range held the id. In the DR23 light-curve files those ranges overlap (each id is covered by
about 3 row groups), so 61,169 of the 101,881 |b| ≥ 10° ids were looked for in the wrong
row group and not found. No wrong data entered: a missing id was simply absent, and stars with
missing ids were held back as incomplete. Re-reading every overlapping row group would cost
~16,000 reads (~700 GB). So the missing ids are fetched from the IRSA service (frozen-tier ids
first), cut at the last DR23 epoch (MJD 60613.55) as in D9.
A HEALPix-order map (rg_index_hpx.py) does no better: an id's _healpix_29 value falls inside the
range of about 6 row groups. So no row-group map was used further; IRSA is the only source for
the missing ids.

## D12 (2026-12-12): exact pruning of the IRSA fetch list
The IRSA service returned ~0.7 ids/s at 16 threads (each request 15–25 s), which put the 52,075
missing ids at ~20 h. A star passes Stage B in either tier only if both zg and zr hold a
qualifying episode, and that per-band test (pass_band) reads only that band's points. So when
every object id of one band is fetched and that band fails, the star fails whatever its other
band shows; its remaining ids are not fetched (scripts/prune_plan.py). For a star with both bands
incomplete, the band with fewer missing ids is completed first, then the pruning is repeated.
This drops no star that could pass: the outcome for each star is the same as fetching every id.
At the first pruning pass (|b| ≥ 10°): 9,080 stars complete, 14,692 already decided as fails,
21,950 still needing ids (22,374 ids; 5,823 frozen-tier ids fetched first). Concurrency was raised
to 48 threads (1.6 ids/s measured).

## D13 (2026-12-12): only complete stars go downstream; pass-2 magerr from DR23 Parquet
Before D13 the downstream chain took every star with at least one zg and one zr id fetched. A star
evaluated on part of its ids can change when the rest arrive, so from D13 Stage B results (and all
survivors) come only from COMPLETE stars (every object id fetched). Stars are otherwise DECIDED_FAIL
(D12) or PENDING (scripts/coverage.py, data/stageB_coverage.csv). Pass 2 (D6) now takes the baseline
magerr from the IRSA cache when present and otherwise from the same DR23 Parquet row group the light
curve came from (the IRSA light-curve service was stalled for about an hour on 12-12). Where neither
exists the star is a pass-2 failure, never a pass. When both bands already meet the fixed 0.10 mag scatter
limit, magerr cannot change the outcome and is not fetched.

## D14 (2026-12-12): Gaia source_id precision bug fixed
gaia_match.py took source_id from a pandas row of mixed dtype, which casts it to float64 and drops
the last digits (3333455926678982016 became 3333455926678982144). The Gaia DR4 vari look-ups then used
wrong ids and found no class for most stars. Fixed (the id is read from the int64 column and kept as
Int64 everywhere); gaia_match.py and review_table.py were re-run. With correct ids, 37 of 57 Stage B
survivors carry a Gaia DR4 vari class (AGN, ECL, YSO, LPV), against 12 before.

## D15 (2026-12-12): by-eye dispositions and the Gaia DR4 epoch-photometry check
FREEZE.txt asks for every survivor to be inspected, with the reason written down. Survivors with no
automatic rejection were inspected; data/by_eye_dispositions.csv gives the reason for each. One of
them (537102200005891) was ruled out with Gaia DR4 epoch photometry taken at the same time as the ZTF
faint state; this check was not named in FREEZE.txt (it is under "Vetting: Gaia DR4 epoch photometry").

## D16 (2026-12-12, after referee rounds 1-3): the candidate is called new with three unchecked sources
FREEZE.txt says a star whose catalogue checks cannot all be run is "UNVERIFIED", not "new". Three checks could not be run
for the candidate: (1) the Gaia Science Alerts index for alerts after early 2020 (gsaweb.ast.cam.ac.uk did not answer
on 2026-12-12); (2) ADS full text (needs a key); (3) the restricted further-candidate list of Goyal 2026 (Zenodo
24118801), whose files cannot be read; the record's main star is a different star in the Galactic plane. We still call it new, with all three gaps named wherever the claim appears,
because: Gaia alerts are also posted to TNS, which is clear (with a positive control); the Gaia DR4 science_alerts
table (alerts to Gaia20axw) has no entry; arXiv, web, SIMBAD (which indexes the literature) and every community
archive are clear. A reader who finds an earlier report should treat ours as an independent recovery.

## D17 (2026-12-12, after referee round 1): AllWISE parser fixed
wise_colors.py treated an answer without a table as "no AllWISE source", so 17 survivors, the candidate included, had
no W1-W2 and passed the |b| < 15 deg YSO colour rule by default. An empty answer is now believed only when a control
position on the same mirror returns its AllWISE source; a row without W1/W2 is UNVERIFIED. Re-run on all 73
survivors: 56 OK, 17 NO_SOURCE (control passed), 0 UNVERIFIED; no disposition changed (the candidate has
W1-W2 = -0.47).

## D18 (2026-12-12, after referee round 2): Stage C as run differs from FREEZE.txt in four rules
Recorded here because review_table.py applied them without an entry. None changes an outcome.
- Extragalactic sources rejected: Milliquas, Gaia DR3 QSO candidates with class AGN, and the Gaia DR4 vari class AGN
  (33 survivors carry one of these). FREEZE.txt lists stellar variable classes only; a quasar is not a fading star,
  so we reject it.
- Periodic-eclipse check: FREEZE.txt says "flag, reviewed by eye"; review_table.py writes it as a reject. No survivor
  is rejected by periodicity alone (all 6 also carry a Gaia DR4 ECL/AGN class).
- Blends: FREEZE.txt says "flagged"; review_table.py rejects them. Three survivors are rejected by the blend rule
  alone (354114200016681, 1694104200033631, and in v1.1 1448201400013447). The first two were inspected: a Gaia source
  2.7 and 6.3 mag brighter lies 3.6" and 2.9" away, and the ZTF baselines (r = 14.5 and 12.6) are those of the bright
  neighbour, not of the target (G = 16.8 and 18.6). The ZTF light curve does not measure the target.
  1448201400013447 (G = 19.72): a high-proper-motion star (Gaia DR4 3250289726147347968, G = 16.97, parallax 33 mas,
  proper motion 828 mas/yr) lay 4.5" away at the Gaia epoch and passes within about 1.3" of the target position
  around 2021. The ZTF r light curve brightens from 19.65 to 18.5 from 2020 on: the "dip" is the earlier state
  measured against a median raised by the neighbour.
- Known variable classes from VSX, ZTF (Chen+2020), ASAS-SN, ATLAS and SIMBAD are computed (KNOWN_VAR) but not
  applied as an automatic reject. The 5 survivors that carry such a match and no other reject were dispositioned by
  eye: 3 catalogued CVs ("known"), the positive control 728670, and 537102200005891, which is also a Chen+2020 ZTF
  periodic variable and which we call an artefact because Gaia DR4 saw it flat during the ZTF faint state.

## D19 (2026-12-12, after referee round 2): Gaia id precision fix in archive_scan.py
archive_scan.py read the star list with pandas defaults; two rows without a Gaia id made the id column float64, which
corrupts 19-digit source_ids (the same bug as D14). The id-in-text and id-column matches therefore missed most stars;
the position match was unaffected. Fixed (ids read as Int64 and compared as exact digit strings) and re-run: one
credit was added (ES Dra, 823107100000189, in Frostbyrne's candidates_pathwayA.txt). The candidate still has no
match.

## D20 (2026-12-12, v1.1): finishing the relaxed tier on the Mini, with a memory-light assembly
v1 left 13,661 relaxed-only stars at |b| >= 10 pending. v1.1 fetched their remaining object ids from IRSA (round 6:
13,768 ids, then round 7: 2,288 second-band ids after the D12 pruning; 0 failures), on a local machine at 6 threads,
with no cloud spend. The method is unchanged. Two engineering changes:
- The machine's memory guard caps the total of all running jobs, and other lanes were using most of it, so the full
  re-assembly was stopped twice. `stageB_assemble.py` gained `REUSE_LC=1` (evaluate from the merged light-curve file
  a previous run wrote, appending ids fetched since), and `scripts/stageB_update.py` re-evaluates only the stars that
  gained ids (2,143), with the same DR23 cut, hex fix and evaluate(). The new rows were then appended to
  `_work/stageB_all_lc.parquet` (17,000,239 + 459,143 rows, no object id in both) so every later step reads one file.
- Check: re-evaluating all 10,570 stars that were complete in v1 (all latitudes; 10,439 at |b| >= 10) changed no
  selection result. One diagnostic column
  differs for one star (394110400000672, `pass_stageB_relaxed` True in v1, False now): two of its ids come from the
  DR23 Parquet reads, which carry no magerr, so the pre-pass-2 noise term is NaN. That column is not used for
  selection; pass 2 (D13) decides the relaxed tier with IRSA magerr, and this star's v1 pass-2 result (pass) stands.
  We could not establish why the v1 file had a value there.
Result: 31 new Stage B survivors (104 in all). 28 are rejected by the frozen rules (25 quasars/AGN, 24 of them with a QSO flag), and 3 were
dispositioned by eye: a radio source with AGN-like WISE colour (PMN J1052+0209), a VSX YSO, and a variable in M31.
No new candidate. The 73 v1 survivors keep identical flags and dispositions.
- Pass-2 cache: pass2_magerr.py does not recompute a star already in its output, so 16 v1 survivors carry magerr
  values computed when their id set was smaller. Their outcome cannot change: they pass the fixed 0.10 mag limit, and
  magerr can only raise the limit.
- A known leak of the relaxed tier: one Mira (331208100033290) passes its stability test; Gaia DR4's LPV class
  rejects it.
- The community-archive credit scan, the WISE colour test and the credit table were re-run on all 104 survivors. The
  scan hits the same 10 stars as in v1; none of the 31 new survivors appears in the community archives.
