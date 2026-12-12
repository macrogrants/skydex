# muse_compactgal — ultra-compact dwarfs / compact elliptical candidates: FROZEN RULES

Written 2026-12-12 11:34 UTC, BEFORE any candidate (individual source, colour, or cutout) was looked at.
What had been looked at at writing time: AGENTS_COMMON.md; progress.md §§2,3,7; progress-muse.md;
work/dwarfgal/HANDOFF.md (boundary: that search is low-surface-brightness diffuse dwarfs, e.g.
Roman J034248.2-473222, PR 619, and the 1061 object Roman J033137.9-522330, PR 658 — large,
diffuse, Re arcsec-scale; this search is the opposite size regime: resolved-but-compact);
README.md; catalogue SCHEMAS only (column names) of work/highz/master, work/highz/cat raw
cells, and work/muse_clusters/cat merged tables; code/highz/04_master.py and sizelib.py
definitions (r50 = weighted-mean `fluxfrac_radius_50`, fwhm = weighted-mean catalogue
`fwhm`, ext = weighted-mean `is_extended`, f2/f4 = inverse-variance mean aper02/aper04 flux,
all per filter, over per-visit L3 coadd catalogues). No source-level colour, size, or
candidate list had been examined. Any later change is a dated amendment at the bottom
stating what had already been seen.

Resource amendment noted: 2026-12-12 user/coordinator raised this agent's cap from
1 to a maximum of 2 computing workers (load<26 gate per launch, 1 core free on kurn,
nice -n 19 ionice -c3, thread vars =1 before numpy, <=~20 GB/process). Own folders
only: code/muse_compactgal/, work/muse_compactgal/, skydex/muse_compactgal/.

## 1. Science target and honest scope
Ultra-compact dwarfs (UCDs: half-light radii ~10-100 pc, luminous star-cluster /
stripped-nucleus regime) and compact ellipticals (cEs: Re ~100-1000 pc, old red
populations) would appear in Roman deep fields as sources that are (a) measurably
resolved compared with the stellar PSF, (b) still compact (well below normal-galaxy
sizes at the same apparent magnitude), and (c) red (old population). NO distances are
available for field sources, so NO physical size (pc) can be claimed. Candidates are
defined honestly as APPARENT-size + colour + luminosity candidates, class tentative:
"compact-galaxy candidate" means only that the apparent profile is resolved-but-compact
and the colour is red; UCD vs cE vs globular cluster vs foreground star cannot be
separated without a distance. In the 1061 field the distance IS known for cluster
members (Abell 3128, z=0.060141 per work/dwarfgal/C1061/ned_redshifts.txt): there a
physical-size proxy at that distance can be stated for sources plausibly at the
cluster distance, labelled as conditional on membership.

Distinct from: dwarfgal (LSB diffuse dwarfs, Re ~3 arcsec, surface-brightness selected —
the opposite size cut), wave-1 muse_clusters (red-sequence OVERDENSITIES; here single
compact sources, no overdensity requirement), muse_redcompact (extremely red POINT
sources — here resolved sources are required, point sources in the colour box are a
control, not candidates), muse_gc (GC clustering around NGC 1433 — here no host galaxy
required; GCs are a contaminant class to flag via catalogues).

## 2. Parent sample (frozen)
Per-visit L3 sky-cell L4 catalogues, linked per cell exactly as code/highz/04_master.py
(copied into code/muse_compactgal/03_build_master.py with only the output path changed):
seeds aper02 S/N>=5, linked 3 px, per-filter inverse-variance f2/f4, weighted r50/fwhm/ext.
- 1062 (EDFS): reuse work/highz/master/1062_*.parquet (read-only).
- 1084 (PFAC): reuse work/highz/master/1084_*.parquet (read-only).
- 1049 (COSMOS, F062+F158 only): build with the copied script from work/highz/cat/1049
  (read-only input) into work/muse_compactgal/master/.
- 1061 (Abell 3128 field): build with the copied script from
  work/muse_clusters/catraw/1061 (read-only input; fetched by the clusters agent from
  the same public bucket) into work/muse_compactgal/master/. If that build fails,
  1061 is reported NOT SEARCHED with the reason; it is never silently dropped.
De-duplicate master sources within 1.5 arcsec across cells (brightest F158 first),
as in muse_clusters amendment A1 — overlapping cells otherwise double-count.
Filters per field (from catalogue availability, stated before selection):
1062: F062 F087 F106 F129 F158 F184. 1084: F087 F106 F129 F158 F184 (F062 via 1088
merge in highz master is NOT used unless present in the master files).
1049: F062 F158. 1061: as present in catraw (expected F062, F146/F158 family — the
script records what exists; colour rule below has a stated fallback).

## 3. Size calibration — star locus (frozen procedure, measured before candidate cuts)
Per program and filter, the STAR locus is measured from bright point-like catalogue
sources only: ext_f158 < 0.10, S/N(f2_f158) >= 20, 18 <= m158_ap <= 22 (m_ap defined
in §4). For these, record median and MAD-based sigma (1.4826*MAD) of r50_f158 and
fwhm_f158. This uses no candidate colour information. The GALAXY locus (ext_f158>0.9,
same S/N range) is recorded for context. Roman WFI pixel is 0.11 arcsec; the F158 PSF
FWHM is ~0.15-0.2 arcsec, so a point source should have r50 ~0.07-0.12 arcsec — the
measured locus, not this expectation, sets the thresholds below.

## 4. Magnitudes
m_ap(F) = 31.4 - 2.5*log10(f2_F) using aper02 (r=0.2 arcsec) flux, UNCORRECTED for
encircled energy (a point-source EE correction of ~0.5 mag in F158 would apply to
stars but not equally to resolved sources; colours from the same aperture in two
filters are far less biased than absolute magnitudes). All magnitudes/colours below
are m_ap unless stated. Colours are differences of m_ap.

## 5. Frozen candidate definition (ALL must hold; applied identically per field)
Parent quality:
- Q1: f2_f158 > 0, S/N_f158 = f2/e2 >= 8.
- Q2: repeated detection: nsn5_f158 >= 2 (catalogued at S/N>=5 in >=2 visit coadds)
  OR ndet_f158 >= 2 with detections on >=2 distinct dates (t1_f158 - t0_f158 > 1 day).
  (Deep-field sources rest on a multi-visit coadd/stack, not one exposure; see §8.)
- Q3: 18.5 <= m158_ap <= 25.0.
Size (resolved-but-compact), in F158:
- S1: r50_f158 > star_med_r50 + 4*sigma_r50 (resolved vs stars, per field) AND
  r50_f158 <= 0.45 arcsec (compact vs normal galaxies).
- S2: fwhm_f158 > star_med_fwhm + 4*sigma_fwhm AND fwhm_f158 <= 0.80 arcsec.
- S3: ext_f158 >= 0.34 (catalogue classified the source extended in a substantial
  weighted fraction of detections).
- S4 (diagnostic, not a hard cut at frozen stage): concentration q = f4_f158/f2_f158
  and the sizelib-style exponential half-light radius re(q) are recorded for every
  passer; a passer with re(q) > 0.60 arcsec is reclassified "normal galaxy" at the
  pixel stage regardless of S1-S3.
Colour (red, old population), requiring the partner filter(s) detected at S/N>=3 in f2:
- C1 (1062, 1084): m106 - m158 >= 0.40 AND m158 - m184 <= 1.00.
- C1 (1049): m062 - m158 >= 0.90 (only two filters exist; see limits note).
- C1 (1061): if F062 and F158 both present use the 1049 rule; elif F106 present use
  the 1062 rule; else F146-F158 >= 0.15 with m158-m184<=1.0 if F184 present.
  The branch taken is recorded; no branch is chosen after seeing survivors.
- C2 (diagnostic only): F062-F158 (1062), F129-F158, F087-F106 recorded; extremely
  red point-source colours (m062-m158 > 2.5) flag possible dusty/redcompact overlap
  but do not by themselves reject (a cE at z~1 can be that red in F062-F158).
Environment: NO environment requirement (field cEs/UCDs are legitimate targets).
Environment is a recorded diagnostic: distance to the nearest wave-1 cluster
candidate centre and, in 1061, to Abell 3128 centre, and whether within 120 arcsec
of either. It never promotes or rejects a candidate at this stage.

## 6. Controls (frozen, same thresholds, counts reported per field)
- K1 colour-shuffled: permute the colour-partner fluxes (hence colours) among the
  Q-passing parent sample (seed 20261212), re-apply C1 only (size/mag cuts unchanged):
  expected count if colour carries no information at the compact sizes.
- K2 size-shuffled: permute (r50_f158, fwhm_f158, ext_f158) jointly among Q-passing
  sources within 1-mag bins, re-apply S1-S3+colour: expected count if size carries
  no information at these colours/magnitudes.
- K3 star-locus box: count sources passing Q+colour with size in the STAR box
  (r50 <= star_med+2sigma AND ext<0.1): the point-source population in the same
  colour/mag box — the contaminant reservoir the size cut must beat; reported as a
  rate, not a candidate count.
- K4 known-object control: positions of catalogued globular clusters / UCDs /
  compact ellipticals fed through the same definition where they fall in a field
  (SIMBAD cone results, §7) — recovery (or not) of knowns is reported. Must-return
  TAP controls are run on every query path (§7) before any empty result is trusted.

## 7. Known-object checks (frozen)
Skydex index first: code/skydex/match.py per candidate (and --program per field).
SIMBAD TAP via the Harvard mirror (https://simbad.harvard.edu/simbad/sim-tap/sync,
the endpoint previous agents found working) and NED TAP, read-only, generic
User-Agent, query dates recorded. Cones: 5 arcsec for the candidate itself
(same-object: GC/UCD/cE/galaxy/star classifications), 120 arcsec for clusters/hosts.
Object-type keywords of interest: GlobCl (?), UCD*, CldG/ClG (cluster), G (galaxy),
* (star). Control query that MUST return rows before results are used: a cone on
Abell 3128 centre (1061) and on a known COSMOS cluster position (1049); if a path
returns nothing for the control it is recorded NOT CHECKED. Known UCDs/cEs/GCs that
match a passer are flagged "known — not claimed as new".

## 8. Pixel verification (frozen criteria; ALL catalogue passers are pixel-checked)
L3 per-visit coadd cutouts are downloaded only for passer cells (via the public
bucket; deleted after rendering, retained footprint <20 GB). For each passer, using
the F158 coadd of its cell (and the colour-partner filter where a second check is
needed):
- P1 resolved profile: radial growth (flux in r=0.4 vs r=0.2 arcsec apertures on the
  pixels, sky from a 2-4 arcsec annulus) exceeds that of >=5 same-detector (same cell
  visit coadd) bright catalogue stars of comparable magnitude by >3 sigma of the
  star scatter, OR is visually broader than every comparison star stamp.
- P2 no diffraction-spike alignment: the elongation position angle (from catalogue
  ellipticity is not in master; judged on the stamp) is not aligned with the
  detector spike directions toward a bright star within 30 arcsec, and no bright
  star (m158_ap < 19 within 30 arcsec) whose spike crosses the source.
- P3 no blend: no catalogue source within 1.0 arcsec (other than the passer itself)
  and the stamp shows a single centred profile; a neighbour within 0.5-1.0 arcsec
  that contributes to the width reclassifies the passer "blend/artefact".
- P4 not a normal galaxy: stamp half-light extent <= ~0.5 arcsec (profile falls to
  sky by r~1 arcsec); visibly extended spiral/irregular/merger morphology ->
  "normal galaxy".
Classification per passer (frozen labels): star/GC-like (unresolved at pixel level),
compact-galaxy candidate (P1-P4 pass), normal galaxy, artefact (blend/spike/edge).
Only "compact-galaxy candidate" pixel passers with no known-object match (§7) and no
Skydex match are draft-worthy.
Latent-image applicability: passers rest on >=2 visit coadds / >=2 dates (Q2), i.e.
multi-visit coadd sources, NOT single-visit sources; the AGENTS_COMMON latent test
applies to single-date/single-visit claims. For each passer the number of distinct
detection dates and visit coadds is recorded; if any passer turns out to rest on a
single date, the predecessor-exposure latent test (code/transients2/21_latent_check.py
method) is run on it before any claim, and the outcome stated.

## 9. Deliverable rule (frozen)
If >=1 passer passes ALL of §5 + §8 (compact-galaxy candidate) with no known/Skydex
match: draft a Skydex entry (or batch entry) in skydex/muse_compactgal/ with default
three-name credit, staging script with the `if grep ...; then exit 1; fi` leftover-path
test proven by a planted bad file in a scratch dry run, offline validator, staged
limits <=95 files / <4 MB. Per candidate the latent applicability statement (§8) and
the conditional physical-size proxy (1061 only) are stated.
If none pass: draft a scoped limits/search entry ONLY as coordinator decides; the
agent prepares the limits numbers either way. Coordinator decides publication.

## 10. Injections (frozen design, catalogue+pixel level where feasible)
Inject synthetic compact sources into the catalogue stage: take real Q-passing star
rows and broaden them? No — honest catalogue-level injection: for a grid of true
r50 (0.10, 0.15, 0.25, 0.40 arcsec) and m158 (21, 23, 24.5), estimate recovery by
measuring, from the real parent sample, the fraction of sources in each (mag,
colour-box) bin whose measured r50/fwhm/ext pass §5 as a function of measured r50 —
i.e. report the selection function in measured-size space, and state plainly that
pixel-level injection through the L4 extraction (which would need L2 reprocessing)
was NOT done. The star-locus width (sigma_r50 vs magnitude) is reported so the
resolved-size sensitivity limit is quantitative. This is a stated limitation, not
a hidden one.

## Amendments
### A1 — 2026-12-12 11:41 UTC (AFTER seeing aggregate calibration statistics and v1 COUNTS only; no individual candidate, colour, or cutout had been examined; v1 outputs kept as *_v1)
Seen at aggregate level: (i) v1 star-locus calibration used one global
median/sigma per field: the catalogue `fwhm` for stars is strongly
magnitude-dependent (worked example, program 1049 ext<0.1 stars: median fwhm
0.528 arcsec at m18-19 falling to 0.239 at m24-25, while r50 stays ~0.13 and
q=f4/f2 stays ~1.33), so the global fwhm_lo exceeded the 0.80 arcsec upper
bound and S2 was impossible in 1062/1084/1061 (0 candidates there by
construction, controls also 0 — uninformative). (ii) v1 passed 6,041 sources
in 1049 against colour-shuffled control counts 3,817-3,917 and size-shuffled
5,044, i.e. no excess; aggregate bins show the flood is faint (m_ap>23)
sources at r50 0.30-0.45 arcsec — normal faint galaxies plus inflated faint
size scatter. (iii) 1061 yields n_Q=0 because each sky cell has exactly one
F158 visit coadd (ncov max = 1), so the >=2-visit clause can never pass there.
(iv) Star-locus r50/q scatter is tight (sigma_r50 ~0.003-0.006, sigma_q
~0.01-0.03) at m18-23 but grows rapidly at m>23.
Fixes (v2 thresholds below REPLACE §5 S1-S3/Q2/Q3; §3 calibration replaces
the single global locus with magnitude-binned loci; colours §5 C1 unchanged):
- Calibration: per program, per 1-mag bin (18-19 ... 24-25), from sources
  passing Q (repeated-detection clause as amended) with ext_f158<0.10 and
  S/N>=8: median/sigma of r50_f158 and q_f158=f4_f158/f2_f158. Bins with
  n<50 inherit the nearest lower populated bin's stats. Galaxy locus
  (ext>0.9) recorded per bin for context.
- Q2 amended: (nsn5_f158>=2) OR (ndet_f158>=2 AND date span >1 d) OR
  (single-visit cells: detected at S/N>=5 in >=3 distinct filters,
  nsn5 summed over filters >=3) — the third clause exists for 1061-type
  fields and flags the source single-date (latent test required, §8).
- Q3 amended: 19.0 <= m158_ap <= 24.5 (the m>24.5 bin, where the star locus
  itself becomes unstable in 1062, is out of scope and stated as a limit).
- S1: r50_lo(bin) < r50_f158 <= 0.30 arcsec, where r50_lo = star median +
  4*sigma in the source's magnitude bin. (Upper bound tightened from 0.45:
  the galaxy-locus median r50 at m21-24 is 0.35-0.46 arcsec, so 0.30 targets
  the barely-resolved compact tail; larger compact ellipticals at low z are
  knowingly excluded — stated sensitivity limit.)
- S2 REPLACED: fwhm hard cut dropped (magnitude-dependent catalogue moment,
  see (i) above; fwhm remains a recorded diagnostic). New concentration cut:
  q_lo(bin) < q_f158 <= 2.45, q_lo = star median + 4*sigma_q per bin.
  (2.45 corresponds, via code/highz/sizelib.py F158 exponential+PSF fractions
  times the point-source EE ratio 0.813/0.618=1.315, to Re ~0.30 arcsec:
  Re=0.15->q 1.80, 0.20->2.05, 0.30->2.45. Consistent with the r50 bound.)
- S3: ext_f158 >= 0.50 (was 0.34).
- S4 unchanged (re(q) diagnostic at pixel stage).
Controls K1-K3 unchanged in design, recomputed under v2 (K3 star box now
uses the per-bin locus). v1 counts are reported in the final report as the
failed first version.

### A2 — 2026-12-12 11:47 UTC (AFTER seeing v2 aggregate counts only; no individual candidate row, position, or cutout examined)
Seen: v2 (field population, no environment requirement) gives 21,783
candidates (1062: 3,104 vs colour-shuffle 1,927-1,961 and size-shuffle 2,517;
1084: 5,865 vs 3,151-3,308 and 3,740; 1049: 10,051 vs 10,171-10,290 and
10,140 — no excess at all in 1049; 1061: 2,763 vs 2,189-2,211 and 2,562).
Diagnosis: the red + barely-resolved box in a deep field is dominated by
ordinary small ellipticals at unknown redshift; without a distance, an
isolated source in this box cannot be called a UCD/cE candidate over a
normal galaxy. UCDs and cEs are, however, physically associated with massive
hosts / clusters (stripped nuclei and compact satellites), which IS testable
without distances via angular proximity.
Fix: an ENVIRONMENTREQUIREMENT is added on top of the v2 catalogue cuts
(field-only sources are counted and reported as searched-not-claimed).
A v2 passer becomes a candidate for pixel verification iff at least one holds:
- E1 cluster association: within 180 arcsec of a wave-1 muse_clusters real
  candidate centre (work/muse_clusters/results/candidates3_<prog>.csv,
  mode=real) in the same program; or, in 1061, within 600 arcsec of the
  Abell 3128 centre adopted here as (52.725, -52.39) deg.
- E2 host association: within 60 arcsec of a distinct host-proxy source in
  the same field: m158_ap <= 19.5, ext_f158 >= 0.50, r50_f158 >= 0.60 arcsec,
  and Q-passing (v2 Q). (A bright large galaxy satellite-search proxy; no
  distance assumed.)
Counts are reported per field and per branch (E1 only / E2 only / both).
Pixel verification (§8) applies to ALL environment-associated passers.
Sensitivity statement: this search is sensitive only to cluster/host-associated
UCD/cE candidates; isolated field compact ellipticals are out of scope by
design (amendment), and the 21,783 field v2 passers are reported as the
searched parent population, not as candidates.

### A2a — 2026-12-12 11:52 UTC (script bug + evidence-based centre restriction; seen: first env-run aggregate counts only)
The first A2 run had two faults: (1) a script bug (program column read as
int, so host lists for 1062/1084/1049 silently used the 1061 master; E2=0
outside 1061 was artefactual, hosts printed 111 for every field) — fixed by
casting prog to str; (2) E1 used ALL wave-1 candidate centres, including the
73 unmatched centres that the wave-1 clusters search itself finally
classified as artefacts/projections (progress-muse.md: 54 coverage-edge,
15 bright-star, 4 projection, 0 credible) — using rejected centres as
environment anchors is not defensible. E1 centres are therefore restricted
to wave-1 centres with a SIMBAD cluster match
(work/muse_clusters/results/real_all_matched.csv, nearest_name present),
plus Abell 3128 in 1061 as before. Wave-1 unmatched centres are excluded.
Thresholds (180 arcsec / 600 arcsec / 60 arcsec host) unchanged. The faulty
first env run (4,123 passers) is superseded and reported as a fault.

### A3 — 2026-12-12 11:58 UTC (AFTER seeing corrected A2 aggregate counts only; no individual candidate examined)
Seen: corrected A2 environment passers still total 5,235 (1049: 2,042;
1062: 1,119; 1084: 1,374; 1061: 700). Diagnosis: 180 arcsec around dozens of
known COSMOS/deep-field cluster centres covers a large sky fraction, and a
60 arcsec host radius has no physical scale without a host distance, so
neither branch isolates a UCD/cE-like population. The only environment with
a known distance scale is a known cluster with a redshift.
Fix (claiming branch replaces E1/E2 of A2; A2 counts reported as searched):
- C-ASSOC: within 90 arcsec of a known-cluster centre (A2a matched centres),
  or within 600 arcsec of Abell 3128 centre (1061, z=0.060141 adopted).
- Centre redshifts are obtained from NED TAP cones (60 arcsec) at each
  matched centre (control: NGC 1316, as in dwarfgal a03_known.py; failures
  recorded). Centres without a NED redshift contribute no candidates
  (counted and reported).
- CONDITIONAL physical cuts at the centre redshift z (flat LCDM H0=70,
  Om0=0.3, astropy cosmology; membership ASSUMED and stated per candidate):
  deconvolved half-light radius Re_dec = sqrt(max(r50^2 - r50_star_med(bin)^2, 0))
  arcsec converted to kpc at z must satisfy 0.03 <= Re_dec <= 1.20 kpc, and
  the conditional absolute magnitude M158 = m158_ap - DM(z) - 0.5 (0.5 mag is
  the approximate F158 point-source aperture-to-total correction for a
  compact source; stated approximation) must satisfy -21 <= M158 <= -11.
- Host branch E2 is demoted to a recorded diagnostic (distances tabulated,
  never a claiming branch without a host distance).
Candidates for pixel verification = v2 catalogue passers satisfying
C-ASSOC + conditional physical cuts. All other v2 passers are reported as
the searched field population with counts per rejection reason.

### A3a — 2026-12-12 12:05 UTC (AFTER seeing A3 aggregate counts only: 183 passers, all in 1049; no individual passer examined)
Faults in the first A3 run: (1) NED centre-z search cone was 60 arcsec, but
wave-1 grid centres can sit >60 arcsec from the catalogued cluster centre,
so only 17/130 centres returned a redshift (1049: 15/15, 1062: 0/58,
1084: 2/57) — the 1062/1084 zeroes were search failures, not absence of
known clusters. (2) A NaN-comparison bug in the 1061 Abell 3128 branch
(dist_known_cluster = NaN when no wave-1 centre exists in 1061) zeroed the
1061 association.
Fixes: centre-z search cone widened to 300 arcsec, taking the nearest
NED cluster/group object with finite z (its name, z and separation from the
grid centre are recorded per centre); the NaN bug is fixed by treating a
missing centre distance as +inf. Association/physical thresholds unchanged.
The first A3 run's 183 (1049-only) passers are superseded.

## Amendment log
- 2026-12-12 (resource, noted above): worker cap 1 -> 2 by user/coordinator.
  No threshold affected.

### A4 — 2026-12-12 (continuation agent; technical fault fix, made before any 1049/1061 pixel inspection and before rerunning the affected 1084 cell)
Fault: 04_pixels.py took the first F158 coadd key per cell in keys.tsv order. For 1084 cell 270p72x67y65 that is a 4.8 MB v020 coadd that does not cover the catalogue x,y positions, so every growth/frac18 value was NaN and its 12 passers were labelled star/GC-like by default. Fix: choose the LARGEST F158 coadd key per cell (deepest visit stack). No RULES SS8 threshold, aperture, or class definition changed. The first-run 1084 pixel table is superseded by the rerun; the fault and counts are reported in the final report.
