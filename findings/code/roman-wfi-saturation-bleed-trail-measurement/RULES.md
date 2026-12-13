# muse_satbleed RULES - frozen 2026-12-13 (before any L2 pixel inspection)

Task: saturation bleed-trail measurement - bleed column length/luminosity vs
source brightness around saturated stars in commissioning fields 1049/1062/1084.
Instrumental measurement only; no new source is claimed. Distinct from the LMC
saturation-fraction CMD censuses (1018/1006, catalogue fractions, no L2 trails),
from muse_persistence (next-exposure latent at the same pixel; this is the
same-exposure trail in the saturating exposure itself), from muse_satstreak
(satellite streak census) and from wave-6 muse_streaks (catalogue mover trails).

## Novelty gate (done before this freeze, 2026-12-13)
- Skydex index (work/skydex_index/findings.csv): grep -i bleed = 0 entries.
  grep -i saturat = 2 entries, both LMC CMD censuses (1018/1006):
  roman-lmc-horizontal-branch-cmd-census-measurement and
  roman-lmc-rgb-agb-cmd-census-measurement. Neither measures L2 bleed trails.
- grep -i persistence/latent = the persistence decay-law measurement
  (same-pixel next-exposure latent), a different observable.
- No code/muse_satbleed, work/muse_satbleed or skydex/muse_satbleed existed
  at start. Proceed.

## Data (catalogue-only selection; pixels read afterwards, only for selected targets)
- Programmes/exposure times: 1049 (60 s, COSMOS mosaic), 1062 (307 s),
  1084 (294 s). Exposure lists from data/index/exposures_<prog>.csv (quality OK),
  matched to catalogue caches work/transients/cat/<prog>/<exp>_<filt>.parquet
  (read-only reuse; L4 per-exposure catalogues).
- Exposures taken per programme/filter (lowercase filter), earliest by start
  time first, parquet present: 1049 F062 x2 + F158 x2; 1062 F062 x2 + F158 x2;
  1084 F158 x2 + F184 x1 + F106 x1. All 18 detectors of each selected exposure
  are measured (no rotating detector blocks).
- Predeclared catalogue-only expansion, applied inside 01_select.py before any
  L2 read: if any programme x AB-bin (<15, 15-16, 16-17) catalogue-saturated
  (image_flags bit 2) target count after all cuts below is < 15, add the next
  earliest exposures for that programme/primary filter (1049 F158, 1062 F158,
  1084 F158) up to +2 exposures per programme, still catalogue-only. Any
  invocation is printed in select_summary.txt and disclosed in the entry.

## Bright-star sample selection (catalogue magnitudes, isolated stars)
- Columns used: det, x_psf, y_psf, kron_flux, psf_flux, aper02/04_flux,
  image_flags, psf_flags, ra_psf/dec_psf (via ra/dec), sharpness.
- AB_kron = 31.4 - 2.5*log10(kron_flux), kron_flux > 0. Bins:
  <15, 15-16, 16-17, 17-18, 18-19, 19-20 (bin edges by AB_kron).
- Catalogue-saturated flag = (image_flags & 2) != 0 (same definition as the
  persistence measurement). psf_flags and all image_flags bits are recorded
  per target; the pixel peak in step 02 is the direct saturation observable.
- Position: 270 <= x_psf <= 3818 and 270 <= y_psf <= 3818 (detector is
  4088x4088), so trails/profiles to offset 260 px stay on the detector.
- Isolation (core): no other catalogue source (same exposure+detector) with
  kron_flux > 10% of the target within 15 px. Trail-corridor neighbours are
  handled by masking (below), not by rejecting the target, unless the masked
  fraction of a corridor exceeds 30% (flagged, excluded from headline medians).
- Cap: at most 6 targets per (exposure, detector, AB bin, saturated flag),
  seeded shuffle (numpy default_rng(20261213)). Bright bins below the cap keep
  all passers. No cut on sharpness/is_extended is applied (bright saturated
  stars fail such cuts by construction); both columns are recorded.

## Trail estimator on L2 cutouts (frozen; primary definitions)
Images are read by HTTP range requests with a copy of the persistence calio
reader (data+dq only, ~60-80 MB compressed per detector-exposure, nothing
written to disk). Pixel values are used in the L2 scale data*njy_per_pix
(njy_per_pix from the file photometry metadata), the same scale as the
catalogue aperture fluxes in the persistence measurement.
- Per detector-exposure: sky = median of finite data pixels (whole detector);
  sigma_pix = 1.4826 * MAD of finite data pixels, both in nJy/pix scale.
- Stamp: 521x521 px centred on the rounded catalogue pixel (cx, cy).
  Other-source mask: pixels within 4 px of any other catalogue source
  (same exposure+detector, inside the stamp) are masked, except the target
  core (within 8 px of centre is never masked by neighbours).
- Column profile (primary): S_y(dy) = sum over dx=-1..+1 of (pix-sky) at
  (cx+dx, cy+dy); NaN if any of the 3 pixels is masked or non-finite.
  Row profile S_x(dx) analogously (sum over dy=-1..+1) = the rotated control.
  Shifted-column control: S_y at cx+41 (same dy range).
  Profile noise sigma_3 = sqrt(3) * sigma_pix.
- Length at threshold T in {5, 20, 100} x sigma_3 (primary headline = 20):
  for each sign direction separately (+y, -y, +x, -x), walk offsets
  9,10,...,260 px from centre; a run continues while S > T allowing gaps of
  at most 3 consecutive steps at/below T or NaN; the run ends at the 4th
  consecutive gap step. length_beyond8 = (offset of last above-T step) - 8,
  or 0 if no step is above T. Lengths are recorded per direction/threshold.
- Trail luminosity (corridor sum): sum of (pix-sky) over dx=-2..+2,
  offsets 9..260 px, per direction separately, unmasked pixels only;
  masked fraction per corridor recorded.
- Core observables: peak = max (pix-sky) in 5x5 px about centre (nJy/pix),
  n_above_100sig = count of (pix-sky) > 100*sigma_pix in 11x11 px,
  DQ fraction != 0 in the 5x5 core and in the +y/-y/+x/-x corridors.
  DQ-flagged trail pixels are NOT excluded (they may be the trail signal).

## Controls (built into the same measurement rows)
1. Opposite column direction (-y vs +y, and vice versa): symmetric lengths/sums.
2. Rotated cutouts = row direction (+x/-x) lengths/sums (same estimator rotated 90 deg).
3. Shifted column at cx+41 px: false-trail lengths/sums along y.
4. Unsaturated stars in the same AB bins (saturated flag False).
5. Planted test (02b_planted.py): synthetic constant-amplitude trails of known
   length (30/80/150/250 px) and amplitude (50x and 200x sigma_pix, 1 column wide,
   injected along +y from the centre pixel) into empty pixels of a real selected
   L2 image; recovered lengths at 5/20/100 sigma_3 must match the injected
   length_beyond8 within the 3-px gap allowance (injected 1-col amplitude A
   gives 3-col profile A, so at A=50 sigma_pix: above 5 and 20 sigma_3, below
   100 sigma_3; at A=200 sigma_pix: above all three). Recovery fractions reported.
   Positive control = the brightest catalogue-saturated isolated stars themselves
   (peak pixel at/near the profile scale); no external known-bleed list exists.

## Analysis / splits (frozen)
- Headline tables: per (programme, filter, AB bin): n, median length_beyond8
  at 20 sigma_3 per direction, median corridor sums per direction, median peak,
  saturated-flag fraction. Medians over targets passing corridor mask <=30%.
- Bleed axis verdict (predeclared): pooled programme/filter catalogue-saturated
  AB<17 targets; the direction (+y/-y/+x/-x) with the largest median
  length_beyond8@20 is declared the bleed axis; the opposite column direction
  and the row directions are reported as controls at the same brightness.
- Length-luminosity relation: median length_beyond8@20 and median +bleed-axis
  corridor sum vs AB_kron bin (the headline law), per programme and pooled.
- Per-detector split: median length_beyond8@20 (bleed axis) and corridor sum
  for catalogue-saturated AB<18 pooled, per detector wfi01..wfi18 (n shown;
  detectors with n<10 flagged unreliable).
- Per-filter split: programme x filter headline table above (exposure time is
  confounded with programme: 60 s vs ~300 s; stated, not separated).
- Photometry truncation limit (where bleeding truncates photometry):
  per programme x filter, saturation onset = the faintest AB bin at which
  either >50% of targets carry the saturated flag OR median bleed-axis
  length_beyond8@20 > 10 px; also report the bin at which median length
  exceeds 25 px. The truncating AB is reported as a bin range, per filter.
- Catalogue AB for saturated stars is itself biased (charge loss/bleed);
  the law is stated vs catalogue AB_kron (the operational quantity a user has)
  and vs psf_flux AB as a secondary column. No true-flux correction is claimed.

## Machine / deliverable rules
- 1 computing worker; start only while 1-min load < 27, start nothing at >= 32;
  nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set in os.environ
  before numpy import in every script and in the shell launcher.
- Retained disk: delete nothing of other agents'; own L2 images are range-read,
  never written. Outputs in work/muse_satbleed/ only.
- Draft staging: <=95 files, <4 MB total, <500 KB/file, images <=150 KB;
  staging script must fail if a limit is exceeded; planted-bad-file self-test
  (if grep ...; then exit 1; fi form) must pass. Offline validator exit 0.
- Credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
  Muse Ember 1.1 (AI agent) on the public products".
- Cutout montages must be viewed before reporting (04_fig.py PNGs inspected).
- HANDOFF.md in work/muse_satbleed/ kept current. No git/PRs/publishing.
  Known-object/TNS checks: not applicable (no new source claimed); stated as such.
  Latent test: not applicable to same-exposure trails; stated in the entry.

## Amendment 2026-12-13 (catalogue-stage, before any pixel result inspected)
The exposure-selection algorithm above is unchanged, but its outcome (from
01_select.py, catalogue-only) is: the two earliest 1084 F158 exposures are
601 s, not 294 s (the 1084 F184/F106 exposures are 294 s; 1062 is 307 s;
1049 is 60 s). Exposure time is therefore filter-dependent within 1084 and
is taken per exposure from exposures_selected.csv in all tables. No cut,
bin, estimator or control definition changes. 12 exposures, 216
detector-exposures, 7,828 targets; the predeclared expansion did not trigger.

## Implementation-fix amendment 2026-12-13 (before re-measurement; definitions unchanged)
The first measurement pass found an implementation bug in estimator.profiles():
row-direction (xp/xm) profiles summed axis=1 over a (3,252) block, returning
3 values instead of 252 (row lengths capped at 3 px). Column (yp/ym) profiles,
corridor sums, planted +y recovery (24/24) and the axis verdict were unaffected.
The estimator definition in this file is unchanged; the code was fixed to sum
axis=0 for xp/xm, core_nan_frac5 was added (saturated cores are NaN in L2 data),
analyse medians switched to nanmedian (peak column), and figure sizes reduced.
Steps 02-05 were then re-run gated from scratch (v1 tables kept as *_v1bug).
A supplementary point-source breakdown (is_extended==False from targets.csv)
is added in 03_analyse.py / pooled_pointsource.csv: bright unsaturated bins are
dominated by extended sources (catalogue peaks 100x below saturated stars), so
the frozen unsaturated control is reported both as-is (headline) and restricted
to point sources (supplementary). No frozen cut changes.

## Implementation-fix amendment 2 2026-12-13 (before second re-measurement; definitions unchanged)
Second bug found after the first re-run, from the montage and the all-zero
opposite-direction medians: estimator.profiles() built ym/xm by reversing the
+y/+x index arrays, i.e. re-sampling the same side far-to-near instead of the
opposite side (length walker then breaks immediately, giving 0). Fixed to use
indices C-9 down to C-260 for ym/xm. Definition unchanged. Steps 02-05 re-run
again gated (v2 tables kept as *_v2bug). Analysis adds per-bin saturated
asymmetry medians (yp-ym, xp-xm): lengths at a fixed sigma threshold include
diffraction-spike extent along each axis, so the one-sided excess over the
opposite direction is the bleed-specific component and is reported as such.
Montage display is cropped to +-160 rows and palette-quantized to meet the
150 KB image limit (stamps on disk unchanged).
