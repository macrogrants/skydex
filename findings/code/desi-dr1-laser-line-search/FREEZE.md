# FREEZE — narrow-line ("laser beacon") search in DESI DR1 single-exposure spectra

Written 2026-12-12, before any spectrum flux was read. Only file headers, the FIBERMAP of one
cframe (to learn the format) and the public exposure/tile tables had been opened.

## 0. Question and claim discipline

Do DESI DR1 single-exposure spectra contain unresolved emission lines that survive instrument,
sky and astrophysical explanations, as a continuous monochromatic optical beacon would produce?
The headline is what the checks show. We never claim a technosignature. A surviving line is a
"unexplained narrow-line candidate", nothing more. A null with injection limits is a result.

## 1. Data and sample

- DESI DR1 (`iron` reduction), public: `https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/`.
- Unit of search: one fiber in one exposure ("single-exposure spectrum"), the `cframe-{b,r,z}{petal}-{expid}`
  files (sky-subtracted, flux-calibrated, 1e-17 erg/s/cm2/A, 0.8 A pixels, with the per-fiber
  resolution matrix). Sky model: `sky-{cam}{petal}-{expid}`. Redshifts: `tiles/cumulative/{tile}/{night}/redrock-*`.
- Sample: tiles from `tiles-iron.csv` with SURVEY=main and PROGRAM in {dark, bright, backup}, shuffled with
  numpy `default_rng(1213)`. Tiles are taken in that order with ALL their science exposures in
  `exposures-iron.csv` (EFFTIME_SPEC > 0, EXPTIME >= 60 s), so same-tile repeats are available for persistence.
- Pilot: the first tiles in that order until >= 100,000 target single-exposure spectra (OBJTYPE=TGT,
  FIBERSTATUS==0). Scale-up: the following tiles in the same order, as far as the Mini's budget allows
  (target ~1,000,000; files streamed and deleted after processing; <= 12 GB per process).
- Controls: all sky fibers (OBJTYPE=SKY, FIBERSTATUS==0) in the same exposures.

## 2. Detection (per camera spectrum)

- Good pixel: IVAR > 0 and MASK == 0. Ignore 15 px at each camera end.
- Continuum: 51-pixel running median of flux (bad pixels interpolated first). Residual r = flux - continuum.
- Noise: s = 1.4826 MAD(r sqrt(ivar)) over good pixels; if s > 1, ivar_eff = ivar / s^2 (inflate only).
- Kernel: the fiber's own line-spread function at pixel j = column j of its resolution matrix
  (desispec diagonal convention, offsets +5..-5), normalised to unit sum. This is exactly what an
  unresolved line looks like in that fiber at that wavelength.
- Matched filter: SNR_j = sum K r w / sqrt(sum K^2 w), w = ivar_eff; line flux F_j = 0.8 A * sum K r w / sum K^2 w.
  Require the centre pixel and >= 9 of 11 kernel pixels good.
- Detection: local maxima of SNR_j with SNR >= 7.0 (primary). SNR >= 6 is kept as a diagnostic tier only.

## 3. Width test (unresolved)

Weighted least-squares Gaussian + constant fit over +-6 px; sigma_fit compared with the kernel's
second-moment sigma_LSF. Unresolved if sigma_fit / sigma_LSF lies in a window W. Frozen rule for W:
the 1st-99th percentile of that ratio for injected unresolved lines recovered at SNR >= 7 in the
tuning phase (sec. 8). Starting value [0.70, 1.40] if tuning is not done.
This rejects resolved astrophysical lines and narrower-than-PSF features (residual cosmic rays, hot pixels).

## 4. Instrument / artifact vetoes (applied to targets and sky fibers identically)

- A1 mask: any MASK bit within +-3 px of the peak.
- A2 extraction chi2: max CHI2PIX within +-2 px > 4 and > 3x the fiber's median CHI2PIX.
- A3 edges: within 15 px of a camera end.
- A4 multi-fiber coincidence: >= 2 other fibers (target or sky, any petal) in the same exposure and camera
  with an SNR >= 5 peak within +-2 px.
- A5 neighbour track/crosstalk: a fiber with |dFIBER| <= 2 in the same petal with forced SNR >= 4 at the
  same pixel (+-1) and forced flux >= 0.3 x the candidate's flux.
- A6 camera overlap: if the line falls in a b/r or r/z overlap, the other camera's forced SNR must be >= 2
  when its expected SNR (candidate flux / other-camera flux error) is >= 5; else reject.

## 5. Sky vetoes ("absent in the sky spectrum")

- S1 sky model: in the exposure's sky model for that fiber, compute the same matched filter on
  (sky - 51 px running median of sky); contrast C = sky line amplitude / running-median sky.
  Reject if any pixel within +-2 px of the peak has C > 0.5.
- S2 sky-fiber rate mask: 1-px wavelength bins (per camera) where the rate of SNR >= 5 peaks in sky fibers,
  over all processed exposures, exceeds 10x the camera median rate (and >= 5 peaks) are masked.
- S3 line list: within 2 A (vacuum) of known airglow / light-pollution lines: [OI] 5578.9, 6302.0, 6365.5;
  Na D 5891.6, 5897.6; Hg 4047.9, 4359.6, 5462.3, 5771.2, 5792.3; low-pressure Na 5684.2, 5689.7, 8185.5, 8197.0.

## 6. Astrophysical labels (targets only; labelled, not hidden)

- K1 redshifted lines: within max(3 A, 300 km/s) of a standard emission line at the target's redrock Z
  (Lya, NV, SiIV, CIV, HeII 1640, CIII], MgII, [OII] 3727/3730, [NeIII] 3870, H8-H-delta, H-gamma,
  HeII 4687, H-beta, [OIII] 4960/5008, HeI 4473/5877/6680/7067, [OI] 6302/6366, [NII] 6550/6585, H-alpha,
  [SII] 6718/6733, [ArIII] 7138, CaII 8500/8544/8664, [SIII] 9071/9533, Pa lines in range) -> KNOWN_ASTRO.
- K2 the same list at Z = 0 (chromospheric / local emission) -> KNOWN_ASTRO_Z0.
- K3 targets whose redrock SPECTYPE is GALAXY or QSO and the line is unmatched: POSSIBLE_BACKGROUND_EMITTER
  (a lone line in a galaxy fiber is most simply a background line emitter). Stars (SPECTYPE STAR, or
  Gaia parallax/error > 5) are the beacon-relevant hosts.

## 7. Persistence

For each survivor, every other exposure of the same TARGETID in the processed set (and, for final
candidates only, extra DR1 exposures fetched on demand): forced matched filter at the candidate
wavelength (max over +-2 px). SNR_exp = F_cand / sigma_F(other).
- PERSISTENT: forced SNR >= 3 in every other exposure with SNR_exp >= 5, and at least one such exposure.
- NOT_PERSISTENT: forced SNR < 2 in some exposure with SNR_exp >= 5 (rules out a continuous beacon).
- UNTESTED: no other exposure with SNR_exp >= 5.

Final candidate = detection + width + A1-A6 + S1-S3 + not KNOWN_ASTRO(_Z0) + (PERSISTENT or UNTESTED).
Tiers reported separately: stellar host vs galaxy/QSO host; PERSISTENT vs UNTESTED.

## 8. Tuning, blinding and injection-recovery

- Tuning phase (before target detections are looked at): only sky fibers and injected lines may be used
  to set W (sec. 3) and to check A2/S1/S2 behave. Any threshold change is written as a dated amendment
  in FREEZE_AMENDMENTS.md and committed BEFORE target-fiber detections are produced.
- Injection: in a random 20% of target spectra, add one LSF-shaped line (the fiber's own kernel) at a
  uniform random wavelength in the camera and line flux log-uniform in [1e-18, 1e-15] erg/s/cm2,
  then run the whole pipeline (all vetoes). Recovered = a final survivor within +-2 px.
  Report completeness vs injected flux and vs injected SNR, per camera; quote 50% and 90% flux limits and
  the fraction of wavelength lost to masks. Injected spectra are never counted as candidates.

## 9. False-positive budget

- Primary: the same pipeline (detection, width, A1-A6, S1-S3, persistence where testable) run on sky fibers.
  FP rate per spectrum = N_sky_pass / N_sky_spectra, with a Poisson 95% interval. Expected target FPs =
  rate x N_target. Caveat stated: targets carry continuum structure sky fibers lack.
- Secondary: the same pipeline on -flux of target spectra (negative "lines"), as a symmetry check.
- Verdict wording: if the number of target final candidates is consistent with the sky-fiber expectation,
  report "no excess over the false-positive budget"; candidates are listed either way.

## 10. Physical limits

For stellar targets with Gaia parallax/error > 5: EIRP limit = 4 pi d^2 F_90 (F_90 = 90% completeness flux
for that camera). Also the transmitter power for the published comparison convention (taken from the
prior-art papers, e.g. a 10 m diffraction-limited aperture), stated as a convention, not a model.

## 11. SDSS

SDSS DR17/DR19 BOSS per-exposure spectra (spCFrame) with the same rules (kernel = Gaussian with the
per-pixel wavelength dispersion WDISP) as a second phase if time and bandwidth allow; otherwise stated as
not done.

## 12. Deliverables

REPORT.md (candidates, FP rate, completeness, physical limits), blind clean-room referee (<= 3 rounds,
only FATAL blocks), release via science-publish (repo, Zenodo DOI, egress-gate PASS, LAUNCH_FACTS.md).
Nothing on X from this lane.
