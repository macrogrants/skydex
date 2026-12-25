# What could hide HSC 73317313 in NGC 253?

The hardest part to explain is the combination of so much light lost and so little left. If the same object supplied the early light and the later infrared changes, it probably kept heating nearby dust after the optical fade. A survivor behind a patch of dust is a concrete possibility. These observations cannot identify the heater.

## How unusual was the change?

[Spitzer fits](irac.csv) give changes of 213.3 and 147.3 µJy at 3.6 and 4.5 µm, with estimated late levels of 19.7 and 31.6 µJy. At 3.5 Mpc these correspond to changes of 68,001 and 37,571 solar luminosities in νLν. Each measures power per logarithmic frequency interval. Adding them would misrepresent total power. The star would have lost 91.5% and 82.3% of its initial light, or 2.68 and 1.88 magnitudes, if the changes and late levels belong to one star.

Five of 417 [SPIRITS catalog entries](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJ/877/110/table3) had at least this large an absolute swing in both bands. Four met both magnitude cuts. None passed all four cuts, even doubling our late levels. With the alternative two-source fit and 60 µJy remaining in each band, SPIRITS 14axv passes. [Karambelkar et al., Appendix A](https://arxiv.org/abs/1901.07179) identify it as a nonperiodic object associated with SN 2005at. The catalog selected for apparent long periods includes contaminants. Assign only half the observed decline to this star and retain the original late levels, and five pass. If the star supplies half of both the change and late levels, just two pass. The catalogs have different sampling and crowding. These counts carry no event rate or statistical significance.

At their published periods, only SPIRITS 15oe clears both nominal ratios in simple sinusoid tests using our dates and independently chosen phases. Its 3.6 µm swing is about 58% of ours. A pulsating survivor with changing obscuration is harder to exclude. A 2,227-day example with 40% fractional luminosity amplitude, two expanding dust regions and a separate opaque patch fits all 17 comparison terms within one adopted scale. The example was selected after exploring many periods. One early Spitzer night cannot establish periodicity.

[Could a patch of dust hide a pulsating star?](geometry.md) · [Models, held-out predictions and independent tests](heaters.md)

## Two simple explanations face different problems

**Residual light from a quiet shutdown.** A thermal echo arriving on June 4, 2010 from light emitted by October 27, 2009 must come from at least 18,959 AU away, allowing 219 days of delay. Even with the most favorable absorption in the sampled equilibrium grain library, at 200,000 solar luminosities that gives at most 0.034 µJy in Kₛ. The measured excess relative to 2019 is 21.38 µJy with 5.67 µJy field scatter. A brighter flash, transiently heated grains, a later cutoff or another source could evade this comparison.

**A fully enclosed steady star.** A thin screen leaks red light. A thick one has to shed the absorbed energy as infrared radiation. For a constant 3,100 K atmosphere and a fully covering passive shell, the upper bounds span 49,000–64,100 solar luminosities for opacity slopes 1, 1.6 and 2.2. One simultaneous early optical and infrared fit to the entire complex needs at least about 74,000 Suns in the cool family at 10% tolerance. These two figures depend on source assignment and spectral assumptions.

The thermal grid mixes gray, modified blackbody, graphite and silicate spectra at 100–1,800 K in July 2025. Each component keeps its emissivity, sees illumination proportional to inverse radius squared and intercepts a nonincreasing share. Expansion cannot accelerate or reverse after October 2009. Each earlier band can take its most favorable permitted temperature. A numerical check for opacity proportional to wavelength raised to −2.2 uses the following inequality in µJy and solar luminosities.

    0.710617 × stellar luminosity ≤ 56802 × F814W(2025)
        + 79.44 × F770W(2023) + 167.85 × F2100W(2023)
        + 883.21 × F3.6(9 March 2016)

The coefficient minimizes the cost of absorbed power plus transmitted red light over optical depth. Ceilings 0.187, 38.225, 49.178 and 26.721 give about 64,050 Suns. A 100,000-Sun star needs room for 55.6 µJy in the last term. That night gave 18.2 µJy with alternative fits of 10.8–25.5. Allowing 60 µJy in both Spitzer bands or 60 K dust removes the exclusion. Gaps, new dust, scattering or self-absorption can also change it.

## What fits the remaining light?

We fitted up to two emitting regions with thinning dust and negligible direct starlight, allowing partial coverage. Assuming a mid-2008 event, the summed squared residuals in units of our adopted scales are 8.88 for a steady heater with thinning dust (radial), 8.26 for a contracting envelope (contract) and 8.50 for gradual accretion (delayed). The latter two scale as elapsed time plus a fitted delay raised to −2/3 and −5/3 respectively. Prompt unshifted accretion and fixed interception of constant power (steady) fit worse. The 17 terms share measurements. These scores are descriptive, and changing the allowed times or onset can reorder them.

All three leading models predict 34–36 µJy at 10 µm when the 2026 Webb data are withheld. Webb measured 22.78. The 2023 filters differ. A static combination of graphite and ionized aromatic grains heated by 8 eV photons, normalized to 2023, gives 23.89 and 29.11 µJy versus 22.78 and 29.47 in 2026. We selected those components after seeing all bands. Fitting in reverse misses 7.7 µm by 3.1 adopted scales. Repeat imaging in the same filters and separate measurements of neighbors would help distinguish actual cooling from spectral features.

Run [hidden.py](hidden.py) with Python 3 to recount catalog matches, check the energy inequality and echo table, refit the two spectral amplitudes and recalculate the scores. The tables contain derived photometry and model outputs. This check does not reduce raw exposures or rebuild the grain library.
