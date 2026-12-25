# How tightly can we constrain a survivor in NGC 3621?

Craig Vander Galien’s HSC 44261340 fell from 3.0 ± 0.2 to 0.10 ± 0.04 µJy in Hubble F814W. One early M2 supergiant spectrum at 6.64 Mpc gives 64,938 solar luminosities. Using 2.8 µJy already lowers that estimate to 60,609. The early infrared images were taken eleven months later. The star could have changed between observations.

## Accounting for the missing light

A complete shell converts the missing starlight to heat. We compared direct and reradiated light to the [Gemini and Hubble estimates](report.md) and [Webb measurements](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faint-counterpart-and-motion). The red limit is 0.18 µJy. The 7.7 and 21 µm allowances are 11.18 and 30.35 µJy. Gemini J and H after background subtraction give −0.31 and −1.07 µJy. Adding twice the local scatter leaves 2.04 and 1.51 µJy. These are modeling choices with correlated background errors. Kₛ uses 6.5 µJy in 2013 from an uncertain subtraction and 9.0 in 2026 from the measured difference.

| Assumptions | Upper bounds in solar luminosities |
|---|---:|
| Initial dust spectra | 53,500–54,600 |
| Wider range of spectra | 59,000–60,200 |
| Wider range, omit Kₛ | 64,000–64,400 |
| Wider range, measure J and H allowances from zero | 62,200–65,100 |
| Same and omit Kₛ | 74,400–74,800 |
| Wider range, raise Webb allowances by 25% | 68,900–70,300 |

The spread covers five opacity exponents between 0 and 2.2. A high ceiling only means the model survives this test. For a 64,938-Sun star, even the best slope needs room for 2.42 µJy in H if we retain Kₛ, or 1.56 without it. Twice the H scatter counted from zero is 2.58. This small difference controls the answer. A partial shell has still more freedom. An [earlier example](report.md) intercepts about 21% of the light and reproduces both Webb fluxes.

## Calculation and alternatives

The shell conserves mass per solid angle and expands without acceleration from at least 2008. Its optical depth falls as inverse radius squared and its opacity as wavelength raised to −p. We allow nonnegative mixtures of gray, graphite, silicate and modified blackbody spectra at 100–1,800 K in February 2026. The expanded library adds smooth emissivity turnovers at 1–5 µm. At each optical depth the direct light and heat together must fit every nonnegative weighted sum of filter allowances. We take the most favorable earlier temperatures separately by band and bound intermediate depths using the least absorption and least direct light in each interval. Changing grains, scattering, fresh dust, colder material and a changing star can invalidate those bounds.

A separate comparison assumes an early 2007 event, negligible direct light and up to two emitting regions with declining interception. Seven infrared terms give summed squared residuals of 1.29 for a constant heater (radial), 1.29 for contraction (contract) and 1.34 for gradual accretion (delayed). The declining power laws use exponents −2/3 and −5/3 with fitted time offsets. Prompt unshifted accretion gives 11.09. The scales are approximate and measurements overlap. These scores do not establish the cause.

[hidden.py](hidden.py) checks the adopted allowances, tabulated bounds and model scores with Python 3. It uses derived outputs, without repeating image reduction or spectral integration. Absolute H and Kₛ photometry separating the neighbor would sharpen this energy test. A repeat Hubble F814W image remains the direct test of the conditional 2.7-fold recovery.

[Common heating models for NGC 3621 and NGC 253](https://github.com/macrogrants/skydex/blob/main/findings/code/ngc-253-hsc-73317313-fade/heaters.md)
