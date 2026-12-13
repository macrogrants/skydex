# muse_radiocounter - RULES (frozen 2026-12-13, before any field matching)

Search: radio-counterpart census in the Roman deep fields program 1062 (EDFS,
dec ~ -49.5) and program 1084 (PFAC, dec ~ +73), using cached Roman L4
sky-cell catalogues in work/highz/cat/<prog>/ (read-only).
Wave-11 NEW. Folders only: code/muse_radiocounter/, work/muse_radiocounter/,
skydex/muse_radiocounter/. No git/PRs/publishing/reports by agent.
Cap: 1 computing worker, nice -n 19 ionice -c3, thread vars =1 before
numpy import, launch gate 1-min load <27, <=4 concurrent requests to any
non-Roman host (we use 1 at a time), read-only public queries, generic UA
"muse-radiocounter/1.0", no personal details in any request.

## 0. Novelty (checked first, 2026-12-13)
- PR761 muse_xray (roman-cosmos-edfs-xray-counterpart-search-limits) is the
  X-ray analogue in programs 1049/1062: SIMBAD otype-X sources matched to
  Roman. This task is the radio analogue (VLASS/FIRST-class) in 1062/1084.
  Distinct external catalogue (radio vs X-ray), distinct second field (1084).
  NOT a duplicate. Method boundary adopted from PR761: deduplicated
  source-level Roman counts are primary; row-level counts are transparency
  only; VizieR TAP host timed out there - here the VizieR ASU (asu-tsv)
  mirror path copied from code/qsopair/catq.py is tested by canaries below.
- code/qsopair and agy/bh_agn_offset queried VLASS/FIRST/RACS cones as
  ancillary AGN-parent/known-object lists for other searches; neither is a
  radio-counterpart census of the 1062/1084 Roman catalogues with shifted
  controls and mag/colour fractions. Their on-disk tables are read as
  cross-checks only, not as the primary input (primary = fresh logged
  queries below; if fresh queries fail, on-disk tables are the stated pivot).
- Skydex index: match.py check on field centres / program ids is run in
  script 05 before drafting; no radiocounter entry existed at folder
  creation (2026-12-13).

## 1. External radio catalogues - canaries FIRST (all 2026-12-13 UTC)
Service paths copied from existing project helpers (qsopair catq.py VizieR
ASU mirrors; agy CASDA TAP for RACS). VizieR TAP (tapvizier.../TAPVizieR/tap)
was unreachable during muse_xray and is NOT used here; the ASU asu-tsv cone
service is the VizieR route tested here.

- FIRST VIII/92/first14 via vizier.cfa.harvard.edu/viz-bin/asu-tsv:
  VERIFIED. Canary cone at 3C 273 (187.27792,+2.05239, r=0.05deg) returned
  3 rows; nearest FIRST J122906.7+020308 at 0.62 arcsec (Fpeak 35558 mJy).
  Numeric columns _RAJ2000/_DEJ2000 are used (RAJ2000 is sexagesimal text).
- VLASS J/ApJS/255/30/comp (VLASS QL Ep.1 CIRADA) same ASU route: VERIFIED
  for moderate sources. Canary at the on-disk qsopair F34 component
  VLASS1QLCIR J172150.04+730234.9 (260.45851919,+73.04303722) returned that
  exact component (sep 0.0, QualFlag 0, MainSample 1, DupFlag 1).
  FAILED-BRIGHT canaries recorded, not treated as empty sky: cones at
  3C 273 and 3C 286 (r=0.05deg) returned 0 rows on 2026-12-13 - the QL
  component table evidently excludes/handles Jy-level sources. Therefore
  VLASS completeness at the bright (Jy) end is NOT claimed from this table;
  bright-end statements are limited to the tabulated range actually fetched.
- RACS-low AS110.racs_dr1_sources_galacticcut_v2021_08_v02 via CASDA TAP
  (casda.csiro.au/casda_vo_tools/tap/sync): VERIFIED. Canary cone at
  Pictor A (79.867,-45.767, r=0.2deg) returned the 48 Jy source
  RACS-DR1 J051931.4-454552 at 35.8 arcsec (total 48332 mJy, maj_axis
  125 arcsec): formal e_ra/e_dec ~0.5-0.7 arcsec but an extended-source
  centroid offset of tens of arcsec - hence the RACS annulus in Sec.3.
  EDFS-centre cone (58.90,-49.24, r=0.5deg) canary returned 50 rows (TOP 50).
  An earlier PKS 1934-638 canary attempt (00_canary.py) returned only a
  26 mJy row 176 arcsec away (coordinates/source handling suspect) and is
  recorded FAILED in the log; Pictor A replaces it.
- SIMBAD Harvard TAP (simbad.harvard.edu/simbad/sim-tap/sync): VERIFIED,
  M31 canary returns a row. Used only for classification cones (Sec.6).
- NED TAP: used only for classification cones if SIMBAD route works per
  query; failures recorded as FAILED, never as empty.

Coverage (stated before fetching): VLASS QL covers dec > about -40 deg and
FIRST covers dec > about -2 deg, so neither is expected in the 1062 EDFS
footprint (dec -49.9..-48.8). A null VLASS/FIRST result in 1062 is a
coverage statement, not an astrophysical limit. RACS-low (888 MHz, ASKAP)
covers the southern sky including 1062 and is the FIRST/VLASS-class
southern radio list for that field; it does not cover dec +73 (1084).
RACS-mid and LoTSS are NOT added (scope frozen here to keep one southern
and the two named northern lists); their absence is a stated limit.

## 2. Roman footprints and sources (frozen, method as muse_xray A1)
Primary footprint per program = union of sky-cell squares centred on
(ra_c,dec_c) per unique cell in work/highz/cat/<prog>/meta_0.csv, side =
median cell step in each projection (computed at run time, expected
~0.0733 deg), axis-aligned approximation (slightly overcovers gaps).
1062: 351 cells, 6 filters (F062,F087,F106,F129,F158,F184),
2026-09-29 and 2026-10-11. 1084: 470 cells, filters F087,F106,F129,F158,
F184 (NO F062 in the cached catalogue), 2026-10-01..2026-12-01.
Radio cone queries use the footprint bounding box centre with radius =
half diagonal of the box + 0.1 deg, then the cell-union test selects
in-footprint radio sources. Radio positions are J2000 catalogue positions;
Galactic/extragalactic radio sources have negligible proper motion between
catalogue epoch and 2026, so no propagation is applied (stated: PM
negligible; any high-PM Galactic radio star would be an exception class,
flagged only via SIMBAD star classification).

Roman primary source cut (frozen, as muse_xray): det_significance>=5 AND
psf_flux>0 AND psf_flux/psf_flux_err>=3. image_flags NOT a cut (recorded).
Deduplication per filter on a 1-arcsec grid (median ra/dec/flux), because
pooled cells repeat sources across visits. AB mag = 31.4-2.5log10(psf_flux nJy).

## 3. Radio clean cuts and match radii (frozen, per catalogue)
- VLASS primary list: QualFlag==0 AND MainSample==1 AND Fpeak>0.
  DupFlag recorded, NOT cut (the verified canary component has DupFlag=1).
  Primary radius R=2.0 arcsec. Justification: VLASS QL astrometry is
  ~0.5 arcsec (systematic floor; per-source e_RAJ2000/e_DEJ2000 in the
  table are formal ~0.05-0.2 arcsec and are recorded but not used alone),
  so 2 arcsec is ~4x the systematic. Annulus 2-5 arcsec reported separately.
- FIRST primary list: p(S)<0.05 AND Fpeak>0 (p(S) is the sidelobe
  probability in the catalogue). Primary radius R=3.0 arcsec.
  Justification: FIRST beam 5.4 arcsec; catalogue positions are typically
  within ~1 arcsec (bright) to ~2-3 arcsec (faint, low S/N), so 3 arcsec
  is about the catalogue astrometric envelope. Annulus 3-6 arcsec separate.
- RACS-low primary list (1062 only): total_flux_source>0 AND peak_flux>0.
  Primary radius R=5.0 arcsec for compact matches. Justification: formal
  centroid errors ~0.5-1.5 arcsec at RACS-low S/N with a ~25 arcsec beam,
  so 5 arcsec is a few-sigma compact-source radius; extended sources can
  sit tens of arcsec away (Pictor A canary), hence annulus 5-20 arcsec
  reported separately and NEVER counted in the primary fraction.
Separations use cos(dec) scaling (unit-vector chord in code, checked on
the canary pairs above).

## 4. Radio-start census (frozen)
For each clean in-footprint radio source: nearest deduplicated Roman
source (any filter), separation, per-filter Roman magnitudes/colours/
is_extended/semimajor, and matched flag at the catalogue primary radius.
Report per field x catalogue: N radio, N matched primary, sep histogram
(<=1,1-2,2-3,annulus), and matched fraction in radio flux bins
(VLASS Ftot: <1,1-3,3-10,>10 mJy; FIRST Fint: <3,3-10,>10 mJy;
RACS total: <5,5-20,>20 mJy). Flux bins are frozen here before fetching.

## 5. Roman-start counterpart fractions (frozen)
Denominator: deduplicated F158 Roman sources in the footprint passing the
primary cut (F158 present in both fields). A denominator source is
"radio-matched" if a clean radio source (any catalogue applicable to that
field) lies within that catalogue primary radius.
Fractions reported vs: (a) F158 AB mag bins <22,22-24,24-25,25-26,26-27,>=27;
(b) colour bins <0.5,0.5-1.0,1.0-1.5,1.5-2.5,>2.5 mag where the colour
filter source exists within 1.5 arcsec - 1062 colour = F062-F158,
1084 colour = F106-F158 (no F062 cached for 1084; stated, not substituted);
(c) type proxy: F158 is_extended (max over dedup rows) and semimajor.
Unmatched-colour sources are counted in the mag bins, excluded (counted
separately) from colour bins.

## 6. Controls (frozen)
Shifted radio positions: (+30,0),(-30,0),(0,+30),(0,-30),(+60,0),(-60,0),
(0,+60),(0,-60) arcsec (RA shifts scaled by 1/cos(dec)), same footprint
filter, same radii and Roman cuts. Report false-match rates per radio
flux bin (radio-start) and per Roman mag bin (Roman-start), real vs
shifted mean/range. Excess = real - mean(shifted). No claim from a bin
whose shifted range covers the real count.

## 7. Bright matches - disposition (frozen)
Bright = top flux bin of Sec.4 (VLASS Ftot>10 mJy; FIRST Fint>10 mJy;
RACS total>20 mJy) AND primary-radius matched. For every bright match:
SIMBAD cone (3 arcsec VLASS/FIRST, 5 arcsec RACS) + NED cone (same radii)
at the Roman position; failures recorded FAILED with date.
Classes: known-AGN/QSO-like (SIMBAD AGN/QSO/Sy*/BLL or NED AGN/QSO type),
galaxy host (SIMBAD G/rG/EmG or NED galaxy), star (SIMBAD star otypes),
radio-source-itself (nearest SIMBAD object is the radio source), or
uncatalogued (no SIMBAD/NED object in cone). "Uncatalogued" means no
catalogue object in cone - it is NOT a new radio source claim (no new
radio sources are claimed anywhere in this work).

## 8. Pixel checks for highlighted (frozen)
Highlighted = bright primary matches classed uncatalogued, plus the 3
brightest primary matches per field/catalogue (cap 8 cutouts total).
Pixel check via L3 coadd cell for the position (download via
code/s3util.py read-only, measure, delete after use; method copied from
muse_xray forced-aperture subset): record central source presence/aperture
vs background and save a small PNG stamp per highlighted target. If L3
access proves infeasible in-wave, record NOT CHECKED with reason.
Latent (persistence) test: INAPPLICABLE to catalogue-matched multi-visit
sources (no single-date claim rests on a pixel stamp; stamps are checks
on already-matched catalogue sources) - stated in the draft. If a
highlighted stamp rests on a single visit, the predecessor-exposure test
is required before highlighting; otherwise it is dropped to NOT CHECKED.

## 9. Novelty, draft, credit (frozen)
Skydex index via code/skydex/match.py only (field centres + program ids,
10 arcsec / program queries in script 05). Draft census entry in
skydex/muse_radiocounter/ with staging script proving: scratch dry-run,
planted-bad-file test (if grep...; then exit 1; fi form), <=95 files and
<4 MB total, <500 KB/file, <150 KB/image, short_description <=120 chars,
offline validator (skydex_repo/scripts/check_finding.py) no hard failures.
House credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products". These names appear
only in the draft, never in external requests.
Claim type: census/measurement with limits (null-result style if no
excess survives controls). No new radio source claims.

## 10. Machine rules
1 worker; gate load<27 checked before each launch; nice/ionice; thread
vars=1 set before numpy import in every script; <=1 concurrent external
request; query log with UTC dates, hosts, canaries and failures preserved
in work/muse_radiocounter/ (failures = "not checked", never empty-sky).

Amendments: dated lines appended below with reason and what had been seen.
(none at freeze time)

## Amendment A1 - 2026-12-13 (before any Roman matching; after canaries + first field fetches)
Seen so far: canary results (Sec.1), raw field fetch counts (1062 VLASS 0 /
FIRST 0 in 0.89deg cone; 1084 VLASS 778 raw in 1.32deg cone, FIRST 0 raw),
and a FAILED RACS-low single-cone fetch (CASDA VOTable error, likely the
extra error columns e_total_flux_source/e_peak_flux/posang/min_axis do not
exist in that table; the agy-project column list is used instead).
Changes, none of which use any Roman-match outcome:
(a) 1084 footprint test replaces the ra/dec square with an angular test:
a point is in-footprint if its great-circle distance to the nearest
meta cell centre is <=0.055 deg (half-diagonal of a 0.0733deg sky cell
plus margin). Reason: 1084 cells come from four near-pole tangent
projections (259p76/261p72/270p72/270p76); ra/dec squares with a single
side (median dec step 0.146deg) misrepresent them. 1062 keeps the square
test (equatorial grid, side 0.0733deg). Area recomputed on the same grid.
(b) RACS-low 1062 fetch: agy column list only
(source_name,ra,e_ra,dec,e_dec,total_flux_source,peak_flux,maj_axis),
fetched as a grid of 0.3deg cones over the bbox (sequential, 1 request
at a time), deduplicated by source_name; single-cone failure recorded.
(c) FIRST dec-limit probe: cones at dec 65/68/70 (ra 150.2) are queried
and logged to bound the empty dec~73 result (62deg cone is already known
to return rows). FIRST results in 1084 are reported as fetched, with the
probe outcome stated; no extrapolation beyond the fetched cone.
