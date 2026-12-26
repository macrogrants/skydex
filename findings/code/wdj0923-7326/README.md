# Grey fades of WD J0923+7326

- `check.py`: rebuilds the numbers of the entry from the tables below (numpy only). `--save` writes `numbers.json`.
- `numbers.json`: its output.
- `make_figure.py`: draws the figure.
- `gaia_visits.csv`: 103 passages of the star through Gaia's field of view, 2014 to 2019, 99 of them with usable spectra. Time (BJD in TCB, minus 2455197.5), G magnitude and its signal-to-noise ratio, BP and RP flux with error, then the flux with error in 16 wavelength steps (names in nm). Fluxes in electrons per second. Steps from 360 to 650 nm come from the BP spectra, from 640 to 980 nm from the RP spectra. The spectra were corrected for a slow drift (see below); G, BP and RP are as published by Gaia. The step from Gaia's raw spectra to this table is described here but its code is not attached.
- `predictions.csv`: for every step, the extra scatter measured in constant stars, what a planted grey fade gave in four constant stars (median and scatter), and the fade divided by the fade in G for each model: dust after Fitzpatrick (1999) with R_V 2.5, 3.1 and 5.5; dust after Gordon et al. (2023) with R_V 5.5; a surface 1,000 K cooler (hydrogen atmospheres of Koester 2010) for a star at 16,700 K or 13,710 K; the same for a black body; spots of 8,000 K or 6,000 K on a star of 16,700 K, for a fade of 0.5 magnitude. Both temperatures of the star are from Bhattacharjee et al. (2025): 13,710 K from their spectrum, 16,700 (error 3,700) K from Gaia photometry.
- `ztf_30day.csv`: 30-day averages of ZTF g and r. Averages of single nights, one zero point per light curve, ZTF colour term applied.

## How the slope is measured
In every step the flux is fitted as a constant times 10^(-0.4 S x), where x is the change of G on the same passage. S = 1 means the step loses the same share of light as G. Errors in both quantities are used, points beyond 3.5 sigma are dropped, and errors come from 250 resamplings of the passages.

Four of 90 BP and six of 80 RP readings are dropped. All ten are too bright, by factors of 1.3 to 12. In 90 constant white dwarfs of the same brightness 5 percent of BP and 6 percent of RP readings are off in the same way, so this is foreign light in Gaia's window and not a property of this star.

## Three analyses
AI agents measured the slopes three times with separately written code, from the same Gaia files and with the same wavelength scale (GaiaXPy). The second did not know the result of the first; the third was a check before publication. The tables here belong to the second.

| | first, 8 steps | second, 16 steps | third, 16 steps |
|---|---|---|---|
| chi-square, grey | 5.6 | 15.9 and 17.6 | 13.1 |
| best cooler surface | 231 (hydrogen model) | 98 and 90 (black body), 185 (hydrogen model) | 89 (black body), 156 (hydrogen model) |
| best dust | 258 | 163 and 146 | 190 |
| largest deviation from grey | | 1.6 sigma | 2.1 sigma |
| depth ~ wavelength^p | | 0.00 (-0.07 to 0.07) | 0.06 (-0.01 to 0.13) |

Two values are two runs with different random draws. The third analysis let the star cool to as little as 8,000 K and also tried a black body of 20,400 K, the upper end of the Gaia temperature.

## Drift of the spectra
In four constant stars the flux of the single-passage spectra changes slowly with time: mostly within 5 percent, more in the first months, in the blue and red spectra. We divided it out with those four stars. Without the correction the fitted wavelength dependence of the second analysis is the same within 0.01.

Mean fade divided by the fade in G, before and after August 2016 (a date chosen after seeing the data):

| passages | second analysis, 360-515 nm | 680-980 nm | third analysis, 360-515 nm | 680-980 nm |
|---|---|---|---|---|
| 35 until August 2016 | 1.16 +- 0.13 | 1.12 +- 0.19 | 1.07 +- 0.13 | 1.03 +- 0.25 |
| 68 after | 0.96 +- 0.03 | 0.94 +- 0.05 | 0.94 +- 0.03 | 0.95 +- 0.05 |

Blue and red agree with each other in both parts. The later passages alone give chi-square 15.5 for grey, 106 or more for a cooler surface and 162 or more for dust (second analysis).

## Spots
Colder spots are harder to tell from grey. Chi-square in the second and third analysis, for a fade of 0.5 magnitude on a star of 16,700 K: 8,000 K spots 40 and 49, 6,000 K spots 25 and 27, 5,500 K spots 23 and 23. At 13,710 K or for a deeper fade the fit is worse. A 6,000 K spot covers 40 percent of the star's face for a fade of 0.5 magnitude and about 70 percent for the full range of 1.08.

## Bright state
From March 2017 to January 2018 (20 passages) the median is G 17.73 with a scatter of 0.04 magnitude, against a median of 18.33 up to October 2016 (`bright state` in `numbers.json`). Bhattacharjee et al. (2025) describe a brightening by a factor of about 1.5 or more in ATLAS just before the ZTF data begin, and set it aside because of two neighbours 8 to 10 arcseconds away.

## Tests
- Fades planted in 71 constant white dwarfs (BP and RP) come back within 0.005 in BP and 0.013 in RP for the grey, temperature and dust cases. In the third analysis, with 90 stars, they come back within 0.012 in BP and 0.003 in RP.
- The same planted in the spectra of four constant stars come back within 0.09 in every step.
- The first method was also run on WD J1013-0427, the first star of this kind with a published reddening (Bhattacharjee et al. 2025). It came out not grey (chi-square 22 for 7 degrees of freedom), but too noisy to tell dust from a cooler surface.

## ZTF: change in r divided by change in g
30-day averages: 1.03 +- 0.03 (`check.py`); 1.05 +- 0.03 with planted signals in neighbour stars as calibration; 1.04 +- 0.04 in the third analysis, which gives the same for 15 and 60 days. Other fits to the same light curves (r on g, g on r, both axes; averages over 1 to 100 days; pairs of g and r at most 30 minutes to 12 hours apart; differences between successive 30-day averages) give 0.92 to 1.18. The high values come from fits of g on r, which noise pulls above the true value; fits of the brightness itself with errors on both axes give 0.96 to 1.07. That code is not attached. Predicted: grey 1; dust 0.61 to 0.78; cooler surface 0.74 to 0.84.

## Sources
Gaia DR4 (ESA/Gaia/DPAC), ZTF public light curves through IRSA, Koester (2010) models through the SVO theory server, Gaia passbands from the SVO filter service, GaiaXPy for the wavelength scale of the spectra.
