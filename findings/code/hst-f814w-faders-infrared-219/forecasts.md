# Can a single fade predict the next measurement?

[Refit the Hubble histories](optical.md) · [Refit the Spitzer data](cadence.md) · [Repeat the Webb comparison](webb.md)

Run `python3 forecasts.py` beside [forecasts.csv](forecasts.csv) and [recovery-census.csv](recovery-census.csv). The standard-library script reproduces the summary from site-level scores. It reads the precomputed model errors and per-band win flags. It does not refit the physical models.

## Why the two Hubble counts differ

The original forecast held back usable F814W visits at least 120 days after the **selected faint visit**. Of 219 positions, 215 passed the initial individual-exposure test. Of those, 170 lacked an eligible later visit. Among the 45 tested, 18 never cleared half in all three estimates, 14 cleared half and another 13 cleared the full reference. That gives 27 returns, including 20 in M31.

The [chronological audit](recovery.md) starts instead at the **first qualifying low after the bright reference**. This can reveal a rise before the selected faint image. It gives 35 returns among 110, including all 27 above. Seven of the eight additions faded again. The choice of an initial bright image and a later faint one strongly affects what can be inferred. The forecast scores below retain the original time origin.

## Three illustrative optical histories

The [survey](https://skydex.org/hst-f814w-faders-infrared-219) selected 205 variable infrared sites and 14 with earlier excess. Time histories describe positions, which may contain unresolved stars. A unit bright reference stays constant until an event between the chosen bright and faint dates. At age a in years, the modeled red light is

`b + (1 − b) A exp[−q (10/(a + 0.3))²] (1 + a)^(−p)`.

The three power histories use p of 0 for constant underlying power behind clearing dust, 2/3 for a fading remnant and 5/3 for fallback accretion. These stand for specific approximations. The calculations used 16,384 Sobol draws per history and site, uniform event time, uniform blend b from 0 to 0.25 and log-uniform q from 0.001 to 100. A equals one for constant power and is log-uniform from 0.1 to 10 otherwise.

Observed red light is the median ratio across profile, aperture and Gaussian measurements. The training cost sums squared residuals scaled by combined profile and aperture errors, variance across estimates and 5% absolute and proportional error floors. Predictions average model draws weighted by exp(−training cost/2). Absolute errors are averaged within each site, then equally across 45 sites. Errors are in units of the original bright flux. The broad check raises floors to 10% and expands the free amplitude range to 0.01–100.

| Prediction | Primary error | Broad check |
|---|---:|---:|
| Constant power behind dust | 0.600 | 0.606 |
| Fading remnant | 0.625 | 0.603 |
| Fallback accretion | 0.648 | 0.644 |
| Repeat the low state | 0.660 | 0.660 |
| Always guess half | 0.502 | 0.502 |

The half-light benchmark was added after seeing the errors. It beat all three, and two models change order under broader assumptions. These simple histories predict the sample too poorly to rank physical causes.

## Spitzer comparisons

The archive supplied 3,176 paired site-days across the 219 positions, including 3,122 at the 215 retained. Standardize the 3.6 and 4.5 μm channels separately from training data. Require at least 12 paired days spanning 600 days, with training and test spans of at least 400 and 90 days. Search 401 equally spaced frequencies from a 120-day period up to the shorter of 1,500 days or two thirds of the training span. The sinusoid shares a period across channels, with independent offsets, phases and amplitudes.

Training on the first 70% of dates, the wave beat both a constant and a straight line in each channel at 29 of 69 eligible sites. It more than halved both errors in each channel at 16. A diagnostic with 2,000 random reorderings of the held-out pairs gave mean counts of 12.5 and 2.5. Such permutations destroy time correlations and ignore sample selection. Of 53 sites eligible at 60%, 70% and 80% training, 12 won at all three splits and eight kept the longest fitted period within 10% of the shortest. One reaches the grid boundary. These are overlapping tests of infrared variability in crowded fields.

Only 44 positions have any paired day after the selected Hubble faint date. Twenty-one support a separate chronological test restricted to those dates. Ten also enter the optical forecast. Each power law uses 2,200 cooling dust shapes combining five event dates, five expansion factors, 22 temperatures from 200–1,800 K and four optical depths. The radius grows fractionally with a 0.3-year offset, temperature scales as power to the quarter divided by square root of radius and absorbed fraction scales as one minus exp(−initial optical depth divided by squared relative radius). Each channel has a free offset and nonnegative amplitude. Fit the first 70% and compare squared errors on the last 30%.

| Model | Beats constant on average across channels | Beats constant in each channel |
|---|---:|---:|
| Constant power behind dust | 6/21 | 3/21 |
| Fading remnant | 5/21 | 3/21 |
| Fallback accretion | 5/21 | 2/21 |
| Repeating wave | 13/21 | 10/21 |

The stricter wave test against **both** a constant and a line in **each** channel gives 6/21 (postIR_cycle_cycle_wins_both). The direct comparison with a constant alone gives 10/21, verified from separate channel errors postIR_wave1, postIR_wave2, postIR_flat1 and postIR_flat2. This distinction matters for a fair comparison. A wave may describe only a portion of the light curve, and another unresolved source can produce it. A blank score means inadequate coverage. No stellar-death probability follows from these forecasts.
