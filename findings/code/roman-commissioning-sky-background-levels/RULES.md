# muse_skybg — frozen rules, dated 2026-12-12 (written before the analysis sample was measured)

Novelty check (done before this file): grep of README.md, progress-muse.md and
skydex_repo findings for "sky background / skybg / sky-background / background
level / pedestal" found no dedicated sky-background measurement entry for this
release. Tile-pedestal remarks exist in the ICL / [KLI2012] 490 follow-up and in
the tidal-hosts entry, and per-source local backgrounds are used inside other
searches, but no cross-program/per-filter/per-detector sky level, scatter and
gradient table was found. Scope is therefore not a duplicate; it measures the
quantity those entries refer to qualitatively. No candidate is claimed.

Technical pilot before freezing (schema/timing only, no sky values computed or
printed): L2 _cal.asdf array names/shapes (data/dq/dq2/err..., 4088x4088),
conversion_megajanskys and pixel_area in the header, L4 catalogue columns
(x_psf/y_psf 0-indexed, psf_flux in nJy, aper_bkg_flux in nJy/arcsec^2, bbox_*),
and the byte size / fetch time of one data block. The pilot exposure
(1049 r0104901001001001001_0001 wfi02) was used only for timing.

## Sample (frozen algorithm, applied to data/index/exposures_<prog>.csv only)

- Programs: deep fields 1049, 1062, 1084; high-cadence field 1018 (F146 only).
- 1049/1062/1084, per imaging filter present in the index (PRISM in 1084
  excluded, stated here): the first exposure (earliest `start`, quality OK) on
  the earliest date for that filter, and the first exposure on the latest date
  for that filter. Date = first 10 chars of `start`.
- 1018: first and last exposure of the earliest date, and first and last of the
  latest date (quality OK).
- Detectors: earliest-date exposures — all 18 (wfi01..wfi18). Latest-date
  exposures — frozen subset wfi01, wfi04, wfi07, wfi10, wfi13, wfi16 (the
  per-detector replication / time-split subset). For 1018, "earliest" exposures
  are the two earliest-date exposures, "latest" the two latest-date exposures.
- Expected size: 14 earliest exposures x 18 + 14 latest exposures x 6 = 336
  detector-exposures (1049: 2 filters; 1062: 6; 1084: 5 imaging; 1018: 1 filter
  counted as earliest/latest pair). The manifest script lists exactly what the
  algorithm selects; any deviation (e.g. a missing filter date) is reported,
  not silently patched.

## Product and units

- Product: L2 `_cal.asdf` per detector-exposure, read by HTTP range requests
  (data and dq/dq2 blocks only); no full file is retained on disk.
- Primary reported level: median of masked pixels in cal data units, and the
  same median converted to surface brightness,
  SB [nJy/arcsec^2] = data * 1e15 / 206264.806^2,
  i.e. treating cal data as MJy/sr. Unit validation frozen here: per
  detector-exposure, the median catalogue `aper_bkg_flux` (nJy/arcsec^2, L4,
  sources with finite values) is recorded and the ratio
  pixel_SB / aper_bkg_median is reported in aggregate. The raw cal-unit median
  and the exposure time are always tabulated alongside, so a rate/total
  ambiguity, if the validation shows one, is visible without re-measuring.
  No conversion factor will be tuned to force agreement; a mismatch is a
  reported result (and any re-interpretation would be a dated amendment).

## Masking (frozen)

Per detector-exposure, a pixel is usable only if all hold:
1. data finite;
2. dq == 0 and dq2 == 0 (any DQ bit set excludes the pixel);
3. outside every catalogue mask: for every L4 row with finite x_psf/y_psf,
   a disc centred there (0-indexed pixels) with radius by AB magnitude
   m = 31.4 - 2.5*log10(psf_flux) for psf_flux > 0, else the faintest radius:
   m<17: 20 arcsec; <18: 12; <19: 8; <20: 5; <21: 3; <22: 2; <24: 1.2;
   else 0.8 arcsec (1 arcsec = 1/0.1092 pixels), UNION the source bounding
   box (bbox_xmin-2 .. bbox_xmax+2, bbox_ymin-2 .. bbox_ymax+2) where those
   fields are finite and ordered.
4. After (1)-(3), two symmetric robust clipping passes for the estimators:
   compute median and MAD over currently usable pixels, drop pixels outside
   median +/- 5 * 1.4826 * MAD; repeat once. Clipped fraction is reported.
   (This removes uncatalogued compact sources / cosmic rays from the
   estimator sample; it does not remove whole exposures.)

## Estimators (frozen)

Per detector-exposure:
- n usable pixels and usable fraction (after masking, before clipping, and
  after clipping); median; MAD; robust sigma = 1.4826*MAD; 16th/84th
  percentiles of the clipped usable sample (converted units reported too).
- Gradient: divide the detector into blocks of 128 pixels (edges 0,128,...,
  4088; last block 120 px). Block value = median of clipped usable pixels in
  the block, kept if >=50% of block pixels are clipped-usable and >=1000 px.
  Fit by ordinary least squares, equal weights:
  block_median = a + bx*u + by*v, u = (x_centre-2043.5)/2043.5,
  v = (y_centre-2043.5)/2043.5. Report a, bx, by (nJy/arcsec^2 per unit u/v,
  i.e. centre-to-edge), gradient magnitude and position angle in pixel coords.
- Controls frozen here: (a) checkerboard split — the same plane fit on blocks
  with (block_x+block_y) even vs odd; slope differences recorded per frame;
  (b) time split — earliest vs latest date on the 6-detector subset, paired
  per program/filter/detector; (c) detector scatter within each
  program/filter/exposure across the 18 detectors.
- Frame quality flags (frozen, applied mechanically): usable fraction after
  masking < 0.20, or kept blocks < 100, or header conversion metadata missing
  -> flag BADQ and exclude from group aggregates (still listed in the table).
  No exposure is excluded because of its sky level. Group summaries use
  medians, so single-frame outliers do not drive them; outliers are listed
  as observed values only.

## Attribution discipline

Outliers / trends are described as observed. Earthshine, zodiacal light, or
time trends are named as causes only if exposure metadata in hand supports
them (start time, pointing, filter, exposure time); otherwise the entry says
"observed, not attributed". Implications for other searches (e.g. tile
pedestals in L3 coadds used by icl/tidalhosts work) are stated as numbered
statements about what an L2 per-exposure level does and does not imply for
an L3 tile pedestal; no cause is claimed for any L3 tile.

## Machine discipline

1 worker process; nice -n 19, ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads = 1
(set in shell and at the top of every script before numpy import); gated
launcher checks 1-min load < 27 before launching and launches nothing at
load >= 27 (and never at >= 32); no retained cal frames (range reads only),
catalogues are read in memory; retained footprint is tables/figures only
(< 20 GB, expected << 1 GB), reported with du at the end.

## Deliverables

Per-detector-exposure table (CSV), per program/filter/detector summary table,
figure (level vs time coloured by filter, faceted by program; gradient panel),
draft Skydex entry under skydex/muse_skybg/ staged <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/cutout, with planted-path proof and offline validator
run; HANDOFF.md current in work/muse_skybg/.

Credit for the draft entry: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
