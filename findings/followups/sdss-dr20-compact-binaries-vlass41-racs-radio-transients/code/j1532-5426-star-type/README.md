# J153247.9-542631 and J051805.3-695836: what each file is

| file | content |
|---|---|
| `spectra.csv` | J153247.9-542631: the two public SDSS DR20 spectra (field 112242, MJD 60547 and 60548, one 15-minute exposure each): vacuum wavelength, flux, inverse variance, sky |
| `template.csv` | one BOSZ model spectrum (7,500 K, log g 4.5, metals +0.5), wavelengths converted from air to vacuum |
| `lightcurve.csv` | J153247.9-542631: brightness relative to the median, times in BJD_TDB. Gaia DR4 G, BP, RP; VIRAC2 Ks; TESS sectors 39, 65, 102, 103 in 30-minute averages, slow trends removed, scaled to a half-size of 0.1 because other stars share the pixels |
| `j0518_spectra.csv` | J051805.3-695836 and another star of the same field (SDSS field 110202, catalogue numbers 63050395785774996 and 63050395785536584), MJD 60607 and 60673 |
| `measure.py` | velocities, period, phases, masses, a rough radius, the X-ray position, and J051805.3-695836 (about a minute) |
| `make_figure.py` | the figure |

The two exposures of J153247.9-542631 were centred on BJD_TDB 2460547.47134 and 2460548.48364 (24 and 25 August 2024, UTC). SDSS's `spAll` table marks the field quality of both as `bad`. In these, the sky lines at 5577 and 6300 angstroms agree within about 3 km/s, so the wavelengths hold.

## Repeated analyses
All were made by AI agents working for the same person, from the same public data. Only `measure.py` is in this folder.

| | `measure.py` | first analysis | second, not told the result | final check, line by line |
|---|---|---|---|---|
| velocity change, km/s | 486.8 ± 4.8 | 488.3 ± 4.5 | 485.5 ± 10 | 484 ± 8 |
| speed around the orbit K, km/s | 257 ± 3 | 258.5 ± 4.0 | 257 ± 6 | 256 ± 4 |
| mass function, solar masses | 0.50 ± 0.02 | 0.507 ± 0.024 | 0.50 ± 0.03 | 0.49 ± 0.02 |
| temperature, K | not measured | 7,630 | 7,700 | 7,750 (7,250 from metal lines alone) |
| radius, solar radii | 0.47 to 0.50 (rough) | 0.49 ± 0.02 | 0.49 ± 0.03 | 0.47 ± 0.02 |

SDSS's own tables give F2III for both spectra and velocities of -262.5 and +225.7 km/s. Their automatic fits:

| SDSS fit | temperature, K | log g |
|---|---|---|
| BOSSNet, both spectra together | 7,340 ± 68 | 4.65 ± 0.07 |
| BOSSNet, each spectrum | 6,845 ± 159; 7,090 ± 286 | 4.34 ± 0.09; 4.52 ± 0.13 |
| XCSAO, each spectrum | 6,612 ± 194; 6,505 ± 165 | 4.28 ± 0.58; 4.36 ± 0.51 |

## Who had what before
- Velocity change of 479.8 ± 10.9 km/s and class sdB: the parent entry, by Brian Jordan.
- Period: VIVACE (Molnar et al. 2022, entry 1187116) 0.2834613 d, class EA/EB with probability 0.66. Gaia DR4 `vari_eclipsing_binary` 0.2834610 d, model ELLIPSOIDAL.
- Spectral type and temperature: AAVSO VSX, type A. Khalatyan et al. 2024 (SHBoost), 7,510 K and log g 4.43, and Huson et al. 2025, 7,450 ± 150 K and log g 4.23, both from Gaia's low-resolution spectra. Four other Gaia-based estimates are cooler: 6,635 K (Gaia DR2), 6,940 ± 410 K (Bai et al. 2019), 6,340 ± 200 K (Zhang et al. 2023, which gives this temperature a confidence of only 0.01) and 6,004 K (Gaia DR4, with log g 4.50, metals -0.94 and no dust found, against the reddening of 0.23 from our colour fit).
- Listed as a pulsating star: AAVSO VSX (DSCT|GDOR|SXPHE, 0.14173 d, half the orbit) and Hey & Aerts 2024 (hybrid, 7.0558 and 3.5305 per day; the orbit gives 7.0556 and 3.5278).
- X-ray source: Tomsick et al. 2016, table 5, source 7 in the field of IGR J15335-5420 (17 counts, position error 2.31 arcsec at 90 percent confidence). We do not claim that the star has anything to do with IGR J15335-5420 itself.

## From size to mass
A star that fills its Roche lobe in a known orbit has a known mean density, so its size gives its mass (Eggleton 1983). A radius of 0.46 to 0.52 solar radii and a star reaching 90 to 100 percent of the mean radius of its lobe give 0.17 to 0.33 solar masses. The lobe must be nearly full because the light changes by a half-size of 0.09 to 0.10 twice per orbit; the first-order formula of Morris (1985) gives at most 0.13 for a full lobe and 0.09 at 90 percent of its radius.

The page says "at least about 0.7": a visible star of 0.17 solar masses and a velocity change two errors below the measured one give 0.72. The orbit alone, for a visible star of no mass, requires 0.5.

Models of the light curves with a star stretched by its partner (not in this folder) give a partner of 0.8 to 1.7 solar masses. The answer depends on how strongly the stretched parts darken and on whether some of the light comes from elsewhere, and every model fits badly. So no value is quoted on the page.

## Surface gravity
Mass and size give log g about 4.4. Our own fits give at least 4.9, at the edge of the model grid (5.0). The SDSS fits and the two catalogues above give 4.2 to 4.65. We do not know why our value is high.

## A normal star as the partner
`measure.py` compares Ks with the online table of Pecaut & Mamajek (2013), for a distance of 1.11 kpc and reddening E(B-V) 0.23 (our fit to the colours of the star, ± 0.04). A normal star of 0.70 solar masses would by itself be 0.15 mag brighter in Ks than everything we see. The visible star alone accounts for the infrared light.

## Points left out of the curves
`measure.py` drops points more than 4.5 sigma from the curve: 5 of 72 in BP and 2 of 71 in RP, none in G and Ks. The curves in the figure leave out points more than 4 sigma off, mainly a few low Ks points, which are still drawn. TESS times are corrected to the Sun for the middle of the detector, not for the star, which can shift them by up to about a minute.

## J051805.3-695836
In the parent table: 530 km/s, 60.8 sigma, `CATALOG_UNAUDITED`, sky-line shift 0.0. In the public files, the night-sky lines of the second exposure (MJD 60673) lie about 400 to 500 km/s from those of the first, depending on the wavelength. The other star in the same two exposures moves by the same amount in every part of the spectrum, within 50 km/s (last block of `measure.py`).
