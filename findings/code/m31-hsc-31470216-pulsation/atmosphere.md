# Which star changed, and could dust explain it?

HSC 31470216 in Andromeda (11.21644°, +41.54682°) is most consistent with a cool long-period variable. The additional light is very red. Its position and narrow-band colors favor a pulsating, oxygen-rich giant. A static star behind a simple changing dust screen has a harder time reproducing all six bands. More complicated dust and crowding can erase this advantage.

Run `python3 atmosphere.py` beside the eight atm-*.csv tables. This checks the arithmetic from extracted measurements and saved model predictions. Reprocessing the images or searching the full model grid would require the source archives. Flux densities are in µJy, offsets in arcseconds. Positions describe fitted peaks. Their separation does not measure astrometric accuracy.

## Hubble color and infrared luminosity

[MAST](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) program 12111, ACS visits 19 and 15, measured the June 30 to December 19, 2012 change. We aligned on surrounding stars, matched image blur and subtracted June from December. In atm-optical.csv, kernel 2 and a 0.16″ aperture (ap16) give +20.602 at F814W and +0.514 at F475W, a ratio of 40.1. The peaks differ by 0.008″. The largest absolute changes in 60 displaced patches were 0.580 and 0.079. These controls sample subtraction residuals. A steady blue neighbor can bias the total color.

WFC3 visit 18 on July 6 gave 23.101 and 30.371 in 0.32″ apertures at F110W and F160W. We subtracted median aperture-minus-catalog offsets of 0.214 and 0.255 mag using 22 [PHAT field matches](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/259/41) within 0.09″ (atm-zeropoints.csv). The corrected fluxes are 28.14 and 38.43, or Vega magnitudes 19.50 and 18.66.

At 323.4 days with [distance modulus 24.407](https://arxiv.org/abs/2107.08029) and zero additional extinction, the [Huang et al. Mira calibration](https://arxiv.org/abs/2312.08423) predicts a mean F160W of 17.41. The single measurement is 1.25 mag fainter. A sinusoid in magnitudes would need a full amplitude of at least 2.49 mag to explain this by phase alone, well outside their selected 0.4–0.8 mag range. The [broader synthetic relations](https://arxiv.org/abs/2107.03397) give 17.80 with 0.37 mag scatter. Using their amplitude ratio 0.484 and lag 0.050 cycles with an assumed 2.25–2.54 mag optical swing near minimum leaves a smaller 0.25–0.32 mag shortfall. We lack a measured infrared mean and a secure Mira subtype.

## An atmospheric clue

[CFHT MegaCam](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/search/) frames 1645737–1645742, 1646652, 1646655, 1651471 and 1651474 sample August 5, August 12 and September 3, 2013. The filters probe cyanogen (CN) and titanium oxide (TiO). Molecular absorption can amplify the optical swing of a cool pulsating giant ([Reid and Goldston](https://arxiv.org/abs/astro-ph/0106571)).

On September 3, detector 12, both peaks lay within 0.08″ of Hubble. The 0.56″ aperture CN/TiO ratio, normalized to bright comparison stars, was 0.856. The same detector gave medians of 0.801 for 72 M-type and 0.259 for 11 carbon candidates. The highest carbon value was 0.350. In atm-cn.csv, comparison IDs and labels come from [Goldman et al.](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/259/41). We required offsets under 0.24″ and peak-to-sky scatter ratios of at least 2.5 in both bands.

With 810 common references on the first and last nights, CN and TiO fluxes increased by factors of 2.73 and 2.22. The CN/TiO ratio of the additional light was 0.983, compared with September medians 0.815 and 0.269 for 57 M and eight carbon candidates with common coverage. The 24 rows of atm-rises.csv vary aperture (2–4 pixels or Gaussian weighting), F814W limit and reference statistic. The ratio of additional light ranges from 1.17 to 1.28 times the M median. Seeing, blends and a small carbon sample limit this comparison. We have no spectrum or absolute molecular band strengths.

## Resolving the neighbor

A competing source lies 0.269″ west and 0.741″ north. We fit a free position for the change, then amplitudes at four fixed positions with local sky. In atm-ztf.csv, T and N mark the target and northwest neighbor. For 163 [ZTF](https://irsa.ipac.caltech.edu/Missions/ztf.html) i images registered to Hubble, 67 predicted bright versus 44 faint exposures give +9.7 and +0.1. Omitting 2022 gives +8.4 and +0.1. We used cosine above +0.5 or below −0.5 with phase (MJD − 56108.8663)/323.4 − 0.46. The lo and hi columns span the central 68% of 1,200 resamples of months for the phase tests or frames for the calendar comparisons. These omit shared systematics. The phase centroid favored the target in 93% of resamples. This is a stability check, with no source probability implied.

[Spitzer IRAC](https://irsa.ipac.caltech.edu/Missions/spitzer.html) supplied 12 paired days in 2010–11. We averaged within three groups separated at MJD 55400 and 55600, then subtracted the middle group from the average of the outer two. In atm-irac.csv, aligned/both, Gaussian width 0.8″ and fit radius 4.9″ give target changes of 22.7 and 19.6 at 3.6 and 4.5 µm. The fitted peaks lie 0.24″ and 0.23″ from Hubble versus 0.74″ and 0.84″ from the neighbor. All 144 combinations of channel, registration, bright epochs, width and fit radius favor the target by distance. They reuse the same data. HSC and NW amplitudes use the 0.8″ filter normalization. The approx column adjusts the target response for other widths. Detector orientation changes with season and infrared variability helped select this source.

## How far can the dust explanation go?

We integrated solar-metallicity [PHOENIX templates](https://ssb.stsci.edu/trds/grid/phoenix/phoenixm00/) over [filter responses](https://svo2.cab.inta-csic.es/theory/fps/), using 2400–4000 K in 100 K steps, log g of 0, 0.5 or 1, and a 780 kpc distance. The ordered test vector in atm-models.csv comprises changes at F475W and F814W, faint F814W, F110W and F160W levels, then the two IRAC changes. We used (0.60, 27, 3.4, 28.14, 38.43, 23, 20). The first three are rounded proxies adjusted from 0.24″ apertures. We divided residuals by (0.115, 3, 1.1, 3, 4, 7, 7) and summed their squares. These are chosen tolerances across different cycles. Scores have no probability interpretation or adjustment for model flexibility.

Extinction varies as wavelength to the power −p, with A measured at 1.1 µm. Screens allow A from 0 to 5 mag in steps of 0.05. Intrinsic models use constant foreground A up to 0.75, p from 0.8 to 2.4 and luminosity ratios 1 to 6. We fit the overall scale to Hubble in each trial. HST rows select on Hubble alone. Check rows reselect using all bands.

| Family | Combined score | Refit with IRAC tolerances doubled |
|---|---:|---:|
| Temperature and luminosity scale vary | 3.92 | 2.31 |
| Steady star, changing screen, p = 0.8 to 2.4 in 0.4 steps | 13.73 | 12.42 |
| Steady star, changing screen, p = 0 or 0.4 | 17.69 | 13.26 |
| Temperature varies at fixed luminosity | 77.60 | 53.12 |

The best Hubble-only variable-luminosity fit overpredicts the infrared changes at 84 and 49. Reselecting with Spitzer yields 29 and 13. Hubble alone also accepts a nearly gray screen. Treat the static spectra as color templates. The winning gravity would be implausible for a one-solar-mass giant at the implied radius.

In atm-patches.csv we let different fractions of a steady star dim by different amounts. Nonnegative weights fit all bands, with p ≤ 2.4, bright and faint extinctions up to 2 and below 20 mag respectively, and a soft ceiling near 15,000 solar luminosities. Patch entries list thousands of solar luminosities followed by bright and faint extinctions. The score falls from 8.68 to 3.14 if independent contamination up to 20% of each faint flux is allowed. The fit uses that freedom almost entirely at F110W. This is a demonstration of ambiguity. The data do not establish this contaminant.

A circular 323.4-day orbit around two solar masses puts a clump at 1.16 AU. A directly illuminated black grain there reaches about 2,170 K at an assumed 5,000 solar luminosities. Equilibrium at 1,500 K requires 2.43 AU. Shielding, other masses and dust in an outflow can change this argument. These tests omit scattering and dust emission. Resolved infrared photometry across a cycle and spectra measuring repeated velocity and molecular-band changes would test pulsation directly.
