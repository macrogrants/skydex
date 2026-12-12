# muse_crowding — frozen rules (written before any injection)

Frozen: 2026-12-12 (before any synthetic source was injected, pixel or catalogue,
for this measurement). Amendments must be dated below; none after seeing recovery
results without stating what had been seen.

## Novelty (checked first, 2026-12-12)
No existing completeness-vs-crowding entry was found: grep of skydex/ for
"crowding" returns only incidental mentions (white-dwarf companion, M13, flare,
LMC short-brightening, binary and grism crowding limitations), progress-muse.md
has no crowding-completeness measurement, and work/skydex_index was not rebuilt
for this task (read-only grep of existing skydex drafts only). Boundary vs prior
work: muse_lmcclusters / muse_oldclusters used the 1018 catalogues for cluster
density searches and noted crowded-field depletion qualitatively (oldclusters:
faint channel depleted in known cluster cores); muse_faintcounts measured
catalogue-level completeness vs magnitude in the deep fields (1049/1062/1084),
with no crowding axis. This entry measures recovery vs magnitude x local
crowding in program 1018 itself. If a duplicate is found later, stop and hand off.

## Question
Completeness vs crowding in the densest Roman field: program 1018 (LMC bar,
F146 only, 865 exposures). Recovery fraction as a function of true F146 magnitude
and local catalogue-density quintile, for (a) pixel injections into a frozen
single-exposure L2 subset measured with a frozen PSF-fit replicating catalogue
S/N cuts (labelled as such; the full L4 detection/deblending pipeline is NOT
rerun), and (b) a large-N catalogue-level injection using measured errors/
sharpness stratified by the same quintiles (explicitly labelled catalogue-level;
it measures recovery through the catalogue cuts given the measured error
distribution in each crowding bin, not pixel detection).

## Crowding metric (frozen before injections; inventory 01 only)
Computed 2026-12-12 from the date-A (d0) reference catalogues
(work/lmc/lc/wfiNN_d0_ref.parquet, read-only; those catalogues are the single
middle reference exposure of date A per detector, as built by code/lmc).
Cut sample (same cuts as muse_lmcclusters/muse_oldclusters): psf_flux_err>0,
SNR=psf_flux/psf_flux_err>=10, mag=31.4-2.5log10(psf_flux)<=22.5,
0.35<=sharpness<=1.10. N=1,452,904 cut sources over 18 detectors.
Primary metric N30 = number of OTHER cut sources within 30 arcsec radius
(2-arcsec grid disk-convolution on tangent plane about (80.5,-69.5));
secondary covariates N2 (within 2 arcsec) and nn_arcsec (nearest cut source).
Source-weighted N30 quintile edges (01_crowding_metric.py output, inventory
only, before injections): approx [984, 1129, 1229, 1290] (bin0 <=984<bin1<...
bin4 >1290); quintile medians N30 = 833/1065/1185/1261/1326; overall median
N30=1185, N2 median=8, nn median=0.81 arcsec. Per-detector median N30 ranges
872 (wfi07) to 1305 (wfi01). The quintile contrast is therefore only a factor
~1.6 in median density; a weak/none trend vs N30 quintile alongside a strong
trend vs nn/N2 is a possible outcome and will be reported as measured.
image_flags are NOT a cut (OTHER_BAD_PIXEL lesson).

## Pixel injections (frozen subset and method)
- Exposures/detectors: first date-A exposure
  r0101801003001001001_0001, detectors wfi07 (lowest median N30), wfi15
  (mid), wfi01 (highest), chosen from the per-detector inventory above.
  L2 _cal.asdf per detector downloaded once, read, deleted; L4 _cat.parquet
  for the same exposure/detectors downloaded for source positions (crowding
  density at injected positions computed from that catalogue: count of L4
  sources with finite x_psf/y_psf within 30 arcsec = 272.7 pix, KDTree ball
  count; quintile assigned with the global edges above, scaled-check reported:
  median N30 in the pixel catalogues vs the d0 cut sample).
- PSF: empirical median stamp per detector-exposure from bright isolated L4
  stars (mag 18-20.5, no L4 neighbour within 15 pix, stamps 15x15 pix aligned
  to integer pixel centre, background annulus subtracted, normalised to unit
  sum; at least 20 stamps required or the detector is dropped with reason).
  Counts-per-nJy conversion per detector-exposure: median over those stars of
  (background-subtracted stamp sum within radius 6 pix) / psf_flux_nJy.
  Injection: stamp shifted by the fractional pixel phase (scipy ndimage shift,
  order 3) scaled to the true flux of the assigned magnitude.
- True magnitude grid (frozen): centres 20.5, 21.5, 22.5, 23.5, 24.5, 25.5.
  Quota: 40 injections per (magnitude x N30-quintile) pooled over the three
  detectors (total 6x5x40=1200), positions uniform random in pixel space,
  interior margin 40 pix, minimum separation 30 pix between injections in the
  same image, stratified by quintile (rejection-sampled against that image
  catalogue density; per-cell achieved N reported if a quintile cannot be
  filled in a detector). Seed 20261212.
- Measurement (frozen, labelled approximation to the L4 catalogue):
  15x15 pix stamp, weighted linear least squares for (PSF flux, constant
  background) with the empirical PSF at each centroid on a grid of offsets
  {-1,-0.5,0,0.5,1} pix in x and y (25 fits), weights from the L2 err array;
  best-chi2 centroid kept. SNR = fitted flux / its linear-fit error.
  Primary recovery: SNR>=5 AND centroid offset <=1.42 pix (best grid point
  within 1 pix each axis) [corner 1.414]. Secondary: SNR>=10 same centroid.
  Also record fitted/true flux ratio and SNR. This replicates a catalogue
  S/N cut only; it does not rerun L4 detection, deblending, sharpness or flags,
  and confused blends with a real neighbour inside the stamp are retained as
  measured (that is the crowding effect being measured), not masked.
- Controls (frozen, same positions/magnitudes): (i) blank = measurement on the
  uninjected image at the same positions (true flux 0); (ii) inverted =
  measurement after subtracting the same PSF at the same true flux (true flux
  -F). False-positive rate = fraction of controls meeting SNR>=5 (blank and
  inverted-signed) and, additionally for inverted, |SNR|>=5 with negative
  fitted flux, reported separately per quintile pooled over magnitudes at the
  faintest two magnitudes and overall. Note blank positions can sit on real
  sources; that contamination is part of the measured blank rate and is stated.

## Catalogue-level injections (frozen)
Donor pool: d0 cut sources (above) with their single-exposure psf_flux_err and
sharpness, quintile from N30. True magnitudes: centres 20.25 to 25.75 step 0.5
(12 bins). Per (magnitude, quintile): 2000 trials. Donor sampled uniformly from
the quintile pool with observed mag within +-0.75 of true mag (widened to
+-1.5 if <500 donors; counts reported). Observed flux = true flux +
Normal(0, donor_err); observed SNR = obs_flux/donor_err; sharpness = donor
sharpness (joint donor row). Primary recovery (the lmcclusters/oldclusters
point-source sample cuts): SNR>=10 AND 0.35<=sharpness<=1.10 (no mag<=22.5 cut
on the primary, because that would make bins above 22.5 recover only by
brightening noise; the mag<=22.5-and-SNR>=10 sample-pass fraction is reported
as a secondary column). Secondary recovery SNR>=5. Binomial errors
sqrt(p(1-p)/N). Controls: blank (true flux 0, same donor errors) and inverted
(true flux negative) with the same cuts, per quintile pooled over magnitudes.
Also split catalogue recovery by nn_arcsec (<1.1 vs >=1.1) at representative
magnitudes 21.75/22.75/23.75 as a secondary table (donor nn travels with the
donor quintile row; this is a within-quintile diagnostic, labelled as such).

## Outputs and draft rule
Tables: recovery vs mag x quintile with errors (pixel primary+secondary,
catalogue primary+secondary), control FP rates, flux-ratio/SNR summaries,
crowding metric map figure (10-arcsec binned d0 cut-source counts), recovery
figure. Implications for LMC variable/cluster searches stated only as measured
limits (e.g. which (mag, quintile) cells are >50%/<10% complete in this frozen
measurement), not as speculation about other searches. Latent-image test: not
applicable to a completeness measurement on injected sources (no faint source
is claimed from a single date); stated in the draft.
Credit: Muse Ember 1.1 ONLY. Draft in skydex/muse_crowding/ with staging
limits (<=95 files, <4 MB, <=500 KB/file, <=150 KB/image), planted-bad-file
leftover-path proof, offline validator, HANDOFF.md current. No git/PR/publish.
Machine: 1 worker, nice/ionice, threads=1, load gate <27 (nothing at >=32),
<20 GB retained per process; L2 files deleted after use.

## Amendments
(none yet)

## Amendment A1 (2026-12-12, before any recovery result; script failure only)
The frozen donor pool (d0 CUT sources, mag<=22.5) contains no donors near true
magnitudes >23.25, so the first catalogue run failed with an empty donor range
before computing any recovery fraction. Correction: errors/sharpness donors are
drawn from the UNCUT d0 reference sample (psf_flux>0, psf_flux_err>0, finite),
whose observed magnitudes extend faintward; each donor is assigned a quintile
by the same cut-source N30 density grid (2-arcsec convolution of the 1,452,904
cut sources, looked up at the donor position) and an nn distance to the nearest
OTHER cut source (KDTree k=2 for cut donors, k=1 otherwise). The density
definition, quintile edges, magnitudes, trial counts and recovery cuts are
unchanged. This amendment was written after seeing only the traceback, no
recovery numbers.

## Amendment A2 (2026-12-12, before pixel injections)
Pixel-position N30 is computed by a 3-arcsec grid disk-convolution lookup
(same 30-arcsec radius definition and global quintile edges; 3-arcsec cells)
rather than per-position KDTree ball counts, for speed. Quota implementation:
15 injections per (magnitude x quintile) per detector (pooled target 45 per
cell over 3 detectors; achieved N reported per cell, shortfalls stated).
No recovery result had been seen when this was written.

## Amendment A3 (2026-12-12, before aggregating pixel recovery by quintile)
The pixel run log showed the all-L4-source N30 median in the three images
(1568/1363/1359) is offset from the cut-sample global edges (median 1185),
because the all-source catalogue is deeper than the cut sample used for the
quintile edges. Before any pixel recovery was aggregated by quintile, pixel
quintiles are therefore recomputed on a cut-equivalent basis: for each pixel
detector/exposure, L4 sources passing SNR>=10, mag<=22.5, 0.35<=sharpness<=1.10
(single-exposure catalogue, comparable to the d0 reference cut sample), N30 by
the same 3-arcsec grid, global edges applied. The as-run all-source quintile
(q_all) is retained as a secondary label. Magnitudes were assigned randomly
within q_all strata, so mag is independent of q_cut by construction; achieved
counts per (mag, q_cut) are reported. NN distance to the nearest cut source
and N2 (cut sources within 2 arcsec) at each injected position are also
computed in the same step. No pixel recovery number by quintile had been seen.

## Amendment A4 (2026-12-12, AFTER primary pixel results seen; secondary diagnostic only)
Primary pixel results (04 output) showed: (i) q_cut Q4 contains only 5 injected
positions in total (area-weighted random positions rarely reach the top
source-weighted quintile in these three detectors), so Q4 cells are
uninformative; (ii) blank forced fits reach SNR>=5 at 49.8% of random positions
(neighbour flux in the 15x15 stamp), so the frozen forced-fit recovery is not a
catalogue-detection completeness. A secondary diagnostic is therefore computed
from the existing measurements (no new injections): flux-consistent recovery =
primary criteria PLUS 0.5<=fitted/true<=2.0, tabulated by mag pooled and by
q_cut where n>=20; and recovery/blank rates for the isolated subset
nn_arcsec>=2 (no cut source within 2 arcsec of the injected position).
The frozen primary table remains the headline pixel result; this diagnostic
does not replace it.
