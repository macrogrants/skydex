# Method amendments (dated)

No method was frozen before the target was found. It came out of an exploratory proper-motion sweep. Every change made after results were seen is listed here with its reason.

- **2026-12-14:** v1 (`pm` batch). Target searched within 1 FWHM of the stationary prediction. Systematic floor capped at 0.05". One global RNG.
- **2026-12-14:** v2. Target search widened to 0.35", after v1 was found blind to sources moving more than ~1 FWHM between epochs. Near-twin cross-filter pairs allowed.
- **2026-12-15:** v3. HST WFC3/IR support. For pixels coarser than 0.1", minimum centroid window 0.85 px and minimum aperture radius 1.5 px. Systematic-floor cap raised to 0.3", because HST→JWST reference residuals are 34–76 mas, and the run now flags when the cap is hit. Independent start positions per epoch. **This change was made after the first HST result was seen.**
- **2026-12-15:** the default search returned to 1 FWHM. The 0.35" radius gave the spectroscopic galaxy JADES-GS-z14-0 a false 121 mas/yr (a neighbor or noise lock in a shallow epoch). The HST epochs are now searched at 1 FWHM around the position predicted from JWST-only motion. A radius scan from the ERS.YD9 catalogue start is reported, not used.
- **2026-12-15:** fake-source placement now rejects mosaic edges and chip gaps.
- **2026-12-15:** after the hostile referee review:
  - The HST-tie injection null was removed. It could not fail, because its search window capped the fakes below the observed motion. It is replaced by a false-association rate and a null on real faint field sources.
  - The absence test now uses the HST-measured positions moved into the JWST frame.
  - A second HST epoch (2010–2012 stack) was added.
  - Thick-disk and halo velocity ellipsoids were added.
  - The per-call seeded RNG makes the numbers deterministic.
  - NaN is written as null.
  - Program PIs come from MAST.
  - The trials correction is stated.
- **2026-12-15:** the population velocity values were checked against a primary source. Bensby, Feltzing & Oey 2014 (A&A 562, A71, Table A.1; arXiv:1309.2631) lists thin disk (35, 20, 16, −15), thick disk (67, 38, 35, −46) and halo (160, 90, 90, −220) km/s, identical to the values used. The citation now points to that table. The 2003 paper first cited was not available to read, so it is no longer cited. No number changed.
- **2026-12-15:** run robustness (no method change). arXiv queries retry on HTTP 429 and 5xx after 15, 45 and 120 s, then stop the run instead of writing an error string into results.json. The run writes `results.json.partial` and replaces `results.json` only when it finishes, so a crash no longer leaves a half-written results file.

## Round-2 referee fixes: rules frozen 2026-12-15, before any of these tests was run (freeze unverified: see the round-3 section)

These rules were written down before the new tests below had produced any number. The final results file reports every row named here, whether it is adopted or not. No hash, timestamp file or earlier commit proves this, so the freeze is unverified.

- **Catalogue frame offset.** Bouwens et al. 2015 (VizieR J/ApJ/803/34, CfA mirror) sources within 120" of the target are matched to detections in each HST stack. The match uses two passes: first within 0.6", then within 1 FWHM after removing the median offset. The frame offset is the median of the catalogue-minus-HST positions, with a robust error (1.4826 × MAD / √n). It needs n ≥ 10, or the run stops. The ERS.YD9 catalogue offset is compared with it.
- **Independent HST start.** In the 2009 stack the target is also searched for within 1 FWHM of the ERS.YD9 catalogue position corrected by the measured frame offset, a start that uses no JWST information. **Adopted rule:** if this search and the JWST-predicted search find the same peak (centroids within 0.05"), the motion is unchanged and the HST–JWST agreement is reported as a test that could fail. If they find different peaks, the independent-start result is adopted, and the JWST-predicted result is reported as superseded.
- **HST fake-source precision.** For each HST stack, 200 fakes are made: Gaussians with the pipeline's HST width, at the target's measured flux. They are placed at blank positions 3–25" from the target and measured with the same 1-FWHM search from their true positions. The empirical per-axis centroid scatter (1.4826 × MAD) is σ_inj. **Adopted error rule:** the HST-tie error per axis is the larger of the pipeline error and √(σ_inj² + σ_JWST,target² + 2 × floor² + fit variance), converted to mas/yr.
- **Neighbour-galaxy bias.** 100 fakes are placed on a ring around the brightest detection 1.0–3.5" from the target, at the target's distance from it, at least 0.6" from the target. **Adopted rule:** if the mean bias along either axis exceeds twice its standard error, it is subtracted from the HST position and the corrected motion is adopted. Otherwise the bias is reported only. A local-background run (median filter about 1.5" wide, subtracted before centroiding) is reported as a sensitivity row and is never adopted.
- **Stack epoch.** The epoch of each HST stack becomes the exposure-time-weighted mean of its inputs' mid-exposure times. The midpoint of the extremes is no longer used.
- **Known answers through the HST tie.** JADES-GS-BD-8 and JADES-GS-BD-4 (published motions in arXiv:2611.08346) go through the same HST-stack-to-JWST tie. Their HST 2009–2012 stacks use the same product rule as the target. The search is 0.35" around the JWST position, with no motion prior. A control needs SNR ≥ 10 in HST to count. The result is reported as a per-axis z against the published motion.
- **Static-source alternative.** Fakes with the dwarf's own JWST flux are placed at blank JWST positions. The forced SNR is measured at the injected position plus a random offset drawn from the HST-to-JWST position error. The false-absence rate is the fraction of fakes at or below the largest observed absence SNR, or < 1/(n + 1) when none are.
- **Identity statistics.** The chance-coincidence rate is read at the fixed 1-FWHM search radius, not at the observed offset. It is reported per alternative: noise peak or unrelated source (product of the two stacks, with hit counts and Poisson 95% upper limits), and static source (the false-absence rate).
- **Population wording.** p-values are scanned over distance (300–2000 pc, 25 pc steps), for the Bensby 2014 ellipsoids and for a stress-test thick disk with dispersions × 1.3 and asymmetric drift × 2. The claim is stated as a distance threshold at p < 0.0027 (3σ), not as a tail probability.

### Added after the frozen rules, with reasons (2026-12-15)

- **Static-source test.** The frozen forced-aperture test is weak for JWST F150W: its aperture is only about 0.05" wide, while the HST-to-JWST position error is 61–147 mas, so a fake often falls outside the aperture. Two changes:
  - **Inside the frozen rule:** each HST epoch now uses its own position error instead of the larger one. The three JWST images are combined jointly, because a static source would have to be missing from all three at once, at the same wrong position.
  - **Added test:** a peak search within 3 × the position error. The frozen result is still reported.
  The first test run, before these changes, gave per-image false-absence rates of 0.21, 0.16 and 0.71, using the 147 mas error for both epochs.
- **Known answers through the HST tie.** Both frozen controls (JADES-GS-BD-8 and JADES-GS-BD-4) were not detected in their 2010–2012 HST stacks (SNR ≤ 3), and neither has 2009 coverage. The step now tries every brown dwarf with a published motion in arXiv:2611.08346, under the same rules.
- **Catalogue coincidence.** The independent start, from the ERS.YD9 catalogue position corrected by the measured frame offset, landed 0.034" from the JWST-only prediction. The chance that an unrelated Bouwens 2015 source lies within 1 FWHM of a given point is reported. It is computed from the catalogue's surface density and is not used in the claim.
- **Scope of the independent-start rule.** The frozen rule names the 2009 stack. The code also runs the independent-start search in the 2010–2012 stack. There it found nothing within 1 FWHM, because the catalogue position is a 2009 position and the dwarf had since moved about 0.13". So that stack used the JWST-only prediction, as the frozen rule requires, and the result is the same. Its motion moved from (63.7, −9.1) to (64.6, −9.2) mas/yr only because of the frozen change to an exposure-weighted stack epoch (baseline 12.42 to 12.25 yr).

## Round-3 fixes after the second referee review (2026-12-16)

- **Freeze not verifiable.** The round-2 rules above were written before those tests ran, but there is no hash, timestamp file or earlier commit that proves it. Treat that freeze as unverified.
- **Static-source threshold.** The frozen rule compares fakes with "the largest observed absence SNR". The code had used each epoch's own largest value (0.83 for 2010–2012) instead of the overall largest. It now uses the overall largest for both epochs, as frozen. The 2009 result does not change, because its own largest value was the overall largest.
- **Short-wave-only rates.** An impostor need not share the T dwarf's very red colour, so the static-source rates are now also reported for F150W alone, for both the forced-aperture and the peak-search versions. Per-image rates for the peak search are reported too.
- **Bright neighbour galaxy.** The frozen ring test uses the brightest detection 1.0–3.5" from the target. A much brighter galaxy sits 4.6" NE, outside that ring. The same ring test is now also run on the brightest detection within 6.0". It is reported and never adopted.
- **Bookkeeping.** HST exclusion reasons now separate grism exposures, and name the filter and epoch of each non-HAP product. Control failure reasons are counted separately for the published brown dwarfs and the spectroscopic galaxy.
- **Not tried.** A 2015 HST WFC3/IR F153M image is a possible third HST epoch. It is not a HAP single-visit product in the MAST query, so the product rule leaves it out. It was not tried.
- **After the round-3 referee review (no method change to any adopted number):**
  - SIMBAD TAP is retried twice per mirror. If every mirror fails, the page lists SIMBAD as failed instead of as checked.
  - The static-source result now carries a 95% upper limit. The page says that its rate is set mostly by the tail of the assumed Gaussian position error.
  - The ring tests record where the lost fakes fall around the galaxy, and the pull for recovered fakes within 60 degrees of the target's direction.
  - `results.json` refuses to save if it contains a local path or an internal name in any known form.
  - The round-2 static-test results are archived in `superseded_runs.json`.
