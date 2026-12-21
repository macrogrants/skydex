# HSC 44261340 • Energy balance and observing tests

[Reproduction instructions](README.md) · [Measurements](../faint-counterpart-and-motion/methods.md)

Flux densities are in μJy unless specified.

## 1. How luminous was the original star?

The 2003 Hubble profile measurements give about 0.16 in F555W and 2.8 in F814W. I tested a range of effective blackbody colors with approximate foreground extinction of 0.22 mag in V, extra reddening and the 2004 JHKₛ estimates. Using only optical and near-infrared fluxes, a 2,450 K color gives about 42,000 solar luminosities. A 3,500 K color with about 2.8 mag extra extinction gives about 92,000. Some fits run to the hot end of the grid. These are examples of degeneracy. Molecular absorption, existing dust emission, aperture losses and the year between observations complicate interpreting color as temperature. There is no reliable mass estimate here. The ambiguity matters because [luminous asymptotic giant branch stars and red supergiants overlap](https://academic.oup.com/mnras/article/411/3/1597/972094).

Using [SVO filter responses](https://svo2.cab.inta-csic.es/svo/theory/fps/index.php?asttype=&gname=JWST&mode=browse), one blackbody fitted to the 2024 aperture fluxes gives 301 K and 9,840 solar luminosities at 6.64 Mpc. Target-fixed profile fluxes give 284 K and 11,863. These estimates describe a warm emitter under a single-component assumption. They leave open the stellar power escaping elsewhere.

![Several models matching the Webb fluxes](../../assets/dust-survival-predictions/models_deep.webp)

## 2. Can a star still be there?

**Yes, under specific assumptions.** A simple completely enclosing shell reradiating 45,000 solar luminosities at about 300 K would be far too bright. Dust covering part of the sky as seen by the star, including our line of sight, has more freedom. I tested two model families. The first assigns a temperature evolution to an ideal blackbody. The second, used below and in the explorer, balances the energy absorbed and radiated by wavelength-dependent dust. All model outputs are conditional. No fit establishes that these ejecta exist.

### A concrete counterexample to a necessary collapse

Suppose an effective 2,450 K source continues to shine at 45,000 solar luminosities. Give the obscuring material a 2008 launch date, optical depth varying inversely with wavelength, and 20 magnitudes of V-band extinction in 2024. The date is an example inside the gap. The two aperture fluxes set the dust temperature and covering fraction.

| Quantity | Model result |
|---|---:|
| Effective dust temperature in June 2024 | 250 K |
| Fraction of the sky covered as seen from the star | 20.9% |
| Total thermal power | 9,164 solar luminosities |
| Effective radius and constant speed | 764 AU and 220 km/s |
| Gas plus dust mass for the assumed opacity | 0.032 solar masses |
| Predicted 2004 minus late Spitzer flux at 3.6 and 4.5 μm | 10.35 and 7.53 |
| Predicted 2014–15 minus 2016–19 flux | 0.07 and 0.38 |
| Predicted F200W and F444W in December 2026 | 0.30 and 1.65 |

This model hides essentially all direct optical and 2013 Kₛ light. It therefore needs the measured residuals to arise from other light, such as a companion, scattered light or blending. The early effective spectrum predicts 0.20, 2.34, 8.66, 12.45 and 13.59 in F555W, F814W, J, H and Kₛ respectively. Close agreement in every filter is unwarranted for a smooth blackbody and noncontemporaneous variable star. The model also leaves the brighter 2000–02 state to earlier variability.

**There is a physical cost.** At 100 cm²/g of V-band opacity per total mass, the example requires about 1.5 × 10⁴⁶ erg of kinetic energy. Its radial momentum is about 470 times the single-pass photon momentum of the entire star integrated over 16.45 years. A simple single-scattering radiation-driven wind would struggle. An energetic ejection, pre-existing structure, a different mass opacity or different geometry would change the argument. An extinction law proportional to wavelength to the power −1.5 instead of −1, at the same 20 mag, gives about 2,340 AU, 674 km/s and 0.30 solar masses. Thus a successful color fit can demand substantial ejecta.

### A separate test if the faint Hubble peak is direct starlight

Force direct light from the original star to account for the full 3.12% F814W ratio. Keeping the same 2008 example now requires about 5.37 mag of V extinction in 2024, dust at 225 K covering 24% of the sky and a speed near 427 km/s. The model predicts **brightening** by about 1.2 in each Spitzer band between the two warm periods, opposite the tentative observed trend. That tension warrants another epoch. It cannot by itself reject survival.

I varied the launch year, stellar parameters, opacity law and Webb flux choice. The table shows approximate December 2026 F200W predictions for cases with Kₛ retention below 30% in 2013, effective 2013 dust temperature below 1,500 K and covering fraction below one. These are illustrative screening choices. None is a formal detection threshold. Some grid speeds are extremely high. The ranges are conditional extrema over the tested grid, with no likelihood weighting.

| Direct starlight in 2023 as a fraction of the original I signal | Freely expanding material | Fixed obscuration after the fade |
|---|---:|---:|
| 3.12% | 3.92–10.40 | 2.73–3.62 |
| 2.00% | 3.40–9.88 | 2.26–3.01 |
| 1.00% | 2.73–9.11 | 1.69–2.25 |

Every expanding case passing these cuts at 3.12% predicts some brightening at 3.6 μm over the warm-mission interval. Several changes are far below the empirical scatter. A fully hidden star can evade the entire test. For example, at 50 mag the 2008 model predicts only 0.0011 at 2 μm and 0.38 at 4.4 μm in December 2026.

[Early fits](early_sed.csv) · [Simple screen calculation](dust.py) · [Equilibrium examples](examples.csv) · [Direct-light models](residual_models.csv) · [Sensitivity](sensitivity.csv)

### What went into the calculation

The equilibrium calculation assumes a star of constant power after the 2003–04 baseline. A layer at radius R covers solid-angle fraction f with optical depth τ at a given wavelength. It absorbs a fraction 1 − exp(−τ) in covered directions, and one effective outward surface emits with that same wavelength-dependent emissivity. I solve for the temperature that balances the absorbed and emitted power. In the expanding models R grows linearly and τ falls as R⁻². The mass estimate is 4πfR²τᵥ/κᵥ, with a [fiducial opacity scale](https://iopscience.iop.org/article/10.1088/0004-637X/743/1/73) of 100 cm²/g. This estimate scales inversely with opacity.

The model uses response-weighted flux densities with weights proportional to transmission times the differential of log wavelength. It neglects scattering, line and silicate features, dust temperature gradients, detailed viewing-angle effects, radiation exchanged between different parts of the shell and time-dependent dust formation. The 2MASS filters approximate ISAAC. A constant screen is a phenomenological comparison. The fitted 2024 fluxes are inputs, so matching them is guaranteed. Spitzer differences are predicted using the actual warm observing dates. The model treats its pre-fade spectrum as a single effective state. It does not fit a pre-fade light curve or a collapse model. It cannot supply odds for competing fates.

There is precedent for the ambiguity. In another galaxy, [De and colleagues](https://doi.org/10.3847/2041-8213/ae468d) and [Beasor and colleagues](https://academic.oup.com/mnras/article/546/3/stag052/8424233) reached different conclusions about the interpretation of M31-2014-DS1 despite spectroscopy and a better-sampled history. Neither study concerns HSC 44261340.

## 3. Observations that could change the verdict

1. **Obtain Hubble-aligned JWST NIRCam F200W and F444W imaging.** [NIRCam's resolution](https://jwst-docs.stsci.edu/jwst-near-infrared-camera/nircam-performance/nircam-point-spread-functions) is sufficient to attempt a simultaneous fit of the target and northern star. I found no usable NIRCam exposure of this exact position in the archive search. Prioritize a local, artificial-star-verified F200W limit below **1 μJy**, about AB 23.9. This would strongly test all the direct-light scenarios tabulated above if observed around late 2026. A goal near 0.1 μJy, AB 26.4, would test appreciably thicker obscuration. These are science targets. Exposure times and achievable completeness in this field need instrument-specific calculations.
2. **Repeat optical and mid-infrared imaging.** Test whether the faint F814W peak brightens, stays constant or fades. Repeat F770W and F2100W with additional filters near 10 and 15 μm and fit the epochs together. The measured spread in 21 μm flux makes small changes difficult to interpret. Registration and matching the point response are essential.
3. **Obtain an independent crowded-field reduction before classification.** A resolved luminous star at the original position with a compatible spectrum would weigh heavily toward survival. Persistent faintness across a much broader spectrum would strengthen a terminal interpretation. A near-infrared upper limit alone leaves optically thick or uneven dust viable.
