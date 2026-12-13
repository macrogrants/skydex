# muse_crowdbulge — frozen rules (written before any bulge density/injection)

Frozen: 2026-12-12 (before any density, nearest-neighbour, or injection number
for this task was computed; only catalog geometry — field centres in
code/bulge/common.py, LC reference-exposure indices, file lists — was read).
Amendments must be dated below with what had been seen.

## Novelty gate (checked first, 2026-12-12)
- skydex/muse_crowding/roman-lmc-completeness-vs-crowding-limits/ (PR 898 in
  progress-muse.md) measures completeness vs crowding in program 1018 (LMC
  bar, F146, date-A reference catalogues). It is program 1018 only.
- Grep of skydex/ drafts and progress-muse.md for bulge/program-1054 crowding,
  source-density-vs-subfield, and completeness-vs-crowding returns no 1054
  crowding-limit entry; 1054 entries found are variable recovery (PR 908),
  bulge PNe (muse_bulgepn), Cepheid/RR-Lyrae/eclipse/transit searches, and
  incidental crowding mentions. code/muse_crowding is the LMC agent's folder.
- This task is therefore distinct: program 1054 bulge subfields (6 pointings)
  x detectors, F146 (primary), with per-subfield crowding limits. If a
  duplicate 1054 crowding entry is found later, stop and hand off.

## Question
In program 1054 (Galactic bulge survey, 6 subfields f0..f5 along a strip,
18 WFI detectors each, F146 primary): how dense are catalogued sources per
subfield/detector, what is the nearest-neighbour separation distribution,
and where (magnitude x crowding) do catalogues become incomplete/confused?
Measured by (a) catalogue densities/NN from the cached bulge LC master
catalogues (all 6 subfields x 18 detectors, night 2), and (b) injected-source
recovery on real bulge L2 stamps (empirical-PSF forced fit, labelled as such;
full L4 detection/deblending is NOT rerun), plus a catalogue-level injection
secondary. Catalogue density vs seeing/PSF is reported plainly as a secondary
axis (per-exposure sharpness/roundness in the LC files).

## Stamp/subfield selection (frozen, geometry only, before densities)
- Catalogue density: ALL subfields f0..f5 x detectors wfi01..wfi18, night-2 LC
  masters work/bulge/lc/f{0..5}_n2_wfi*.npz (built by code/bulge/02 from the
  public L4 catalogues). No subfield dropped after seeing densities.
- Pixel injections: subfields f0, f3, f5 — first, middle (index 3 of 0..5),
  and last strip pointings in code/bulge/common.py FIELD_RA/DEC order,
  chosen by strip position before any density was computed. Detectors
  wfi01 and wfi18 (first/last SCA numbers, spanning the focal plane).
- Pixel exposure per subfield: the night-2 wfi01 LC reference exposure
  (iref in f{field}_n2_wfi01.npz; code/bulge/02 rule = median source count
  among non-first-of-visit exposures — a quality rule, frozen here, not a
  density choice). Same exposure for both pixel detectors of that subfield.
- Pixel quota: 12 injections per (true mag x crowding quintile) per
  (subfield,detector), magnitudes 20.5,21.5,22.5,23.5,24.5,25.5 (same grid
  as the LMC entry for comparability); positions uniform random in detector
  pixel space, 40-pix interior margin, >=30-pix separation between injections
  in the same image, seed 20261212. Achieved counts/unfilled cells reported.

## Catalogue crowding metric (frozen definitions; numeric edges from step 01)
Step 01 (01_density.py) runs BEFORE any injection and writes
work/muse_crowdbulge/crowding_meta.json: source-weighted N30 quintile edges.
- Cut sample (LC masters, night 2): median-over-night-2 psf_flux > 0,
  mag = 31.4-2.5log10(median psf_flux) <= 22.5, median sharpness in
  [0.35,1.10]. (LC masters do not store psf_flux_err; this is a master-
  catalogue cut sample, labelled as such — not one exposure's L4 sample.)
- N30 = other cut sources within 30 arcsec (grid disk convolution, pixel
  scale derived per detector from LC ra/dec vs x/y linear fit; expected
  ~0.11 arcsec/pix, value reported). Secondary: N2 (within 2 arcsec),
  nn_arcsec (KDTree nearest other cut source), fractions with nn < 0.11,
  0.22, 0.55, 1.1 arcsec (1,2,5,10 pix) by subfield and by magnitude bin.
- Densities reported per subfield and per detector: cut sources per
  arcmin^2 of detector active area (4088x4088 pix x scale^2), N30 quantiles,
  nn quantiles. image_flags are NOT a cut (OTHER_BAD_PIXEL lesson).
- Seeing/PSF secondary: per-subfield night-2 median LC roundness/sharpness
  over exposures, and per-detector median catalogue sharpness of the cut
  sample; stated plainly, not used as a selection cut.

## Pixel injections (frozen method)
Adapted from the frozen LMC measurement (code/muse_crowding/03), re-pointed
at program 1054: per (subfield,detector), download that exposure's L4 _cat
and L2 _cal for F146, build empirical PSF from bright isolated L4 stars
(mag 18-20.5, no neighbour within 15 pix, 15x15 stamps, annulus background,
>=20 stamps or detector dropped with reason), counts-per-nJy from the same
stars. Inject PSF stamps at the frozen positions/magnitudes.
- Stratification quintile q_cut is computed at each position from the
  CUT-equivalent L4 sources of that same exposure/detector (SNR>=10,
  mag<=22.5, 0.35<=sharpness<=1.10; N30 by 3-arcsec grid), using the global
  edges from step 01. q_all (all L4 sources) retained secondary.
- Measurement: 15x15 stamp, weighted linear PSF+constant fit over centroid
  grid offsets {-1,-0.5,0,0.5,1} pix, weights from L2 err, dq==0 pixels only.
  Primary recovery: SNR>=5 AND centroid offset <=1.42 pix. Secondary:
  SNR>=10; flux-consistent (primary AND 0.5<=fitted/true<=2) is reported as
  a PRE-DECLARED secondary diagnostic here (not an after-the-fact rescue),
  because the LMC entry showed forced-fit SNR alone is neighbour-dominated.
- Controls (same positions/magnitudes): (i) blank = uninjected image;
  (ii) inverted = subtract the same PSF; (iii) shuffled positions = blank
  measurement at mirrored positions (x -> nx-1-x, same y, mag labels travel
  with the original row). Sparse-field comparison = f5 (far strip end) vs
  f0 (near end) recovery at matched magnitude/quintile cells as achieved.
- L4 donor sample for the catalogue-level secondary is saved by this step
  (flux, err, sharpness, mag, N30_cut at source, subfield, detector).

## Catalogue-level injections (frozen secondary)
Donors = saved L4 samples from the 6 pixel (subfield,detector)s. True mags
20.25..25.75 step 0.5; 2000 trials per (mag x subfield f0/f3/f5); donor from
that subfield with observed mag within +-0.75 of true (widened +-1.5 if
<500 donors, counts reported; widened bins flagged unreliable).
Observed flux = true + Normal(0, donor psf_flux_err); sharpness = donor's.
Primary: SNR>=10 AND 0.35<=sharpness<=1.10. Secondary split by q_cut
quintile of the donor position and by nn (<1.1 vs >=1.1 arcsec).
Controls: blank, inverted, and shuffled-quintile (quintile labels permuted
among donors within subfield) — shuffled must show no quintile trend if the
quintile axis is to be interpreted.

## Outputs / draft rule
Tables: per-subfield/detector density + NN quantiles; density and
nn<2pix fraction vs magnitude bin per subfield; pixel recovery (primary,
SNR>=10, flux-consistent) vs mag by subfield and by q_cut with binomial
errors and achieved n; control rates (blank/inverted/shuffled); catalogue-
level recovery vs mag by subfield/quintile. Crowding limit stated per
subfield as the faintest magnitude at which flux-consistent pixel recovery
stays >=0.5 (and >=0.8) at achieved n>=20, else 'not reached/not estimable'.
Figures viewed before staging. Latent test not applicable (no faint source
claimed; injected known positions) — stated in draft.
Credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by
"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". claim:/reproduce:/images complete.
Stage <=95 files, <4 MB total, <=150 KB/image, <=500 KB/file; planted-bad-
file staging test; offline validator exit 0. HANDOFF.md current.
Machine: 1 worker, nice -n 19 ionice -c3, threads=1 env, launch gate
1-min load <27, start nothing at >=32 (AGENTS_COMMON ceiling), own folders
ONLY code/muse_crowdbulge/, work/muse_crowdbulge/, skydex/muse_crowdbulge/.
No git/PRs/publishing. L2/L4 raw files deleted after use.

## Amendments
- A0 (2026-12-12, script failures only, before any recovery number): 01 used
  cKDTree.query_ball_point unpacking incorrectly (traceback, no output kept);
  fixed to the scalar return. density_vs_mag NN fractions initially included
  self-matches for cut sources (distance 0); found when inspecting the first
  tables, fixed to exclude self (k=2, second neighbour for cut members) and
  step 01 rerun. Pixel injections used position-based NN (no self-match) and
  are unaffected; catalogue-level donor NN is recomputed excluding self in
  step 04 (sample-based, labelled there).
- A1 (2026-12-12, AFTER pixel/catalogue results seen; flagging only): the f3/f5
  single-exposure L4 donor catalogues truncate near F146 20, so catalogue-level
  bins faintward of ~21 in f3/f5 have donor pools <500 even after widening.
  Such bins are flagged unreliable/not estimable in tables and no claim rests
  on them. This does not change any frozen cut, grid, or pixel result; it
  prevents quoting recovery fractions from near-empty donor pools. The
  truncation itself is reported as a measured depth result.
