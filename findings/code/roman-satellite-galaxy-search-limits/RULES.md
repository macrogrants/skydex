# muse_satellitehosts RULES - frozen 2026-12-12 (before any satellite-box radial count)

Satellite-galaxy census around nearby Roman hosts: EXTENDED galaxies
(SAGA-like search) in projected apertures around the four wave-2 GC hosts.
This is a catalogue-level census of extended-galaxy box members versus
annulus/offset controls, not a membership-confirmed satellite list
(no redshifts are measured here).

## 0. Novelty scan FIRST (2026-12-12, before freezing)
Skydex index match.py as-is (no rebuild), checked 2026-12-12:
--program 1089/1020/1049 lists no satellite-host census for these hosts.
Boundaries read read-only:
- muse_gc PR739 + muse_gc_outer PR853: POINT-source GCs (r50_158<=0.22,
  is_extended==False, old/red colour 0.7-2.8, GCLF mag window), 2-35 kpc
  and 35-250 kpc around the SAME four hosts/distances. This search is
  the disjoint extended-galaxy complement (size cut inverted, mag window
  in absolute M158, outer aperture starting at 25 kpc).
- muse_ymclusters: young clusters, BLUE (-0.6..0.9), M158 -15..-8.5,
  mildly resolved 0.18<r50<=0.45 arcsec, disc 1-20 kpc. Tier E below is
  disjoint in size (>0.45 arcsec); Tier M overlaps in size but is at
  r>=25 kpc with colour>=0.0 and is reported separately, never promoted.
- muse_smoothdwarfs: field-wide smoothed-LSB search in 1062/1084 cells,
  no host aperture. muse_satclumps: resolved point-source clumps in
  COSMOS/EDFS, field-wide. dwarfgal PR619: ONE published dwarf near
  NGC 1433 (Roman J034248.2-473222) - known object, positive-control /
  provenance only here, never re-claimed. tidalhosts PR852: diffuse
  tidal features, not discrete catalogue galaxies.
No duplicate found; proceed. Folders ONLY: code/muse_satellitehosts/,
work/muse_satellitehosts/, skydex/muse_satellitehosts/. No git/PRs/
submissions; read-only public queries only.

## 1. Targets, distances, visit sets (read-only from parent GC search)
Identical hosts/distances/methods to work/muse_gc/RULES.md section 1 and
work/muse_gc_outer/RULES.md section 1 (read-only audit 2026-12-12);
distances NOT re-derived here.
| target | prog | ra, dec (J2000) | dist Mpc (method) | M_B | DM |
| NGC 1433 | 1089 | 55.506354, -47.222014 | 9.04 (NED-D) | -19.06 | 29.78 |
| NGC 3213 | 1020 | 155.322197, 19.651721 | 21.984 (CF3-Z) | -17.73 | 31.71 |
| NGC 7145 | 1020 | 328.334196, -47.882563 | 23.60 (NED-D) | -20.04 | 31.86 |
| PGC 028923 | 1049 | 150.043203, 2.155949 | 27.79 (CF3-Z only) | -17.59 | 32.22 |
PGC 028923 distance is CF3-Z only (no SIMBAD name confirmation in parent
check); +-10% distance error shifts M158 by +-0.21 mag (inside bin width).
Visit/filter sets identical to parent (one set per target; F158+F062 used
for the primary box; other filters secondary/provenance only).
Sample: read-only reuse of the parent EXTENDED pre-cut matched catalogue
work/muse_gc_outer/sample/<target>_matched.parquet + <target>_f158pos.parquet
(F158 seeds, family-L cells, 100 px inset, 0.35 arcsec matching; build
radius 450 kpc + 6 arcmin where cached catalogues exist, parent section 4).
No parent file edited, no rebuild in this search. Arcsec/kpc at adopted
distance: 22.82 / 9.38 / 8.74 / 7.42 (target order above).

## 2. Frozen selection (primary + secondary tiers)
Base (ALL must hold; aper02 fluxes, AB=31.4-2.5log10(nJy)):
- S/N(158)>=8 and S/N(062)>=5; colour error sigma(F062-F158)<=0.40 mag.
- nn_distance_158>=0.8 arcsec; |sharpness_158|<=2.0.
- Image/psf flags recorded, NOT used as cuts (OTHER_BAD_PIXEL lesson).
Colour (satellites old OR star-forming; wider/bluer than the GC box):
- 0.0 <= F062-F158 <= 3.0.
Magnitude (absolute, at adopted host distance; M158=mag158-DM):
- -19.0 <= M158 <= -9.0. (Bright core for criterion (ii): -19..-13.)
Tier E EXTENDED (PRIMARY, disjoint from GC point cuts and YMC Tier A):
- is_extended_158 == True; 0.45 < r50_158 <= 3.0 arcsec;
  r50_062 > 0.30 arcsec (finite required); ellipticity_158 <= 0.75.
  r50 in pc at host distance is tabulated per target (1 arcsec =
  43.8/106.6/114.4/134.8 pc). Tier E is a catalogue-compactness box:
  it does NOT capture kpc-scale LSB dwarfs as single catalogue sources
  (stated completeness caveat, section 6).
Tier M MILDLY EXTENDED (SECONDARY, reported separately, never promoted
on catalogue values alone):
- 0.25 < r50_158 <= 0.45 arcsec; r50_062 > 0.20 arcsec (where finite);
  ellipticity_158 <= 0.75; is_extended either value.
Point-like sources (r50_158<=0.25, incl. the parent GC box) are NOT in
either tier and are not counted here.
Calibration before counts: 01_calibration.py prints bright-star locus
and err-vs-flux (no radial counts). If it contradicts the frozen size
loci, a dated amendment is appended BEFORE section-3 counts.

## 3. Radial design, controls (frozen before counts)
Bins (kpc at adopted distance): 0-10, 10-25, 25-50, 50-100, 100-150,
150-250, 250-350. Primary aperture P = 25-150 kpc (excludes host body/
disc confusion <25 kpc). Extended test 25-250 kpc reported where its
covered fraction >=0.3 (context, headline uses P). Searched radius per
target = largest bin edge with covered fraction >=0.5.
- Background A (primary control): annulus 175-275 kpc, scaled by covered
  area ratio. Buffer 150-175 kpc in neither P nor A. Mechanical validity:
  if cov(A)<0.10 or N_A<20, A is INVALID for that target (criterion (i)
  fails as not established) - no post-count substitution.
- Background B (offset fields, identical cuts): centres drawn RNG
  20261212, displacement 275-400 kpc uniform azimuth, annulus 25-150 kpc
  around the offset centre, kept only if covered fraction of that annulus
  >=0.5; max 300 tries, first 12 kept; >=8 required else B FAILED.
  Offset counts coverage-corrected to full geometric annulus area.
  Offset annuli may include host 100-150 kpc sky at some azimuths
  (conservative, stated).
- Control C (diagnostic only): 50 colour permutations (seed 20261212)
  among base sources at r<350 kpc; Tier-E count in P recomputed.
- Control D (diagnostic sidebands): Tier-E morphology with M158 in
  [-21,-19] (bright) and [-9,-7] (faint); P excess vs A.
Errors: Poisson sigma^2 = N_in + N_ctrl*(A_in/A_ctrl)^2 (covered areas).

## 4. Coverage (frozen method, parent lineage)
Grid step = clamp(1 kpc angle, 8, 30) arcsec. A grid point is covered
if >=2 F158 catalogue sources (f158pos) lie within 20 arcsec (parent
proxy). Grid extends to 550 kpc angle (offset extent). Covered fractions
reported for every bin, P, 25-250, A, and each offset annulus.

## 5. Pass/fail (frozen)
A credible satellite population around a target requires ALL:
(i) P excess vs A >=5 sigma; (ii) bright-core (M -19..-13) P excess vs A
>=3 sigma; (iii) real coverage-corrected P count > offset mean+3sd
(requires >=8 offsets; else FAIL/not established).
If any fails: stated limits only, no candidate claim. Pixel-provisional
objects (section 7) without a population pass are provenance rows, not
candidates. Known-object positive control: PR619 dwarf position checked
against the matched sample/box (recovery reported as n of 1, or not in
sample - stated either way); SIMBAD host-cone galaxy recovery attempted
with control-verified queries (section 7).

## 6. Completeness and limits (frozen framing)
No pixel-level injection is claimed. Catalogue-level injection only:
20000 synthetic per target per tier, M158 bins -19..-7, colour uniform
0.2..2.8, true r50 log-uniform in tier range, fluxes perturbed by
empirical err-vs-flux; recovered = passes base S/N + colour + mag cuts
with MEASURED size ASSUMED = true size and ell/is_extended assumed pass.
Recovery is therefore a detection/colour UPPER-BOUND completeness vs
mag and r50(pc); size-measurement scatter, shredding of large/LSB
galaxies, and blending are NOT modelled (stated). Headline limit is the
BOX limit in the covered area (no recovery correction):
N_sat_box(P, covered) < max(excess,0)+1.645*sigma_cons (95%, sigma_cons =
larger of Poisson sigma and, if >=8 offsets, offset sd scaled by
sqrt(A_P/A_P_annulus_geometric) as in gc_outer clarification).
Recovery-corrected limit also tabulated where recovery>=0.02, labelled
optimistic. Limits quoted WITH covered fraction of P; if cov(P)<0.3 the
covered-area limit is the headline (no extrapolation).

## 7. Pixel + catalogue verification (frozen scope)
Pixel: Tier-E members in P per target - ALL if <=60, else brightest 60
by mag158 (truncation stated); Tier-M brightest 20/target as a separate
probe. L3 F158+F062 stamps (parent l3io/cellwcs lineage, copied/imported
read-only), automated classes: satellite_candidate_provisional /
background_galaxy / artefact / star_point (definitions in 04_pixel.py
header). Pixel class NEVER proves membership (no redshift).
Catalogue: SIMBAD Harvard TAP + NED TAP cones (10 arcsec, must-return
ULAS controls, query date logged) on pixel-provisional objects and on
any Tier-E P member with a catalogue redshift conflict; Skydex match.py
10 arcsec (no rebuild). A catalogue z with |z-z_host|>0.01 (where z_host
from catalogue/parent) reclassifies to background_galaxy (known);
z consistent = known satellite/group galaxy, not new.
Latent test: required per-source (21_latent_check.py) before ANY claim;
not run = not a pass. No claim is made unless sections 5+7 all pass.

## 8. Sequence
01_calibration.py -> 02_select_counts.py -> 03_inject.py ->
04_pixel.py -> 05_catalogue.py -> 06_limits_fig.py -> 07_make_draft.py
-> staging + offline validator. Amendments appended below, dated, BEFORE
any count they affect. Credit (house): discoverer "@pmcao, Anna Cao,
Alex Cao"; found_by/measured_by with Muse Ember 1.1 only as AI.

Amendments: none at freeze time.
Calibration note 2026-12-12 (after 01_calibration.py, before any satellite
radial count): bright-star point locus r50_158 median 0.129-0.132,
p16 0.126-0.130 (all targets); bright sources with r50_158 in (0.45,3.0]
are 99.7-100% is_extended_158==True, and (0.25,0.45] are 98-100%.
Frozen thresholds are consistent with these loci; no threshold changed.
Sample max separations (geometry only): NGC1433 2289as=100kpc,
NGC3213 2978as=318kpc, NGC7145 2640as=302kpc, PGC028923 1956as=264kpc
at adopted distances - coverage fractions in section 4 will state the
searched radius honestly per target.

## Amendment A1 - 2026-12-12 (coverage-driven fallback OFFSET DIAGNOSTIC only)
Trigger (coverage metadata): frozen Background B offsets returned 0 usable
centres in 300 tries for every target (annulus 25-150 kpc at displacement
275-400 kpc with cov>=0.5 is unreachable in these footprints). Frozen
criterion (iii) therefore FAILS as not established for every target and is
NOT changed by this amendment. As a secondary diagnostic only (never a
pass, never used in sigma_cons or limits), fallback offsets are computed
mechanically: annulus 25-75 kpc around offset centres, displacement
125-225 kpc uniform azimuth, seed 20261212, cov>=0.5, max 300 tries, first
12 kept; real Q(25-75) coverage-corrected count compared with the offset
distribution. For NGC 1433 only (frozen A annulus cov=0.000, sample max
100 kpc), an adjacent-annulus diagnostic (signal 25-50 vs control
50-100 kpc, covered-area scaled) is likewise reported as diagnostic
context for a covered-area 25-50 kpc box limit; the frozen A-invalid
status and criterion (i) failure stand.
