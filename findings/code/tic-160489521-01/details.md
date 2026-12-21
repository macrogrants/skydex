# tic-160489521-01: methods, results and the independent review

Companion file of the Skydex entry. `verify.py` checks every number in it. [ours] = the factory pipeline (stages S1-S3, rerun on 2026-12-21 with the corrected stellar radius and the injection-calibrated timing test); [review] = an independent AI review asked to break the candidate with its own code on public data it downloaded itself (`independent_review.json`). Where the two differ, both are given with their source.

## Prior report

| When | Who | What |
|---|---|---|
| 2026-10-08 | eumemic/exoplanets (automated catalogue, `results_public/all_signals_faint_t1.csv.gz` and `vetted_signals_faint_t1.csv.gz`, commit 33fe28dfc873) | 1.8831516 d, t0 = BTJD 1683.67545, 1.47 h, 281 ± 31 ppm (mean of transits), S/N 9.2, 287 events in 25 sectors, odd/even 1.1σ, 1.01 R⊕ from the TIC radius; status 'new'; one failed automated test, 'inconsistent transit SNRs'. Not in that project's candidate or follow-up tables or its READMEs (12 files searched by the review) |

Same signal: its period is 0.96σ and its epoch 3.4 min from the review's ephemeris. It used the same public TESS photometry, so it is an independent detection, not independent data. No TOI, no CTOI, no SPOC TCE (26 TCE runs searched, 0 rows), no exofinder candidate, no Skydex entry and no paper were found; SIMBAD, OpenAlex and ADS did not answer, so 'no paper' is not established.

## Methods

- Data [ours]: SPOC 2-min PDCSAP in 16 sectors (S14, S15, S19-S22, S25, S26, S40, S41, S47-S49, S52, S53, S86) and TESS-SPOC 200-s full-frame PDCSAP in 9 sectors without 2-min data (S59, S60, S73-S76, S79, S80, S82); QLP and SAP fluxes as checks.
- Fit [ours]: one joint batman + emcee fit of 280 transits (190 2-min, 90 200-s), quadratic limb darkening, a stellar-density prior of 4.88 g/cc from M* and R*; 32 walkers, 64 autocorrelation times. The quoted ephemeris and S/N therefore include the full-frame sectors.
- S/N [ours]: matched filter at the ephemeris against 1,000 null ephemerides (other periods), 0 as high. Timing: 11 groups, errors from 200 injections without timing variation.
- Leakage-free test [review]: the discovery used 2-min data only. The review fitted an ephemeris to the 2-min data alone (1.8831444 ± 0.0000077 d, BTJD 2259.92154 ± 0.00182) and measured the 9 full-frame-only sectors at it, against 300,000 random ephemerides.
- Star [review]: Mann et al. (2015) radius and Teff relations and Mann et al. (2019) mass from M_Ks; five bolometric corrections; a Gaia DR4 reference sample within 80 pc for the main-sequence test. Pixels: difference images of all 25 sectors with an empirical PRF, and flux-weighted centroids. Gaia DR4 epoch velocities and astrometry fitted with its own code.

## Numbers: ours against the review

| Quantity | Ours (pipeline) | Independent review |
|---|---|---|
| Period (d) | 1.8831452 ± 0.0000053 | 1.8831477 ± 0.0000041 |
| Mid-transit (BTJD) | 2615.8359 ± 0.0016 | 2595.12133 ± 0.00128 |
| Depth at mid-transit (ppm) | 324 | 337 (303–376) |
| Box depth by reduction (ppm) | 2-min 271 ± 53; TESS-SPOC 275 ± 41; QLP 224 ± 59 | weighted mean of the 25 sectors 334 ± 35 |
| T14 (h) | 1.41 | 1.44 (1.38–1.50) |
| S/N | 7.8 (joint fit, 1,000 nulls) | 9.2 (joint fit); 7.75 (2-min alone, 5,000 nulls); 5.27 (full-frame alone) |
| Full-frame recovery | 375 ± 68 ppm, p = 0.005 (the floor of 200 nulls) | 344 ± 65 ppm, 0 of 300,000 nulls (largest 5.12 against 6.18) |
| Impact parameter | 0.33 (+0.17/−0.19), density prior | 0.27 (0.10–0.42) with the star's density; 0.47 (0.15–0.76) with none |
| Planet radius (R⊕) | 0.97 (0.90–1.04); 95 %: 0.84–1.10 | 0.99 (0.92–1.06); 95 %: 0.85–1.13 |
| R* (R☉) | 0.535 ± 0.016 (Mann 2015, M_Ks) | 0.535 ± 0.018 |
| M* (M☉) | 0.532 ± 0.016 (Mann 2019, M_Ks) | 0.532 ± 0.019 |
| Teff (K) | 3480 (Gaia DR3 GSP-Phot) | 3630 ± 90: 4 colour relations, 3547–3646 |
| Luminosity (L☉) | 0.038 (from R* and 3480 K) | 0.0466 ± 0.0019 (bolometric corrections) |
| Stellar density (g/cc) | 4.88 (prior) | 4.89; from the transit alone 3.9 (1.6–5.6) |
| Teq (K), insolation | 788, 64 × Earth's (zero albedo, 3480 K) | not repeated here |
| Localisation, 99.7 % | 10.8″ (bootstrap); 238 of 322 transits dip, z = 7.8 (expected 7.1) | 14.8″ (PRF fit, 8.3σ on target); 9.2″ (centroids) |
| Odd/even depth | 1.2σ | 1.4σ: even 376 ± 49, odd 277 ± 50 ppm |
| Secondary eclipse | −26 ± 41 ppm at phase 0.5; largest 2.1 robust σ at phase 0.45 | see verdict |
| Timing variation | p = 0.93 | p = 0.88 (the same groups), 0.98 (seasons), 0.49 (sectors) |
| Per-transit depths consistent | p = 0.93 | |
| Gaia DR4 RV mass limit at P (3σ) | 5.5 M_Jup (not used: see below) | 7.0 M_Jup |
| TRICERATOPS FPP | 0.041 (3 runs, 0.038–0.043) | 0.043 ± 0.003; 0.030–0.045 over inputs |

**The signal is real [review].** The 2-min data alone give a peak that a full search would match by chance in 0.6 of 19,427 stars (2.9 in 100,000), so they do not settle it. The full-frame-only sectors do: at the 2-min-only ephemeris they give 344 ± 65 ppm, and none of 300,000 null ephemerides is as strong. Control: the second peak of the same 2-min search (0.4410 d, 222 ± 33 ppm) gives −4 ± 49 ppm in the same full-frame sectors, where z = 4.5 was expected: noise, no second planet. All 25 sectors are positive (9 of 9 full-frame-only); the scatter between them is χ² 34.8 for 24 (p = 0.07), largest in sector 86 (841 ± 211 ppm, +2.4σ; p = 0.33 for one of 25). This answers the failed 'inconsistent transit SNRs' test: mild scatter, not a contradiction. 14 neighbours on the same camera and CCD give 4 ± 27 ppm at the ephemeris in the full-frame-only sectors: no shared instrumental dip. A flat-bottomed model beats a grazing V by Δχ² = 6.1.

**The star [review].** M_G = 8.84, 0.56 mag above the median of 4,187 clean Gaia stars of its colour, 1.2σ of the single-star spread (0.46 mag); 4.5 % of clean stars are as bright. A near-equal unresolved companion is not excluded; the review puts it at 3 % (1-8 %), a judgement. It would make each star 0.417 R☉ and the planet 1.12 (1.04–1.20) R⊕, and the observed duration would need an eccentric orbit. The transit alone gives 3.9 (1.6–5.6) g/cc: it fits the single star (4.89) better than a twin (8.0). Our 3480 K (Gaia DR3 GSP-Phot) carries extinction that a star at 75.5 pc should not have; the colour relations give 3630 ± 90 K. In our fit the Teff enters only the limb-darkening prior; it also sets our Teq. Earlier pipeline values withdrawn: R* = 0.629 R☉ (Gaia DR3 FLAME) and a Gaia DR4 FLAME luminosity of 0.21 L☉ (tied to a rejected 5122 K solution). Listed as a rotational variable (VSX ROT, 13.19-13.22 G, no period); no modulation at the transit period (cos 8 ± 17, sin 10 ± 16 ppm) and no ellipsoidal signal (< 51 ppm, < 19 M_Jup).

**Companions [review, Gaia DR4].** 47 of 48 epoch velocities are valid (the other reads +933.7 km/s); they are constant: −8.26 ± 0.36 km/s, χ² 56.5 for 46 over 1,952 d. At the transit period and phase K = −0.70 ± 0.58 km/s; floored at zero, K < 1.73 km/s (3σ), a companion < 7.0 M_Jup (< 11.3 M_Jup at 2P). Our pipeline's 5.5 M_Jup is a one-sided quantile of K ≥ 0, which a negative best-fit K tightens; it is not quoted in the entry, nor its eccentric-orbit limit (10.2 M_Jup), built the same way. Epoch astrometry (73 transits): no orbit at 0.1–20 yr and no acceleration (0.016 ± 0.007 mas/yr²); inside 20 yr only a near-twin companion survives. RUWE 1.08 (DR4), 1.26 (DR3).

**False-positive probability.** [ours] TRICERATOPS, target alone in the star table (the pixel test excludes every Gaia neighbour), eclipsing binaries on the target dropped (Gaia RVs): FPP 0.041; a planet on an unresolved bound companion 0.041; eclipsing binaries 0.0004; planet on the target 0.96 = 1 − FPP, of which 0.15 with an unresolved companion diluting the transit (the planet would then be larger). Above the 0.015 line: not a validation. [review] 0.043 ± 0.003 with its star (0.033 ± 0.010 with the first draft's star), the same scenario carrying it; 0.0021 ± 0.0002 if a 4-m speckle image were clean (a simulated contrast curve, not an observation). TRICERATOPS does not use the Gaia epoch astrometry, which removes most of the companions it draws.

**Probabilities** [review's judgement, not a computed posterior]:

| Outcome | Best | Range |
|---|---|---|
| false alarm (noise or instrument) | 0.003 % | 0.00001–0.2 % |
| astrophysical false positive, total | 1.5 % | 0.5–6 % |
| · planet on an unresolved bound companion (incl. a near-twin) | 1.3 % | 0.4–5 % |
| · eclipsing binary on a bound companion | 0.1 % | 0.01–1 % |
| · background or foreground eclipsing binary or planet | 0.01 % | 0.001–0.1 % |
| · eclipsing binary or brown dwarf on the target | 0.001 % | 0.00001–0.05 % |
| **planet transiting the target** | **98.5 %** | 94–99.5 % |

A planet on a companion counts as a false positive here because the host and radius would be wrong; a transiting planet somewhere in the system: about 99.8 %.

**Next.** TESS observes the star again in sectors 117 and 119-121 (May-September 2027): 56 transits, about +3.3σ expected; the first predicted transit is 2027-05-11 03:29 UTC (± 6 min) [review]. Decisive [review]: one speckle or adaptive-optics image in a red band on a 3.5-4 m class telescope (contrast ≥ 3.8 mag at 0.2″ and 4.3 mag at 0.5″, from 0.05″ to 1.2″), and one high-resolution spectrum (R ≥ 40,000, S/N ≥ 25) for double lines and [Fe/H] (+0.2 to +0.35 supports a single star). The star never sets north of latitude +13°. The free route is a CTOI; as a TOI it would get TFOP imaging and reconnaissance spectra.

**Log.** 2026-12-19: factory stages S1-S3. 2026-12-21: independent review (S4); pipeline rerun with the Mann radius and the calibrated timing test; corrections (S5). Not posted.
