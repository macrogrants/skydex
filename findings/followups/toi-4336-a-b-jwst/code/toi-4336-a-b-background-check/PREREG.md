# Spectra lane: pre-registration

Written 2026-12-11 (UTC) before any data for the tests below were downloaded or looked at.
Committed to git and sealed with OpenTimestamps (`~/data/astro/sealed/`) before analysis.
Any change after the first look at data is listed under "Deviations" with its date and reason; the
original text stays.

Honesty rule for everything this lane writes: no current data can confirm life. We test claimed
detections and measure molecules. A molecule that some organisms make is not evidence of life by itself.

## Lane ranking (2026-12-11)

Skydex already holds, from 8 to 10 Dec 2026, several independent JWST spectra audits:
- a 5-pipeline K2-18 b MIRI DMS/DMDS refutation plus a 54-planet biosignature sweep (Rhys Sullivan);
- TRAPPIST-1 e, LHS 1140 b/c and LTT 1445 A c upper limits (David Jimenez Alba);
- LP 890-9 c, TOI-771 b and LHS 1140 b eclipse 3 (Sullivan).

A further K2-18 b DMS audit would be the fifth or more. So the order is:

1. **A1: audit of the newest positive claim, TOI-4336 A b (Skydex `toi-4336-a-b-jwst`, 10 Dec 2026).**
   One JWST NIRSpec G395H transit (GO 4711 obs 002, public since 2026-07-31) is claimed to show a
   3.2–3.5 µm excess depth of +98 ± 15 ppm relative to the local NRS1 continuum (6.7 "local σ"). It is
   the only positive molecular-band claim on a temperate (Teq ≈ 309 K) small planet that has not been
   independently checked. Its author flags poor absolute fits and a parity control with p = 0.009.
2. **Lane (b): molecules in newly public JWST transit spectra** with no published spectrum. This is
   coordinated with astro-feeds, and we check Skydex first because two Skydex contributors work this ground.
3. **K2-18 b**: used here only as a known-answer control (CH4 at 3.3 µm in G395H). A full audit is
   re-opened only if new K2-18 b visits become public.
4. Lanes (c) SPHEREx ices and (d) IR-excess technosignatures: parked. (d) is crowded on Skydex
   (Hephaistos A–J, Hestia, 212 HZ hosts), and (c) waits for the literature survey.

## A1: TOI-4336 A b 3.3 µm band

### Independence
Before our numbers are frozen, we do not read the claimant's code, Zenodo record or figure. Only the
Skydex finding text (the claim, band and errors) is used. Afterwards we compare.

### Data
MAST JWST GO 4711 observation 002, NIRSpec BOTS F290LP/G395H, SUB2048, NRS1 and NRS2, 3 segments each.
- **Reduction A:** STScI pipeline `x1dints` products as archived.
- **Reduction B:** our own extraction from `calints`:
  - per-integration column-wise background from rows away from the trace (1/f);
  - box aperture of fixed half-width 4 pixels about a fitted trace;
  - 5σ temporal outlier clipping per pixel column.
  The `calints` are deleted after extraction; only 1-D time series are kept.

### Light-curve model (both reductions, fixed now)
- **White light (NRS1, 2.90–3.70 µm):** batman quadratic limb darkening, Kipping q1, q2 uniform [0,1].
  - Fitted: T0, Rp/Rs, a/Rs, b, a systematics baseline and a white-noise jitter.
  - P = 16.3364 d, fixed; this hardly matters for a single transit.
  - Priors: a/Rs uniform [20, 120], b uniform [0, 1].
  - Baseline: linear in time. Quadratic only if the white-light BIC prefers it by more than 10.
  - Integrations in the first 20 minutes are dropped (settling ramp).
- **Bands:** geometry (T0, a/Rs, b) fixed to the white-light best fit.
  - Each band light curve is fitted for depth, q1, q2, baseline (same form as the white light) and jitter.
  - Errors: emcee posteriors, then multiplied by the β red-noise factor, computed from binned
    residual RMS over 5–60 min bins (β ≥ 1).

### Primary statistic
Δ = depth(B) − depth(C), where:
- B = 3.20–3.50 µm;
- C = 2.90–3.15 µm ∪ 3.55–3.70 µm, fitted as one light curve.

σ_Δ comes from both bands' posteriors (independent pixels).

### Controls and nulls
1. **Look-elsewhere scan:** the same statistic for every 0.30 µm window stepped by 0.05 µm over
   NRS1 (2.90–3.70) and NRS2 (3.85–5.10), each against flanking continua of 0.25 µm on each side
   inside the same detector.
   - Windows overlapping 3.15–3.55 µm or the CO2 band 4.15–4.45 µm are excluded from the null set.
   - Empirical z = rank of Δ/σ_Δ among the null windows.
2. **Mock transits:** the band-minus-continuum differential light curve (B/C) is fitted with the same
   transit shape at shifted mid-times wherever a full transit duration fits in out-of-transit data.
3. **Injection-recovery:** inject a +98 ppm extra depth into B, with the real geometry, into the real
   light curves, and refit. The pipeline must recover it within 1σ, or the reduction is broken.
4. **Known-answer controls with the identical code:**
   - **K2-18 b**, GO 2722 G395H: same B and C on NRS1. We expect a positive CH4 band (published
     CH4 detection).
   - **WASP-39 b**, ERS 1366 G395H: CO2 window 4.20–4.45 µm against NRS2 flanks. We expect a large
     positive Δ (published CO2).
5. **Second instrument context (not used in the verdict):** NIRISS SOSS obs 001 covers 0.6–2.8 µm.
   We note whether CH4 bands at 1.7/2.3 µm appear, but triple-star dilution in SOSS makes this
   context only.

### Verdict rules (fixed now)
- **Replicated:** in both reductions, Δ/σ_Δ ≥ 3, the point estimate is within 2σ of +98 ppm, the
  look-elsewhere empirical rank lies above the 99th percentile of null windows, and the controls pass.
- **Not replicated:** in both reductions either Δ/σ_Δ < 2, or Δ is inconsistent with +98 ppm at ≥ 3σ.
- **Inconclusive:** anything else. It is reported as such, with the reason.
- **Controls fail** (injection not recovered, or K2-18 b CH4 / WASP-39 b CO2 not positive at ≥ 2σ):
  we give no verdict on A1 until the pipeline is fixed. The fix is logged as a deviation.

Whatever the verdict, it says nothing about life. A 3.3 µm band, if real, is most simply methane or
other C–H absorbers in a hydrogen-rich atmosphere. A second G395H transit is the decisive test.

## A2: K2-18 b, newly public G395H visit (GO 2372 obs 006) and visit-to-visit repeatability

Written 2026-12-11 ~04:45 UTC, before any GO 2372 data were downloaded. Obs 006 was observed on
2025-12-09 and became public on 2026-12-10 at 21:19 UTC. The other G395H visits are GO 2372 obs 004,
005 and 007 (public 2025-05 to 2026-05) and GO 2722 obs 001 (2023).

**Question.** Do the CH4 (3.3 µm) and CO2 (4.3 µm) band contrasts reported for K2-18 b appear in the
new visit, and are they the same in every G395H visit? No biosignature claim is tested here. DMS and
DMDS have no band in G395H that is separable from CH4 at this precision, and we will not claim one.

**Method.** The A1 code, unchanged: reduction A (x1dints) for every visit; reduction B (own
extraction) for obs 006 only.
- CH4: B = 3.20–3.50 µm against C = 2.90–3.15 ∪ 3.55–3.70 µm (NRS1).
- CO2: B = 4.20–4.45 µm against C = 3.90–4.10 ∪ 4.60–4.85 µm (NRS2).
- P = 32.940 d.

**Rules.**
- Detected in a visit: Δ/σ_Δ ≥ 3.
- Repeatable: the per-visit Δ values are consistent with one constant (χ² p > 0.01 over the visits),
  and the inverse-variance mean has Δ/σ ≥ 5.
- Obs 006 contradicts the others if its Δ differs from the mean of the other visits by ≥ 3σ.

## A3: uniform molecular screen of every small temperate planet with public JWST transits

Written 2026-12-11 ~05:15 UTC. This follows Sam's widened brief, relayed by the coordinator: search the
whole habitable-zone/temperate sample for biosignature gases and disequilibrium pairs, keep the
verification bar, and report promising signals early with their verification stage. Only the
target list (MAST metadata, `~/data/spectra/survey/a3-targets.json`) has been looked at. No survey
spectra have been opened.

**Sample.** Planets with Teq < 500 K and R < 4 R⊕ (NASA Exoplanet Archive pscomppars, 2026-12-11).
- Included: every public JWST calibrated time series of their hosts (NIRSpec G395H/G395M/G235H/PRISM,
  NIRISS SOSS, MIRI LRS).
- Each visit is assigned to the planet whose predicted mid-transit (archive ephemeris, propagated
  with its errors) lies inside the visit.
- Excluded: visits matching no such planet, eclipse/phase-curve visits (screened separately later),
  and visits matching two planets (listed, not screened).
- Order of work: hosts with the most HZ-relevant planets and visits first, starting with K2-18,
  LHS 1140, TRAPPIST-1, TOI-270, LTT 3780 (TOI-732), L 98-59, LP 890-9, TOI-4336 A, LTT 1445 A,
  TOI-700, GJ 357, TOI-1231, TOI-1468.

**Stage 1: screen (reduction A, x1dints).** The A1 machinery is used unchanged (white light,
common-mode correction D2, band and continuum fits with β), per visit, for every pre-listed band
inside the visit's coverage:

| Molecule | Bands (µm) |
|---|---|
| H2O | 1.33–1.50, 1.80–2.05, 2.55–2.90 |
| CH4 | 1.62–1.78, 2.20–2.45, 3.20–3.50, 7.40–8.00 |
| CO2 | 4.20–4.45 |
| CO | 4.55–4.85 |
| NH3 | 1.95–2.10, 2.95–3.10, 10.30–10.90 |
| N2O | 4.45–4.58, 7.70–7.95 |
| O3 | 9.40–9.90 |
| O2 | 0.755–0.775 (PRISM only, if covered) |
| SO2 | 7.20–7.60, 8.50–8.90 |
| PH3 | 8.70–9.30 |
| CH3Cl / DMS / DMDS / C2H6 (C–H and C–S region) | 6.70–7.10, 9.50–10.10 |

- **Continuum:** [a−W, a−g] ∪ [b+g, b+W], with W = max(0.25, 0.8(b−a)) µm and g = 0.05 µm
  (0.15 µm in MIRI). It is clipped to the detector or order, and at least W/2 µm of it is required.
- **Combining visits:** per-visit Δ values are combined per planet by inverse variance. Their χ²
  consistency is reported.
- **Calibration:** per visit, a sliding-window null (window width equal to the band, step 0.02 µm,
  same continuum rule, windows overlapping any listed band excluded) gives z_cal as in D1.
- **Stage-1 hit:** combined z_cal ≥ 3 for a band, or z_cal ≥ 3 in two or more visits separately.
- **Expected chance hits:** about 600 band × planet tests are expected, so roughly 1 chance hit even
  with perfect calibration. A stage-1 hit is reported as "screen hit, unverified", never as a detection.

**Stage 2 (only for hits), the full bar:**
- reduction B (own extraction) on every contributing visit;
- per-visit repeatability (χ² p > 0.01);
- injection-recovery;
- mock transits;
- a stellar-contamination check (TLS spectrum from spot and facula coverage fitted to out-of-band
  data);
- attribution by model comparison against rival absorbers, with an isothermal free-chemistry
  transmission model and opacity data (petitRADTRANS line lists; HITRAN-derived DMS/DMDS
  from Zenodo 15299348).

A molecule is called "detected" only if it passes stage 2 in both reductions and beats its best rival
by ln B ≥ 3. A disequilibrium pair (CH4+CO2 without CO; O3 with CH4; N2O with CH4) is reported only if
both members are detected.

**Calibration controls for A3:** WASP-39 b CO2 (passed in D2); K2-18 b CH4 (A2); and, for PRISM and
SOSS, a published robust H2O or CO2 detection in the same mode (chosen before running: WASP-39 b
PRISM, ERS 1366 obs 4).

## Deviations
**D1 (2026-12-11, before any data were opened; downloads still running):** the look-elsewhere rule
as written cannot be evaluated. With 0.25 µm flanks on both sides inside one detector, NRS1
(0.8 µm wide) holds a single window, and NRS2 holds only about three null windows once the CO2 band
is excluded, so a 99th percentile is undefined. Replacement:
- **Windows:** test window [a, a+0.30] µm, stepped by 0.02 µm.
- **Continuum:** [a−0.25, a−0.05] ∪ [a+0.35, a+0.55], clipped to the detector (NRS1 2.90–3.70,
  NRS2 3.85–5.10). At least 0.15 µm of continuum is required.
- **Null set:** every window not overlapping 3.15–3.55 or 4.15–4.45 µm.
- **Calibrated significance:** z_cal = (Δ/σ_Δ) / max(1, RMS of Δ/σ_Δ over null windows).
  Null windows are correlated, so this measures whether σ_Δ is understated. It is not a p-value.
- **Verdict change:** "Replicated" needs z_cal ≥ 3 in both reductions in place of the 99th-percentile
  rank. The rank is still reported.

**D2 (2026-12-11 ~05:00 UTC; after the WASP-39 b control only; TOI-4336 and GO 2372 data still unopened):**
The WASP-39 b known-answer run showed a ~4000 ppm step in the middle of the transit (the known
mirror-tilt event in ERS 1366 G395H), plus wavelength-independent noise. Band light curves therefore had
β ≈ 3.9, and the per-band errors were dominated by noise that cancels in Δ.

Added, for all targets: **common-mode correction.**
- Each detector's white light (NRS1 2.90–3.70, NRS2 3.85–5.10) is fitted with the NRS1 geometry fixed.
- Each band light curve is divided by its detector's white-light residual series (data / model) before
  the band fit.
- The common-mode-corrected Δ is primary, and the uncorrected Δ is reported beside it.

Nothing else changes: bands, rules and controls are as before. The verdict rules apply to the corrected Δ.

**D3 (2026-12-11 ~05:40 UTC; before any A3 survey data were downloaded):** practical settings for
the A3 screen.
- **Null windows:** one standard null width of 0.25 µm per detector or order, step 0.083 µm, in place
  of a separate null scan for each band width (about 10× cheaper). z_cal for every band in that unit
  uses that unit's null RMS(z).
- **MCMC:** 1500 steps, 500 burn-in, for band and null fits alike.
- **Geometry priors per visit:**
  - a/Rs uniform in [0.5, 2] × the archive value;
  - T0 within ±(3σ_pred + 0.08 d) of the ephemeris prediction;
  - T0 start found by optimising from 25 trial times.

