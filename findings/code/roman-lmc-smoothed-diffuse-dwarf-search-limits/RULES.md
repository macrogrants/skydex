# muse_lmcsmooth — smoothed low-surface-brightness dwarf search in the LMC field (program 1018, F146) — FROZEN RULES

Frozen 2026-12-13T14:07Z, BEFORE any detection map, survivor list, or pixel
inspection was made for this search. Amendments to be appended dated, with
what had been seen, before any change takes effect.

## Disclosure of what was already seen (required)
Seen before this freeze, read-only: AGENTS_COMMON.md; progress.md §§2,3,7;
progress-muse.md (muse_snr and muse_smoothpfsc entries/lines); the frozen
RULES/HANDOFF/code of muse_snr (ring-shell search, PR 747 limits entry) and
muse_smoothpfsc (PFAC smoothed dwarf search, wave-7 extension of wave-6
muse_smoothdwarfs PR 914), whose masking/smoothing machinery is reused here
with provenance below; muse_lmcclusters and muse_oldclusters HANDOFFs and
their merged candidate tables (not yet used for any dedupe decision here);
row counts and mag distribution of the read-only catalogue
work/muse_lmcclusters/sample.parquet (1,452,904 sources mag<=22.5; mag<17:
10,214; <18: 32,469; <19: 132,350; <20: 204,119) used only to quantify LMC
crowding for the masking adaptation; and plumbing checks only (no detection):
the listing of retained muse_snr tiles, one tile's array keys/shapes, and a
WCS-alignment test on 2 tiles (median distance from mag<18 catalogue sources
to the nearest tile bin with data>5 nJy/pix: 2.6 and 3.1 arcsec, versus
39-40 arcsec for a +60 arcsec shifted control — the stored tile TAN WCS is
aligned to a few arcsec, consistent with 1.1 arcsec bins plus PSF wings).
No survivor positions for this search were seen. The muse_snr ring-search
candidate list was NOT used to select or tune anything here.

## Relationship / boundaries (frozen)
- Distinct from muse_snr (ring/annulus shells; this search looks for filled,
  centrally concentrated diffuse light, not rings), from
  muse_lmcclusters/muse_oldclusters (resolved point-source density peaks;
  this search masks catalogue sources and looks at the remaining diffuse
  light), and from muse_smoothpfsc/smoothdwarfs (same smoothed statistic in
  PFAC/EDFS galaxy fields; here the field is the crowded LMC, single filter
  F146 only).
- SINGLE FILTER LIMITATION (stated in any draft): program 1018 L3 exists
  only in F146. There is NO colour information to separate a diffuse dwarf
  from a star cluster's unresolved glow, a nebula, or a background galaxy.
  No second-filter confirmation is possible; candidates rest on morphology
  in F146 plus catalogue exclusions only.
- No distance and no LMC-membership claim beyond position: "in the LMC
  field" means positional (inside the 1018 LMC sky-cell footprint). A
  survivor could be an LMC cluster/nebula, a foreground/background object,
  or an artefact; that is what the checks below are for.

## Footprint (frozen, exact)
- Source tiles: the retained muse_snr SNR-search binned tiles,
  work/muse_snr/tiles/<cell>.npz (read-only reuse, provenance:
  code/muse_snr/02_build_maps.py, frozen muse_snr RULES §§1-2). Each tile is
  one L3 F146 coadd (5000x5000 native, 0.055 arcsec/pix) from program 1018,
  binned 20x20 native to 250x250 bins of 1.099 arcsec; stored fields include
  data (bin mean nJy/native-pixel), err, valid, cell, visit, key,
  n_asn_members, exptime, tfirst, centre RA/Dec and the TAN WCS (cd, crpix,
  crval). The per-cell coadd chosen by muse_snr was the median visit-group
  token for that cell (their inventory.csv); exact keys are copied into
  work/muse_lmcsmooth/tiles_inventory.csv at run time from the tiles
  themselves. NO new coadd is fetched for the detection stage.
- INCLUDED cells (frozen): the 167 tiles whose cell name starts with
  082m68 (sector RA 79.33-81.26, Dec -70.03..-69.14), visits in the tiles:
  v01003001001109 (87 cells), v02001001001214 (73), v02001001002106 (7).
  Gross area 167 x 0.005836 deg2 = 0.975 deg2; usable area after masks is
  measured per tile and summed (tile_stats.csv).
- EXCLUDED (stated): the other 95 muse_snr tiles (sectors 135m68, 135m72,
  142m68; all visit v01004001001001, a single 19 s exposure at RA~138.3,
  Dec~-69.6, not the LMC field — the only such exposure in
  data/index/exposures_1018.csv). muse_snr included them in its 262-cell
  footprint; this search excludes them as non-LMC and says so. Also
  excluded: any cell whose tile file is absent/corrupt (recorded failed, no
  substitution); repeat coadds of a cell in other visits (not searched
  separately at detection stage; used only for Tier-2 second-exposure
  checks of finalists).

## Masking (frozen; catalogue grown radii adapted from smoothpfsc A4)
Smoothpfsc/icl A4 radii (arcsec): mag<17:20, <18:12, <19:8, <20:5, <21:3,
<22:2, <24:1.2, else 0.8. In the LMC field that table is unusable as-is:
at the read-only catalogue density, A4 radii applied to mag<20 sources
alone sum (ignoring overlap) to >800% of the field area (mag<19: >700%) —
the field contains ~200k mag<20 sources over ~0.28 deg2 of catalogue
coverage. The frozen adaptation for this crowded field:
- Catalogue: work/muse_lmcclusters/sample.parquet (read-only; epoch-0
  sources, SNR>=10, mag<=22.5, sharpness and extended flags as built by
  code/muse_lmcclusters/01_build_sample.py; mag here is the F146
  PSF magnitude, 31.4-2.5log10(psf_flux/nJy)). Positions are stored as
  xi,eta tangent offsets about RA0=80.5, Dec0=-69.5
  (xi=(RA-RA0)cos(Dec0)*3600, eta=(Dec-Dec0)*3600); converted back to
  RA/Dec for tile work.
- Applied only to sources with mag<20.0 (fainter sources are left as the
  measured background; masking them would mask the field).
- Adapted radius r_adapt = min(0.25 * r_A4(mag), 3.3) arcsec, i.e.
  mag<17: 3.3 (was 20), <18: 3.0 (12), <19: 2.0 (8), <20: 1.25 (5).
- A 1.099 arcsec bin is catalogue-masked if its centre lies within
  r_adapt + 1.1 arcsec (one bin) of a source centre (the +1 bin absorbs
  binning and the few-arcsec WCS alignment scatter measured above).
  Effective radii: <17: 4.4, <18: 4.1, <19: 3.1, <20: 2.35 arcsec (the
  19<=mag<20 group uses r_adapt=1.25; +1 bin as stated).
  Implementation note: the +1-bin allowance is applied uniformly.
- PLUS the muse_snr tile valid mask (native: bins with <180/400 valid
  native pixels or >20% native pixels above 50 nJy/pixel, dilated by
  2 bins) — retained as-is; it is NOT recomputed here.
- Masked fraction per tile is recorded (tile_stats.csv: snr_valid_frac,
  catmasked_frac_of_valid, usable_frac). No masking change after seeing
  survivors except by dated amendment.

## Detection statistic (frozen; smoothpfsc D1-D5 adapted to 1.099 arcsec bins)
Provenance: code/muse_smoothpfsc/sd_lib.py background()/detect()/dedup()
(wave-6 muse_smoothdwarfs, carried into muse_smoothpfsc), with only the
bin scale changed (0.55 -> 1.099 arcsec superpixels) as noted.
- SB map: SB = tile data (mean nJy/native-pixel) x (1/0.05495^2)
  nJy/arcsec2 on usable bins (SNR-valid AND not catalogue-masked);
  usable weight w = 1 on usable bins, 0 elsewhere (bin is atomic here —
  there is no sub-bin unmasked fraction as in PFAC; stated adaptation).
- D1 background: per tile, block-median background on 4x4-bin blocks
  (4.396 arcsec; the 250x250 grid trimmed to 248x248 for blocking, as
  sd_lib trims 496x496), empty blocks take the tile median; median-filter
  the block grid 15x15 (~66 arcsec); bilinear upsample to 250x250 by block
  centres (map_coordinates, order=1, mode=nearest). Residual = SB-bg on
  usable bins, 0 where w=0.
- D2 smoothing: normalised Gaussian G(resid*w)/G(w) (scipy
  gaussian_filter, mode=constant) at sigma = 1.5, 3, 6 arcsec
  (sigma_bins = sigma/1.099 = 1.365, 2.730, 5.459).
- D3 noise: per tile/kernel, sigma_SN = 1.4826 x MAD of the smoothed map
  over bins with w>=0.5 and >=15 bins (16.5 arcsec) from the tile edge.
  S/N = smoothed/sigma_SN.
- D4 peaks: per kernel, local maxima (maximum_filter footprint
  ceil(2*sigma_bins) made odd) with S/N>=4 recorded; deduped across
  kernels within 10 arcsec keeping the highest S/N. Counts reported at
  S/N>=4,5,6,7,8,10 per kernel and deduped. SURVIVOR (inspection set) =
  deduped S/N>=6.0. Every survivor is pixel-classified (below).
- D5 validity: peak >=15 arcsec (14 bins) from tile edge; G(w) at
  sigma=3 arcsec at the peak >=0.5; peak bin usable (w=1).
- C1 candidate-level smoothed cuts (for the Tier-1 class D to be possible):
  S/N>=7 in at least one kernel AND S/N>=5 in at least one other kernel
  (per-kernel S/N read at the peak bin), and D5 ok.

## Controls (frozen; same code path, same thresholds)
- K1 inverted: -residual, same w, rerun D2-D4. Primary null.
- K2 rotated-180: rot180(residual) and rot180(w), rerun D2-D4 (positions
  are in the rotated frame; counts only are compared).
Real vs K1 vs K2 counts reported per kernel and deduped at every D4
threshold, pooled over the footprint. No threshold tuning after seeing
real counts.

## Injections (frozen)
Exponential-profile dwarfs (n=1, circular, b/a=1 — stated: no ellipticity
grid) with Re in {2,4,8,16} arcsec at surface brightness at Re,
mu_e in {24,25,26,27,28} AB mag/arcsec2
(Ie = 10^((31.4-mu_e)/2.5) nJy/arcsec2; I(r)=Ie*exp(-1.678*(r/Re-1))).
Injected one at a time into the residual SB map of a fixed subset (every
13th INCLUDED tile in sorted order), at a usable interior position
(>=30 arcsec from edges, w=1 in a 6 arcsec disk), receipt-position seed
fixed per (tile, config). Recovery (primary) = after injection, a peak
with S/N>=5 (any kernel, before dedupe) within max(10 arcsec, Re) of the
injected centre, where the un-injected tile had no such peak there.
1.5/3/6 arcsec kernels and the tile's own sigma_SN are used (sigma_SN
NOT recomputed per injection — stated; recomputing on a map containing
one dwarf changes MAD negligibly). Subset size: 13 tiles x 20 configs =
260 injections. Injections are at binned-tile level (masking/background
not rerun on injected light — stated limitation inherited from
smoothpfsc, where native-pixel injection also remains NOT DONE).
Positive controls: known LMC clusters/nebulae from the SIMBAD cone list
(§Catalogue checks) whose centres fall in the searched footprint are
checked for a survivor within 60 arcsec; recovery reported, not tuned on.

## Pixel classification of every survivor (frozen)
Tier 1 (every deduped S/N>=6 survivor), computed on the retained binned
tile (residual SB, w, per-kernel S/N maps) plus the read-only catalogue.
Radial means on usable bins: rings 0-3, 3-6, 6-12, 12-24 arcsec; central
ring 0-1.65 arcsec (first bin ring); usable fraction within 12 arcsec;
connected S/N>=3 (sigma=3 arcsec kernel) equivalent radius at the peak;
nearest catalogue source (any sample source, mag<=22.5) separation/mag;
sector gradient toward the nearest mag<20 source (3-6 arcsec annulus,
toward vs opposite 90-degree sectors).
Operational classes, precedence A > H > G > D > U:
- A artefact: D5 fails, OR usable fraction within 12 arcsec <0.5, OR
  peak bin not usable.
- H halo-wing: nearest mag<19 source within (r_effective+5) arcsec
  [r_effective = adapted radius incl. +1 bin for that source's mag],
  OR within 3 arcsec of a mag<20 source, OR toward/opposite sector
  ratio >2 with a mag<20 source within 20 arcsec and opposite-sector
  mean >0.
- G core/galaxy: central (0-1.65 arcsec) mean exceeds the 3-6 arcsec ring
  by factor >6 (ring mean >0) AND a catalogue source (any mag<=22.5)
  lies within 2.2 arcsec of the peak.
- D diffuse dwarf-like: C1 pass, rings declining (r0_3 > r6_12),
  connected S/N>=3 equivalent radius >=2 arcsec, and none of A/H/G.
- U unclear: everything else.
Tier 2 (every Tier-1 D survivor; the finalist set): fetch the tile's exact
L3 coadd key (from the tile metadata) from the public bucket, one at a
time, delete after use; extract a 60x60 arcsec native cutout (0.055
arcsec/pix) at the peak via the coadd's own gwcs (meta.wcs, as in
code/muse_lmcclusters/04_pixels.py), save a PNG stamp, and measure native
radial rings (0-0.55, 0.55-1, 1-3, 3-6, 6-12 arcsec) on pixels excluding
non-finite and pixels >50 nJy/pix (the muse_snr bright criterion,
stated). Tier-2 pass (frozen): native rings decline (r1_3 > r6_12),
the peak is NOT a single compact core (native 0-0.55 mean does not
exceed 3-6 arcsec ring by factor >6 with a catalogue source within
2.2 arcsec — i.e. the Tier-1 G test does not newly trigger at native
resolution), and no bright-star wing accounts for it (3-6 arcsec sector
toward the nearest mag<20 source does not exceed the opposite sector by
factor >2, recomputed natively). Also: second-exposure check — find
another F146 coadd of the same cell in a different visit token via
data/index/keys.tsv; if one exists, fetch it (delete after) and require
a >=2.5 sigma-equivalent excess (mean residual SB within 6 arcsec /
tile MAD sigma at sigma=3 arcsec scale, computed the same way) at the
position; if none exists, the object is recorded single-exposure-only
and CANNOT be a candidate (artefact exclusion, cf. muse_snr RULES §6;
latent images are pixel-scale and cannot make a Re>=2 arcsec diffuse
profile, but the second-exposure test is still applied to finalists).
Retained disk: native coadds are deleted immediately; stamps and tables
only are retained (<30 GB total retained by design).

## Catalogue checks (frozen; finalists = Tier-1 D passing Tier-2, plus Tier-1 D failing Tier-2 are reported as rejected with reason)
- Skydex: code/skydex/match.py on the EXISTING index (no rebuild by this
  agent), cone 60 arcsec per finalist (and 10 arcsec nearest noted).
  A match within 10 arcsec in a finding that is about that object
  excludes it; 10-60 arcsec table-row (individual-star) matches in this
  dense field are recorded, not auto-excluding.
- SIMBAD: Harvard TAP mirror (https://simbad.harvard.edu/simbad/sim-tap/sync,
  LANG=ADQL, generic User-Agent, no personal details). Must-return
  CONTROL FIRST: cone on N132D (RA 81.2567, Dec -69.6447, r=60 arcsec)
  must return the SNR before any empty result is trusted; if the control
  fails, SIMBAD is recorded NOT CHECKED with date/reason and no candidate
  is claimed on its basis. Per finalist: cone radius 60 arcsec; object
  types retained. A match within 60 arcsec typed as cluster / globular
  cluster / PN / HII region / SNR / nebula (or named NGC/OGLE-CL/BSDL
  cluster) flags the finalist as KNOWN — excluded from candidates.
- Dedupe vs point-source density searches (read-only tables):
  work/muse_lmcclusters/candidates_merged.csv (60 rows) and
  work/muse_oldclusters/candidates_merged.csv (57 rows). A finalist
  within 60 arcsec of a merged candidate position is flagged
  DUPLICATE of that search (not a new diffuse candidate). Separations
  recorded for finalists; counts of survivor-level matches also reported.
- Known-object positive-control list: SIMBAD clusters in the LMC bbox
  (from the same TAP service, cone/bbox as in muse_lmcclusters
  work/muse_lmcclusters/simbad_clusters_cone.csv if its control passes
  there — it did 2026-12-12), centres inside the searched footprint,
  checked for nearby survivors (§Injections).

## Candidate definition (frozen)
CANDIDATE = Tier-1 D AND Tier-2 pass (incl. second-exposure visibility)
AND no SIMBAD known flag within 60 arcsec (control passed) AND no Skydex
exclusion within 10 arcsec AND no lmcclusters/oldclusters duplicate
within 60 arcsec. Zero candidates is an allowed, reportable outcome.
No distance, size-in-kpc, luminosity, or LMC-membership claim for any
survivor; only F146 morphology + position.

## Execution rules (frozen)
Max 1 computing worker. Launch gate per brief: start a worker/batch only
while 1-minute load <35 (and nothing at >=40), keep 1 core free (the
gate plus single worker does this; AGENTS_COMMON's stricter <27/>=32
figures are also respected whenever load permits checking — in practice
check before each stage and record). nice -n 19 ionice -c3; OMP/
OPENBLAS/MKL/NUMEXPR threads=1 set before numpy import in every script.
Folders ONLY code/muse_lmcsmooth, work/muse_lmcsmooth,
skydex/muse_lmcsmooth. No git/PRs/submissions/external reports. External
queries read-only, generic client name, <=4 concurrent per host (we use
1). SIMBAD only for finalists (and the one control + positive-control
list). Skydex index not rebuilt.

## Draft rule (frozen)
If >=1 candidate passes the frozen definition: draft a candidate entry in
skydex/muse_lmcsmooth/. Else draft a scoped limits/search entry in
skydex/muse_lmcsmooth/ (footprint and usable area, real vs K1/K2 counts,
survivor classification summary, injection recovery grid, positive-control
recovery, failures/not-checked, single-filter limitation) for the
coordinator to decide on. Either way: staging script with proven
grep-before-sed planted-file test (if grep ...; then exit 1; fi), scratch
dry-run into a copy of the public Skydex repository, offline validator
(scripts/check_finding.py --offline per that repo's tooling, recorded),
limits enforced in the staging script (<=95 files, <4 MB total,
<=500 KB per file, <=150 KB per cutout). Credit (Muse Ember wording per
brief): discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna
Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1
(AI agent) on the public products".

## Amendments
(none at freeze; append dated amendments with reason and what had been
seen before any change.)

## Amendment 1, 2026-12-13 (execution only; after detection counts were seen, before any Tier-2/catalogue result)
What had been seen: the frozen detection completed on all 167 tiles.
Real vs inverted/rotated counts and the Tier-1 class tally were printed
by the aggregator (real deduped S/N>=6: 11,801 survivors; Tier-1:
A 9,108 / H 577 / G 2 / D 853 / U 1,261; inverted deduped >=6: 15).
No Tier-2 pixel, SIMBAD, Skydex, or dedupe result had been seen.
Changes (no threshold, cut, or class definition changed):
(a) Bug fix in the aggregator of 02_detect.py: per-tile survivor parts
with zero rows are empty files that pandas cannot parse; aggregator now
skips empty parts. Per-tile detection outputs were unaffected.
(b) Tier-2 execution grouping: the 853 Tier-1 D finalists fall in only
82 distinct cells, so 05_tier2.py fetches each cell's exact coadd ONCE
(one at a time, deleted after loading) and measures every finalist in
that cell from the in-memory frame, instead of refetching per survivor.
Identical measurements; only download count changes.
(b2, recorded 2026-12-13 while Tier-2 was running; no Tier-2 measurement
had been inspected at that point — only cell names, fetch times and stamp
counts from the log): the second-token lookup greps keys.tsv for
<cell>_f146_coadd.asdf and takes the first key != the search key. In
bucket order that is often a program 1006 coadd of the same sky cell
(e.g. r01006_p_v01001001007014_082m68x29y36_f146_coadd.asdf for the first
cell), not a second 1018 visit. Ruling adopted and recorded here: any
independent F146 coadd of the same cell (any program/token != search key)
counts as the second-exposure check — it is a different exposure at a
different epoch, which is exactly the artefact exclusion the frozen rule
intends; the exact key used is recorded per finalist in tier2.csv.
No threshold changed.
(c) Second-exposure excess definition (clarifying the frozen wording):
the second-token coadd crop is binned 20x20 native (1.099 arcsec),
background-subtracted by its 18-30 arcsec annulus median, Gaussian
smoothed at sigma=3 arcsec with the same normalised convolution, and
the excess is the smoothed value at the position divided by
1.4826xMAD over the crop (same construction as D3). Pass >=2.5 as frozen.

## Amendment 3, 2026-12-13 (query/parsing bug fixes; after first catalogue run, before any verdict)
What was seen: the first 04_catalog.py run finished Tier-2-independent
checks (Skydex cones and point-source dedupe computed; 56,463 Skydex rows)
but the SIMBAD must-return control FAILED with HTTP 400, and the Skydex
nearest-match extraction produced no separations. Diagnosis (no verdict
had been computed): (a) the SIMBAD otype filter included
`otype LIKE 'PN%'` clauses, which the Harvard TAP rejects with HTTP 400
(the same failure muse_snr recorded 2026-12-12); (b) match.py --csv output
columns are query/sep_arcsec/finding_id, not pid/sep/entry as assumed.
Fixes: otype filter reduced to the exact-type list used by muse_snr
(SNR/PN/HII/Cl*/OpC/GlC/MoC/Em*); Skydex parsing reads query/sep_arcsec/
finding_id. No cone radius, type inclusion intent, threshold, or verdict
rule changed. 04_catalog.py was rerun whole; the earlier NOT_CHECKED
SIMBAD column and empty Skydex columns were discarded uninterpreted.

## Amendment 4, 2026-12-13 (catalogue-coverage validity; after Tier-2, catalogue checks, first verdicts and stamp inspection of the sole strict-logic candidate)
What was seen: Tier-2 passes 22/853 Tier-1 D finalists; under the frozen
verdict logic exactly one object passed everything
(082m68x61y38__x48_y149, RA 80.210539, Dec -69.150204). Its native stamp
shows no convincing diffuse object (a faint inter-star patch at the cross).
Diagnosis: that position lies OUTSIDE the coverage of the read-only
catalogue sample (tangent eta = +1259 arcsec vs sample maximum +1247;
no sample source within 30 arcsec; its tile's catalogue-masked fraction
of valid bins is 0.019 against a footprint mean of 0.55, with only 332
mag<20 sources in the tile). The epoch-0 detector sample does not cover
the full sky-cell footprint (24/167 tile centres lie outside even the
sample bounding box, and there are inter-detector gaps inside it):
2,049/11,801 survivors and 611/853 Tier-1 D finalists have NO catalogue
source within 30 arcsec, where in covered LMC field ~10^3 sources are
expected in that radius. At such positions the catalogue mask, the
nearest-source wing/core tests (Tier-1 H/G and Tier-2 wing/core) were
void — "no source found" was silently treated as "test passed".
Ruling (uniform, stricter, no threshold loosened): a finalist with
nearest_sep = NaN (no sample source within 30 arcsec) is recorded
catalogue-coverage-absent and CANNOT be a candidate; its Tier-1/Tier-2
classes stand as computed but are flagged as catalogue-void in
finalists_verdicts.csv (verdict reason
catalogue_coverage_absent_nearest30_nan). The usable-area headline is
likewise stated with this caveat in the entry. This removes the sole
strict-logic candidate; the coordinator may reinstate it only by
reversing this amendment explicitly.
