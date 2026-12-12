---
id: roman-1054-bulge-ir-variables
name: "15 Infrared Variable-Star Candidates 13′ from the Galactic Centre in an Early Roman Bulge-Survey Field"
batch_count: 15
short_description: "15 faint stars near the Galactic Centre that changed brightness within 5 hours in Roman infrared images"
claim: "15 point sources in one Roman WFI F146 field 13′ from Sgr A* (program 1054, 2026-09-29/30, 35 exposures over 5.0 h) vary by 0.11–0.33 mag with time-correlated light curves that survive a visit-group-shuffle control (16 real passes incl. a known binary vs 1.0 expected by chance); none is listed in SIMBAD, Gaia DR3 or AAVSO VSX as of 2026-12-12. The lead, 15817, also shows a candidate period of 0.665264 d in 2010–2019 VVV data (stronger than 197–198 of 200 similar field stars). They are candidates; roughly one may be a statistical false positive."
claim_type: new discovery
status: candidate
kind: variable-star-candidates
moving: false
discoverer: "Ruturaj Bhosale (@RUTURAJROCks)"
discovered_date: "2026-12-12"
viewer: data-plot

images:
  cutouts:
    - src: findings/assets/roman-1054-bulge-ir-variables/lead_max.webp
      label: "Lead candidate 15817 at its brightest · Roman WFI01 F146 · 2026-09-30 01:37 UT"
    - src: findings/assets/roman-1054-bulge-ir-variables/lead_min.webp
      label: "Lead candidate 15817 at its faintest · same scale · 2026-09-29 22:17 UT"
    - src: findings/assets/roman-1054-bulge-ir-variables/lead_vvv_fold.webp
      label: "Lead 15817: VVV Ks 2010–2019 folded at the candidate period 0.665264 d (blue) with the Roman night (red; its phase and a 1.20× amplitude scale are fitted)"
  cutout_label: "Roman WFI F146 (WFI01), detector frame, not rotated · same display stretch in both frames"
  crosshair: [0.50, 0.50]
  fov_arcsec: 2.75
  scale_label: "2.75″ across · 25 × 25 native 0.11″ pixels, enlarged without smoothing"

coords:
  ra_deg: 266.675883
  dec_deg: -29.209017
  epoch_mjd: 61312.96

identifiers:
  - "Roman-1054 WFI01 star 15817 (lead)"
  - "OGLE-BLG-ECL-098452 (known eclipsing binary, recovered blind as a canary; not claimed)"

summary_rows:
  - label: batch
    value: "15 variable-star candidates · Δ 0.11–0.33 mag in 5 h"
    dim: "from 15,781 stars with ≥ 80% coverage on one Roman detector (WFI01) of a repeated bulge pointing"
  - label: lead
    value: "15817 · eclipse-like 0.26 mag dip, minimum ~1.7 h into the window"
    dim: "pixel-level aperture ratio 1.33 vs catalog 1.39 after local-sky subtraction"
  - label: lead in VVV (candidate period)
    value: "15817 · P = 0.665264 d in 190 VVV Ks epochs, 2010–2019"
    dim: "stronger than 197–198 of 200 similar field stars (p ≈ 0.02) · Roman night consistent, rules out the 0.40 and 0.29 d aliases but not a period near 2.0 d or other 0.7–1.2 d values"
  - label: control
    value: "16 pass vs 1.0 expected (visit groups shuffled as blocks)"
    dim: "range 0–3 per permutation, 20 permutations, 15,781 stars · a point-by-point shuffle gives 0 but is too lenient for grouped cadence"
  - label: known variable recovered blind
    value: "OGLE-BLG-ECL-098452 (only testable one; 18 of 35 points partly saturated)"
    dim: "other 41 VSX objects in the field are saturated, flagged or off-detector in F146"
  - label: not listed in
    value: "SIMBAD (2″) · Gaia DR3 (1″) · AAVSO VSX (5″) · OGLE-IV bulge eclipsing binaries and RR Lyrae (2″)"
    dim: "checked 2026-12-11/12 UTC with a canary on every query path · VVV: 12 of 15 detected as VIRAC2 sources, none in the VVV variable list (unverified: that list lacks the canary)"
  - label: data
    value: "Roman WFI program 1054 (CAR-910 Early GBTDS) · F146 · 35 × 66 s"
    dim: "2026-09-29 20:37 to 2026-09-30 01:38 UT · public commissioning data (AWS open data)"

viewer_data:
  export_pill: "15 IR variable candidates near the Galactic Centre · Roman WFI program 1054"
  plot:
    mode: time
    x_label: "Hours since 2026-09-29 20:38 UT (mid-exposure)"
    y_label: "Relative flux, Roman F146 (ensemble-calibrated)"
    y_ref: 1.0
    legend_pos: bottom-right
    series:
    - label: "Lead candidate 15817 · 35 exposures, PSF flux ± 1σ"
      color: "#2563eb"
      style: points
      points:
      - [0.0000, 1.09780, 0.00559]
      - [0.0228, 1.06362, 0.00541]
      - [0.0456, 1.08667, 0.00602]
      - [0.0684, 1.07792, 0.00536]
      - [0.0912, 1.07453, 0.00552]
      - [0.7843, 1.00000, 0.00824]
      - [0.8071, 0.98223, 0.00587]
      - [0.8299, 0.97869, 0.00573]
      - [0.8527, 0.98078, 0.00568]
      - [0.8755, 0.98650, 0.00564]
      - [1.5692, 0.93417, 0.00608]
      - [1.5920, 0.95182, 0.00560]
      - [1.6148, 0.95506, 0.00608]
      - [1.6376, 0.93265, 0.00585]
      - [1.6604, 0.90847, 0.00641]
      - [2.3548, 0.95821, 0.00570]
      - [2.3776, 0.93551, 0.00579]
      - [2.4003, 0.97283, 0.00660]
      - [2.4231, 0.92971, 0.00676]
      - [2.4459, 0.94786, 0.00588]
      - [3.1385, 0.97754, 0.00634]
      - [3.1613, 0.98841, 0.00561]
      - [3.1841, 0.99769, 0.00547]
      - [3.2069, 1.02037, 0.00543]
      - [3.2297, 1.02686, 0.00593]
      - [3.5666, 1.04901, 0.00579]
      - [3.5894, 1.05235, 0.00544]
      - [3.9225, 1.09492, 0.00578]
      - [3.9453, 1.07689, 0.00539]
      - [4.2775, 1.11565, 0.00582]
      - [4.3003, 1.12950, 0.00512]
      - [4.6301, 1.17093, 0.00550]
      - [4.6529, 1.18579, 0.00498]
      - [4.9841, 1.26315, 0.00597]
      - [5.0069, 1.18867, 0.00609]

reproduce:
  command: python3 findings/code/roman-1054-bulge-ir-variables/recompute.py
  files:
    - path: findings/code/roman-1054-bulge-ir-variables/recompute.py
      label: "Recomputes amplitude, von Neumann eta, and group-shuffle and point-shuffle controls per star (numpy + pandas)"
    - path: findings/code/roman-1054-bulge-ir-variables/lightcurves.csv
      label: "Light curves of the 15 candidates + canary: MJD start/mid, RA/Dec, PSF flux, calibrated mag, errors, saturation flag, pixel x/y"
    - path: findings/code/roman-1054-bulge-ir-variables/candidates.csv
      label: "Candidates: positions, amplitude, eta, shape, confidence, which pass only via the later-added rule"
    - path: findings/code/roman-1054-bulge-ir-variables/known_check_log.csv
      label: "Every catalog query with status (match / no-match / error / not-checked), radius and canary"
    - path: findings/code/roman-1054-bulge-ir-variables/vvv_periods.py
      label: "VVV periods, shuffle thresholds, rank against 200 control stars (default); sidereal-alias test with null tests ('alias'); bootstrap period error ('perr'). numpy + pandas + astropy"
    - path: findings/code/roman-1054-bulge-ir-variables/known_check_vizier.py
      label: "Canaried OGLE-IV / VVV RR Lyrae and eclipsing-binary queries, with catalogue coverage near the lead (astroquery)"
    - path: findings/code/roman-1054-bulge-ir-variables/vvv_ks_lightcurves.csv
      label: "VIRAC2 Ks epochs 2010–2019 for the 12 matched candidates and the canary (ESO safcat.VVVX_VIRAC_V2_LC)"
    - path: findings/code/roman-1054-bulge-ir-variables/vvv_periods.csv
      label: "Period-search results per star, with the fraction of control stars at least as strong"
    - path: findings/code/roman-1054-bulge-ir-variables/vvv_period_control.csv
      label: "The same period search on 200 random field stars of similar Ks and epoch count"
    - path: findings/code/roman-1054-bulge-ir-variables/virac2_scatter_comparison.csv
      label: "VIRAC2 long-term Ks scatter of each matched candidate vs same-Ks field stars within 4′ (24,975 stars)"
  repo: null
  data_inputs: "Public NASA Roman WFI program 1054 on the AWS open-data bucket: https://stpubdata.s3.amazonaws.com/roman/public/1054/L4/r01054020020010030??_000?_wfi01_f146_cat.parquet (35 per-exposure source catalogs); pixel checks from the matching L2 *_cal.asdf images"

credit:
  observed_by: "NASA Roman Space Telescope (WFI), commissioning program 1054, PI T. Barclay"
  measured_by: "STScI Roman pipeline L4 source catalogs (PSF photometry); pixel checks by the submitter"
  found_by: "Ruturaj Bhosale"

data:
  survey: "Roman Space Telescope WFI"
  release: "Public commissioning data, AWS s3://stpubdata/roman/public/1054 (files dated 2026-12-09)"
  usage_rules: "Public, non-proprietary"

known_check:
  date: "2026-12-12"
  sources: ["SIMBAD (2″)", "Gaia DR3 (1″)", "AAVSO VSX (5″)", "VVV via ESO TAP: VIRAC2, VVV_VAR_V2, MW_BULGE_PSFPHOT (1″)", "OGLE-IV bulge eclipsing binaries J/AcA/66/405 (2″)", "OGLE-IV bulge RR Lyrae J/AcA/64/177 (2″)", "VVV Galactic-centre RRab J/ApJ/863/79 (2″)"]
  result: "No candidate matched SIMBAD, Gaia DR3 or VSX; each path returned the canary. VVV (via ESO TAP, 2026-12-12): 12 of 15 candidates have a VIRAC2 source within 0.5″ (Ks 15.7–17.2), so VVV detects them as stars, but none is in the VVV variable list (VVV_VAR_V2). That list also omits the in-field canary, so its non-matches are unverified. VIRAC2 long-term Ks scatter does not single the candidates out (median 59th percentile of same-Ks field stars; none ≥ 90th), but the known binary itself ranks only 82nd, so this test is inconclusive in either direction. A Gaia non-detection is expected: these stars are heavily reddened near the Galactic Centre. OGLE II/213 and Dong+2017 were also queried, but neither returned the in-field canary, so they are not counted. OGLE-IV (added 2026-12-12, VizieR via the CfA mirror): the bulge eclipsing-binary catalogue returns the canary OGLE-BLG-ECL-098452 and none of the 15; it lists only 7 binaries on this whole detector, because extinction this close to the Galactic Centre hides most stars in the optical. The OGLE-IV bulge RR Lyrae and the VVV Galactic-centre RRab catalogues (each canaried on its own first entry) return none of the 15, but they barely cover this field (0 and 1 entries within 15′ of the lead), so those non-matches carry little weight."

reported_to: "not yet"
---

## Evidence
- **The visit-group control (the main test).** The 35 exposures fall into 10 visit groups (5,5,5,5,5,2,2,2,2,2). Shuffling single points breaks those groups up and makes a control too easy to pass, so whole groups were permuted instead, with the order inside each group kept, 20 times over all 15,781 field stars. At the original cut (η < 0.838) about 12 random stars passed per permutation (range 5–17) against 19 real, **so that cut was too loose**. With the cut recalibrated to η < 0.390 (≤ 1 false positive per permutation), **16 real stars pass (these 15 plus the canary) against 1.0 expected (range 0–3)**. Two earlier candidates, 17469 and 12481, failed and were dropped. In 1,000 per-star group shuffles (`recompute.py`), at most 3.2% of shuffles beat any candidate's own η (that maximum is 12785).
- **Blind recovery of a known variable.** OGLE-BLG-ECL-098452 (P = 0.3397 d) is the only catalogued variable on this detector that can be tested. It is partly saturated in 18 of its 35 exposures and passes only in the tier that keeps those points. The pipeline found it without being told where it was: a 0.54 mag eclipse (5–95%) at 2.4 h. Its faintest group comes 80 min before the minimum predicted from the OGLE ephemeris, 12,697 cycles later. That is within the ±45 min gaps between groups plus the drift in the ephemeris, so it confirms the time stamps only to that level.
- **A candidate period for the lead in VVV (added 2026-12-12; the control and alias test below were designed after this period was seen).** The VIRAC2 source 0.06″ from 15817 has 190 clean Ks epochs from 2010 to 2019. Its 1-harmonic Lomb-Scargle periodogram peaks at 0.665261 d (3-harmonic bootstrap: 0.665258 ± 0.000015 d, 100 resamples), at 2.18 times its own 99% shuffle level. That level alone means little here: 26% of 200 random field stars of similar Ks (15.3–16.8) and epoch count (140–260) also pass their own 99% level, mostly at sidereal-day harmonics. Ranked against those controls, 15817 is stronger than 197–198 of 200 (1–1.5%, p ≈ 0.02 for this star, which was the lead before VVV was looked at). Across all 12 tested candidates, the chance that at least one reaches that level by chance is about 17–21%. No Roman source lies within 1.4″ of 15817, and the nearest one (1.43″, 1.7 mag brighter) is flat on the Roman night, so the VVV signal is not a neighbour's. In VVV the star's scatter is only modestly above its errors (Ks std 0.166 vs median error 0.138).
- **The Roman night is consistent with the period but does not select it.** Fitting the VVV light-curve shape to the 35 Roman points (free phase, offset and amplitude scale up to 2) gives χ² 103 at 0.665 d against 782 at the 0.399 d alias and 347 at 0.285 d, so those aliases are rejected. The alias near 2.0 d (the 3 × period subharmonic, which is the strongest peak in a 3-harmonic VVV periodogram) gives χ² 275 with the scale at its cap, and 129 if a 3.5× larger amplitude in F146 than in Ks is allowed. Null tests on the same points: a cubic polynomial fits as well (χ² 95), and 13 of 144 random period draws between 0.2 and 2 d (about 7 distinct periodogram peaks) fit better than 103, all between 0.70 and 1.20 d. So the Roman night shows a variation on a timescale of roughly 0.7–1.2 d, not this exact period. The canary passes the same test only at half its catalogue period (χ² 279); at its true 0.3397 d the template fits badly (χ² 3000), so the test mostly measures how well a template matches, not whether a period is right. The 7-year extrapolation from VVV to Roman is too imprecise to test timing (±0.18 in phase).
- **The pixels agree.** At each candidate's brightest and faintest exposure, I took aperture photometry straight from the L2 images, with radius 2 and 3 pixels and the median of a 6–10 pixel sky annulus subtracted. The pixel ratio matches the catalog ratio for every kept candidate (e.g. lead 1.33 vs 1.39; canary 1.62 vs 1.68). Star 20618 failed this test (1.04–1.09 vs 1.20) and was removed.
- **Not a dither or neighbour effect (checked by the pipeline's second, adversarial AI agent; not independent confirmation).** The 5-position dither (about ±2 px) repeats between the two observing blocks. After removing a time trend, 11 of the original 17 candidates have repeating residuals of 0.02 mag or less. Those with larger repeats were dropped (17469, 12481) or marked lower confidence (5974). For each candidate, the median light curve of similar-brightness stars within 20″ varies by only 0.01–0.02 mag. Correlation with individual neighbours never exceeds 0.47. No candidate stands out in its correlation with x/y position, FWHM, sharpness, background or fit quality.
- **Not a bad pixel.** No candidate has a data-quality flag other than "jump detected" in its central 5 × 5 pixels at either epoch, except one pixel (value 4096) on 17751 at faint epoch. Candidates are spread across the detector (x 108–3881, y 953–3961).
- **Positions are accurate.** 906 Gaia DR3 stars with G < 19, propagated to epoch 2026.75, match with a median offset of (+4, −17) mas and a robust scatter of 24 mas.
- **One correlation noted.** Most candidates (16 of 18 before cuts) look brighter in exposures where their catalog FWHM is larger (median r = −0.38). The known binary shows the same (−0.60), so this is most likely a side effect of the brightness change, not its cause.

## Measured
| star | RA (deg) | Dec (deg) | F146 inst. mag | Δmag (5–95%) | η | light curve in the 5.0 h window | confidence |
|---|---|---|---|---|---|---|---|
| 12718 | 266.644722 | -29.226361 | -11.365 | 0.248 | 0.086 | steady brightening over 5 h (0.26 mag) | normal |
| 16720 | 266.572750 | -29.249633 | -12.463 | 0.264 | 0.096 | steady fading over 5 h (0.26 mag) | normal |
| 22454 | 266.577703 | -29.154019 | -10.598 | 0.177 | 0.117 | steady fading over 5 h (0.18 mag) | normal |
| 20321 | 266.591163 | -29.171481 | -10.281 | 0.222 | 0.140 | steady fading over 5 h (0.24 mag) | lower (pixel ratio below catalog) |
| 20392 | 266.664256 | -29.217600 | -10.077 | 0.303 | 0.149 | 0.3 mag rise over 2.5 h, then flat | lower (pixel ratio below catalog) |
| 15817 | 266.675883 | -29.209017 | -11.022 | 0.263 | 0.151 | single dip (eclipse-like) inside the window | normal |
| 20271 | 266.651865 | -29.245238 | -11.309 | 0.264 | 0.161 | single dip (eclipse-like) inside the window | normal |
| 15081 | 266.542427 | -29.179858 | -11.949 | 0.333 | 0.184 | flat for ~2.5 h, then fading 0.3 mag | normal |
| 16744 | 266.657676 | -29.193222 | -11.010 | 0.295 | 0.186 | smooth 0.3 mag dip, minimum at ~2.4 h (eclipse-like or pulsation) | lower (dither-repeat check, added 2026-12-12: r 0.54, repeat 0.045 mag; brighter neighbour at 1.47" is itself flat) |
| 5974 | 266.592305 | -29.154062 | -12.275 | 0.280 | 0.222 | flat, then 0.25 mag drop starting ~3.5 h (possible eclipse ingress) | lower (passes only via the later-added range rule; 29 points; dither residuals repeat) |
| 24625 | 266.585021 | -29.209198 | -10.706 | 0.145 | 0.228 | fading 0.15 mag in steps over 5 h | normal |
| 18966 | 266.649152 | -29.226137 | -10.532 | 0.106 | 0.290 | 0.1 mag fade then partial recovery (shallow dip) | lower (equal-brightness neighbour at 0.88") |
| 11502 | 266.575058 | -29.222086 | -12.765 | 0.186 | 0.302 | single 0.19 mag brightening, peak at ~2.5 h | normal |
| 17751 | 266.556368 | -29.215067 | -12.185 | 0.145 | 0.322 | 0.17 mag rise over 3.5 h, then slight fall | normal |
| 12785 | 266.625890 | -29.226423 | -11.617 | 0.182 | 0.378 | short ~1 h dip of 0.17 mag at ~1.6 h (eclipse-like) | normal |

### VVV periods (added 2026-12-12; numbers from `vvv_periods.py`)
| star | VIRAC2 match | Ks epochs | strongest period (d) | power ÷ own 99% shuffle level | control stars at least as strong | verdict |
|---|---|---|---|---|---|---|
| 15817 | 0.06″ | 190 | 0.665258 ± 0.000015 | 2.18 | 2 of 200 (3 of 200 with matched shuffles) | candidate period |
| 11502 | 0.28″ (possible VVV blend) | 160 | 0.2410 | 1.52 | 7 of 200 | marginal |
| 15081 | 0.05″ | 233 | 0.7041 | 1.39 | 7 of 200 | marginal |
| 17751 | 0.09″ | 196 | 0.3379 | 1.38 | 7 of 200 | marginal |
| canary 4152 | 0.04″ | 381 | 0.169859 (= ½ × 0.339720) | 4.45 | 0 of 200 | catalogue period recovered |

The other eight matched candidates have 22 to 167 of 200 control stars at least as strong (no period claimed). Three candidates (12718, 18966, 24625) have no VIRAC2 source within 0.5″. With 12 candidates tested, about 0.4–0.5 would reach the 3.5% level by chance, so the three marginal periods are not claimed.

## Inferred
For 14 of the 15, nothing physical is claimed: a 5-hour window cannot pin down periods longer than about 10 hours or separate eclipsing binaries from pulsators, and the shapes in the table are descriptions only. 12785, 15817 and 16744 look eclipse-like on the Roman night.

For the lead 15817, the night's single eclipse-like dip and the candidate VVV period of 0.665 d (or a period near 2.0 d, not excluded) are consistent with a periodic variable. Its type is open: a pulsator, or an eclipsing binary at twice the period, both fit. The folded VVV curve is roughly symmetric, and a 0.45 mag Ks range would be large for an RR Lyrae star at this period.


## Confidence
**Computed:** the group-shuffle control predicts about 1 false positive among the 16 passes, so most, but probably not all, of these candidates are real. The lead 15817 also has a candidate period in VVV (p ≈ 0.02); it is not an independent confirmation. **Judgment:** that each candidate is a single star rather than a blend in this extremely crowded field. Five candidates are marked lower confidence:
- 20321 and 20392: their pixel ratios fall below their catalog ratios (20392 fails the packaged pixel test at r = 2 px, 1.17 vs 1.19 needed, and passes at r = 3 px).
- 16744 (added 2026-12-12): the packaged dither-repeat check flags it (r 0.54, repeat 0.045 mag).
- 5974: passes only through the later-added range rule, has 29 points, and its dither residuals repeat.
- 18966: has an equal-brightness neighbour 0.88″ away.

## Left out
- **Dropped:** 20618 (failed the pixel test), and 17469 and 12481 (failed the group-shuffle cut, with dither-correlated residuals).
- **Rule changed after looking (disclosed).** The first rules required a median-based excess scatter above 2. That missed the known binary, because an eclipse affects only 5 of 35 points, so a 5–95% range excess above 2 was then also accepted. Stars that pass only through that later rule: 5974, 12785, 15081 (and the canary).
- **Control replaced after review (disclosed).** The first draft reported a point-by-point shuffle (0 hits). The pipeline's adversarial AI reviewer showed it was too lenient for grouped exposures, so the claim now rests on the visit-group shuffle.
- 41 VSX objects in the field could not be tested (saturated, flagged or off the detector).
- Only one of WFI's 18 detectors (WFI01) and one pointing were analysed.
- **A two-week comparison was tried and not used (2026-12-12).** The 10 F146 exposures of 2026-09-15 at the neighbouring pointing calibrate 4–5 times worse than the main night (ensemble scatter 0.06–0.09 mag vs 0.018). The first exposure after each slew keeps almost no clean sources. Only 4 of the 15 overlap, and none changes beyond that noise.

- **Re-checked with the packaged checks from the WFI02–05 entry (2026-12-12).** The same pipeline, now packaged as code (`vet.py`, `pixcheck.py`, `split_half.py`, `fresh_permutations.py` in roman-1054-bulge-ir-variables-wfi02-05), reproduces this entry's neighbour, local-systematics and pixel numbers. It flags 16744 for a repeating dither residual (now lower confidence), confirms 20392's weak pixel ratio (it fails at r = 2 px and passes at r = 3 px; the same pattern keeps WFI02–05 stars at lower confidence, and only a failure at both radii removes a star), and finds that 12785 and 17751 fall below the field's 1st percentile of η in only one of two interleaved halves (a test that also misses some real variables, so they stay). With 100 fresh permutations this detector's expected false positives are 0.85 (range 0–9) instead of 1.0.

## Open questions
- Program 1054 revisits other bulge pointings on 2026-09-15 and 2026-10-07/12/19 in other filters. Can those pin down periods and colours?
- Is 15817 periodic at 0.665 d, near 2.0 d, or something else? A second Roman night with a few hours of overlap in phase would decide it; a spectrum would give the type.
- Do the other 17 detectors of this pointing hold more candidates?

## Reproduce
`python3 findings/code/roman-1054-bulge-ir-variables/recompute.py` recomputes the statistics and both controls from `lightcurves.csv`. The full pipeline (catalog download, cross-match, controls, canaried known-object checks, pixel stamps) is in the submitter's `roman-agent` code.

**Full dataset:** https://huggingface.co/datasets/RUTURAJROCks/roman-1054-bulge-ir-variables holds what is too large to attach here: variability statistics for all 15,781 stars that passed the quality cuts and their 693,338 per-exposure measurements (CC-BY-4.0), so the search, controls and false-positive estimate can be re-run on the whole field.

## Corrections
- 2026-12-12: 16744 moved to lower confidence and the WFI01 re-check disclosed (see Left out); added a candidate VVV period for 15817 (p ≈ 0.02; 11502, 15081 and 17751 marginal, not claimed), OGLE-IV and VVV RR Lyrae checks with their coverage, and the two-week comparison that was tried and not used.
