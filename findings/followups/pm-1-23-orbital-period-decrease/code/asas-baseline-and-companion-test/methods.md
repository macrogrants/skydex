# Additional measurements and limitations

The ASAS-SN tables use the data returned on 19 December 2026 UTC, including preliminary live updates, with BJD below 2461394. The client may fall back to the frozen release when an update times out. Check its warnings and the exposure counts in ground.csv before comparing future runs. Both reductions draw from the same survey exposures.

## Adding positions to the timing test

The main follow-up table and figure use the new joint fits in joint.csv and dates.csv. The earlier timing-only solutions in direct.csv, stress.csv and forecast.csv are retained for comparison. Their predictions differ because the orbital elements were refit. The calibration uses ASAS-3 aperture 2 and five extra minutes of timing scatter.

Gaia returned 85 position visits. I kept 78 usable transits after checking blends, usable centroid samples, matching G-band flux and rejecting extreme residuals. Individual scan measurements were combined with inverse variance weights. I fitted sky position, proper motion, parallax, a color term and two brightness terms. The position scatter was set using the baseline model. For a trial orbit I coupled its projected sky motion to the light-time orbit through inclination and parallax. The total score adds the change in positional χ² to the timing and ASAS-3 score defined below. ASAS-SN was not used to optimize these orbits. The joint search uses numerical restarts and cannot guarantee a global minimum.

At fixed shapes the original 11.13-year and deliberately tuned 12.36-year cap-1 models add 13.3 and 15.4 points from the positions, respectively. If the center of light moves by one quarter of the assumed displacement, the penalties fall to 0.9 and 2.0. The uncorrected parallax is small, around 0.056 mas. The [DR4 parallax systematics](https://gea.esac.esa.int/archive/documentation/GDR4/Data_processing/chap_cu3ast/sec_cu3ast_results/sec_cu3ast_syst.html) matter. The offsets in bias.csv are sensitivity checks, not a correction for this source.

Refitting the orbits gives total scores of 55.6, 40.7 and 36.1. The corresponding ASAS-3 contributions are 28.0, 27.9 and 27.3 against 2.3 for drift. Restricting eccentricity to 0.90 gives total scores of 61.5, 42.5 and 36.1. Long-term dynamical stability and combinations of external acceleration and intrinsic drift were not assessed. The new 11.45-year fit changes the held-out ASAS-SN aperture score by +1.2 with a 90-day block scale of 11.0. The previously archived forecast uses a different model.

The [Gaia velocity validity flags](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_single.html) fail for all 39 spectroscopy visits. Twenty-five have numerical velocity estimates. I did not use those estimates in the orbital fits.

## Does a third star explain the timing change?

The parent correctly raises light travel time as a possible cause. There is an additional constraint from acceleration. If the entire quadratic timing coefficient of −2.41 min/yr² comes from motion, its second derivative corresponds to about 2.7 km/s per year. For a circular 50-year orbit, treating this as the instantaneous acceleration would require a velocity semiamplitude of at least 22 km/s. A comparable-mass ordinary companion on that particular orbit is difficult to reconcile with this scale.

## A direct test with the older light curve

I fit the original [ASAS-3 photometry](https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?065413-1045.6,asas3) and the 21 full-period timings from the parent. For every trial delay curve I shifted the ASAS dates and refit the sinusoid with free phase, amplitude and baseline. The four modern data streams have separate timing offsets and a common linear term. This avoids forcing a cycle count across the gap. A separate robust four-harmonic fit directly to ZTF gives quadratic coefficients of −2.39 in g and −2.28 in r, in min/yr².

The competing models have either a quadratic drift or a constant intrinsic period with a Keplerian light-time delay. I searched outer periods of 7–140 years, eccentricities through 0.98 and all orientations in projected delay, using two numerical search seeds. A mass-function cap limits projected orbital size. For example, equal 1-solar-mass components of the outer orbit seen edge-on give a mass function of 0.25 solar masses. The caps limit projected size. Each cap is a mass function in solar masses, distinct from an inferred companion mass.

| ASAS aperture | Added scatter | Drift | Cap 0.25 | Cap 1 | Cap 4 |
|---|---|---|---|---|---|
| 2 | 5 min | 16.3 | 55.5 | 38.7 | 37.8 |
| 2 | 10 min | 8.8 | 41.9 | 33.3 | 32.3 |
| 0 | 5 min | 15.5 | 60.5 | 42.6 | 37.0 |
| 0 | 10 min | 8.6 | 46.7 | 36.4 | 28.0 |

The score adds modern χ² to the change in ASAS χ² relative to a free sinusoid, scaled by that sinusoid’s reduced χ². Smaller is better. For aperture 2 and five minutes of added noise, the cap-1 model fits the recent timings well, but pays 27.6 points on the old observations. The older data drive the distinction.

These are numerical fits under specific noise and light-curve assumptions. They give no calibrated exclusion probability. The search can miss a narrow solution, and one of ten exploratory aperture and weighting choices selected a different ASAS alias. Wind-driven shape changes and a combination of intrinsic drift and external motion remain possible. Repeat full-orbit spectroscopy in multiple seasons and compare systemic velocities and conjunctions with both photometric minima.

## An independent check from ASAS-SN

[Sky Patrol V3](https://asassn-v3.ifa.hawaii.edu/) returned 3,817 good aperture measurements for star 46341494 from December 2014 through December 2026. I used quality zero, positive errors and BJD below 2461394. I fit four harmonics of the full 1.262809-day period, separate V and g waveforms, field-camera offsets, and a common linear and quadratic time shift. Errors use 30-day clusters of robust fit scores. A negative rate means a shortening period.

| Photometry | Change in full photometric period, s/yr |
|---|---:|
| Aperture, both bands | −1.012 ± 0.087 |
| Aperture, g alone | −1.011 ± 0.149 |
| Image subtraction, both bands | −1.080 ± 0.086 |
| Aperture, dropping each season in turn | −1.110 to −0.903 |

The pipelines overlap. Two or six harmonics and equal weighting keep the two-band aperture result between −1.024 and −1.000 s/yr. V alone is weak. These errors do not cover changes in the brightness pattern.

I also froze the original predictions from the ASAS-3 aperture 2 fit with five minutes of added scatter. I refit only ASAS-SN waveform and baseline terms. Relative to steady drift, the three outer solutions at mass-function caps 0.25, 1 and 4 change twice the soft-L1 cost by +32.33, −0.53 and +2.57, respectively. Lower is better. For the middle model the 90-day block scale of the cost difference is 8.36. The new data reproduce the curvature but barely distinguish the middle model from drift. The historical ASAS-3 fit is still the main reason for preferring steady drift.

## Do both minima move?

I re-extracted the five [TESS image sequences](https://mast.stsci.edu/tesscut/) in sectors 6, 7, 33, 87 and 110. I fit a six-harmonic waveform with local quadratic baselines to a 3 × 3 pixel aperture and timed the two dips separately. These are the same visits as the parent's TESS timings. The two dips appear in the same waveform.

| Marker | Quadratic coefficient in min/yr² | Central 95% of resamples |
|---|---:|---:|
| Deeper minimum | −1.83 | −2.38 to −1.24 |
| Shallower minimum | −1.75 | −2.71 to −0.85 |
| Orbital frequency | −2.89 | −4.98 to −0.89 |
| Twice orbital frequency | −2.31 | −2.74 to −1.91 |

In 2,000 trials I flipped the residual signs by orbital cycle within each sector and refit with fixed clipping. The interval on the difference between the two dip curvatures includes zero. Both dips retain negative curvature under all six choices of extraction and detrending. Their similar trends make an effect confined to one dip less plausible. A moving pattern affecting both minima still works. The trials cannot capture unknown offsets between the five visits.

## A test with two observing seasons

The original cap-1 orbit and drift predict changes of +44.15 and −33.89 minutes, respectively, by 1 January 2028 relative to sector 110 and the fixed reference period. That difference looks decisive. I searched again, adding a penalty for missing the drift prediction at that date by more than a few minutes. **This is a simulated constraint.** With a five-minute scale the cap-1 search finds a 12.36-year orbit with eccentricity 0.769. Its score on existing data is 42.35, against 38.67 for the original cap-1 orbit and 16.28 for drift. It comes within 1.96 minutes of drift in January 2028. This example demonstrates ambiguity in a future test, without making the alternative equally likely.

Obtain full-orbit velocities and both minima in January 2027, January 2028 and again by April 2028. Compare consistent stellar line tracers and check wind contamination. Relative to January 2027, the original 11.13-year orbit predicts a systemic velocity change of −12.1 km/s by January 2028. The 12.36-year orbit predicts +18.4 km/s and steady intrinsic drift alone predicts zero. The latter orbit departs from the drift timing by 16.3 minutes by April 2028. These are examples conditional on specific fits. A spectroscopic conjunction that shifts with both minima while systemic velocity stays steady would provide stronger evidence for intrinsic orbital evolution.

The forecast table uses the sector 110 baseline for both columns. Subtract the January 2027 row to obtain the velocity changes quoted above. For consistent model comparisons, prediction and forecast use the archived direct and stress solutions. Running the optimizer again writes independent copies to the temporary output directory.
