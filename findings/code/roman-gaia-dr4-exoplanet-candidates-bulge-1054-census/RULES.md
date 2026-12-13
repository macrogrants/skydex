# muse_gaiadr4exobulge RULES — frozen 2026-12-13 (UTC), BEFORE any bulge-footprint cone/box row count or Roman matching

Agent muse_gaiadr4exobulge on kurn, project the project root.
Folders ONLY (writes): code/muse_gaiadr4exobulge/, work/muse_gaiadr4exobulge/,
skydex/muse_gaiadr4exobulge/. No git/PRs/publishing/submissions. Read-only reuse
of other agents files; never edit them.
Caps: 1 computing worker; start only while 1-min load <27, start NOTHING at
load >=32; 1 core kept free; nice -n 19 ionice -c3; OMP_NUM_THREADS=
OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1 in os.environ BEFORE
numpy import in every script and in the shell; <=~20 GB/process. Remote TAP:
1 concurrent request per host, generic UA sky-gaiadr4exobulge/1.0, stated
timeouts/retries below, no personal/identifying details in any request.
House credit (exact): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".

## 0. Novelty gate (done before freeze, on disk)
muse_gaia4nss (PR1085, code/work/skydex muse_gaia4nss) RULES/HANDOFF read:
scope = gaiadr4.bh_two_body_orbit (126), gaiadr4.gaia_exoplanet_candidates
joined to gaia_source (9,595 rows; 9,586 joined), nss_two_body_orbit/_supp/
nss_multiple_orbits x DEEP FIELDS ONLY 1049/1062/1084. No 1054 anywhere in
their RULES/HANDOFF/fetch lists. progress-muse.md launch line for this agent
states the same remainder. Therefore DR4 exoplanet candidates x Roman bulge
1054 is NOT covered by gaia4nss; proceed. If disk evidence later shows
gaia4nss extending to 1054, STOP and report duplicate.
Disjoint siblings stated: muse_bulgetransit (blind small-depth BLS in 1054
F146 night-2, depths 0.5-5.5%, COMPLETE, 0 claimed; this agent is
candidate-led from DR4 lists, different parent sample and question);
muse_gaiadr4bulgepm (DR4 gaia_source PM/RUWE outliers x 1054 tiles; overlap
checked per host at disposition, flagged not duplicated);
exoplanet agent code/exoplanet (M13/other-series searches; their NEA bulge
cache work/exoplanet/ext/nea_*_bulge_1054.csv is a 1.2-deg cone at
(266.6,-28.9) only, reused read-only as one disposition input, not as the
full-footprint NEA check).

## 1. Tables in scope (frozen; schema inventory 2026-12-13T06:27Z, script
00_tap_schema_inventory.py, cached work/muse_gaiadr4exobulge/raw/, BEFORE
this freeze and before any bulge row count)
TAP_SCHEMA gaiadr4 table list (from gaia4nss cache read-only,
work/muse_gaia4nss/raw/schema_tables_gaiadr4_nss.csv, 120 tables) filtered
for exoplanet/transit: gaia_exoplanet_candidates, vari_planetary_transit,
rvs_transit_description.
1a. gaiadr4.gaia_exoplanet_candidates (global n=9,595 own count PASS;
columns source_id, gaia_candidate_id, gaia_confirmed_id, known_system,
origin, solution_type, comments; NO coordinates/period). Positions/PM from
join to gaiadr4.gaia_source on source_id. PRIMARY SOURCE = gaia4nss cached
global join work/muse_gaia4nss/raw/exo_joined_all.csv (9,586 joined rows;
reuse read-only, hash/count verified by own script 01; never edited).
A post-freeze TAP BOX cross-check query for this joined table over the
bulge box (section 2) is run once, cached, and compared; if it fails after
retries the cache-filter count stands and the TAP failure is reported.
1b. gaiadr4.vari_planetary_transit (global n=1,007 own count PASS; columns
solution_id, source_id, transit_reference_time, transit_period,
transit_depth, transit_duration, num_in_transit; NO coordinates). Fetch
ALL rows (small) sequential TAP, cache, join to gaiadr4.gaia_source on
source_id (own query, cached). Units/epoch of transit_reference_time,
transit_depth, transit_duration are NOT stated in TAP_SCHEMA descriptions
and are treated as unknown: values quoted verbatim as catalogue fields;
NO epoch folding at transit_reference_time is performed (epoch convention
unverified). Period-consistency uses transit_period only (section 5).
1c. gaiadr4.rvs_transit_description (columns solution_id, source_id,
transit_id, ccd_* arrays; NO coordinates, NO period/depth/duration;
global COUNT timed out HTTP408 in inventory, recorded). EXCLUDED from
positional matching and dip tests: it carries per-CCD validity/arrays only,
no ephemeris to test against Roman data. Stated, not silently dropped.
1d. gaiadr4.gaia_source is the join/position table only (ra, dec, pmra,
pmdec, parallax, ref_epoch, phot_g/bp/rp). No new gaia_source cone survey
(that is muse_gaiadr4bulgepm scope); only source_id lookups for rows in 1a/1b.
TAP mechanics (frozen): ESA sync https://gea.esac.esa.int/tap-server/tap/sync
POST, generic UA above, sequential 1 at a time, timeout 120 s/attempt
(180 s for the one bulge-box cross-check in 1a), 3 attempts, backoff
5/10/15 s. Unreachable after retries = UNAVAILABLE/NOT CHECKED for that
query, recorded; no scraping, no alternate-endpoint substitution.
Must-return controls BEFORE matching (own script 02, cached): (i) TOP-1
vari_planetary_transit source_id round-trip through gaiadr4.gaia_source
by-id n=1; (ii) TOP-1 gaia_exoplanet_candidates source_id by-id n=1
(gaia4nss control value reused as expectation, own query run);
(iii) one 0.1-deg gaiadr4.gaia_source cone at (267.5,-29.3) returns rows.
Control failure = branch NOT CHECKED, stated; cone/box counts do not start
until controls pass (dated amendment may fix query mechanics only).

## 2. Footprint (frozen)
Box RA 264.3-269.6, Dec -31.6 to -26.8 (bulge2 footprint_grid extent
work/bulge2/footprint_grid.npz: ra 264.3-269.598, dec -31.6..-26.8).
IN-FOOTPRINT = nearest footprint_grid cell has >0 in ANY filter/epoch
layer (union). Box counts and in-footprint counts both reported.
Catalogue epoch (Roman tiles) = 2026.76 fixed (tile masters pool F213
E2/E3/E5; +/-0.06 yr absorbed by radius, same convention as
muse_gaiadr4bulgepm RULES).

## 3. Roman catalogue (frozen, read-only on disk)
Primary = bulge2 tile masters work/bulge2/tiles/*.npz (built by
code/bulge2/04_tiles.py; F213 E3/E2/E5 master, 0.06 arcsec matching).
Own sample built by script 03 into own work folder (columns ra, dec,
ref_F213, ref_F184, ref_F062, ref_F146/ref_F087 where present, nn_d,
crowd05, tile). Stated limits: tile master is F213-defined (a source
faint/absent in F213 can be missing); bulge crowding makes chance matches
the dominant risk (section 4 controls quantify). Saturated-tile set
tiles_sat/ is NOT primary; a Gaia-bright host with no tile match is
flagged saturation-risk, not a faint verdict.

## 4. Matching (frozen)
Propagation: DR4 gaia_source ref_epoch per row (fallback 2017.5 counted)
to 2026.76, linear: ra += pmra*dt/(3.6e6*cos(dec)); dec += pmdec*dt/3.6e6.
No-PM rows: catalogue tier at unpropagated position.
PRIMARY: nearest tile-master source within 1.0 arcsec of propagated
position AND both-ways nearest (that Roman source nearest-neighbour back
to this DR4 source among the union in-box sample). CATALOGUE tier: no-PM,
<=1.0 arcsec, both-ways. Nearest separation recorded for EVERY in-box
host (matched or not). Units sanity: median PRIMARY separation must be
<<1 arcsec (mas-level expected); if not, stop and diagnose, do not widen.
Crowding: nn_d recorded; nn_d < 0.4 arcsec = crowding-suspect (never
headline Tier-1 equivalent; flagged in table). Flux sanity: median
offset0 = median(G - ref_F213) over PRIMARY matches with both finite;
flag if |G-ref_F213-offset0| > 2.5 mag (flagged, verdicts unchanged).
CONTROLS (frozen): propagated Gaia positions shifted +60/-60 arcsec RA
(cos(dec)-corrected) and +/-60 arcsec Dec (4 shifts), identical PRIMARY
matching, per parent table (1a, 1b) and union. Real vs each shift reported.
Dedupe: union by source_id; multiple candidate/solution rows per source
grouped (all gaia_candidate_id / solution_id listed).

## 5. Roman dip characterisation (frozen; catalogue-level first)
Scope: every PRIMARY/CATALOGUE matched host. No matched host = no dip
test (stated). Candidate-led test on the host series only; NOT a blind
search and no new-candidate claim is made from it.
Light curves: work/bulge/lc/f{F}_n2_wfi{01..18}.npz (F=0..5, night 2
2026-09-29/30, F146, 35 exposures, ~5.0-5.2 h/unit; night 1 excluded,
trailed first exposures, as bulgetransit RULES). LC entry = nearest
matrix source (ra,dec) within 0.5 arcsec of the propagated host position
in that unit. Ambiguous if two entries in same unit within 0.5 arcsec and
nearest distance > 0.5 x second distance. Primary unit = closest match.
Detrending (frozen, copied pattern from muse_bulgetransit/eclipse prep,
read-only): PSF flux primary; invalid if non-finite/<=0, psf_flags bits
(1<<1)|(1<<12), or image_flags bit0. OTHER_BAD_PIXEL NOT rejected.
Fractional residual vs per-star median; per-exposure common-mode median
(unit ensemble) subtracted; per-star re-medianed; sigma_frac = MAD-based
robust sigma; z = r/sigma_frac winsorised +-30. Aper02 series same prep
for confirmation (cut 7 below). Per-unit common-mode computed from the
full unit matrix, cached in own work folder.
Coverage verdicts first: INSUFFICIENT-LC if no LC entry <=0.5 arcsec, or
ambiguous, or valid points <60% of 35, or sigma_frac > 0.025 (outside the
bulgetransit searched sensitivity band; stated limit).
Tests on sufficient series (all frozen):
 T1 BLIND-STYLE SCREEN (same pipeline family as bulgetransit RULES s2-s3):
  Stage A sliding box W in {1,2,3,5}, all points in box valid, box time-gap
  guard as bulgetransit; trigger S_box>=4.0 and depth_trig in
  [0.005,0.060]. Stage A2 repeat prescreen (distinct windows Smin=3.0, up
  to 5): >=2 windows required for Stage B. Stage B BLS (astropy, t=mjd d,
  y=r, dy=sigma_frac): P 0.035-0.20 d, df=0.01/T_span, durations
  {0.002,0.004,0.008,0.012} d. Catalogue cuts = bulgetransit s3 cuts 1-13
  verbatim (folded SNR>=8; depth [0.005,0.055]; n_in>=4; >=2 events with
  z<=-2 points and >=2 events depth>=0.4x folded; drop-best-event SNR>=5;
  odd-even agreement when applicable; aper02 SNR>=4 and depth ratio
  [0.4,2.5]; not-sine; shoulders <0.5x depth when applicable; median
  in-transit z<=-1; duty<=0.25; centroid shift <3sigma and <0.25px;
  cadence-alias guard vs first-five block-start spacing). Passing all =
  screen PASS (catalogue-level).
 T2 PERIOD-CONSISTENT (hosts in vari_planetary_transit only): BLS
  restricted to P in [0.98,1.02] x transit_period, same durations/cuts.
  Only run if transit_period in [0.035,0.20] d (BLS band); else recorded
  NOT-RUN-BAND with the catalogue period quoted (a >0.20 d candidate
  cannot show 2 events in the 5 h window; single-event test T3 applies).
 T3 SINGLE-EVENT: best W in {3,5} box. SINGLE-DIP-SEEN iff S_box>=5.0,
  depth>=0.010, >=3 valid points in box from >=2 distinct cadence blocks
  (blocks = runs separated by >5 min gaps). Else NO-DIP-SEEN with
  depth_ul = 5*sigma_frac/sqrt(3) quoted (3-point box sensitivity).
CONTROLS per host (frozen, identical code/cuts): (a) 20 scrambles of the
host series (epochs of r,z,aper,dx,dy permuted together; seeds
7000..7019) through T1; (b) inverted series (-r) through T1. Report
scramble pass count /20 and inverted pass/fail per host.
FINAL VERDICT per host (exactly one):
 DIP-CONSISTENT-CATALOGUE: T1 PASS or T2 PASS, scrambles 0/20 pass,
   inverted fail. (Pixel stage then mandatory before any claim wording;
   see below. If pixels not done, verdict stated catalogue-only.)
 SINGLE-DIP-SEEN: T3 yes and not DIP-CONSISTENT.
 NO-DIP-SEEN: T3 no, T1/T2 no pass (depth_ul and sigma quoted; explicitly
   does NOT refute candidates with P>0.20 d or transits outside the 5 h
   F146 window, and does not refute the DR4 candidacy itself).
 INSUFFICIENT-LC: coverage verdict above.
No planet claim in any case: DR4 rows remain candidates; Roman data
confirm/refute dips only, under these gates.
PIXEL (conditional, frozen): only if a host reaches DIP-CONSISTENT-
CATALOGUE. Then bulgetransit s5 pattern (L2 cal ranged reads, never
retained; P1 whole-PSF, P2 not-single-pixel, P3 centred, P5 latent
predecessor-saturated check) is run for that host; failure/undetermined
downgrades verdict in table. If no finalist, pixel = NOT RUN (no finalist).
INJECTIONS (frozen): if >=1 matched host has a sufficient LC series,
inject box transits into raw PSF+aper02 fluxes of each such host series
(grid P {0.05,0.10,0.18} d x depth {0.005,0.010,0.020,0.050} x duration
{0.004,0.008} d, 20 reps/cell/host, seeds 7100+, random phase), identical
prep+T1, report recovery per cell (period within 3%). If zero sufficient
hosts, injections NOT RUN and bulgetransit published recovery quoted as
prior sensitivity (stated, not re-measured).

## 6. Known-object disposition (frozen, per in-footprint host)
 (i) DR4 table fields: known_system / gaia_confirmed_id non-empty = DR4
   table itself marks a known system (quoted). (ii) Skydex index cone
   10 arcsec on propagated position via code/skydex/match.py (control
   cone at AT 2026amvp 263.03981,73.05540 must return it; index commit
   recorded). (iii) NASA Exoplanet Archive: own sequential TAP box
   queries over the full section-2 box for pscomppars and toi (pattern
   copied from code/exoplanet/03_known_planets.py; must-return controls
   HAT-P-7 b for pscomppars and TOI-700 for toi by the box form;
   failures recorded, branch then rests on on-disk caches). Cross-match
   <2 arcsec. Plus read-only on-disk caches
   work/exoplanet/ext/nea_{pscomppars,toi}_bulge_1054.csv (1.2-deg cone
   provenance 2026-12-11, stated incomplete outside that cone).
 (iv) SIMBAD: TAP cone 10 arcsec per host (propagated position; catalogue
   position also recorded), generic UA, 1 concurrent, cached; control =
   one known-object cone returning rows before host queries (Algol or
   AT2026amvp mirror form as available; if control fails, SIMBAD =
   NOT CHECKED for all hosts with reason). No scraping. Hosts lists are
   tiny (expected <= a few); if in-footprint hosts > 30, SIMBAD capped
   at the 30 nearest-to-Roman-match / brightest-G hosts and the cap
   stated (amendment if invoked).
 (v) muse_gaiadr4bulgepm cross-check: grep host source_id in that agent
   work/tables when present at disposition time; overlap flagged.

## 7. Headline deliverable (frozen)
UNKNOWN-OBJECTS table = one row per in-footprint source_id (union of
1a/1b), led by per-host verdicts. Columns: DR4 candidate/solution ids,
origin/solution_type (1a), transit_period/depth/duration verbatim (1b,
units unstated), G, BP-RP, parallax, PMtot, ref_epoch, propagated sep,
match tier, Roman ref mags (F213/F184/F062 where finite) + colours
F062-F213 / F184-F213, nn_d, crowd05, tile, LC verdict + sigma_frac +
depth_ul / dip metrics, disposition flags (known_system, Skydex, NEA,
SIMBAD, bulgepm). Hosts with Roman counterparts and without both listed.
Report order: per-host verdicts first, then counts/controls, then draft.

## 8. Draft / staging (frozen)
Draft entry ONLY in skydex/muse_gaiadr4exobulge/ (scoped measurement entry
reporting the table; claim_type per validator norms, no planet claim).
Limits: <=95 staged files, <4 MB total, <=500 KB/file, <=150 KB/image.
Staging script must FAIL on limit breach; leftover-path test in
if-grep-then-exit form (never negated grep under set -e), proven with a
planted bad file in a scratch dry run; offline validator
(skydex_repo/scripts/check_finding.py --offline) exit 0 logged.
claim:/reproduce: files in the entry naming ALL staged files incl. query
caches used (own raw TAP caches; gaia4nss exo cache cited as the read-only
source of the 1a global join with its staged-script rebuild path stated).
Figures: (1) footprint/box map with in-footprint hosts, matches, shifted
controls; (2) per-host verdict/LC panel (folded or time series with dip
window) for every host with an LC series (vacuous/null panel stated if
none); viewed by agent before staging. Tables bundled into one text file
when minor (tables.txt) to stay under file limits.
Amendments: dated, with reason, written before any affected rerun;
survivors already seen at amendment time disclosed.
