# muse_lmcclusters — frozen rules (written before any density maxima)

Frozen: 2026-12-12 (before computing any density map or peak list for this search).
Amendments below are dated; none may be added after seeing a candidate list without
stating what had already been seen.

## Question
Young star-cluster candidates in the Roman LMC field (program 1018) found as
spatial overdensities of point sources, that do NOT match a catalogued LMC
cluster. Distinct from muse_gc (external-galaxy GC systems) and muse_satclumps
(deep-field resolved clumps). LMC young clusters are ~1-15 pc (at 50 kpc,
1 pc = 4.1 arcsec), so search radii 15, 30, 60 arcsec.

## Sample (inventory checked first, schema/distributions only)
- Program 1018 exposures: 865 in data/index/exposures_1018.csv, ALL F146
  (865 F146, 0 other filters). One stray exposure outside RA 79-82 dropped by
  the existing lmc loader convention. Two dates: A 2026-11-17 (216 exp,
  prefix r0101801003001) and B 2026-11-29/30 (648 exp, r0101802001001).
- CONSEQUENCE (stated honestly): there is NO colour information in 1018.
  "Blue" cannot be measured. The colour lever is replaced by a single-band
  magnitude lever: channel B uses only bright point sources (F146 <= 20.5),
  where a young cluster's upper main sequence should concentrate. A
  candidate found here is a *density* candidate; any "young cluster"
  reading must come from the pixel morphology, the bright-star excess, and
  the known-cluster catalogue (ages where available), never from a Roman
  colour. If no candidate survives, the limits entry must say the search is
  single-band (bright/faint density only), not a blue-colour search.
- Source lists: the linked (multi-exposure) reference catalogues built by the
  earlier LMC work, read-only: work/lmc/lc/wfiNN_d{d}_ref.parquet,
  18 detectors x 2 dates = 36 files (columns incl. ra, dec, psf_flux,
  psf_flux_err, sharpness, is_extended, x_psf, y_psf).
  work/highz/cat contains no 1018 products (1049/1062/1084/1088/1089/1020 only).
- Pooling/dedup (frozen): per detector, start from date-A (d0) sources; add
  date-B (d1) sources with no d0 source within 0.5 arcsec (KDTree in the
  tangent plane below). Epoch provenance recorded. This covers the shifted
  date-B footprints (e.g. wfi09 date-B is offset; only ~33% of its d0 sources
  have a d1 match within 0.5 arcsec, vs 86% for wfi01).
- Point-source cuts (frozen, from the global distributions of 4 detectors:
  sharpness 10-90% ranges ~0.44-0.96 across mag 18-23, SNR>10 for ~100%):
  psf_flux_err > 0, SNR = psf_flux/psf_flux_err >= 10,
  F146 mag = 31.4 - 2.5log10(psf_flux) <= 22.5, 0.35 <= sharpness <= 1.10.
  is_extended is NOT a cut in the primary sample (in a crowded LMC field
  28-40% of mag 20-23 sources are flagged extended, including blends in real
  cluster cores); the extended fraction is recorded per candidate and a
  not-extended sensitivity recount is reported. image_flags are not used as
  a cut (OTHER_BAD_PIXEL lesson, AGENTS_COMMON).
- Channels: A = all point sources passing cuts. B = bright subset, mag <= 20.5
  (upper-main-sequence lever in lieu of colour).

## Coverage
Tangent plane about (80.5, -69.5): xi = (ra-80.5)*cos(-69.5deg)*3600,
eta = (dec+69.5)*3600 (arcsec; field small enough that this is <0.1% distortion).
2-arcsec grid over the pooled-source bounding box. Coverage mask = cells
containing >=1 pooled reference source (before cuts), dilated by 3 cells
(6 arcsec) to bridge hairline gaps. A search position is usable only if the
covered fraction of its inner disk >= 0.85 and of its annulus >= 0.70.
Detector gaps/edges failing this are excluded, not extrapolated.

## Statistic and frozen threshold (before unblinding)
For each scale R in {15, 30, 60} arcsec and channel A/B:
- N_in = sources within R of a grid point (disk kernel convolution on the
  2-arcsec binned counts).
- N_ann = sources in annulus 1.5R-3R (disk(3R) - disk(1.5R) kernels).
- Expected background B = N_ann * (A_in_cov / A_ann_cov), with covered areas
  from the same convolutions applied to the coverage mask.
- Excess E = N_in - B. Significance S = E / sqrt(B*(1 + A_in_cov/A_ann_cov)).
- Thresholds (frozen): channel A: S >= 7 and E >= 25. Channel B: S >= 6 and
  E >= 12. Both channels at all three scales.
- Peaks: local maxima of S (maximum filter of diameter 2R). Merge across
  scales/channels by descending S, suppressing any weaker peak within
  60 arcsec of a stronger one. The merged above-threshold list is the
  complete list to be pixel-checked; no top-N truncation.

## Controls (frozen; real counts reported against these)
1. Shifted catalogues: source coordinates shifted by (+180,0), (-180,0),
   (0,+180), (0,-180) arcsec (mask unchanged); rerun the full statistic;
   count peaks above the frozen thresholds per scale/channel.
2. Magnitude-shuffled (channel B only, 3 seeds): permute magnitudes among
   channel-A positions; rerun channel B. This tests whether bright sources
   cluster more than the overall point-source distribution.
3. Colour-shuffled: NOT APPLICABLE — 1018 is single-filter (F146 only);
   stated, not silently omitted.

## Injections (frozen)
Into the (+180,0) shifted catalogue, add Gaussian clusters (sigma = R/2,
truncated at 3 sigma; magnitudes resampled from the corresponding field
channel distribution). Grid: A-channel N_inj in {15,30,60,120}, B-channel
N_inj in {10,20,40,80}, at R in {15,30,60} arcsec, 20 trials each at random
covered positions. Recovery = frozen threshold met at the grid point nearest
the true centre (within R). Report recovery vs (R, N_inj) per channel.

## Known-cluster exclusion (frozen method; queries actually run)
Named sources to query (2026-12-12), each with a must-return control:
1. SIMBAD TAP (Harvard mirror, simbad.harvard.edu/simbad/sim-tap/sync):
   cone 0.9 deg on (80.5,-69.5), otype IN ('Cl*','ClG','ass') — CONTROL:
   this cone must return OGLE-CL/BSDL/H88 clusters (probe query 2026-12-12
   returned OGLE-CL LMC 370 etc.). All returned clusters in/near the
   footprint form the exclusion list. Per-candidate cones also run.
2. VizieR Bica et al. 2008 LMC cluster catalogue (J/ApJS/179/97) via TAP or
   direct catalogue download, with the same OGLE-CL control. (First TAP
   attempt 2026-12-12 timed out at connect; retry recorded in HANDOFF.)
A candidate is flagged KNOWN if a catalogued cluster lies within 120 arcsec
of its centre (record name, catalogue, separation). 120 arcsec matches the
largest search scale's cluster extent better than a bare 2R rule and is
applied uniformly. Anything 120-300 arcsec away is recorded as "nearby
known cluster" but not an automatic exclusion — adjudicated with the pixel
cutout and stated per object.

## Pixel verification (frozen)
Every merged above-threshold group: extract a cutout from the relevant L3
F146 coadd cell(s) (download one cell at a time, read, cut ~240 arcsec,
save PNG, delete the coadd; 1 worker, <20 GB per process). Classify each as:
young-cluster candidate / known cluster / OB-association subgroup /
artefact (bright-star spikes, saturation, coverage or cell edge).
Only groups classified young-cluster candidate AND not flagged known may be
drafted as candidates. Latent-image note: these are multi-visit coadds of
>=200 exposures, not single-date/single-visit detections, so the
predecessor-exposure latent test (AGENTS_COMMON) does not apply to a
cluster-scale overdensity; this applicability statement goes in any draft.

## Skydex / novelty
Check the Skydex index (code/skydex/build_index.py already run 2026-12-12:
600 findings) via match.py at each surviving candidate before drafting.

## Draft rule
If >=1 unmatched candidate passes cuts + pixel check: draft candidate entry
in skydex/muse_lmcclusters/ (default three-name credit unless coordinator
rules otherwise for this wave; staging proven grep-before-sed planted test,
scratch dry-run, offline validator, <=95 files / <4 MB).
Else: draft a scoped limits/search entry (coordinator decides) stating
coverage, single-band limitation, real vs control counts, injection
recovery, and the per-object classification of the full above-threshold list.

## Amendments
- 2026-12-12 (A1, before inspecting any candidate position; reason: sample/control
  construction flaws found from the first pooled run's control counts and
  injection rates only — no real peak positions were examined):
  (i) SAMPLE: the pooled d0+d1 dedup at 0.5 arcsec is dropped as primary.
  In this crowded field the unmatched-d1 fraction varies hugely by detector
  (wfi01 ~14% new vs wfi18 ~85% new, partly real footprint shift, partly
  centroid scatter >0.5 arcsec), so pooled density is non-uniformly inflated
  in overlap regions. Primary sample is now date-A (d0) linked catalogues
  only (18 detectors). Date-B (d1) sources, cut identically, are used only as
  an independent confirmation density at surviving candidate centres.
  Areas covered only on date B are NOT searched (stated limitation).
  Same point cuts, channels, scales, thresholds, mask rules as frozen above.
  (ii) CONTROLS: whole-catalogue shifts are dropped as the primary control —
  they preserve real clusters (just moved) and move them across the strong
  bar density gradient, so they do not null the statistic (first run: shift
  counts exceeded real counts at every scale, e.g. A/R15 251-264 vs real 148).
  Replaced by block-shuffle controls: source positions uniform-randomised
  within their own 240x240 arcsec block (magnitudes travel with sources),
  4 seeds; this destroys <240 arcsec clustering while preserving the
  large-scale gradient and coverage. Magnitude-shuffle (channel B) unchanged.
  Injections now go into a block-shuffled catalogue instead of a shifted one.
  The pooled/shift run is retained in run01.log as a superseded diagnostic.
