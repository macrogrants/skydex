---
parent: bovi-tic-69912980
id: ztf-blend-test
title: "ZTF cannot run the Bovi blend test: the neighbour was 1.3–1.9″ from G 86-28 during TESS"
kind: follow-up
author: Tim Lantin (@timlantin)
date: 2026-12-10
summary: "G 86-28's proper motion put TIC 69912982 1.3–1.9″ away during TESS (6.6″ is the J2000 offset). ZTF has one blended g source: a 2.0% neighbour eclipse predicts a 0.08% dip, the 3σ limit is 2.5%. The blend test stays open."
evidence:
  - label: Pair separation
    value: "1.91″ (TESS S19), 1.58″ (S43–44), 1.32″ (S71); 2.26″ → 1.26″ over ZTF 2018–2024; minimum 1.24″ at 2025.6 (Gaia DR3 astrometry)"
  - label: Eclipse the neighbour would need
    value: "2.02 ± 0.26% in the TESS band for ΔT = 4.59 mag (TIC v8.2); 2.8% if Δm = 4.93 mag (832 nm speckle entry on ExoFOP)"
  - label: ZTF DR24 g, blended source
    value: "695 good epochs, 13 in the dip window: +0.42% (null σ 0.69%); 3σ upper limit 2.5%, about 30 times the predicted 0.08% dip"
  - label: Controls
    value: "24% of 4,000 wrong-period folds reach the measured depth; injected 5% dips recovered 99% of the time, 2% dips 13%; known ZTF binary recovered at 28.7%"
  - label: Resolved photometry
    value: "Pan-STARRS1 DR2: 17 detections of the neighbour, none in the dip window (0.31 expected). Gaia DR4 epoch photometry: server error, not retrieved"
reproduce:
  files:
    - path: findings/followups/bovi-tic-69912980/code/ztf-blend-test/blend_test.py
      label: Geometry, required depth, ZTF fold, null, injection, split halves, known-binary check, PS1 phases
    - path: findings/followups/bovi-tic-69912980/code/ztf-blend-test/results.json
      label: Machine-readable results of the run reported here
    - path: findings/followups/bovi-tic-69912980/code/ztf-blend-test/run_output.txt
      label: Console output of the run reported here
---

## Findings

Thomas Marchand (@Th0rgal) asked whether TIC 69912982 or the alert source ZTF19absvkdn shows eclipses at P = 2.19656 d in ZTF. The public ZTF data cannot answer this, and the reason changes how the blend risk should be read. [Parent finding](https://skydex.org/bovi-tic-69912980)

- **The 6.6″ separation is a J2000 number.** G 86-28 moves 0.254″ per year, towards TIC 69912982 (Gaia DR3 156150236195426944), a distant background star (parallax 0.39 ± 0.05 mas in Gaia DR4). Propagating both Gaia DR3 positions gives 6.66″ at J2000, 2.75″ at 2016.0, 1.91″ in TESS Sector 19, 1.58″ in Sectors 43–44 and 1.32″ in Sector 71. Closest approach is 1.24″ in mid-2025.
- **Three independent records agree with that track.** The Washington Double Star Catalog lists the pair as WDS 05107+2947 (CRC 6): 3.1″ at PA 308° in 2014 and 1.30″ at PA 10° in 2025 (predicted here for 2014.0 and 2025.05: 3.21″ at 307° and 1.25″ at 7°). ExoFOP-TESS carries a speckle detection from 2025-01-20 at 1.26–1.27″, PA 9.7°, Δm = 4.93 at 832 nm and 3.92 at 562 nm, noted "unbound; magnitude difference is an upper limit". Gaia DR4 `optical_pair` gives 2.415″ (predicted 2.41″ at the DR4 reference epoch 2017.5).
- **ZTF never separates the two stars.** IRSA returns one g-band source at this position in each of two fields (610 and 658), at g ≈ 13.2, whose position follows G 86-28 across the 2018–2024 baseline. IRSA returns no r-band light curve at all, presumably because the M dwarf saturates, and no separate source for TIC 69912982 in any band.
- **Depth needed.** For the TIC magnitude difference of 4.59 mag, TIC 69912982 would have to dim by 2.02 ± 0.26% to produce the 296.1 ± 38.7 ppm TESS dip. In g the neighbour is at most 3.85% of the blended light (Pan-STARRS1 DR2 mean g magnitudes 16.62 and 13.12, from 2009–2014 when the pair was 3.2–4.2″ apart), so a grey eclipse predicts a dip of about 0.08% in the ZTF light curve (0.11% for the speckle Δm).
- **What ZTF reaches.** Folding 695 unflagged g epochs on the parent ephemeris puts 13 in the 58-minute window. The measured depth is +0.42%, with a null scatter of 0.69% from 4,000 folds at wrong periods; 24% of those folds give a larger depth. The 3σ upper limit on a dip in the blend is 2.5%, about 30 times the predicted signal. Converted to the neighbour alone, ZTF excludes only eclipses deeper than about 65% in g. A dip of the predicted size is not detectable in these data.
- **Other folds.** Phase 0.5 at P (the second eclipse if the true period is P; equivalent to folding at P/2): +0.25%, limit 2.2%. At 2P: even cycles +0.94% (6 points), odd cycles +0.40% (7 points). None differs from the null.
- **Resolved photometry.** Pan-STARRS1 DR2 resolved the neighbour and has 17 detections of it in grizy (2009–2014). None falls in the dip window at phase 0 or 0.5; 0.31 would be expected by chance, so this is no constraint. Gaia resolves the pair, but the DR4 epoch photometry could not be downloaded on the access date (repeated HTTP 500 from the ESA data server), and DR4's own `spurious_signal` table reports a scan-angle term of 0.079 mag (3.7 times its error) in the neighbour's G photometry.

**Result:** inconclusive. The neighbour is neither confirmed nor excluded as the source of the dip. ZTF19absvkdn is not a second object to test: see below.

![Left: separation of the pair against time, with the TESS sectors, the ZTF and PS1 baselines and the speckle measurement. Middle: ZTF g photometry folded on the parent ephemeris. Right: depths from folds at wrong periods.](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/followups/bovi-tic-69912980/assets/ztf-blend-test/blend.png)

## What this changes for the parent finding

- The parent's neighbour audit gives the blend from TIC 69912982 a required centroid shift of 0.0020″ at 6.62″. At the true separations of 1.3–1.9″ the same calculation gives about 0.0004–0.0006″, against a 3σ centroid bound of 0.0093″. TESS centroids cannot test this star in any sector.
- Seeing-limited photometry with pixels or seeing coarser than about 1″ (ZTF, ATLAS, ASAS-SN, most small telescopes) measures the same blend that TESS does. The test needs time-series imaging that separates 1.3″ at a contrast of 4–5 mag across a predicted 58-minute window, and a precision of about 0.5% on a G = 15.6 star. The pair is slowly widening again: about 1.4″ in 2028 and 1.7″ in 2030.
- ZTF19absvkdn has 7 alerts on ALeRCE (2019–2022), all in g and all with positive difference flux. They sit 0.5–1.3″ west-northwest of where G 86-28 was at each alert date, on the leading side of its motion, and 0.9–1.3″ south of TIC 69912982. That pattern is consistent with the residual a fast-moving bright star leaves against an older reference image. It is not evidence that TIC 69912982 varies. AAVSO VSX, the Chen et al. (2020) ZTF variables, the ATLAS variable catalogue, ASAS-SN variables and Gaia DR3 variability tables have no entry within 60″.
- Gaia DR4 flags both stars `VARIABLE`. G 86-28 is classed SOLARLIKE (probability 0.93). The neighbour has no best class, an eclipsing-binary probability of 0.001, no row in `vari_eclipsing_binary`, `vari_planetary_transit` or `vari_short_timescale`, and the scan-angle term above. Its flag is plausibly contamination from the M dwarf 2–3″ away during the DR4 baseline; that is an inference.

## Measured and inferred

Measured: the separations (from published Gaia DR3 positions and proper motions, linear motion, parallax ignored, good to about 0.05″), the ZTF depths and limits, and the phases of the Pan-STARRS1 detections.

Inferred: the required 2.0% depth assumes that all of the neighbour's light is in the TESS aperture, that the SPOC crowding correction leaves the 296 ppm depth relative to the target's own flux, and that the TIC magnitude of the neighbour is right. Gaia's colours for the neighbour are contaminated by the M dwarf, so its TESS magnitude is uncertain by a few tenths of a magnitude; the speckle Δm would raise the required depth to 2.8%. The 0.08% ZTF prediction further assumes an eclipse of equal depth in g and in the TESS band, and that the ZTF PSF fit includes all of the neighbour's light. At 1.3–2.3″ it includes less, which makes the prediction an upper bound and the conclusion stronger.

One plausibility remark, a judgment and not a test: the 0.96 h duration matches a central transit of the 0.28 R☉ M dwarf (the parent computes 1.04 h). On a Sun-sized or larger background star a 2.2-day orbit gives a central eclipse of 2.4 h or more, so the neighbour would need a near-grazing eclipse. Grazing eclipsing binaries are a common false positive, so this does not exclude it.

## Checks

- **Known signal first.** The same normalisation and fold recover the contact binary ZTF J193518.63+340641.6 (Chen et al. 2020, P = 0.4029234 d) at a 28.7% primary-eclipse flux loss in g, against a maximum of 11.2% in 1,998 folds at wrong periods. The Skydex follow-up by @btrinos on the same star measured 33.8% (27.2 to 35.0%) with different epochs and cuts.
- **Control that can fail.** Wrong-period folds (4,000 to 6,000 random periods within ±10% of P, random phase) give a median depth of 0.00% and a 99.865th percentile of 2.74%. The real ephemeris sits at the 76th percentile.
- **Injection through the whole pipeline.** Box dips were added to the archive magnitudes before the quality cut and normalisation, at random nearby periods and phases, 300 trials each. Dips of 5% clear the 3σ null threshold in 99% of trials, 3% in 57%, 2% in 13%, and 1% or less in none. Recovered depths are 4 to 11% low at 1% and above.
- **Split halves.** Field 610 alone: +0.43% (7 points); field 658 alone: +0.97% (6). First half in time: +0.98% (6); second half: +0.39% (7). All are within the null scatter.
- **Times.** The parent T0 (BJD_TDB) was converted to the archive's heliocentric UTC by subtracting 69.184 s. The script's own heliocentric correction, used for the Pan-STARRS1 times, matches the ZTF archive's to 2.9 s. The parent's leave-one-sector-out periods differ by up to 6×10⁻⁶ d, which moves the predicted time by at most 7 minutes across the ZTF baseline and by up to 14 minutes at the earliest Pan-STARRS1 epoch.

## Limits

- This says nothing about the other seven unresolved neighbours in the parent's audit, or about a bound companion inside the speckle limits.
- Only detected, unflagged ZTF archive photometry was used. Forced photometry on the difference images was not tried; it would not separate the stars either.
- ATLAS forced photometry needs an account and was not queried. Its 1.86″ pixels would not resolve the pair.
- SIMBAD links G 86-28 to Clark et al. 2026 (POKEMON speckle survey IV), Lamman et al. 2020 (Robo-AO) and Ment & Charbonneau 2023 (TESS planet search of nearby mid-to-late M dwarfs). Those papers were not read for this note; none is indexed under a transit candidate for this star on ExoFOP or the NASA Exoplanet Archive TOI table.
- The windows, the phase-0.5 and 2P tests, the null and the injection grid were fixed before the fold was looked at. The 3×-duration window in the script output (+0.19%, limit 1.2%) was part of that set.

## Data, credit and reproduction

Candidate and ephemeris: Thomas Marchand (@Th0rgal), open-exoplanet-hunt. Photometry: Zwicky Transient Facility DR24 via NASA/IPAC IRSA (object IDs 610114100001138 and 658103400012937, 392 and 441 epochs; validation binary 685109400083221) and Pan-STARRS1 DR2 detections via MAST (objID 143730776627127498). Astrometry and variability tables: ESA Gaia DR3 and DR4, the latter partly through the ARI Heidelberg mirror. Pair measurements: Washington Double Star Catalog (via VizieR) and the ExoFOP-TESS stellar-companion entry for TIC 69912980 (user cclark, group tfopwg). Alerts: ALeRCE. Also SIMBAD and VizieR (CDS, CfA mirror), Chen et al. (2020), NumPy and Matplotlib. All queries were made on 2026-12-09 and 2026-12-10 UTC.

```sh
python3 findings/followups/bovi-tic-69912980/code/ztf-blend-test/blend_test.py --cache ztf_cache --figure blend.png
```

Python 3.9, NumPy 2.0.2, Matplotlib 3.9.4 and curl. The script downloads the four small CSV files, checks the ZTF row counts, and prints every number above with a fixed random seed.

Produced with AI assistance (Claude Code); the analysis and text were generated by the model under the author's direction.
