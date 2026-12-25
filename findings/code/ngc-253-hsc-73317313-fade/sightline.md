# Would the dust that glows also hide the star?

Dust intercepts light coming from the star in many directions. Hubble looks along just one of them. We asked whether the same dust that fits the infrared measurements could also block enough red light in our direction.

**In NGC 253 the best infrared fit for a steady star lets too much red light through.** If the red optical depth equals the effective depth for absorbed energy, even the more opaque of its two emitting regions would transmit 58% of the star’s old red light in 2020 and 74% in 2025. Our adopted ceilings allow about 6% and 12%. These percentages describe one fit to a star of unchanged color and power. Other distributions of dust can hide it.

We repeated the fit with a new requirement. At least one emitting region must block enough direct red light on every date. We then allowed extra red opacity toward Earth. The table shows how well each steady star fits the same measurements as we change that assumption. Lower scores mean smaller residuals. Compare entries within a row.

| Field | No direct-light requirement | Same depth | Triple depth | Ten times the depth |
|---|---:|---:|---:|---:|
| NGC 253 | 8.88 | 12.64 | 9.26 | 8.93 |
| NGC 3621 | 1.29 | 1.32 | 1.29 | 1.29 |

In [NGC 3621](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) the original steady model also lets too much red light through, about 36% in 2023 against a ceiling of 6%. But requiring enough obscuration changes the fit very little. In NGC 253 a higher optical depth in our direction helps appreciably. An uneven cloud or stronger absorption of red light could produce that effect. These calculations cannot show that such a cloud exists or tell us if the star survived.

## Calculation

We used the [two-region heating models](heaters.md). The transmission examples use the finer 72-temperature grid. All scores in the table use the same 45-temperature grid. The [model rows](sightline-models.csv) include 12 original fits and 24 refits. A blank contrast leaves direct light unconstrained. Otherwise the contrast multiplies each region’s effective optical depth toward Earth while leaving the heat calculation unchanged. The zones column lists temperature, radial expansion parameter and absorbed power at the reference date. A depth of inf means full absorption.

At radius R the transmitted fraction is exp(−C q (R₀/R)²), with contrast C and reference depth q. We multiplied this by the initial red flux scaled by the ratio of current luminosity to benchmark luminosity. We assumed 1.553 µJy per 100,000 solar luminosities in NGC 253 and 3 µJy per 64,938 in NGC 3621. Keeping this color even for the contracting and accreting models is illustrative. We imposed the [direct-light ceilings](sightline-inputs.csv) separately from the dust emission scores. The test omits scattered light, changes in the spectrum and extra direct light in the infrared. The scores carry no calibrated probabilities.

Run [sightline.py](sightline.py) with Python 3 to recalculate all 36 scores and check the direct-light limits from the tables. Use `python3 sightline.py --refit` with [compact.py](compact.py), [thermal.py](thermal.py), the [filter responses](thermal-bands.csv), [observing dates and fluxes](thermal-terms.json), NumPy and SciPy to repeat all 24 constrained fits.
