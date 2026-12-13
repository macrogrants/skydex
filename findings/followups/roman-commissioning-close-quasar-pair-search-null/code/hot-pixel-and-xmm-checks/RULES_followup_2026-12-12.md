# Follow-up to the close-quasar-pair search: rules written before any new measurement (2026-12-12T03:56Z)

The published entry is roman-commissioning-close-quasar-pair-search-null. Its rules (RULES_2026-12-11.md, with
amendments A1 to A8) stay in force unchanged. This file fixes what is added. Nothing below had been measured when it
was written; the pixel cutouts of the first run had been deleted, so every new measurement starts from a new harvest.

## F1. Fields not read in the first run
- F03, F05, F09, F37 and the unread part of F34 are harvested from the same job rows (jobs_rest.csv; the 13
  detector-exposures of F34 already read are not read again), measured with the same script and options as the other
  fields outside COSMOS (one third of the control objects), and selected with the SAME thresholds as the published run:
  thresholds.json of the published selection is frozen and applied (07_select.py --thresholds). Consequence: no grade
  or companion of the published sample can change. Controls of the new fields do not enter the thresholds.
- Grades with --minsep 0.274 as published. Amendment A8 is applied to the new fields by its own criterion (a field
  whose controls pass the grade-1 measurement criteria at more than 0.10 per object is left out).
- Every new grade 1 companion gets the same tests of alternatives (16_checks.py, including the star tests added in the
  first run). F37 has one filter only, so nothing there can be grade 1.
- The two F37 parents fetched as positive controls in the first run (cut_pc) are now ordinary parents of F37; the
  positive-control measurement set is dropped from the selection so that they are not counted twice.
- Order of harvest: F03, F09, F05, F34, then F37. If time runs out, what was not reached is reported.

## F2. Inactive-galaxy control
Purpose: the published entry finds more similar-colour companions around strong parents than around stars and faint
unresolved sources at 2.5 to 5 arcsec (45 against 19.1 +- 2.7, same-field controls) and says that stars are not a
control for galaxy neighbours. This measures the same companion rate around galaxies that are in no AGN catalogue.
- Fields: F19 (COSMOS) and F35, the two fields kept in the result that have a second filter and the most measured
  parents. (F33, the third, only if time allows; said plainly if not.)
- Parents matched: searched T1/T2 parents with at least two usable filter-A exposures in the published selection and
  a second filter.
- For each such parent, in the L4 catalogue of the detector-exposure of its first filter-A job row: sources with
  is_extended true, PSF-flux S/N >= 10, PSF magnitude within 0.3 mag of the parent's PSF magnitude in the same
  catalogue (the PSF flux is what sets the S/N and the flux-ratio scale of the companion measurement), between 15 and
  150 arcsec from the parent, at least 6 arcsec from every entry of the full parent table (all 47,251, including the
  WISE C75-only tier) and of the known pair/lens table, and at least 6 arcsec from a galaxy already chosen.
- In COSMOS the galaxy must also have a COSMOS2015 (Laigle et al. 2016) entry within 0.6 arcsec classed as a galaxy
  with a photometric redshift, and, when the parent has a catalogue redshift, |z_gal - z_parent| <= 0.2 (1 + z_parent).
  Outside COSMOS there is no redshift condition (no photometric redshifts were available to this search).
- The two candidates nearest in PSF magnitude are taken (ties by a hash of the position). A galaxy is used only if
  every job exposure of its parent (both filters) covers it at least 55 pixels from the detector edge; it is then cut
  and measured in exactly those exposures, with the parent's two filters, the same S/N pre-filter, the same
  measurement and the frozen thresholds. Galaxies are not used for any threshold.
- Comparison (fields with galaxies only): companions passing the grade-1 measurement criteria (confirmed in filter A,
  seen in filter B, flux ratio >= 0.10, colour difference <= 0.5 mag) in the bins 0.274-0.6, 0.6-1.2, 1.2-2.5, 2.5-5
  arcsec. Expected count for the parents = sum over cells (field, filter, S/N class 20-50, 50-150, > 150) of
  n_parents x k_galaxies / n_galaxies; cells with fewer than 10 galaxies are dropped and their parents left out of
  both counts. Primary sample: T1 parents. Also reported: T1+T2; the same split by whether the parent is flagged
  extended in the L4 catalogue; and all confirmed companions with flux ratio >= 0.10 whatever the colour.
- Reading of the result, fixed now, for the 2.5-5 arcsec bin: "attributed to galaxy neighbours" if the parents' count
  lies within 2 sigma of the galaxy expectation (Poisson error of the observed count and error of the expectation in
  quadrature) and the galaxy expectation is more than 2 sigma above the star/faint-source expectation of the same
  parents; "not attributed" if the parents exceed the galaxy expectation by more than 2 sigma; otherwise "undecided".
  The numbers are reported whichever way it falls.
- Known limits, stated in advance: a galaxy matched to a point-like quasar in PSF magnitude is not matched in
  stellar mass or environment; outside COSMOS the galaxies are not matched in redshift; the galaxies are fainter in
  total light than they are in PSF flux, so a companion of a given flux is a smaller fraction of the galaxy.

## F3. Corrections and sensitivity
- The pooled comparison of the published sample is rerun with the two positive-control-only objects (F37_01295,
  F37_00662) removed (14_grade.py --dropobj); nothing else changes.
- Injection test outside COSMOS and in F146: all filter-A exposures of the F35 parents are harvested again (parents
  only), measured and selected with the frozen thresholds; PSF-model companions are injected on 300 parents chosen by
  hash (4 injections each; 08_inject.py as in the first run, model mode) and on the same pipeline. The 50 per cent
  point (flux ratio >= 0.3, primary S/N >= 60) and the plateau from 0.6 to 5 arcsec are reported per filter with the
  definitions of 15_inject_summary.py.

## F4. F42_00075 and the 35 companions of unknown nature
- Redshift or spectrum: a catalogue redshift counts for a component if the catalogue position lies within 0.5 arcsec
  of it and nearer to it than to the other component. Sources: DESI DR1 (all spectral types; DR2 if a public table
  answers), SDSS DR17 spectra, 2dFGRS, 6dFGS, GAMA, and the SIMBAD and NED answers already cached. A companion
  redshift within 0.01 (1 + z) of the parent's is "same redshift"; that alone is a galaxy at the same redshift, not
  AGN evidence. AGN evidence needs a spectral class of quasar/AGN or the variability test below.
- Gaia DR3 at the companion position (0.25 arcsec): parallax or proper motion of 5 sigma or more makes it a star (as
  in the published grades); 3 to 5 sigma is reported and decides nothing.
- Variability, for objects whose field has at least two dates: both components are fitted with two PSFs at fixed
  offset in every exposure of every filter (10_dossier.py, up to 40 exposures). Dates are calendar days; a date
  counts in a filter if it has at least two usable exposures. Flux of a date = mean over its exposures; error = the
  larger of the formal error of the mean and the scatter of its exposures divided by sqrt(n), with the filter's
  PSF-model systematic term s (sys.json) times the flux added in quadrature for each date. A component is "variable"
  in a filter if, between its brightest and faintest date, the difference is at least 5 times its error and at least
  0.10 mag. Both components are "independently variable" only if both are variable in the same filter and their
  fractional changes between those dates differ by at least 3 sigma or have opposite sign (a zero-point shift between
  dates would move both by the same factor). Only that counts as AGN evidence for both. Control of the test: the same
  statistic for the components classed as stars in the published table that have several dates.
- If a companion acquires independent AGN evidence it is reported first and drafted as its own candidate entry.

## Amendments and notes (each dated; each says whether results had been seen)
- FA1 (2026-12-12T03:58Z; AFTER seeing its effect on the published comparison, BEFORE any new field, galaxy or injection was
  measured). While rerunning the pooled comparison for F3 it was found that the published parent-against-control
  tables (14_grade.py) count every object with one usable filter-A exposure, although a companion can pass the
  grade-1 measurement criteria only if its primary has at least two usable exposures in filter A and at least one in
  filter B. Parents have these far more often than the controls (strong parents 41.8 per cent, control stars 48.0
  per cent, faint control sources 11.7 per cent; fields left out by A8 excluded), because parents were given up to
  four exposures per filter and controls were whatever fell in the same image chunks. The published expectation from
  controls is therefore too low. Corrected comparison, used from now on for every parent-against-control number
  (24_compare.py): both sides are restricted to objects with at least two usable filter-A exposures and at least one
  usable filter-B exposure ("eligible"); for the single-filter companion rates, to at least two usable filter-A
  exposures. Seen before this was written: with the restriction the published sample gives, for strong parents
  against same-field controls, 37 against 32.6 +- 5.1 at 2.5 to 5 arcsec (published: 45 against 19.1 +- 2.7) and 52
  against 55.3 +- 6.8 over 0.274 to 5 arcsec (published: 61 against 35.8 +- 4.4). The published excess is therefore
  not supported. A further variant matched in the number of usable exposures is reported as a robustness check.
  This applies to the galaxy control of F2 as well: both sides eligible.
- Note (2026-12-12T03:58Z): the F3 rerun without F37_01295 and F37_00662 changes nothing, because those two objects were never in the
  pooled comparison: its 6,773 strong-parent entries are those measured in F158 and F146; entries in other search
  filters (22, among them the two F37 objects in F106) have no control cell. The bookkeeping note of 03:47Z in
  RULES_2026-12-11.md, which said the two objects were in the denominator, was wrong on that point.
- Note (2026-12-12T04:04Z; no result involved): F4 names SDSS DR17 spectra; the VizieR table that answers is SDSS
  DR16 (V/154/sdss16), which holds the same BOSS/eBOSS optical spectra. DR16 is what was queried.
- FA2 (2026-12-12T04:04Z; before any multi-date photometry was made): F4 says "up to 40 exposures" for the
  all-exposure fit. The dossier script spreads its exposures over filters and dates, so 40 would leave one exposure
  per date in the fields with many dates, and no date would count. The cap is raised to 120 for the variability fits.
- Note (2026-12-12T04:35Z; no result of the stages concerned existed): order of the downloads changed. The
  machine's link was saturated by all users (my 10 requests got about 12 MB/s), which makes the full programme about
  seven hours. Order now: injection-test exposures of F35, the multi-date fits of rule F4, the new fields F03, F05, F09,
  F34, the galaxy control (F19, F35), and F37 last. What is not reached is reported as not done.
- Note (same time): 05_harvest.py now reads the data-quality array one request at a time. Before, each of a worker's
  two threads could open 4 requests for about a third of a second while reading that array, so 4 or 5 workers could
  exceed 10 simultaneous requests to the bucket for moments (also in the first run). The four workers of the first
  attempt at the F35 harvest were stopped and restarted with the corrected script.
- Note (2026-12-12T04:43Z): machine limit lowered by the coordinator: workers start only while the 1-minute load is
  below 27 (was 28); nothing starts at 32 or above. gated.sh, fu/lane.sh and queue.sh changed accordingly.

## F5. Latent-image test (added 2026-12-12T04:44Z, before it was run; required by the common rule of 04:30 UTC)
- For each of the 35 companions of unknown nature: the search exposures in which it was detected (a detection within
  0.08 arcsec of the confirmed offset) and their dates. Detected on two or more dates: not a latent image of one visit;
  nothing more is done. Otherwise, for up to 6 detection exposures spread over the filters: the one or two exposures
  taken just before on the same detector (any program or filter, within 120 minutes), and in the L4 catalogue of that
  detector the sources within 6 pixels of the companion's pixel. "Latent image possible" if a source of AB 18 or
  brighter lies there; a preceding exposure that is not an image (no catalogue) is reported as not checked.
- Note (2026-12-12T05:20Z): the machine is at its ceiling (1-minute load 27 to 37 from all users), so a worker
  can seldom be started. The remaining harvest stages are therefore run as one process with 10 request threads each
  (about a third of one core, 10 requests to the bucket) instead of 5 processes with 2 threads: one start per stage.

## Resumed by a new session (2026-12-12T05:58Z)
- Note (2026-12-12T05:58Z; nothing below had been queried or computed): the 15 remaining all-exposure fits of rule F4
  and the F35 injections of rule F3 were restarted unchanged (the injections with the same command file; the fits in two
  gated lanes of 4 bucket requests each). var_F24_00425 had written phot.csv and then stopped in the plotting step
  (negative error bar); its phot.csv is used as is.
- FA3 (2026-12-12T05:58Z; written before any query below was made; the published outcome of F42_00075 had been seen,
  no archive answer had). F42_00075 has only one Roman date, so the variability test of F4 cannot be applied. One
  more check is added: the shared archive coverage tool (code/archives/coverage.py, read-only, at most 4 requests per
  host, positive controls on) is run at the primary and the companion. How each answer counts, fixed now:
  (a) an X-ray source (Chandra CSC, 4XMM, eRASS1) or radio source (VizieR list) counts for the companion only if its
  position is within its 2-sigma error of the companion, nearer to it than to the primary, and the 2-sigma error
  radius is below 0.6 arcsec (half the separation); otherwise it is "unresolved, belongs to the pair" and decides
  nothing about the companion;
  (b) catalogue entries (Legacy Survey DR10, DES DR2, Pan-STARRS1 DR2, Gaia, CatWISE, Euclid) within 0.4 arcsec of
  the companion and nearer to it than to the primary are listed with their type and colours; they are measurements
  of a second facility and decide nothing on their own (a Gaia entry is judged by the 5-sigma motion rule of F4);
  (c) high-resolution images that resolve 1.2 arcsec (HST, JWST, Euclid VIS, HSC) are listed as "would settle the
  morphology"; they are not analysed in this step;
  (d) multi-epoch ground photometry (PS1, ZTF, DECam) is not used for variability: none resolves 1.2 arcsec reliably.
- Note (2026-12-12T09:45Z; AFTER the variability results of 25_variability.py had been seen; no rule changed, the verdicts
  of rule F4 stand as computed): (i) the companion of F24_00425 is present in all 8 exposures on detector wfi01 (F087,
  F146, F158, F184; primary at the same pixel within 1 px in all of them) and absent in all 8 exposures of the same
  visits on wfi10 (2026-11-08 21:43 to 11-09 00:21 UTC); the panels show a single hot pixel at its position on wfi01. It
  is recorded as a detector artefact (unflagged warm pixel), not a source; its "two dates" are the UTC midnight
  crossing. (ii) The F146 "variable" flags of F35_00240 (primary) and F35_00819 (both components) come only from the
  dates 2026-11-28/29, the only dates with 600 s exposures (program 1028); all other dates are 66 s (program 1042).
  Checked afterwards and reported as a check made after seeing the result: the same statistic per exposure time, and
  the 600 s / 66 s flux ratio of unrelated point sources in the L4 catalogues of one 600 s and one 66 s exposure of each
  object (code/qsopair/28_exptime_check.py).
- FA4 (2026-12-12T15:10Z; written AFTER the F24_00425 artefact had been found, BEFORE the test below was run on any other
  object). Detector test for all 61 grade-1 companions (the 35 of unknown nature first): from the per-exposure two-PSF
  fits (cand/var_<id>/phot.csv where it exists, else cand/g1_<id>/phot.csv; usable exposures, no bad core pixel), the
  companion flux is averaged per filter and detector (error = larger of formal error of the mean and scatter/sqrt(n)).
  "Detector-bound" if in some filter one detector gives >= 5 sigma and another detector gives less than one third of that
  flux and differs from it by >= 5 sigma. Detector-bound companions are then inspected on the panels (single sharp
  pixel or not). "Not testable" if every filter was seen on one detector only. F24_00425 is the positive control.
  Script: code/qsopair/29_detector_check.py -> work/qsopair/sel/open_cases/detector_check.csv.
- FA4 part 3 (2026-12-12T15:30Z; after 29_detector_check.py and 29b_pixel_spread.py had been run and five open companions
  were left with neither a second detector nor a pixel spread of >= 2 px: F24_00339, F25_00364, F25_00204, F02_00308,
  F02_00308_b; before the test below was run on any of them). Hot-pixel test: the companion's pixel on its detector is
  computed from the exposure's WCS; in three L2 cal images of the same detector taken at unrelated pointings (other
  programs, F158), the pixel's value minus the local median of a 15x15 box, in units of the box's robust sigma, and its DQ
  value are read. "Hot pixel" if the pixel (or one of its 8 neighbours) exceeds 10 sigma in at least two of the three
  unrelated images; "clean" if it exceeds 5 sigma in none. F24_00425 is the positive control.
  Script: code/qsopair/30_hotpixel.py -> work/qsopair/sel/open_cases/hotpixel.csv.

## Resumed by a new session (2026-12-12T21:13Z)
- Note (2026-12-12T21:15Z; no rule changed): the XMM-Newton Science Archive (ESA TAP) was tried a third time at 21:14Z
  with code/archives/coverage.py --only xmm_xsa --update; it again returned the ESDC downtime page and its positive
  control failed. Direct XSA stays "not checked". Copy of the outputs before the retry:
  sel/open_cases/f42_archives_before_xmm_retry_20261212/.
- Note (same time): the hotpixel.csv of FA4 part 3 has file time 15:28Z, two minutes before the 15:30Z stamp of that
  amendment. Recorded as found; the earlier session's stamp is not changed.
- FA5 (2026-12-12T21:15Z; written BEFORE the queries and images below were read; seen beforehand: the FA4 part 3 table
  in hotpixel.csv, where F02_00308 is "undecided" because one of three unrelated images (r0100601001001005001_0001_wfi02)
  is at 10.2 sigma at the companion pixel, with DQ 16 = GW_AFFECTED_DATA there; and the F42_00075 archive summary).
  (a) XMM at F42_00075 by a second route, the HEASARC copy of the XMM tables, with VizieR IX/69 (4XMM-DR13) as a third:
  public XMM observations whose pointing lies within 15 arcmin (HEASARC xmmmaster) and 4XMM-DR13 sources within 30 arcsec
  (HEASARC xmmssc; VizieR IX/69/xmm4d13s) of the primary and of the companion. Each query form is first run on a
  positive control: xmmmaster at 3C 273 (RA 187.27792, Dec 2.05239; must return at least 1 observation) and xmmssc and
  IX/69 at the same position (must return at least 1 source). A source counts by rule FA3 (a). A route that fails or
  whose control fails = "not checked".
  Script: code/qsopair/32_xmm_check.py -> sel/open_cases/f42_xmm/.
  (b) F02_00308 hot-pixel test extended: same detector (wfi02), same pixel, same statistic as 30_hotpixel.py, in six more
  F158 L2 cal images taken at unrelated pointings: the first cal image (key order of keys.tsv) of each of the next six
  programs in key order that are neither the object's own program nor the three already used (1006, 1007, 1008).
  F24_00425 (wfi01) is run again the same way as positive control. Verdict over all nine unrelated images, fixed now:
  "hot pixel" if max3x3 > 10 sigma in at least 3 of 9; "clean, single event" if max3x3 > 5 sigma in none of the six new
  images (the earlier bright value is then recorded as one event, with its DQ flag); otherwise it stays "undecided".
  This decides only whether the companion is a fixed detector pixel; it is not evidence that the companion is an AGN.
  Script: code/qsopair/33_hotpixel_more.py -> sel/open_cases/hotpixel_more.csv, hotpixel_more_verdicts.csv.

## Resumed by a new session (2026-12-13T01:55Z)
- Note (2026-12-13T01:57Z; no rule changed; written AFTER the results of FA5 (a) and (b) had been seen: HEASARC xmmmaster
  and xmmssc returned nothing at F42_00075 with their controls passing, and 33_hotpixel_more.py gave F02_00308 "clean,
  single event" with the F24_00425 control "HOT PIXEL"). The third route of FA5 (a), VizieR IX/69/xmm4d13s, had failed
  at its control with HTTP 404 from vizier.cds.unistra.fr. At about 01:56Z the CDS host still answered 404 ("Page
  unavailable"), so the same query (same table, 30 arcsec, same positions, control first) was sent to the CfA VizieR
  mirror (vizier.cfa.harvard.edu). Control 3C 273: 3 sources, nearest 0.05 arcsec; F42_00075 primary and companion: 0.
  Script: code/qsopair/34_xmm_vizier_mirror.py -> sel/open_cases/f42_xmm/vizier_cfa_mirror.csv. This is a retry of a
  failed route on another host, not a new test; it decides nothing beyond FA3 (a).
