# Additional measurements and limitations

The ASAS-SN tables use the data returned on 19 December 2026 UTC, including preliminary live updates, with BJD below 2461394. The client may fall back to the frozen release when an update times out. Check its warnings and the exposure counts in ground.csv before comparing future runs. Both reductions draw from the same survey exposures.

## Remeasuring the Gaia spectra

The calcium line centers in the template are 850.035, 854.444 and 866.452 nm. Gaia's epoch spectra use a 961-point barycentric wavelength grid. The nominal Gaussian width is 0.048 nm. The period searches locate the peak of the combined line correlation in each visit and fit two pulsation harmonics simultaneously with a trial orbit. All targets and candidate periods were known. The 5–40 day search appears in scan.csv, with three line widths, two velocity windows and two weighting choices. The 1.5–300 day search in wide.csv matches the parent's frequency grid. The leading peaks are grid locations.

For each velocity window I also flipped the signs of residuals in five-day groups. With a ±160 km/s extraction, 28 of 3,000 runs reached Pup's observed maximum. At ±250 km/s, 903 did. Cas had zero in both. These are exploratory diagnostics, sensitive to the window and error model. Zero counts do not imply a zero false-alarm probability. The per-visit sensitivity and rank checks use the full frequency grid with the nearest peak counted within 0.10 d of the adopted period. Rank transforms and clipping are computed before single-visit omissions.

The separate fixed-period fit in calcium.csv uses the entire correlation curve at each visit. Five-day jackknife errors on K are 2.4 and 2.5 km/s. They omit template and orbital model uncertainty. The three individual lines give 71.0–76.4 km/s for Cas and 53.2–54.0 km/s for Pup. The earlier unweighted fit to published velocities below serves as a comparison and uses a different estimator.

The search in secondary.csv shifts to the primary frame, projects out mean and pulsation-dependent line variations and tests opposite motion over 0–80 km/s. No convincing second set of lines emerged. In masses.csv, fitting the projected circular orbits to the Gaia scans gives inclinations of 69° and 68° if all the light comes from the pulsator, or 50° and 44° if the apparent motion has half the amplitude. The retained fraction is a sensitivity parameter. The assumed pulsator masses of 0.25 and 0.65 solar masses are inputs. The score ranges do not include systematics.

## An earlier test of the orbital motion

I used the two periods from Cătălin’s analysis, 12.0871 and 20.2328 days. I fit Gaia velocities with a circular orbit and two pulsation harmonics, then integrated only the orbital terms. This predicts the sign, phase and size of the pulse delay. I kept all three fixed in the timing comparison.

I remeasured the pulses from [TESS QLP](https://archive.stsci.edu/hlsp/qlp) fluxes using a seven-harmonic template per sector, a quadratic local baseline and one-day segments. I removed a constant and slope from both prediction and data in each sector. The timing scatter plot shows one point per sector. All 14 lie below equal scatter.

| Star | Additional sectors | Pooled rms before → after | Fitted scale as a diagnostic |
|---|---|---|---|
| V1047 Cas | 17, 18, 57 | 32.12 → 20.12 s | 0.95 |
| V0739 Pup | 7, 8, 34, 35, 61 | 30.42 → 18.48 s | 1.07 |

Using 1.5-day segments also improves all eight earlier sectors. The corresponding scales are 0.97 and 1.02. This supports motion of the pulsators at the adopted periods. These are additional epochs outside the parent timing table. The target selection and periods were already known.

## The extra frequency

I took all 12 stars flagged in the parent brightness table and checked 77 star-sector light curves. I searched separately near 0.68 and 1.68 times the main frequency. For both binaries the higher peak agrees with the sum of the main and extra frequencies to within 0.0033 cycles/day in every sector. I then fit the sum exactly, alongside the main signal, its harmonics, the extra signal and neighboring combinations.

With five-day detrending, the two stars have the largest median sum-to-extra amplitude ratios in flux, 0.80 and 0.84 against 0.16–0.55 for the other ten. Both remain highest with nine-day detrending. **One comparison observation overlaps** their range. TIC 53696303 reaches 0.783 in sector 9, with the independently located upper peak displaced by 0.031 cycles/day. Its median is 0.444. A single high ratio would be a poor selection rule.

[Benkő & Kovács, Tables 1 and A.1–2](https://arxiv.org/abs/2311.11670) discuss this combination in both pulsation modes. In magnitudes the inverse ratios here are 1.28 and 1.23, closer to their typical fundamental-mode value. Mode confusion or pulse shape might explain the association. The stars were selected for an extra signal. Repeated sectors of one star are correlated. This comparison establishes neither a mass nor a population rate. Spectroscopic mass ratios and an inclination constraint would test the stripping interpretation.

## What can TESS recover without the orbital periods?

I searched from 5 to 40 days, allowing a free sine and cosine for each trial frequency. Both the data and the two columns of the model lose a separate constant and slope per sector. The main pulsation periods, stars and search band were known in advance. The orbital periods, amplitudes and phases were free.

| Star | Best period in days | Timing variance removed | Competing period | Variance removed |
|---|---:|---:|---:|---:|
| V1047 Cas | 12.08151 | 68.56% | 12.49810 | 64.86% |
| V0739 Pup | 20.23275 | 76.69% | 19.69156 | 76.44% |

These are peak locations, with more digits shown to identify the peaks. Using 1.5-day chunks gives 12.08134 and 20.23191 days. I repeated the period search leaving out each sector, then used the fitted sine and cosine to predict that sector. Every held-out sector improved for both chunk sizes. With one-day chunks the Cas peak remains near 12.08 days every time, but the Pup peak switches to an alias in five of eight runs. Whole-sector sign flips in peaks.csv are a coherence diagnostic with few independent patterns. The comparison was exploratory.

A strong periodic pulse shift alone can be misleading. I applied the search to the other ten targets. Nine have enough sectors. **TIC 201252114 beats both candidates**, removing 80.0% of the one-day timing variance at 14.26334 days. I then fit independent harmonics within 1.5-day windows, allowing for the extra mode and its combinations. If the main harmonic's phase shift were entirely circular orbital motion, differentiating the delay gives the following radial-velocity predictions.

| Star | Period tested in days | Predicted K | Fitted K | Gaia rms before → after prediction |
|---|---:|---:|---:|---:|
| V1047 Cas | 12.0871 | 79.6 | 71.1 | 40.3 → 20.1 |
| V0739 Pup | 20.2328 | 41.2 | 39.1 | 47.4 → 40.4 |
| TIC 201252114 | 14.26334 | 123.2 | 2.3 | 4.9 → 91.8 |

All velocities are in km/s. Fitted K comes from a simple unweighted circular fit to Gaia with two pulsation harmonics. The prediction keeps the TESS phase and amplitude fixed, with a small correction for the finite chunk length. The first two periods use the parent values. **At Cas's TESS-only peak the velocity rms changes from 40.3 to 40.7**. The small period difference is important when extrapolating across years. Gaia supplies essential information. Even Cas shows some harmonic disagreement. In the comparison star the first two harmonic delays have amplitudes of 81 and 263 seconds, inconsistent with a simple common time shift. A mass function in peaks.csv assumes pure light travel time and a circular orbit. It should not be used as a measured mass.

## Are the pulsations speeding up?

I fit [ASAS-SN Sky Patrol V3](https://asassn-v3.ifa.hawaii.edu/) fluxes with six harmonics, separate camera-field offsets and a quadratic time shift. Quality must be zero, flux errors positive and BJD below 2461394. The errors below use 30-day clusters of robust fit scores. They describe noise around the adopted model and omit longer-term variations.

| Pulsation period change, seconds/year | Cas | Pup |
|---|---:|---:|
| ASAS-SN g, 2018–2026 | −0.105 ± 0.010 | −0.121 ± 0.011 |
| Same exposures, subtraction pipeline with its own quality cuts | −0.102 ± 0.030 | −0.127 ± 0.010 |
| ASAS-SN g and older V, independent templates | −0.055 | −0.078 |
| TESS first harmonic after removing orbital delays | −0.110 | −0.067 |

Dropping each g season in turn gives −0.114 to −0.093 for Cas and −0.159 to −0.106 for Pup. TESS has just three distinct visits separated by years for Cas and four for Pup. The first four harmonics in Cas give −0.109 to −0.112 s/yr. For Pup the first-harmonic timing residuals about a parabola have rms 2.46 minutes, against 0.22 for Cas. Older V-only fits are noisy and even change sign relative to g. Two of ten comparison stars, TIC 231065067 and TIC 53696303, shorten faster than both targets in the g-band fit. Changes in phase are [known in RRc stars](https://academic.oup.com/mnras/article/521/1/443/7049979).

I also recovered 630 [ASAS-3 grade A/B observations of Pup](https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?075127-4136.2,asas3). At their mean epoch of 2005.30 the period is approximately 0.27 seconds above the reference 0.33571210277 days, with a leave-season-out jackknife error of about 0.08 seconds. Three apertures, two harmonic orders and two weighting choices span 0.258–0.283 seconds. Extrapolating the g fit would give 2.41 seconds. The recent curvature cannot safely be read as decades of steady contraction. The timing strengthens the case for short binary orbits. To weigh the stars we still need a mass ratio and an inclination.
