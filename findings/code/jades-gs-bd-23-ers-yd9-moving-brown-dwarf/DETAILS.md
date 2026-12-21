# JADES-GS-BD-23 = [LBW2011] ERS.YD9: full evidence

Written by `build_md.py` from `results.json`, like the finding page. The page gives the summary; this file keeps every test, caveat and control.

## Evidence

- **What is new here.** Hainline et al. 2025 (arXiv:2510.00111) found JADES-GS-BD-23 as a brown dwarf. They fit it with sub-solar metallicity models and note that such objects are consistent with being thick-disk and halo subdwarfs. Lorenzoni et al. 2011 catalogued the HST source ERS.YD9 as a z ~ 8 galaxy candidate. The same paper (arXiv:2510.00111) links a different source, JADES-GS-BD-7, to a Lorenzoni et al. object. This page adds the link between ERS.YD9 and JADES-GS-BD-23 and a 14-year proper motion.
- **Identity (a post-hoc check, not a prediction made in advance).** The method was not frozen before the HST source was first seen; `AMENDMENTS.md` lists every change, and `superseded_runs.json` keeps the earlier runs.
  - The JWST-only motion (4 F444W pairs, all from first epoch jw01895-o001) predicts where the dwarf was in each HST stack. A 1-FWHM (0.142") search there finds a source in both. Each source has three SNRs, from local noise in a 20" box, from the search cutout, and from the tie cutout.
    - HST 2009-09-20: SNR 7.0 / 5.7 / 6.3, 0.085" from the prediction.
    - HST 2010-10 to 2012-02: SNR 5.7 / 5.3 / 3.8, 0.105" from the prediction. The tie SNR is below 5, so this stack is supporting evidence, not a second detection. The stack also spans 1.35 yr, over which the dwarf moves about 90 mas (0.6 FWHM), so its image is smeared.
  - **Noise peak.** The same 1-FWHM search at random positions in the same stacks finds a peak at or above the search SNR (5.7 and 5.3) 23 of 3000 and 29 of 3000 times (0.0077 and 0.0097). These per-stack rates include real faint sources (about 436 and 549 per arcmin² at that SNR). Noise is independent between the stacks, so the product 7.4e-05 (95% upper limit 0.00014) bounds only noise peaks, or 0.009 expected across the 122 sources measured in the sweep that found this one (`sweep_sources.json`). A real unrelated source would appear in both stacks: that is the static case below.
  - **Static source.** A static object at the HST position would serve both stacks, so the test that matters is JWST. Such a source would have the dwarf's own JWST flux (SNR 35.6, 76.3, 28.7). In 300 trials with fakes of that flux, each displaced by the HST-to-JWST position error (61 mas per axis), a peak search within 0.18" (3 × the position error) reads at or below the observed maximum (SNR 3.9) in all three JWST images 2 of 300 times. Combined with the 0.0077 chance of an unrelated source near the prediction: 5.1e-05 (95% upper limit 0.00023). Each trial draws one Gaussian position error and searches out to 3 sigma, so about 0.011 of bright fakes are missed whatever the data: this rate measures the tail of the assumed error, not JWST's depth.
    - The forced-aperture version follows the frozen threshold (the largest absence SNR, 1.94), but it was changed after its first run to per-epoch position errors and a joint test across images (`AMENDMENTS.md`). It gives 0 of 300 (< 0.0033) for 2009 and 31 of 300 for 2010-2012. The round-2 run had used a 2010-2012 threshold of 0.83 and got 16 of 300 (`superseded_runs.json`). The very first run of the frozen test was overwritten; its per-image rates are quoted in `AMENDMENTS.md`.
    - The forced-aperture version gets most of its power from the two F444W images, which assumes an impostor as red as the dwarf. In F150W alone the false-absence rates are 0.3067 (forced) and 0.0067 (peak search) for 2009, and 0.6933 and 0.0133 for 2010-2012. With the F150W-only peak-search rate, the static chance for 2009 is 5.1e-05, the same as with all three images, because the peak-search rate is set by the geometry of the Gaussian error, not by image depth.
    - All these rates depend on the search radius and on the Gaussian model of the HST-to-JWST position error, whose size is set by an error scale measured on JWST, not HST.
  - **Independent start.** The ERS.YD9 catalogue position, corrected by the measured catalogue frame offset (below), uses no JWST information. It lands 0.034" from the JWST-only prediction, and its 1-FWHM search finds the same source. For a Bouwens et al. 2015 source landing within 1 FWHM of a given point by chance, the catalogue density gives 0.00055. This rate was added after the frozen rules and is not used in the claim.
  - **Catalogue frame offset.** 129 Bouwens et al. 2015 sources within 120" sit at (-156, 381) ± (5, 5) mas (E, N) from their positions in the 2009 stack, with a per-source scatter of (56, 60) mas. ERS.YD9's catalogue position sits at (-172, 294) mas, and the Bouwens et al. 2015 entry for the same object at (-92, 384) mas. After removing the frame offset, ERS.YD9's residual is (-16, -88) mas, larger than 68% of field sources: ordinary in 2009. In the shallower 2010-2012 stack, only 14 sources match: the offset is (-100, 341) ± (20, 24) mas (2.7 and -1.6 sigma from 2009), and ERS.YD9's residual is the largest of them, as expected for a source that moved about 0.13" between the 2009 catalogue epoch and this stack.
  - The 2023 position is empty in both HST stacks at every radius scanned (confirmed). Searching from the uncorrected ERS.YD9 catalogue position finds the source only at radius >= 0.35" in the 2009 stack and >= 0.45" in the 2010-2012 stack.
- **Now empty.** At the HST-measured positions, moved into the JWST frame with the measured frame offset, JWST forced SNR is -0.2, 0.1, 1.9, 0.7, -1.0, 0.8 in F444W jw01895-o001, F444W jw01180-o022, F150W jw01180-o022 (per HST epoch). The dwarf itself is at SNR 35.6, 76.3, 28.7. "Empty" holds for forced apertures. A peak search within 0.18" of the 2009 position finds at most SNR 3.9; within 0.44" of the 2010-2012 position it finds an SNR 5.2 source in F444W jw01180-o022. The static-source test uses these observed peaks as its thresholds.
- **Motion.**
  - HST 2009 -> JWST: (65.8, -8.0) mas/yr over 14.15 yr, tied through 70 field sources; adopted error ± 4.3 per axis.
  - HST 2010-10 to 2012-02 -> JWST: (64.6, -9.2) ± 12.0 mas/yr over 12.25 yr. Stack epochs are exposure-time-weighted.
  - JWST only: (66.0, -4.3) ± 7.1 mas/yr. Its pairs share one epoch, so it counts as one measurement. It differs from the adopted motion by 0.01 sigma (E) and 0.44 sigma (N). This comparison can fail: the HST position was confirmed from the independent catalogue start, not only from the JWST prediction.
- **Null that can fail (JWST pair).** 150 stationary fakes at the target's flux. The largest apparent motion the search allows is 145 mas/yr; the fakes reach at most 18.2 (99th percentile 16.9), against the observed 66.3.
- **HST error budget.**
  - 197 fakes at the target's flux in the 2009 stack: centroid scatter (13.5, 14.2) mas per axis, 1.48 times the analytic error (Gaussian with the pipeline HST width (FWHM 0.142")). The 2010-2012 stack: (17.8, 17.7) mas.
  - The injection-based shift error is 35.6 mas; the pipeline error (systematic floor plus the faint-source scale fallback control 1.79) is 61.0 mas. The larger is adopted, by the rule written before the test (that freeze is unverified: `AMENDMENTS.md`).
  - Neighbour galaxy 2.62" away (2.0" W, 1.7" N, SNR 13.5; the brightest point-like detection 1.0-3.5" away, by the frozen rule; extended galaxies are not in the detection list): 100 fakes on a ring at the target's distance show a bias at the target of (0.3, 0.5) ± (1.6, 1.5) mas; not significant, not applied. The much brighter galaxy 4.58" away (3.8" E, 2.6" N, SNR 605), tested the same way after the review (77 of 100 ring fakes recovered; lost fakes sit a median 123 deg from the target's direction around the galaxy, recovered ones 95 deg; the 27 recovered within 60 deg show a pull toward the galaxy of 1.5 ± 2.5 mas): bias (1.8, 0.7) ± (2.0, 2.3) mas in 2009, not significant. In 2010-2012 it is (3.5, 6.7) ± (2.0, 2.1) mas, significant: it would move that stack's motion by (0.29, 0.55) mas/yr, small against its ± 12.0 mas/yr error. Both are reported, not applied. Ring fakes within 0.4" of other sources are rejected. A local-background subtraction changes the motion by (0.19, 0.09) mas/yr (sensitivity only).
  - Real faint field sources through the tie: n = 2 (2009) and 5 (2010-2012), too few to be informative.
- **Known answers.**
  - Published brown-dwarf motions through JWST pairs (arXiv:2611.08346 Table 5): 7 of 14 attempted pairs measured, max |z| = 1.33 per axis. Failures (7): 4 target SNR or centroid, 1 coverage or edge, 2 reference sources. Those published motions come from JWST epochs that overlap these, so agreement is partly shared data.
  - Spectroscopic z = 14 galaxy: 2 of 3 pairs measured, at most 2.68 sigma (19.1 mas/yr); chi2 = 10.48 on 4 dof against zero (p = 0.0331, approximate: its pairs share an epoch). Read as an error check, JWST pair errors may be low by about 1.62x (point estimate); scaled up by that factor, the JWST-only check of this target would agree even more closely. The adopted motion uses the HST tie, not these errors.
  - Through the HST tie: none. Of the 7 brown dwarfs with published motions, 7 stacks could be built for 6 of them and 0 gave a measurable HST detection. The fake-source test above is the only check of the HST tie.

## Measured

- Adopted motion (HST 2009 -> JWST 2023): mu_E = 65.8, mu_N = -8.0 mas/yr, ± 4.3 per axis.
- Displacement 0.939" = 15.4 sigma.
- HST detections (local noise / tie): SNR 7.0 / 6.3 (5 products, 4 visits) and 5.7 / 3.8 (8 products, 5 visits). JWST F150W reference: SNR 35.4 at the centroided peak (28.7 in a forced aperture at the JADES catalogue position).

## Inferred

- **Distances** are not measured here. They are the three SED fits of arXiv:2510.00111 Table 7, with statistical errors only: LOWZ: T_eff 849 K, [M/H] -1.5, 1020 (-10/+20) pc, chi2_red 8.61; ATMO2020: T_eff 872 K, [M/H] -1.0, 1090 (-40/+30) pc, chi2_red 8.8; Sonora Elf Owl: T_eff 527 K, [M/H] -0.9, 1330 (-200/+170) pc, chi2_red 0.93. The best by chi2 is Sonora Elf Owl. The other two fit poorly, and the three disagree by more than their errors.
- **Tangential velocity:** 4.74 mu d = 318-472 km/s across all fits and distance errors.
- **Population test.** Each Bensby, Feltzing & Oey (2014, Table A.1) velocity ellipsoid (thin (35.0, 20.0, 16.0, -15.0), thick (67.0, 38.0, 35.0, -46.0), halo (160.0, 90.0, 90.0, -220.0); sigma_U, sigma_V, sigma_W, V_asym in km/s) is projected onto the sky at each distance from 300 to 2000 pc, with the measurement error included. These are solar-neighbourhood, in-plane ellipsoids; at about 1 kpc below the plane the thick disk is hotter and lags more, so only approximate 3-sigma threshold distances are given, not tail probabilities.
  - Thin disk disfavoured at > 3 sigma (p < 0.0027) for d > 325 pc.
  - Thick disk disfavoured at > 3 sigma for d > 625 pc. With a stress-test thick disk (Bensby thick disk with dispersions x 1.3 and asymmetric drift x 2.0; a stress test, not a published ellipsoid): d > 900 pc. The stress factors are a judgement, not taken from a model of the thick disk at this height. These thresholds come from Gaussian tails of the ellipsoids, so read them as approximate.
  - Halo consistent (p >= 0.0027) for 300-1750 pc.
  - All three SED distances, including their lower errors, are >= 1010 pc.
- **Expected motions** at the best-fit distance (1330 pc): thin disk (4.0, 0.1), thick disk (7.2, -3.2), halo (24.7, -21.8) mas/yr.
- **Height:** 0.80-1.20 kpc below the plane.
- **Assumptions:** astropy Galactocentric v4.0 solar motion; solar peculiar motion (11.1, 12.24, 7.25) km/s (Schönrich, Binney & Dehnen 2010); flat rotation at 233.4 km/s; radial velocity unmeasured and marginalised (the test uses the projection of each 3-D ellipsoid onto the sky).

## Confidence

- **That ERS.YD9 is this brown dwarf:** high, computed. Noise peaks at both predicted spots have chance 7.4e-05; a static source near the prediction that JWST misses has chance 5.1e-05 (model-dependent, see above); and the catalogue position, once corrected for the measured frame offset, lands 0.034" from the JWST prediction.
- **That it moves at the stated rate:** high, computed, from one HST stack at tie SNR 6.3, a weaker second stack (tie SNR 3.8) and one JWST pair, with the JWST fake-source null and the HST fake-source error budget. No known-answer object could be put through the HST tie.
- **Thick disk disfavoured:** computed, from Gaussian tails, for distances beyond 625 pc (900 pc in the stress test). The published distances sit beyond both, but they come from SED fits that disagree.
- **Halo membership:** a judgment call. It is consistent at the published distances, rests on tangential motion only, and needs a parallax or radial velocity to become a measurement.

## Left out

- HST WFC3/IR products not used (51 of 64; each listed with its reason in results.json): 20 older-pipeline products (not HAP single-visit); 16 grism exposures; 12 detection images; 2 F105W images; 1 F098M images.
- HST single visits: they are used only inside the two stacks.
- Not tried: a 2015.94 F153M image, a possible third HST epoch left out by the product rule (not a HAP single-visit product).

## Open questions

- A parallax (about 0.75 mas at 1330 pc) or a NIRSpec radial velocity would turn the halo inference into a measurement.
- **Other moving brown dwarfs in the same catalogue?** A follow-up sweep (`contamination_sweep.json`) checked Bouwens et al. 2015 z >= 6 candidates for motion between HST (2009-2013) and JWST. This target is the only mover: 1 of 908 screened (0.11%; 95% upper limit 0.52%). 39 missing sources were too faint in HST to test, so up to 4.4% is not excluded; 653 of 1561 candidates were not screened. The test that removed 3 first-pass impostors was added after results were read.

## Reproduce

Run, in order:
1. `python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/reproduce.py --cache ./bd23_cache --out findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json`
2. `python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/make_figures.py --results findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json --cache ./bd23_cache --assets findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf`
3. `python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/build_md.py --results findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json --out findings/jades-gs-bd-23-ers-yd9-moving-brown-dwarf.md`

This run: started 2026-12-20T18:55:22+00:00, finished 2026-12-20T20:48:17+00:00, Python 3.12.15, numpy 2.5.5, scipy 1.18.1, astropy 8.0.3, photutils 3.1.1, s3fs 2026.9.0, requests 2.34.2. Method changes, and the rules written before the round-2 tests, are in `AMENDMENTS.md`. That freeze is not verifiable: there is no hash or earlier commit.

## Corrections

- none
