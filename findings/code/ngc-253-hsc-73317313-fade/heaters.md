# Where did the energy go?

[Repeat all 130 fits](refit.md) · [Check how much red light escapes](sightline.md)

The observations tell us how much energy the dust released at a few wavelengths. Two things could have changed. The star could have dimmed or its dust could have intercepted a smaller fraction of its light. Even if the star died, gas falling back toward a compact remnant could supply heat. The central question is whether one of those explanations makes a distinctive prediction.

## Comparing the same models across two galaxies

[NGC 253](hidden.md) and [NGC 3621](../../followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/hidden.md) have the richest information for these tests. We used the same family of emitting regions in each. Scores sum squared residuals divided by the adopted scales squared. Compare alternatives within a column. Different numbers of data points, correlated errors and different freedom in the models preclude interpreting them as odds.

| Candidate heating history | NGC 253, 17 summaries | NGC 3621, 7 summaries |
|---|---:|---:|
| Constant star with thinning dust | 8.88 | 1.29 |
| Contracting remnant with thinning dust | **8.26** | 1.29 |
| Accretion with a gradual onset of steep decline and thinning dust | 8.50 | 1.34 |
| Control with constant power and fixed interception | 75.31 | 1.54 |
| Control with immediate unbroken steep decline | 190.07 | 11.09 |

The nominal best fits for the three leading histories all give about 28,000–40,000 solar luminosities of absorbed power in October 2009 in NGC 253 and 6,200–6,600 in mid-2024. These numbers depend on the spectrum and the assignment of infrared light to the source. None of these fits tests the identity of the star. The evidence for a particular power source is weak. For instance, remove the two small Spitzer changes in NGC 3621 and even the immediate steep model scores 1.24 against about 1.06–1.07 for the other three.

The [accretion history](https://arxiv.org/abs/1210.7240) is illustrative. Luminosity need not follow the supply of gas. A cooler contracting envelope could follow a [merger](https://arxiv.org/abs/1903.11026) or another eruption. A merger could itself leave a dusty survivor.

### Model specification

Distances are 3.5 and 6.64 Mpc. We used an illustrative mid-2008 event in NGC 253 and early 2007 in NGC 3621. Alternative event years are 2007 and 2009.5 in Sculptor and 2004.6 and 2008.15 in the original field. The first modeled dates are 22 October 2009 and 2 January 2013. No interpolation over the unobserved event or explosion energy is implied. We did not jointly fit all raw exposures, spectra, red progenitor light, early Spitzer losses, timing and astrometry. The common fits cover the post-event flux summaries in the respective flux.csv tables. The earlier observations inform the dates, brightness scales, source attribution and independent physical checks.

For elapsed time a and its initial value a₀ the central power ratio is P = [(a + s)/(a₀ + s)]^(−p). Survival takes p = 0 and assumes 100,000 or 64,938 solar luminosities. These are benchmarks. The contracting envelope takes p = 2/3, motivated by fixed effective temperature and gravitational energy proportional to inverse radius. The illustrative accretion case takes p = 5/3. Both declining cases fit s = 0.1–15 years on the default grid. The prompt control fixes s = 0. We cap the power at the first fitted epoch for the declining families at 200,000 solar luminosities. For the Sculptor prompt control a tenfold higher cap gives 183.14 compared with 190.40 on the standard grid.

At most two emitting regions share the same power history. Each has temperature T₀ = 100–1,800 K, fractional radius R/R₀ = 1 + g(a/a₀ − 1), g = 0, 1/6, …, 1, and T = T₀ P^0.25 (R/R₀)^−0.5. We used 72 logarithmic temperature steps for the primary fine fits and 45 for most sensitivity and held-out tests. The effective initial radius satisfies 4πR₀² σ T₀⁴ = L₀ with the full central irradiation power. The extrapolated radius at the event must be at most 200 AU and speed at most 300 km/s. A zero radius at launch is just an extrapolation.

The intercepted fraction of radiation in each region varies as 1 − exp[−q(R₀/R)²] times its fraction of solid angle. The two regions share initial effective depth q. Taking q to infinity gives fixed interception. In heating.csv, radial uses scale for q, contract and delayed use scale for s in years, and tau records the effective depth for each. For a steady star the total geometric covering is at most one. For a dimming source the radius limit and source power use the minimum central luminosity consistent with the inferred heat, equivalent to filling the sky with the regions. This allows the greatest freedom under the radius and energy limits. The families do not have identical prior volumes. The main grid assumes isotropic thermal emission, no measurable directly visible source and no separate scattering component. Region temperatures are effective blackbody temperatures. Thinning is an approximation for intercepted energy. We did not solve radiative transfer in the changing dust.

Band responses integrate normalized Planck emission using the local throughputs. Some filters are approximations for closely related cameras. The Spitzer convention includes a reference-spectrum correction. Predicted epoch differences use each band and reference date for each difference measurement. Spitzer late medians in Sculptor use a mean over the actual visits in the prediction and a 25% scale. WISE uses the two 2010 visits minus four in 2014–16, then the first 12 minus last 10 of the 22 later visits, preserving the direction balance. The 2023 and 2026 Webb scales include 10% in quadrature with robust control scatter. The original field's smaller Spitzer differences use an adopted 0.8 microjansky scale each. Its two Webb scales are 1.5 and 3.3. The 2023 red flux enters separately as a ceiling. The 2009 near-infrared color reuses the early Ks exposures. The two Ks differences share the 2019 reference. Spitzer changes share visits with the levels. The weights disregard covariance. No score has a calibrated chi-square distribution.

[NGC 253 grid summaries](heating.csv) · [NGC 3621 grid summaries](../../followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/heating.csv)

### Predictions when data are withheld

We removed both 2026 Webb bands and refitted the models. The predictions for 10 microns were 36.0, 34.1 and 35.4 microjanskys for survival, contraction and gradual accretion respectively. Webb measured **22.8** with an adopted scale of 2.45. All three overshot. The 2023 and 2026 visits used different filters, so this could reflect spectral structure, particularly around 10 microns, as well as time evolution or blending. These are retrospective tests after examining the data.

| Group withheld in Sculptor | Steady star | Remnant | Gradual accretion |
|---|---:|---:|---:|
| Early and late near-infrared comparisons | **1.68** | 3.93 | 3.27 |
| Spitzer levels and changes | 13.67 | 11.73 | **5.11** |
| WISE changes | 1.57 | **1.44** | 1.84 |
| Webb 2023 | **29.64** | 43.22 | 56.54 |
| Webb 2026 | 37.11 | **27.05** | 34.51 |

The table gives summed errors on the omitted group only, using the same definition as before. Each family wins somewhere. They all struggle to predict Webb from the other data. No group sizes or nuisance parameters are corrected for. Errors from exclusive dates can still share background and calibration systematics.

## Independent tests in NGC 253

These three calculations use different physical assumptions and different subsets of the data. Their scores have separate meanings. Tables contain derived results, including less successful trials. They supplement the common comparison above. The release checks selected calculations and does not reconstruct every grid or image reduction.

### A star of constant power behind a fixed covering fraction

**NGC 253. A compact cloud that intercepts nearly all the light runs into a severe energy problem.** In a test with 100,000 solar luminosities still shining, the model can put at most 25,200 solar luminosities into compact warm dust. At the lower benchmark of 58,700 the corresponding cap is 25,400. A cloud covering our particular line of sight could hide the star while letting much of its light escape in other directions. A dimmer heater works too. These values depend on the dust spectrum, geometry, distance, and brightness tolerances below.

#### What survives the tests?

| NGC 253 model | Maximum fraction reprocessed at 58,700 solar luminosities | At 100,000 |
|---|---:|---:|
| Smooth emissivities, up to 300 km/s, finer grid | 43.2% | 25.2% |
| Gray emission only | 31.2% | 18.1% |
| Raise both infrared ceilings to 150% of measured values | 48.0% | 27.9% |
| Permit expansion up to 1,000 km/s | 48.4% | 26.8% |
| Permit an initial scale of 6,000 AU | 78.6% | 35.1% |
| Permit an initial scale of 20,000 AU | Full coverage possible | Full coverage possible |

These upper limits use only absolute flux constraints. Allowing other sources to contribute positive light cannot increase the budget under these assumptions. An extended cold component can evade this test. The 20,000 AU stress test would require material already far from the star or a much earlier event. We have not established its presence, prior illumination or mass. An optical decline alone cannot measure the fraction of the sky that dust covers as seen from the star.

In a second exercise we asked how closely the shell emission itself could follow the measurements **including differences across years**. We minimized the largest residual divided by an adopted scale, allowing arbitrary mixtures of sectors. With 100,000 solar luminosities, complete coverage misses by at least 32.2 scale units on the baseline grid. Free coverage gives a representative 10.2% solution with a largest miss of 1.91 units. This model gives a late WISE W1 drop of 5.8 µJy where the blended field gave 21.4 ± 8.2, and an October 2009 relative Kₛ flux of 14.8 µJy where the measurement was 22.2 ± 3.8. Ignoring WISE brings the largest miss to 1.01 units with 12.3% coverage. A closed shroud with a much weaker heater of 23,527 solar luminosities gives 2.12 units with WISE. The two mechanisms differ but the measured dust power can be similar. The scales include model tolerances and shared imaging noise. They are **not statistical significances or odds**. Values cannot be compared directly with likelihoods from other fits.

**NGC 3621.** Two Webb bands and the lack of a Kₛ recovery alone permit a fully covering model around a test star of 64,938 solar luminosities. That solution would require 30.6 µJy already present in 2013. The estimated January 2004 central flux was only 12.1 ± 2.0 µJy, with a measured 2004–13 loss of 11.3 ± 2.0. At a trial 2013 ceiling of 6.5 µJy the covering cap falls to 49.9%. Even allowing 12 µJy gives 66.3%. The 6.5 value is roughly the central difference plus twice the quadrature scatter. These measurements share frames and calibrations so this is a sensitivity check. One 16.1% mixture matches both Webb points and the Gemini change with 0.31 µJy in 2013. There are as many active components as measured values. This is an existence example only. It assigns the remaining optical light to some other component. The [Gemini and Spitzer analysis](../../followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/report.md) separately treats direct light, scattering and the difficulty of fitting the early Spitzer colors.

#### Model and limitations

Each sector intercepts a fixed fraction of a constant luminosity L. The emergent thermal flux per unit surface area is π Bν(T) times an emissivity equal to 1 below 2 µm, and (2 µm / λ)^β above, with β in {0, 1, 2}. At each observation date its integral equals L / (4πR²). Observed isotropic-equivalent flux density per unit covering fraction equals this emergent surface flux density times (R / distance)². We integrated the local passbands at 3.5 and 6.64 Mpc. Radius evolves linearly from the first modeled date, with an upper limit there of 200 AU plus travel since September 2006 or January 2004. The first temperatures cannot exceed 1,800 K, up to numerical precision. The model starts in October 2009 or January 2013. It does not require stable high light all the way back to the first archival observation. In NGC 253 the low luminosity benchmark comes from assigning the whole 2006 Spitzer 3.6 µm decrease to a single source on the published early thermal grid. We have not measured the star's bolometric luminosity.

A linear program maximizes total interception on each grid. Values above one in the raw caps table mean the constraints permit full interception. They have no physical interpretation above one. The shroud has fixed effective emissivity, so these tests do not follow the thinning of a fixed dust mass. They omit optical leakage, light scattered into view, mutual shielding, directional emission, unusual spectral features, flash echoes and changing coverage. Extensive cold dust, spectral evolution, a common calibration error or an incorrect initial luminosity can change the inference. An observer looking through a covered sector can miss a survivor even at low total covering.

For NGC 253 the ceilings use 1.3 times the median late Spitzer contrasts at their median visit date, 1.2 times the four Webb fluxes in their respective years, 40 µJy in Kₛ in 2019, and 0.096 and 0.187 µJy in the red Hubble band in 2020 and 2025. For NGC 3621 the baseline uses 1.2 times 8.18 and 23.75 µJy in 2024 and 0.18 µJy in the red band in 2023. The alternative K6 and K12 tests add the 2013 ceilings. The separate fits target the measured infrared fluxes. They use 30% Spitzer and 20% Webb scales in NGC 253, 1.5 and 3.3 µJy Webb scales in NGC 3621, and the reported local scatter for the additional time differences. The June 2010 and 2009 Kₛ differences share a 2019 reference. W1 uses a June and December 2010 mean compared with 2014–16, then the first twelve minus last ten later visits. Direction, cadence and field crowding limit these comparisons.

### A contracting envelope

Two effective dust emitting areas share one heating history. A fraction f of the power appears at fixed temperature between 750 and 1,650 K, with emitting area proportional to its power. An expanding component receives the rest, at effective radius R₀ + v t and temperature set by its bolometric luminosity and surface area. It is required to stay at or below the fixed temperature during the fitted observations, to numerical tolerance. The two areas represent distinct parts of the source. The speeds and temperatures do not reconstruct the hydrodynamics. No dust absorption feature, scattered light or neighboring source is fit. All thermal emission is assumed isotropic at 3.5 Mpc.

Elapsed time t starts July 1, 2008 as an example within the archival gap. We test L(t) = L₀ (1 + t/τ)⁻ᵖ. The constant-power variant has five fitted parameters shared by the three laws, comprising normalization, initial effective radius, expansion speed, fractional power split and fixed temperature. Both declining variants also fit τ between 0.1 and 15 years. The slope 2/3 follows from contraction at fixed effective temperature. The 5/3 alternative is illustrative. Its fitted τ of 7.17 years greatly softens an immediate decline. It does not verify the timing or energetics of fallback accretion.

| Fixed exponent | Weighted residual sum over ten measurements | Using only Spitzer and Webb, refitted | November 2028 at 3.56 and 7.7 µm, µJy |
|---|---:|---:|---:|
| 0, constant power | 58.57 | 3.64 | 23.6 and 23.9 |
| 2/3, contraction | 10.95 | 2.73 | 12.5 and 18.6 |
| 5/3, delayed steep decline | 10.42 | 2.59 | 5.9 and 13.6 |

The score sums squared differences divided by adopted scales squared. The last column uses all ten measurements. The two declining fits approach the boundary where the two temperatures coincide at the first observation. The six late data points are few enough for six free parameters to be excessive. Scores describe residuals within one geometry. They are unsuitable as odds or formal significance. A fixed star behind a changing covering fraction could yield the same thermal luminosity as the declining fits if energy escapes in other directions.

#### What limits the inference

- **Different filters.** The [single-temperature inversions](envelope-pairs.csv) give 729 K and 11,728 solar luminosities for the 2015–16 Spitzer pair, 397 K and 7,073 for Webb in November 2023 and 275 K and 4,294 in November 2026. A second thermal component changes these numbers substantially. No Webb band is repeated between these two dates.
- **Early infrared attribution.** The constant-power example predicts 1.26 and 0.78 µJy excess in 2009 and 2010, well short of the measured 22.2 and 21.4 µJy. Fitting only half the near-infrared excess gives scores of 24.29, 7.18 and 7.31 in table order. Omitting those two measurements and keeping WISE gives 13.07, 6.65 and 6.41. The freely varying start time scale matters as well. A fixed 0.1-year onset in the initial single-zone 5/3 test fits poorly.
- **Predictive check.** Refitting without November 2026 gives predictions for 10 and 11.3 µm of 39.0 and 43.8 µJy for contraction, 36.8 and 41.6 for the steeper decline. Both overpredict the actual 22.8 and 29.5. The 2028 predictions demonstrate how the models differ. This check cautions against interpreting them as reliable forecasts.
- **Energy.** For an illustrative envelope of mass m contracting around 10 solar masses, take total energy −GMm/(2R) and effective temperature 3,500 K. Since L is proportional to R², integrating −dE/dt = L gives p = 2/3 and τ = GMm/(6 R₀ L₀), with stellar radius R₀ distinct from the dust radius. The base fit gives τ = 0.123 yr, an effective envelope of 0.81 solar masses, and power falling from 49,526 solar luminosities in October 2009 to 8,936 in November 2026. The envelope mass depends on the assumed stellar mass, temperature and extrapolation to launch. It is not measured. The fitted decline requires less thermal power than the pre-fade single-source estimate. A persistent thermal floor of 10,000 solar luminosities yields a score of 16.3. Raising it to 20,000 raises the score to 39.9 with a further optical penalty. This illustrates the difficulty of concealing a persistently luminous remnant if all its power goes through these two components.
- **No unique geometry.** A separate single-temperature coasting shell gives a score of 28.1 for contraction. The improved two-component fit is sensitive to modeling choices. Extra dust at other temperatures, partial coverage or inaccurate allocation of the crowded field can change the results.

### Is a flash sufficient?

A single short flash can illuminate dust at great distances. By November 2023 a flash ending October 27, 2009 must reach dust at least seven light years from the source to be seen as a thermal echo. At those distances a weak flash heats equilibrium grains too little to give the observed ratio of 7.7 to 21 µm light.

| Trial flash peak, solar luminosities | Most light at 7.7 µm in 2023, µJy, subject to the 21 µm limit |
|---:|---:|
| 1 million | 0.0021 |
| 10 million | 0.392 |
| 100 million | 10.97 |
| Webb measurement | 31.75 |

The numbers are upward-rounded maxima of grid bounds. We allowed 46.43 µJy at 21 µm, 20% above the measured 38.69. For example, 10 million Suns could supply at most about 1.3% of the 7.7 µm light under these assumptions. Most of the light would have to come from another source, a different dust process or continued heating. The earlier quiet cutoff test also gives at most 0.034 µJy in June 2010 at 2.15 µm against the measured 21.38 µJy, for an earlier source below 200,000 Suns and local thermal equilibrium.

We tried 30- and 100-day rectangular flashes ending September 8, 2008, March 31, 2009 and October 27, 2009. Heating spectra were blackbodies at 4,000, 30,000 or 50,000 K. The calculation uses an arbitrary nonnegative mixture of gray grains and the 122 graphite and silicate curves in the archived grain calculation. Each spherical shell reradiates promptly. For a delay width w = 2R/c and age a after a pulse of length d, the illuminated fraction is max(0, min(w − a,d))/w. The total absorbed fraction can reach one. For any nonnegative coefficient b, the 7.7 µm flux is bounded by b times the 21 µm ceiling plus the largest positive single-shell difference F7 − b F21. The code minimizes this bound across b. We sampled 400 widths out to 30,000 days plus the pulse edges. Each epoch separately gets its most favorable mixture.

The test excludes a narrow mechanism. Unresolved light from unrelated warm sources, stochastic heating, an unusually hard spectrum, a far more luminous flash, anisotropic dust or time-dependent absorption can change the answer. An existing counterexample needs a flash near two billion Suns and several specially arranged shells. That pulse is hypothetical.

### Continued heating by material falling back

We imposed an illustrative accretion law proportional to time since the event raised to −5/3. Three versions begin declining immediately, saturate at the approximate hydrogen Eddington power of a ten-solar-mass object, or have a freely adjusted plateau. We also tested a constant heater. All versions allow multiple independently heated sectors. Each intercepts a fixed fraction of the power and radiates it as a blackbody through a surface with constant nonnegative expansion speed. Every model assumes complete thermal conversion. Dust temperature scales as power to the one-fourth divided by the square root of radius.

| Engine | Largest residual in units of the adopted tolerances | Example 2009 and 2023 reradiated powers, solar luminosities | Example 2028 flux at 7.7 µm, µJy |
|---|---:|---:|---:|
| Immediate decline | 2.43 | 111,347 and 6,086 | 13.35 |
| Ten-solar-mass cap | 2.43 | 135,996 and 7,433 | 13.35 |
| Adjustable plateau | 1.30 | 15,851 and 8,440 | 16.79 |
| Steady input | 3.20 | 8,831 and 8,831 | 23.31 |

These examples have no calibrated confidence limits. None meets every adopted tolerance. A 10-year plateau ends with a decline that matches the data more closely. The implied ceiling is just 4.8% of the adopted Eddington power. An ordinary Eddington cap alone does not explain it in this model. If the ongoing power all came from accretion with 10% radiative efficiency, this example needs only 1.52 × 10⁻⁷ solar masses of radiatively efficient fuel between October 2009 and November 2026. This is an energy conversion, not a measurement of the total fallback mass. A stellar remnant with the same luminosity history would make identical predictions here.

The 10-year example puts the event in March 2009, after tentative optical dimming. Requiring onset by September 2008 still gives a score of 1.34 with a five-year plateau. The adjustable example predicts a subsequent WISE W1 drop of 9.0 µJy versus 21.4 measured with 8.2 local scatter. Including that blended signal in the fit changes its score to 1.38. With the 2009–10 measurements omitted, the first three scores improve to 1.34, 1.34 and 0.83. Identification of that early light matters. The steady case improves to 2.54 if we remove radius and speed cuts. Dust with changing opacity or covering fraction can defeat any of these tests.

## Tables for the independent tests

- [Contracting envelope · exploratory fits](envelope-fits.csv)
- [Contracting envelope · photometry and scales](envelope-measurements.csv)
- [Contracting envelope · temperatures from pairs of bands](envelope-pairs.csv)
- [Contracting envelope · main fits and sensitivity tests](envelope-sensitivity.csv)
- [Fixed covering fraction · luminosity and geometry tests](steady-limits.csv)
- [Fixed covering fraction · admissible dust mixtures](steady-components.csv)
- [Fixed covering fraction · cold dust alternatives](steady-cold.csv)
- [Fixed covering fraction · later fluxes](steady-predictions.csv)
- [Shutdown and accretion · measurements and ceilings](engine-constraints.csv)
- [Shutdown and accretion · heating histories](engine-grid.csv)
- [Shutdown and accretion · changes to data and tolerances](engine-compared.csv)
- [Shutdown and accretion · emitting regions](engine-zones.csv)
- [Shutdown and accretion · time and velocity tests](engine-audit.csv)
- [Shutdown and accretion · maximum thermal echoes from flashes](engine-echo_limits.csv)
