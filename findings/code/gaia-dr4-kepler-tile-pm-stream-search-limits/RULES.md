# muse_gaiadr4kepstreams RULES — frozen 2026-12-14, BEFORE any strip ranking

Written 2026-12-14 (kurn date at freeze ~09:45 UTC) before any linear-strip
maximum, PM-bin strip score, or candidate list from this agent. Machine/task
gates: 1 computing worker; start a worker only while 1-min load <40, never
at >=48 (rechecked per launch); nice -n 19 ionice -c3; thread vars =1 set
before numpy import in every script and shell; folders ONLY
code/muse_gaiadr4kepstreams/, work/muse_gaiadr4kepstreams/,
skydex/muse_gaiadr4kepstreams/. No git/PRs/submissions; no Mac compute
(scripts run and are written on kurn; only small figure PNGs are copied
off kurn to be viewed). Read-only reuse of other agents' caches.

## Novelty / dedup gate (done on disk 2026-12-14 before freeze; PASSED)
- Own folders code/work/skydex/muse_gaiadr4kepstreams did not exist; wave-12
  muse_kepstreams folders also absent on disk (ls: no such directory).
- Skydex index work/skydex_index/findings.csv: the only stream entry is
  roman-commissioning-stellar-stream-search-limits (1049/1062/1084), i.e.
  muse_streams — Roman L3 spatial strips, no PM, no Kepler tile. No
  Kepler-tile DR4 stream entry exists in the index.
- muse_streams (read RULES+HANDOFF on kurn): spatial-only linear overdensities
  in deep fields 1049/1062/1084; no proper motions, no 1087. Distinct.
- muse_movinggroups (read RULES+HANDOFF): compact DBSCAN groups in
  (pos/300", PM/4) on Roman bulk catalogues (COSMOS pm bulk + Kepler Roman
  second-pass 8,342, >=20 mas/yr); groups are compact (300" linking), not
  elongated strips, and the sample is Roman-PS1 PMs, not Gaia DR4 PMs over
  the full tile. Our remainder: elongated (2-4 deg) PM-coherent strips in
  the Gaia DR4 Kepler-tile bulk. Distinct; dedupe by position/PM anyway.
- muse_kepgaia4new: DR4-new vs DR3 match existence x1087 (no strip search).
  muse_keppmroman: Roman-only 25-d slopes x1087 (no Gaia PM bulk, no strips).
  muse_kepnss4/kepxp4/kepvar4/kepalert4x/gaiadr4kepqso/gaiadr4tdekepler:
  NSS/XP/variable/alert/QSO/TDE scopes, no PM-stream strip search.
  work/pm Kepler PS1-Roman batch (PR875): individual movers, not streams.
- Verdict: no Kepler-tile Gaia-DR4 linear PM-stream product exists on disk.
  Proceed. If a candidate is found it is still checked against all above.

## Prior exposure declared (before freeze)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail, and the
RULES/HANDOFF files above; file inventories and row-count audits already on
disk (kepgaia4new merged cache 9,427,974 rows, its cones capped at 50,000;
kepxp4 cones refetched with MAXREC, up to 170,927 rows/cone, 13,852,142
lines over 314 overlapping cones; Roman sample_1087 30,750 rows). No strip
score, PM-bin map of strips, or candidate had been computed by this agent.

## Data (frozen, read-only caches)
- Gaia DR4 cache: work/muse_kepxp4/gaia/cone_*.csv (314 cones = pm tile
  cones work/pm/kepler1087/cones.csv, r=0.5 deg, columns source_id, ra, dec,
  ref_epoch, parallax(+err), pmra(+err), pmdec(+err), phot_g/bp/rp, bp_rp,
  ruwe), merged here read-only, deduped by source_id (first occurrence).
  The kepgaia4new merged gaia4_1087.csv is NOT used as primary because its
  per-cone fetches were capped at 50,000 rows (its own log); kepxp4 cones
  were refetched uncapped (their A1). Per-cone row counts and any cone at
  exactly 50,000 rows are audited in step 00 and reported.
- Canaries (own, ESA TAP gaiadr4.gaia_source, sequential, generic UA
  sky-gaiadr4kepstreams/1.0, timeout 180 s, max 3 attempts/cone with
  5/10/15 s back-off, >=0.5 s spacing), run in step 00 before ranking:
  (i) Sirius cone RA101.287 Dec-16.716 r=0.1 deg must return >0 rows;
  (ii) 2-arcsec round-trip on a returned Sirius source_id must return it;
  (iii) spot-check: COUNT(*) in cone 45 centre r=0.5 deg must agree with
  the cached cone_045 row count within 2%. Canary (i)/(ii) failure =>
  STOP, ranking NOT CHECKED. Spot mismatch >2% => cone-45 neighbourhood
  (sources nearest cone centre 45) excluded from headline and flagged.
  No bulk re-query is planned; cache is reused read-only.
- Roman cross-check cache: work/muse_kepgaia4new/sample_1087.parquet
  (30,750 sources, F146<=20, >=3 detections, median epoch 2026.83) and
  pm Kepler lists under work/pm/kepler1087/products/ for dedupe flags.

## Sample (frozen cuts, applied per row before merge dedupe)
Finite ra/dec/pmra/pmdec/pmra_error/pmdec_error/phot_g_mean_mag;
12.0 <= phot_g_mean_mag <= 20.0; pmra_error in (0,1.0] and pmdec_error in
(0,1.0] mas/yr; ruwe <=1.4 when finite (non-finite ruwe dropped, counted);
total PM mu=hypot(pmra,pmdec) >=2.0 mas/yr; PM S/N
sqrt((pmra/pmra_error)^2+(pmdec/pmdec_error)^2) >=8. No parallax cut,
no image_flags (Gaia-side). Counts at each cut reported. This is the
"bulk" sample; no Roman match is required to enter it.

## Footprint and coordinates (frozen)
Tile centre = median of cones.csv centres. Tangent plane degrees:
x=((ra-ra0+180)%360-180)*cos(dec0), y=dec-dec0. Grid for strip search:
bin 0.1 deg, u,v in [-10,10) deg (200x200) per angle. Footprint coverage
per window from the all-sample occupancy image (>0 sample stars per
0.1-deg bin) in the same rotated frame; positions are unchanged by PM
controls, so coverage is computed once and reused.

## Strip + PM-bin search (frozen; identical for real and every control)
- PM bins: centres pmra_c, pmdec_c in {-32,-30,...,+32} mas/yr step 2,
  box width 4 mas/yr ([c-2,c+2) per axis). Bins with <250 sample stars
  are skipped (counted). Each star enters up to 4 overlapping bins.
- Angles theta = 0,15,...,165 deg; u=x cosT + y sinT, v=-x sinT + y cosT.
- Lengths L = 2, 4 deg; widths W = 0.2, 0.4 deg (full width).
  Windows stepped by 1 grid bin (0.1 deg) in u and v.
- For each (PM bin, theta, L, W): N = sample stars in strip with PM in
  box (integral image on the 0.1-deg grid). Sideband background mu =
  mean of the two adjacent parallel strips (same L, W, u-window) at
  v-W and v+W, from the same integral image (density-matched locally:
  sidebands are within 0.4 deg of the strip and share its latitude/
  density gradient and any cone-density step). Windows accepted only if
  occupancy coverage >=0.90 in main strip and >=0.80 in each sideband,
  and mu>=5. Score S=(N-mu)/sqrt(max(mu,1)); N, mu recorded.
- Per configuration the top 5 windows by S (S>=6) are retained; all
  configuration maxima are recorded (for controls and positive control).
- Global peak list (real only): retained windows sorted by S descending;
  non-maximum suppression rejects a window if an accepted peak has
  angle within 20 deg AND centre separation <1.0 deg AND PM-centre
  separation <6 mas/yr. Suppressed peaks with S>=6.5 (cap 100 by S) go
  to member QC (Section: gates). Nominal S is NOT significance:
  significance is calibrated only against the control maxima (below).

## Frozen candidate gates (ALL must pass; applied after member QC;
## no gate loosened after seeing survivors)
A suppressed real peak is a stream candidate (claim-eligible, pending
Roman/SIMBAD/Skydex vetting) iff ALL of:
  S>=8.0; N>=30; N-mu>=25; N/mu>=1.35; coverage as above;
  S strictly greater than the maximum S over ALL PM-shuffled controls
  (global, all configurations; Section Controls);
  member along-track span >=0.65*L; largest along-track gap <=0.40*L;
  fraction of members in the middle third of the strip >=0.18;
  per-axis PM robust scatter (1.4826*MAD) <=2.5 mas/yr;
  elongation: RMS along-track >=3 * RMS across-track of members.
Peaks failing any gate are diagnostics only, listed with reasons, never
drafted as streams. No stream claim beyond these gates.

## Controls (frozen; identical search code/grid/bins)
- C-PMshuffle x5 (primary): PM vector pairs permuted among stars within
  1deg x1deg tangent-plane strata (positions, hence spatial density and
  every coverage mask, preserved exactly; destroys position<->PM
  correlation locally). Seeds 20261214+k, k=0..4. Strata with <10 stars
  keep their PMs (counted). Record global max S and per-configuration
  maxima per realisation.
- Sideband mu (above) is the per-window density-matched expectation.
- Positive control: known Kepler-tile clusters NGC 6791
  (290.44,+47.35), NGC 6811 (292.59,+46.25), NGC 6819 (294.28,+38.53)
  (SIMBAD names to be confirmed in checks): report S/N of the
  configuration maxima within 0.3 deg of each centre in the PM bin of
  its members. Compact clusters are expected to fail span/elongation
  stream gates; their role is pipeline sensitivity, not stream evidence.

## Injections (frozen plan; sensitivity only)
Into PM-shuffle seed 20261214+0 catalogue simultaneously inject 12
synthetic streams (centres >5 deg apart, inside tile, coverage>=0.9):
L=3 deg uniform along-track, cross-track Gaussian sigma=0.06 deg,
N_inj = 30, 60, 120 (4 each), PM centre = a search-grid PM centre drawn
from an existing star's PM (rounded to grid), PM Gaussian sigma
1.2 mas/yr/axis. One identical search rerun on the injected catalogue.
Recovery = a retained peak (before control-max gate) with S>=8,
perpendicular centre offset <0.2 deg, angle within 20 deg, along-track
centre offset <1.5 deg, PM centre within 3 mas/yr of truth. Report
recovery fraction per N_inj. Injections never widen a claim.

## Roman cross-check (frozen; only for gate-passing candidates)
Propagate candidate members with finite PM from ref_epoch (default
2017.5) to Roman field epoch 2026.83; match to sample_1087 within
1.5 arcsec. Checkable subset: phot_g<=19.5. roman_frac =
matched/checkable. Shifted control: +60 arcsec in RA (cos dec applied),
identical matching, frac_shift. Claim-eligible requires roman_frac>=0.30,
roman_frac>frac_shift, and >=5 matches; otherwise demoted to diagnostic
(reason stated). Also reported per candidate: fraction of members on pm
Kepler lists (kepler_candidates/kepler_confirmed_all, <=2 arcsec after
propagating member PMs to Roman epoch), median n_detections of matched
Roman sources. Sample_1087 requires >=3 Roman detections, so a match is
multi-detection catalogue evidence; no L2 pixel download is planned and
the latent/predecessor test is inapplicable to Gaia-catalogue strips
(stated in entry). If no candidate passes the strip gates, Roman
cross-checks are run on the top-3 diagnostic peaks for reporting only.

## SIMBAD / Skydex (frozen; for gate-passing candidates, and top-3
## diagnostics if none pass)
- Skydex: rebuild-free read of existing index via code/skydex/match.py
  cones (record index VERSION) at candidate centre and both endpoints,
  radius 60 arcsec; plus findings.csv text search for stream/cluster
  entries in the tile. Matches flagged, never re-claimed.
- SIMBAD: Harvard mirror TAP sync
  https://simbad.harvard.edu/simbad/sim-tap/sync, generic UA, read-only.
  Must-return canary first (cone on NGC 6791 must return the cluster);
  canary failure => SIMBAD NOT CHECKED with reason. Cones: centre radius
  max(0.5 deg, L/4) capped 1.5 deg, endpoints 0.2 deg. Object types
  globular/open cluster, stream, dwarf galaxy, galaxy cluster within the
  segment => flagged known, not new. Query date recorded.

## Figures (frozen plan; every figure viewed before drafting)
Fig1 sky map: tangent-plane sample density (or footprint) with top-peak
strips overlaid (candidates highlighted if any). Fig2 real vs control
global maxima S by configuration/realisation. Fig3 injection recovery
vs N_inj and/or PM plane of top-peak members vs bulk. PNG <=150 KB each
(convert to webp only if needed for staging).

## Draft rule (frozen)
Draft in skydex/muse_gaiadr4kepstreams/ either (a) for gate-passing,
Roman-passing, SIMBAD/Skydex-unrefuted candidates, or (b) otherwise a
scoped limits/search entry stating sample, statistic, real vs control
maxima, injection sensitivity, coverage/truncation caveats, Roman and
catalogue checks, and that no stream passes the frozen gates. Either
way: claim:/reproduce: (every staged file named)/images.figure complete;
house credit EXACTLY
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Staging script skydex/muse_gaiadr4kepstreams/stage_muse_gaiadr4kepstreams.sh:
leftover-path test as `if grep ...; then exit 1; fi` proven by a planted
bad file in a scratch dry run; scratch dry-run into a copy of skydex_repo
under work/muse_gaiadr4kepstreams/scratch_stage/ (deleted after);
offline validator scripts/check_finding.py --offline exit 0; limits
<=95 files, <4 MB total, <=500 KB/file, <=150 KB/image, staging script
fails if exceeded; short_description <=120 chars.

## Amendments
- A1, 2026-12-14 ~09:52 UTC (mechanics only; before any ranking; seen:
  first canary response was an HTTP-200 TAP error text that the CSV
  parser rejected, and run_all.sh without set -e continued past the
  failed step): (i) canary queries now require the expected CSV header
  token in the first 500 chars before acceptance (same check as
  muse_kepgaia4new), retries/back-off unchanged; (ii) run_all.sh uses
  set -e so a failed step aborts the chain. Sample cuts, search grid,
  gates, controls and all thresholds unchanged.

- A2, 2026-12-14 ~09:55 UTC (mechanics/provenance only; before any
  ranking; seen: this agent's own ESA TAP canaries failed all attempts
  with back-off, returning HTTP 200 HTML titled "Gaia ESA Archive --
  Temporarily unavailable" (verified by curl headers/title), i.e. the
  TAP service is down today): no bulk re-query was ever planned (cached
  cones only), so step 00 now proceeds only if the on-disk predecessor
  canaries for this exact cache pass (work/muse_kepxp4/
  canary_verdict.txt = PASS with 2-arcsec round-trip hit; muse_
  kepgaia4new/dr4cones.out Sirius CONTROL PASS), verified read-only and
  recorded in audit.json. The live canary failure and the cone-45
  COUNT(*) spot-check are recorded as NOT CHECKED (spot-check NOT
  performed; cone-45 not excluded on that basis; uncapped-cache claim
  rests on kepxp4's MAXREC refetch audit and per-cone counts here).
  Sample cuts, search, gates, controls unchanged. If ESA TAP recovers,
  canaries will be rerun and the outcome appended to audit/HANDOFF
  without altering any result.

- A3, 2026-12-14 ~10:05 UTC (mechanics only; before any injection
  search; seen: 03_inject placed only 6 of 12 streams in 10,000 tries
  and exited, chain aborted correctly): centre separation relaxed
  5.0 -> 3.5 deg and centre box |x|,|y|<=5.5 -> 6.5 deg (5 deg packing
  of 12 centres in an 11x11 deg box is infeasible; L=3 deg strips at
  >=3.5 deg centre separation remain effectively non-overlapping for
  the frozen recovery tolerances). Injection counts, geometry, PM
  dispersions, recovery definition and all gates unchanged.

- A4, 2026-12-14 ~10:20 UTC (vetting diagnostic + canary mechanics;
  after QC, before entry drafting; seen:
  5 peaks pass the strip gates but are bulk-filled strips
  (N=5,883-38,841 in the two central PM bins), the frozen Roman gate
  fails all of them (roman_frac~0), and the SIMBAD canary cone at
  r=0.3 deg returned rows without the cluster name in its first 2000):
  (i) SIMBAD canary cone radius 0.3 -> 0.08 deg (mechanics; candidate
  cones had not yet been run); (ii) added vetting diagnostic
  04b_samewindow.py: for each gate-passing peak, the score recomputed
  at the SAME window in the five PM-shuffled catalogues, the
  PM-independent total-star density ratio (strip vs sidebands), and a
  Roman-sample completeness audit (sample_1087 is a >=3-detection
  sparse subset, 30,750 sources vs 6.1M Gaia bulk stars, so the frozen
  roman_frac>=0.30 gate is disclosed as miscalibrated and recorded as
  FAILED, not loosened). The same-window diagnostic can only demote a
  peak (refuted if a same-window shuffle score reaches the real
  score); it cannot promote any peak. All frozen gates/thresholds
  unchanged.

- A5, 2026-12-14 ~10:35 UTC (reference-coordinate correction +
  vetting; seen: SIMBAD name query returns NGC 6791 (OpC) at
  RA 290.22083, Dec +37.77806, i.e. the frozen positive-control
  coordinate (290.44,+47.35) in this file was wrong by 10 deg in Dec,
  and the southern gate-passing peaks (ranks 1-7) sit on that cluster;
  the r=0.08 deg SIMBAD canary cone at the wrong position returned
  only field objects, hence "canary failed"): positive-control centre
  for NGC 6791 corrected to the SIMBAD position in 02_peaks_qc.py and
  the 04_checks.py canary cone moved to the same position; cluster
  otype filter extended to OpC/GlC spellings. Controls/gates/search
  unchanged. The coincidence of the southern peaks with the known
  cluster is recorded as a vetting outcome (known object, not new),
  not as a gate change.

(none further at relaunch; dated amendments only below, mechanics only,
with what had been seen and reason. Thresholds/gates above are never
loosened.)
