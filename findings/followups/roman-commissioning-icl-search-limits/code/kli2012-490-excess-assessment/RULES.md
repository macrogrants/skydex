# muse_490 — frozen rules for the [KLI2012] 490 diffuse-excess follow-up

Frozen: 2026-12-12 15:10 UTC, BEFORE any new pixel measurement in this task
(no L3 data block for 490 has been fetched or measured by this agent; only
the bucket key index, catalogue geometry, the Skydex index, and one SIMBAD
name/cone query — with control — were used to write these rules).

## Disclosure: what was already seen (wave-3 ICL search, PR 784)

The lone passer is [KLI2012] 490 (COSMOS, program 1049), centre
RA 149.9705, Dec +2.4658. Under the wave-3 frozen criteria it passed all
four: integrated excess 6.06 sigma vs eight offset controls, fraction
0.53 within 290 arcsec, three inner bins >2 sigma, 3/4 quadrants positive,
F062 integrated excess positive. It was NOT claimed as ICL there because:
the excess profile is flat (about 1025 -> 300 nJy/arcsec2 from the centre
to 290 arcsec); two quadrants carry most of the flux
(1.04e8, 0.08e8, -0.03e8, 0.79e8 nJy); and the F062-F158 excess colour is
blue (about -0.7 mag), unlike old stellar light. PR 784 is
`roman-commissioning-icl-search-limits`; its entry text was not present in
the local `skydex_repo/findings/` mirror at the time of writing (index
commit aa978173; match.py at this centre, 120 arcsec, returns only
unrelated table rows of three other findings), so the wave-3 HANDOFF/RULES
in work/muse_icl/ are the provenance used here. Those files are read-only
sources; this agent copies/adapts their machinery into code/muse_490/.

## Identity / redshift facts established before freezing (design checks)

- SIMBAD (Harvard mirror TAP/sim-id, generic UA, 2026-12-12): name query
  "[KLI2012] 490" returns a galaxy cluster (ClG), ICRS 09 59 55.8 +02 28 00,
  redshift z = 0.6785, radial velocity 142725 km/s (single source
  2012ApJ...753..121K). Positive control: the same name path for
  "Abell 3128" returns ACO 3128, ClG, z = 0.0594, as expected; a cone TAP
  query (basic table, 300 arcsec) also returns rows. A first TAP attempt
  selecting a non-existent `z` column failed (400) and was corrected; that
  failure is recorded, not used.
- NED: the TAP endpoint tried (ned.ipac.caltech.edu/TAP/sync) returned
  HTTP 404 on 2026-12-12; NED is therefore recorded NOT CHECKED for this
  target, and no NED fact is used.
- At z = 0.6785, 1 arcsec is about 7 kpc (standard flat cosmology, stated
  as approximate); 290 arcsec is of order 2 Mpc. Rest-frame wavelengths:
  F062 (observed ~0.62 um) probes ~0.37 um, F158 (~1.58 um) probes
  ~0.94 um — i.e. the 4000-angstrom break of an old population lies
  between the two filters.
- Skydex index (commit aa978173): match.py 149.9705 2.4658 120 ->
  37 table-row matches in 3 unrelated findings (lens candidate,
  close-quasar-pair search tables, PFAC dropout known-recovery table);
  no intracluster-light entry at this centre other than PR 784 itself.

## Resources (binding)

Max 2 computing workers; a worker is started only while the 1-minute
load is < 26 (re-checked before each launch); keep 1 core on kurn free;
`nice -n 19 ionice -c3`; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set in
os.environ before numpy import in every script; no process >~20 GB;
retained footprint (incl. caches) < 15 GB, L3 tiles cached only in
work/muse_490/cache/ and deleted after analysis. Own folders only:
code/muse_490/, work/muse_490/, skydex/muse_490/. Read-only reuse:
code/muse_icl/ (licence of copying: same project), wave-1 catalogues in
work/muse_clusters/cat/, work/muse_icl/results/tiles_1049.csv (tile list),
work/muse_jellyfish/results/cells_1049.csv (F158 meta centres).
No git/PRs/submissions; outside queries read-only, generic UA.

## Frozen measurement base (adapted from muse_icl, unchanged unless stated)

- Centre: RA 149.9705, Dec +2.4658 (wave-3 centre; not re-centred).
- L3 coadds fetched by HTTP range requests (l3io pattern copied), data in
  MJy/sr at 0.055 arcsec/pix; SB conversion 1e15/206265^2 nJy/arcsec2;
  superpixels 10x10 native pixels (0.55 arcsec); superpixel SB = mean over
  finite AND unmasked native pixels; usable if finite>=0.5 and
  masked/finite<=0.9. WCS pix2world/world2pix copied from muse_icl
  (post-A7 fix). Each superpixel is assigned to the nearest kept tile
  centre within its mosaic (no double counting).
- Radial bins (arcsec): 0-15,15-30,30-50,50-75,75-105,105-140,140-180,
  180-230,230-290. Baseline background annulus 320-450 arcsec (weighted
  median of usable superpixels). Baseline masks (A4 table from muse_icl):
  m158<17:20", 17-18:12", 18-19:8", 19-20:5", 20-21:3", 21-22:2",
  22-24:1.2", >=24:0.8", from sample2_1049 plus merged_1049 m<17 sources.
- Integrated excess Fexc(<=290") = sum over bins of
  excess_SB * bin_area / (1-masked_frac_bin); errors from the scatter of
  the eight ring controls at 360 arcsec (45-degree ring, original
  geometry), propagated per bin (independent-bin approximation, as
  wave-3). A bin counts if coverage>=0.6, masked_frac<=0.7, >=2 valid
  controls. "Sigma" for any variant = its own Fexc / sigma_Fexc from its
  own eight ring controls under that variant, unless stated otherwise.
- Tile inventory (frozen procedure, executed before building): all L3
  keys for program 1049 in data/index/keys.tsv. Only f062 and f158
  coadds exist for 1049 (no f106) — F106 is NOT_COVERED and no test below
  requires it. Four visit tokens per filter exist in the key names
  (F158: 01001001002001, 01001001002002, 02002001002001, 02002001002002;
  F062: 01001001001001, 01001001001002, 02002001001001, 02002001001002).
  The primary combined mosaic reproduces the wave-3 choice (deduped tile
  set from work/muse_icl/results/tiles_1049.csv near 490, nearest-centre
  assignment). Per-visit mosaics are built separately for every visit
  token with tiles whose actual (header WCS) centre lies within 800
  arcsec of 490 (F158 candidates preselected by meta centre from
  cells_1049.csv; F062 candidates preselected by cell name from the
  primary tile list, then header-filtered). Superpixel caches are keyed
  by L3 key so a tile built for the primary mosaic is reused, not
  refetched, in a per-visit mosaic.

## Frozen tests (all will be executed and reported, pass or fail)

### T1 Many-offset null tail
Integrated excess (<=290", baseline mask/bg) at a frozen grid of offset
centres: rings at 650 and 800 arcsec from 490, every 30 degrees (24
centres), plus every 15 degrees at 720 arcsec (24 centres), all in the
primary F158 mosaic; centres with disk coverage <0.6 of the geometric
area are dropped and counted. Report: distribution, the percentile rank
of the 490 value, how many offsets reach >= 490's Fexc, and how many
reach >= 6 x sigma_Fexc(490, baseline) and >= 3 x sigma_Fexc(490).
Also report the same for the eight original 360-arcsec ring controls.

### T2 Quadrant / sector variations
Integrated excess to 290" in 4 quadrants (PA east of north: 0-90 NE,
90-180 SE, 180-270 SW, 270-360 NW) and in 8 sectors (45 deg), baseline
variant, with each sector's share of the summed positive-sector flux.
Also per-bin quadrant SBs (as wave-3).

### T3 Mask variations (F158 primary; baseline colour masks in T6 use base+large)
Variants, all else frozen: (a) base; (b) small = 0.6 x all A4 radii;
(c) large = 1.5 x all A4 radii; (d) bright2x = 2 x radii for m158<19,
base otherwise; (e) bright_excl60 = base masks plus exclusion of every
superpixel within 60 arcsec of any merged-catalogue m158<17 source
(applied at superpixel level in analysis). Report Fexc, sigma, coverage
and masked fractions per variant.

### T4 Background-annulus variations (F158 primary, base mask)
Annuli (arcsec): (320,450) baseline, (320,600), (400,600), (450,650).
Report bg level, Fexc and sigma per annulus. (The primary mosaic radius
is 1150 arcsec from 490 so the 450-650 annulus is covered.)

### T5 Per-visit / per-tile decomposition (F158 and F062)
(a) Per visit token: integrated excess to 290" (base mask/bg per mosaic),
coverage per bin, and sigma from that mosaic's own eight 360-arcsec ring
controls where coverage allows; a visit is "adequate" if bins covering
>=70% of the 0-290 disk area are valid. Also epoch-pooled groups
(tokens starting 0100100 vs 0200200) by averaging per-visit profiles.
(b) Per tile (primary mosaics): for every tile contributing superpixels
within 290" of 490, its median SB inside 290" and in its own 320-450"
annulus portion, usable fraction, visit token, filter-pixel position of
490 in that tile, and its share of assigned inner superpixels.

### T6 Colour test
Integrated excesses F062 and F158 (<=290", base mask, each filter's own
ring-control sigma; also under large masks) from the primary mosaics;
colour C = F062-F158 (AB, mag) = -2.5*log10(F062/F158) with propagated
error sigma_C = (2.5/ln10)*sqrt((s62/F62)^2+(s158/F158)^2) (only if both
F>0; otherwise report the fluxes and a limit). Expected old-stellar
colour at z=0.6785, stated numerically BEFORE this measurement: a passive
population has F062-F158 between +1.0 and +2.2 mag; the frozen
conservative lower bound is +0.7 mag. COLOUR PASS iff C >= +0.2 mag
(0.5 mag below the conservative bound) — i.e. the measured excess colour
is not more than 0.5 mag bluer than the bluest plausible old population.
COLOUR FAIL iff C < +0.2 mag. Also report F062/F158 per-bin excess ratio
where both are finite.

### T7 Profile-shape test
Fit to the nine baseline excess bins (primary F158) with sigma_bin from
the eight ring controls: (i) flat model SB = A; (ii) exponential
SB = A*exp(-r_mid/h), h free on a grid 10-400 arcsec, A>=0. Statistic:
dChi2 = chi2_flat - chi2_exp; dBIC = dChi2 - ln(9) (one extra parameter).
PROFILE PASS (concentrated) iff dBIC > 6 in favour of the exponential
AND h_best < 150 arcsec AND mean excess in 0-50" > 2 x mean excess in
180-290". PROFILE FAIL iff dBIC < -6 (flat preferred) OR h_best >= 250"
OR inner/outer ratio < 1.5. Otherwise profile is neither pass nor fail.

### T8 Detector-coordinate stacking
For the primary F158 mosaic: (a) stack tile-pixel maps — for each tile,
superpixel SB minus that tile's median SB (over its assigned area within
1150" of 490), binned into a 5x5 grid of tile pixel coordinates
(0-499 superpixel index); average the 25 bins over tiles weighted by
usable superpixel count; report the stacked 5x5 pattern, its
max/min-corner contrast, and a chi2-like scatter vs flat. (b) For
superpixels within 290" of 490, the same 5x5 detector-bin means of
(SB - baseline bg): if the sky excess were detector-anchored flatfield/
scattered light repeated per tile, the inner superpixels should sit
preferentially in high detector bins; report the fraction of inner
excess flux carried by the top detector quintile vs its area share, and
the correlation between (a) stack and (b) inner means across the 25 bins.

### T9 Bright-star proximity
Catalogue (merged_1049) every m158<19 source within 600 arcsec of 490:
distance, position angle, m158, fl158. For each, whether its PA lies in
the dominant excess sector(s) (T2) and its spike/halo geometry: distance
to the cluster centre vs the sector it illuminates. Report the nearest
m<17 source (wave-3 value: 64.2 arcsec) recomputed, and the brightest
source within 290".

## Frozen verdict criteria

- CONFIRMED diffuse excess iff ALL hold: (1) baseline reproduction
  Fexc > 3 sigma; (2) every T3 mask variant and every T4 background
  variant has Fexc > 2.5 sigma (its own sigma) and > 0; (3) every
  adequate per-visit mosaic in T5a (at least two adequate visits in F158)
  has Fexc > 2 sigma and > 0; (4) T1: fewer than 2.5% of valid offsets
  reach 490's Fexc; (5) T6 colour PASS; (6) T7 profile PASS;
  (7) >=3/4 quadrants positive (T2). No ICL fraction is claimed unless
  this branch is reached.
- SYSTEMATIC iff it fails >=1 major variant: any T3/T4 variant <= 0 or
  <= 2.5 sigma... precisely: any variant with Fexc <= 0, or >=2 variants
  below 2.5 sigma, or an adequate per-visit mosaic with Fexc <= 0, or
  T6 colour FAIL, or T7 profile FAIL (flat-preferred branch), or T1 with
  >=10% of offsets reaching 490's Fexc. (A single variant between 0 and
  2.5 sigma without the above is not by itself systematic.)
- INDETERMINATE otherwise (no major failure, but confirmation branch not
  fully met, e.g. inadequate visit coverage or intermediate profile).

The draft verdict follows whichever branch the frozen criteria select.
Amendments, if any, will be dated below with what had been seen.

## Draft rule (frozen)
Follow-up entry in skydex/muse_490/ referencing PR 784
(roman-commissioning-icl-search-limits): staging script with the
leftover-path test written as `if grep -rn "<patterns>" <files>; then
exit 1; fi` BEFORE any sanitisation (no sanitisation is applied), proven
by a planted bad file in a scratch dry-run (grep BEFORE sed is not used;
the staged copy is checked as-is). Limits: <=95 staged files, <4 MB
total, <=500 KB/file, <=150 KB/image, short_description <=120 chars.
Credit: default three-name lines (discoverer "@pmcao, Anna Cao, Alex
Cao"; found_by/measured_by per AGENTS_COMMON.md 2026-12-11). Offline
validator run on the scratch staging; no git/PR by this agent. No ICL
fraction claim unless the CONFIRMED branch is reached.

## Amendments
### A2 — 2026-12-12 15:50 UTC (provenance correction; no measurement affected)
The disclosure above says the PR 784 entry text was not present in the
local skydex_repo mirror. That was wrong: a directory-listing grep missed
it. Verified 15:50 UTC: skydex_repo/findings/roman-commissioning-icl-search-limits.md
exists (16 KB) and its claim/summary match the wave-3 HANDOFF numbers used
here (6.06 sigma, frac 0.532, flat profile, blue colour). No rule, test
or verdict criterion changes; this only corrects provenance.
### A1 — 2026-12-12 15:36 UTC (bright-exclusion integral definition + per-tile NaN bug; AFTER first analysis pass, BEFORE entry drafting)
Seen on the first full analysis pass (baseline reproduction of wave-3 was
exact: Fexc 1.690e8 vs 1.694e8 nJy, 6.04 vs 6.06 sigma):
(i) the bright_excl60 variant's contiguous-valid-bin integral truncated
at 15 arcsec because excluding 60 arcsec around every m<17 source drops
per-bin coverage below the frozen 0.6 validity cut, while the per-bin
excesses themselves remain ~800-1050 nJy/arcsec2 in all nine bins. The
truncated integral is not a comparable variant measurement. Correction:
bright_excl60 is reported as an all-bin integral to 290 arcsec
(sum of excess*area*masked-area-correction over all nine bins, coverage
still reported per bin), with sigma from the scatter of the same all-bin
integral at the eight ring controls. The truncated row is superseded.
(ii) The per-tile table was all-NaN because np.median/average propagate
NaN from fully-masked-but-finite superpixels; fixed to nanmedian and
finite-only weighted means. No frozen threshold, test list or verdict
rule changes; the first-pass verdict drivers (colour, profile scale,
adequate-visit F158 excess) are unaffected by either fix and are
recomputed identically in the rerun.
