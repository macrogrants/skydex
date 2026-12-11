# Pre-registration: new habitable-zone planets around nearby stars

Written 2026-12-11 (UTC morning), before any RV time series of the sample has been searched or plotted.
If anything here changes after data has been looked at, the change is logged at the end as a dated
deviation with what had been seen at the time.

## Question
Which stars within 30 pc show periodic radial-velocity (RV) signals of planets in or near the
habitable zone (HZ) that are not in the literature, and that survive activity, alias and
data-split checks? Where no such signal exists, what Msini in the HZ is ruled out?

## Lanes, ranked (only lane A is pre-registered here; B and C get their own section before they start)
- **A. Public RV archives (start here).** Largest dense public data, runs on the mini today.
- **B. Gaia DR4 epoch astrometry + HGCA + RVs, joint fits.** True masses, long-period giants and
  HZ companions around the nearest FGK stars. Second: needs per-star epoch astrometry and heavier fits.
- **C. Long-period single/duo TESS transits of HZ periods around M/K dwarfs beyond tess-nearby's
  958-star sample.** Third: tess-nearby covers the most promising part; coordinate first.

## Lane A

### Data (fixed)
All public, all fetched by `hzp/fetch.py` / `hzp/fetch_chunks.py` from VizieR (CfA mirror):
1. HARPS RVBank v2 (Perdelwitz et al. 2024, J/A+A/683/A125): SERVAL RVs with NZP correction
   (`DRVmlcnzp`), plus CRX, dLW, Hα, Na D, DRS FWHM, BIS, R'HK per spectrum. Pre- and post-2015
   fibre-upgrade data (BJD 2457161.5) are separate instruments.
2. California Legacy Survey (Rosenthal et al. 2021, J/ApJS/255/8 table6): HIRES (pre/post 2004
   upgrade as separate instruments), APF, Lick, with S-index.
3. HIRES via Butler et al. 2017 corrected by Tal-Or et al. 2019 (J/MNRAS/484/L8), with S and Hα
   indices, used only for stars not in the CLS (same photons, different reduction: never both).
4. More public sets the literature step finds (e.g. CARMENES DR1, ESO Phase 3 ESPRESSO, published
   RV tables of individual stars) may be added before the first search run; each addition is logged
   with date. After the first search run, additions are deviations.

### Sample (fixed)
Stars matched (≤ 3″ after propagating Gaia DR3 positions to J2000) to Gaia DR3 sources with
parallax > 33.3 mas (≤ 30 pc), with ≥ 30 nightly-binned RVs in total, and a baseline ≥ 300 d.
Spectroscopic binaries with RV scatter > 1 km/s are dropped. Stars with known planets stay in the
search; known signals are controls.

### Pre-processing (fixed)
- Per instrument: drop points with error > 3× the instrument median error for the star; drop HARPS
  points with SERVAL flag ≠ 0; 5σ clip around the per-instrument median (MAD-based), once.
- Nightly binning per instrument (weighted mean of points within the same night).
- Each instrument has its own offset and its own jitter term.

### Search (fixed)
- Iterative likelihood-ratio periodogram: at each step, a sinusoid at frequency f plus per-instrument
  offsets is fitted to the residuals of the current model, with weights 1/(σ² + jitter²).
  Grid: P from 1.1 d to 3× baseline, Δf = 1/(5T).
- The strongest peak is refined to a Keplerian; the full model (all Keplerians, offsets, jitters,
  a linear trend) is re-fitted by maximum likelihood; repeat.
- A signal is kept if its analytic FAP (Baluev 2008 for the χ²-normalised periodogram) < 1e-3.
  Up to 6 signals per star. Iteration stops at the first signal with FAP ≥ 1e-3.
- Sample-wide null: the whole search is run on each star's data with RVs replaced by Gaussian
  noise (σ² + fitted jitter², same times). The FAP threshold for a **candidate** is tightened until
  ≤ 1 null detection in the HZ window remains over the whole sample (never looser than 1e-3).

### HZ (fixed)
Kopparapu et al. (2014) for a 1 M⊕ planet. Optimistic HZ: recent Venus to early Mars.
Conservative HZ: runaway greenhouse to maximum greenhouse. Stellar Teff and L from TIC v8.2
(Mann et al. 2015/2019 relations for M dwarfs), else the RV catalogue's Teff with Gaia-based L.
"Near-HZ" = periods from 0.8× the optimistic inner edge period to 1.2× the outer edge period.
Every signal is kept and reported; only near-HZ ones become candidates for the spectra lane.

### Vetting of every near-HZ signal (fixed, all must pass for stage `vetted`)
1. **Activity.** No peak in the GLS of any indicator (FWHM, BIS, CRX, dLW, Hα, S/R'HK) within
   ±1/T in frequency of the signal (or its 1-day/1-year aliases) with FAP < 1e-2; no |Pearson r| > 0.3
   between the signal's model RV and any indicator. The signal's period is not within 10 % of the
   stellar rotation period or its first harmonic (P_rot/2), with P_rot taken from the literature
   (CARMENES DR1 table, CLS, TESS/ASAS-SN photometry), else from indicator periodograms.
2. **GP model.** A celerite2 quasi-periodic (RotationTerm) GP with a P_rot prior from (1) plus the
   Keplerian must beat the GP alone by Δln L > 10 (ΔBIC > 10 if parameters differ), and K stays
   > 3σ under the GP.
3. **Aliases.** The chosen peak beats its 1-day, sidereal-day and 1-year aliases by Δln L > 5 in full
   fits; otherwise both periods are reported and the signal is "alias-ambiguous" (not vetted).
4. **Splits.** Fitting the Keplerian (period fixed) separately to: first and second half in time; each
   instrument with ≥ 20 nights. K must agree within 2σ in every split, and be > 2σ in each half.
   Stacked Bayesian GLS: signal power must grow with N (no fading signal).
5. **Known-ness.** Not within 5 % in P of any planet in the NASA Exoplanet Archive (pscomppars and
   ps incl. disputed/retracted), the CLS activity/false-positive list (table7), Butler 2017 signals,
   or the literature survey (`~/data/hz-planets/lit/survey.md`). Known → recorded as a control, not a find.

### Controls (fixed: the run counts only if these pass)
- **Known-answer test.** Blind recovery (within 2 % in P) of ≥ 90 % of NASA Exoplanet Archive RV
  planets on sample stars whose expected detectability K/(σ_eff/√N) ≥ 10 in our data. Every miss gets
  a written reason; no setting is changed to rescue one. Changes, if needed, are logged as deviations and
  the whole sample is searched again.
- **Injection-recovery.** For each star, sinusoids at 20 log-spaced periods across its optimistic HZ
  and 6 K values are injected into the residuals of its final model; completeness = fraction recovered
  within 2 % in P with FAP < threshold. Published as per-star Msini limits in the HZ.

### What counts as a find
A near-HZ signal that passes vetting 1-5 and the controls, with Msini < 10 M⊕ ("HZ planet
candidate"), or any mass ("HZ companion"). Stage `vetted` on the ledger only after an independent
second method (e.g. ℓ1/ apodised periodogram or a nested-sampling model comparison) agrees.
Nothing public (Skydex, papers, posts) without Sam's yes through the coordinator.

### Expectations (written now)
Most near-HZ signals around M dwarfs will turn out to be rotation; most FGK HZ periods (200-700 d)
are poorly sampled and below detection at ≤ 1 m/s. A realistic yield is 0-3 credible new
candidates; a null with injection limits is a real result too.

## Deviations
- **2026-12-11, before the first search run (no RV series of any sample star searched or plotted yet).**
  Data changes after the literature survey (`~/data/hz-planets/lit/survey.md`), allowed by Data item 4:
  - HIRES now comes from Teklu et al. 2025 (J/A+A/702/A68: 78,920 RVs to March 2023, NZP-corrected `RVcor`,
    S, Hα, R'HK), the successor of Butler 2017 / Tal-Or 2019, which it replaces.
  - From the CLS, APF and Lick data are always used; CLS HIRES only for stars Teklu lacks (same photons).
  - Added CARMENES DR1 (Ribas et al. 2023; per-star public CSVs; NZP-corrected `AVC`; CRX, dLW, CCF FWHM/BIS,
    Hα, Ca IRT). Data before and after the 2017-09-06 hardware fix are separate instruments.
  - Not added: ESO `safcat.HARPS_RVCAT_V1` and the Laliotis 2023 HARPS part (same spectra as RVBank).
  - RVBank v2: the CfA VizieR mirror refuses 4 recno ranges (1,306 rows) when the BIS column is requested;
    those rows are fetched without BIS (`hzp/fetch_gaps.py`), so they have no BIS value.
  - Target matching: catalogue positions come at mixed epochs (RVBank uses observation-epoch coordinates),
    so a target matches a Gaia DR3 source within 3″ anywhere along its 1990-2026 proper-motion track; targets
    within 60″ that fail this are resolved by name through SIMBAD (Harvard mirror) to their Gaia DR3 id.
  - Final sample before the first search run: 678 stars (681 with ≥ 30 nights and ≥ 300 d; 3 dropped as SBs).
  - Ca IRT (CARMENES) added to the activity indicators checked in vetting item 1.
- **2026-12-11, after the first search run (deviation 2).** Seen at the time: the known-answer test gave 59/74
  = 79.7 % (< 90 %), and 437 of 665 stars had no kept signal. HIP 70849 b (K = 235 m/s) was missed: the jitter,
  fitted before any Keplerian is in the model, absorbed the signal (σ_jit ≈ 16 m/s against 26 m/s RMS), and the
  χ²-normalised FAP with that fixed jitter then under-states the peak (Δχ² = 32, FAP 2e-3). This is a flaw in the
  statistic, not a threshold choice, so the change is made for every star:
  - the periodogram FAP now uses the "standard" normalisation Z = Δχ²/χ²₀ (noise scale free) with Baluev's
    (2008) Davies bound for dH = offsets + trend and dK = dH + 2 (`rvmodel.baluev_fap_std`, following astropy's
    implementation). The 1e-3 threshold and everything else are unchanged.
  - The known-answer test counts as "expected" only planets inside the searched period range
    (1.1 d ≤ P ≤ baseline): 55 Cnc e (0.74 d) was counted against the search although the grid starts at 1.1 d.
  - All first-run outputs were deleted and the whole sample is searched again (null run too). Misses of the
    second run get written reasons and no further changes.
- **2026-12-11, after first vetting pass (deviation 3).** Seen at the time: 47 of the 48 near-HZ non-archive
  signals failed vetting, the one pass (υ And, 642 d) being half the period of υ And d. A known-answer test of the
  vetting itself (108 recovered archive planets, 5-700 d, Msini < 30 M⊕) then passed only 1 of 108 planets:
  the implementation, not the stars, was at fault. Two generic fixes, validated on the known planets before being
  applied again to the unknown signals:
  - Activity (item 1): "a peak with FAP < 1e-2" is now the ordinary global FAP (standard normalisation, Baluev
    2008 over the full 1.1 d-T grid, offsets + linear trend) of the highest indicator peak within ±1/T of the
    signal or its aliases. The first version used a local-window FAP with fixed errors, which red noise (cycles,
    drifts) made significant almost everywhere.
  - GP (item 2): the GP rotation period is kept off ±10 % of the candidate period and of twice it (the
    RotationTerm also has a P/2 component), and rotation guesses come only from literature P_rot or indicator
    peaks with global FAP < 1e-3 away from P and 2P. Otherwise the GP could absorb the candidate.
  - After the fixes the vetting passes 60/108 known planets (activity clean for 87, GP 96, aliases 103, splits
    87): conservative but meaningful. All 48 unknown signals are vetted again with this code; nothing else changed.
  - Bug fix in the same pass: for P > 1 yr the "1 yr −" alias (frequency |f − 1/yr|) was skipped because the
    frequency came out negative; aliases now use the absolute frequency. Vetting and its known-answer test re-run.
