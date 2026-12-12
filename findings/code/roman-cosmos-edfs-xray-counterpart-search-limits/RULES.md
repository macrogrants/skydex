# muse_xray — RULES (frozen 2026-12-12, before any Roman matching)

Search: Roman counterparts of archival X-ray sources in COSMOS (program 1049)
and Euclid Deep Field South / EDFS (program 1062): matched, unmatched, and
variable-across-epochs sources. Wave 3, NEW. Folders only:
code/muse_xray/, work/muse_xray/, skydex/muse_xray/. No git/PRs/submissions.

## 1. Archival X-ray catalogues — verification before naming (2026-12-12)

External catalogues ONLY via read-only TAP (VizieR / NED / SIMBAD Harvard
mirrors), generic User-Agent, no personal details, <=4 concurrent per host,
a must-return control query per service before trusting any empty result.

Verification attempts 2026-12-12 (script outputs preserved in work logs /
HANDOFF):
- VizieR TAP https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync : TIMEOUT on
  TAP_SCHEMA control (35 s, 90 s, 120 s, 60 s capabilities). Alternatives tried:
  vizier.cds.unistra.fr/viz-bin/tap/sync (404), cdsarc.cds.unistra.fr/tap/sync
  (404), vizier.cfa.harvard.edu various TAP paths (404), tapvizier.u-strasbg.fr
  (timeout), vizier.harvard.edu (DNS fail).
  => Chandra COSMOS Legacy, XMM-COSMOS, eFEDS/eRASS-class survey catalogue
  tables via VizieR TAP: NOT CHECKED / UNREACHABLE on 2026-12-12. No web
  scraping substituted. One retry was to be made at the end; result appended
  as a dated amendment if it differs.
- SIMBAD Harvard TAP https://simbad.harvard.edu/simbad/sim-tap/sync : VERIFIED.
  Control SELECT main_id,ra,dec,otype FROM basic WHERE main_id='M 31' returned
  M 31 row (200). COSMOS 1-deg cone otype counts returned (X=366 in r=1deg);
  EDFS 1-deg cone returned (X=5). X-otype sample in COSMOS returned XMMC /
  [CMC2016] / 1RXS named sources.
  => PRIMARY X-ray source list: SIMBAD `basic` rows with otype='X'
  (SIMBAD "X-ray source") inside the Roman footprints (Section 2).
  HONEST LIMIT: SIMBAD is a compilation, not the Chandra/XMM survey
  catalogues; it carries no X-ray fluxes here and is incomplete relative to
  those surveys (in particular faint Chandra COSMOS sources without a
  SIMBAD X entry are absent). All match fractions are fractions of the
  SIMBAD X list, NOT of the full archival surveys.
- NED TAP https://ned.ipac.caltech.edu/tap/sync table NEDTAP.objdir : VERIFIED
  for small cones. Control cone at M31 (r=0.05 deg) returned 2XMM rows (200).
  Large COSMOS cone GROUP BY timed out at NED's 60 s sync limit (recorded,
  not treated as empty).
  => NED used ONLY for classification cones (Section 5), not as the primary
  source list (its blank-type rows are dominated by WISEA etc.).

## 2. Roman footprints (method stated before use)

Per program, from data/index/exposures_<prog>.csv (ra_ref, dec_ref, roll_ref
per exposure): footprint = union over exposures of a square of half-side
0.265 deg (WFI field ~0.53x0.53 deg, 0.28 deg^2) centred on (ra_ref,dec_ref),
rotated by roll_ref. This is an approximation: it ignores detector gaps,
dither pattern details within the index rows, and partial overlaps, so it
slightly OVERCOVERS (chip gaps counted as covered). Area computed on a
0.005-deg grid over the bounding box. SIMBAD query box = footprint bounding
box expanded by 0.5 deg; sources then filtered by the exact square-union
test. Both fields done; COSMOS first is not a stopping point.

## 3. Match radius (frozen)

Primary radius R1 = 3.0 arcsec. Justification: Chandra positions ~0.5-1 arcsec,
XMM (XMMC) ~1-3 arcsec; SIMBAD X positions are catalogue positions without
per-source errors in `basic` used here. Roman L4/L3 catalogue density in these
deep fields is of order 10^5-10^6 rows per square degree pooled over
filters/visits (measured at run time), so a 3-arcsec disc expects of order
0.5-3% chance rows per X-ray position per filter pool — small but nonzero,
hence shifted controls (Section 6). Secondary annulus 3-10 arcsec reported
separately (low confidence; ROSAT 1RXS-named sources have ~10-30 arcsec
errors and are flagged by name, their 3-10 arcsec candidates are NOT counted
in the primary matched total). Separations computed with cos(dec) scaling
(checked on a known pair: M31 control coordinates).

## 4. Roman source cuts (frozen) — cached work/highz/cat read-only

Roman rows from work/highz/cat/{1049,1062}/*.parquet (merged per sky cell,
columns include ra, dec, psf_flux/err, kron_flux, det_significance,
is_extended, semimajor/semiminor, image_flags, visit, filt) with
meta_0.csv giving per-visit/filter t_mean and exptime.
Counterpart cut (primary): det_significance >= 5 AND psf_flux > 0 AND
psf_flux/psf_flux_err >= 3. image_flags / OTHER_BAD_PIXEL is NOT a cut
(lesson in AGENTS_COMMON.md: it removed real transients); flags are recorded.
Rows are deduplicated by (filter, round(ra*3600/2), round(dec*3600/2)) keeping
highest det_significance, because pooled cells repeat sources across visits.
Colours from psf_flux (AB = 31.4 - 2.5log10(flux)): 1049 has F062+F158 only;
1062 has F062,F087,F106,F129,F158,F184 (as present). Extended flag/size from
is_extended, semimajor.

## 5. Classification of matches (frozen)

For each primary match: Roman nearest row per filter (magnitudes, colours,
is_extended, semimajor), separation, and SIMBAD cone (3 arcsec, Harvard TAP)
+ NED cone (3 arcsec => widen to 5 arcsec if empty, recorded) classification
of the Roman position: known AGN/QSO/Seyfert (SIMBAD otype AGN,QSO,Sy1,Sy2,
BLL,LIN...), galaxy (G,rG,EmG...), star (*,PM*,WD*...), or none. The X-ray
source's own SIMBAD main_id/otype is recorded. Classes: "known AGN-like"
(SIMBAD/NED AGN class or X-ray source with galaxy counterpart), "host-galaxy
counterpart" (extended Roman row / SIMBAD galaxy), "stellar" (point-like,
SIMBAD star), "unclassified counterpart". Multi-epoch variability: per-filter
per-visit psf_flux from the pooled rows (visit -> t_mean from meta_0.csv);
variable iff >=2 visits in same filter and max-min > 0.5 mag AND > 3 sigma
(propagated flux errors). Epochs present are stated per field from meta;
if a field/filter has <2 visits, variability = not testable (stated).

## 6. Controls (frozen)

Shifted-position matches: X-ray positions shifted by (+40,0),(-40,0),(0,+40),
(0,-40) arcsec (30-60 arcsec range), same footprint filter (shifted position
must lie in footprint), same radius and Roman cuts. Report real vs shifted
counts per field; excess = real - mean(shifted). Separation distribution of
real matches reported vs shifted.

## 7. Unmatched X-ray sources (frozen)

(i) Roman catalogue presence within 10 arcsec and 30 arcsec in the pooled
rows WITHOUT the primary S/N cut (any det_significance row): class
"faint/offset counterpart candidate" if a row <=10 arcsec, else
"no catalogue counterpart <=10 arcsec" (with nearest-row distance recorded).
Limits stated: pooled L4 rows are detection-threshold limited; absence
<=10 arcsec does not prove absence of flux below threshold.
(ii) Forced aperture at the X-ray position from L3 coadds for a SUBSET only:
up to 5 unmatched sources per field, the ones nearest a cached/downloadable
L3 coadd cell; download via code/s3util.py read-only, measure simple aperture
flux, delete the file after use. If L3 access/measurement proves infeasible
in-wave, record NOT CHECKED with the reason instead of substituting anything.

## 8. Roman-only red/variable near X-ray positions (frozen)

For X-ray positions (matched or 3-10 arcsec annulus), flag Roman counterparts
that are red (1049: F062-F158 > 1.5 mag; 1062: F062-F158 > 1.5 mag where both
present) or variable per Section 5. These are reported as a flagged subset,
not a new search.

## 9. Skydex novelty, latent, credit (frozen)

Before any novelty claim: Skydex index via code/skydex/match.py only
(never queried by web). Latent-image test: INAPPLICABLE to multi-visit
catalogue sources — matched Roman rows are pooled multi-filter/multi-visit
catalogue detections at archival X-ray positions, not single-date claims;
stated per claim in any draft. Any claimed novel subset requires pixel
checks (L3/L2 cutouts) before drafting. Draft (if any) in skydex/muse_xray/
with staging script (proven planted test, scratch dry-run, offline
validator, <=95 files / <4 MB, leftover-path test as `if grep...; then
exit 1; fi`), default credit per AGENTS_COMMON.md unless coordinator states
otherwise. Otherwise a scoped matching-statistics/limits draft only if the
coordinator wants it; the numbers stand in work/muse_xray/ regardless.

## 10. Machine rules

Max 2 computing workers; check 1-min load < 26 before EVERY launch (gate
launcher, no blind batches); nice -n 19 ionice -c3; thread vars =1 set before
numpy import; <=~20 GB per process; keep 1 core free on kurn.

Amendments: dated lines appended below with reason and what had been seen.
(none yet)

## Amendment A1 — 2026-12-12 (before any Roman matching; after step-01 footprint check)
Reason: data/index/exposures_<prog>.csv pointings span far less than the
cached catalogue cells (1049 exposures ra 150.03-150.44 vs meta cell centres
149.65-150.84; 1062 exposures ra 58.61-59.22 vs cells 58.06-59.79), i.e. the
exposure index is an incomplete subset for these mosaics. What had been seen
at amendment time: only SIMBAD catalogue-verification queries and the
exposure-square footprint areas (1049 0.663, 1062 0.556 deg^2, both
UNDERestimates); no Roman-X-ray matching had been run.
Change: primary footprint = union of sky-cell squares centred on meta
(ra_c,dec_c) per unique cell in work/highz/cat/<prog>/meta_0.csv, side from
the median x/y step in each projection (0.0733 deg), axis-aligned
approximation. SIMBAD box query = meta bounding box expanded 0.2 deg.
Exposure-square inclusion retained as a secondary flag. Area from a
0.005-deg grid over the square union (overcovers only projection overlaps).

## Amendment A2 — 2026-12-12 (catalogue verification, after matching began; no Roman survivors affected)
Final VizieR TAP retry (TAP_SCHEMA control, 90 s) timed out again: VizieR
catalogue tables remain NOT CHECKED. NED TAP box/prefix queries for the EDFS
field ('2XMM%', '1RXS%' with RaDec box) timed out at NED's 60 s sync limit in
both cases: recorded FAILED, not empty. SIMBAD X-otype remains the X-ray list.
## Amendment A3 — 2026-12-12 (method clarification, recorded after row-level counts)
Row-level match counts (any pooled row within 3 arcsec) are inflated by
duplicated rows across visits/filters/cells (1049: 73 row-level vs 72
deduplicated). Primary reported counts are the DEDUPLICATED source-level
counts of 03b (unique Roman source per filter on a 1-arcsec grid), which is
the frozen cut applied at source level. Row-level numbers are retained in
work outputs for transparency, not used in conclusions.
Forced-aperture subset (Section 7): DONE for 1 source (XMMC 10804, nearest
in-coverage unmatched; L3 F158 coadd cell 149p03x38y42 visit 2002 downloaded
2026-12-12, measured, deleted). No central source (see summary).
