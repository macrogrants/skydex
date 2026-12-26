# WD 0816-310: what each file is, and details left out of the page

| file | content |
|---|---|
| `check.py` | every number about the period, the field, the lines, the colours and ASAS-SN (needs numpy, under a minute) |
| `gaia.csv` | Gaia DR4 G, BP and RP flux (electrons per second) and errors on every pass; MJD in TDB at the solar-system barycentre. Passes that Gaia's own flags reject in a band are left empty there |
| `gaia_spectra_bands.csv` | Gaia DR4 per-pass BP and RP spectra summed in nine bands, relative to the median. `relative_flux`: as they come. `tied_flux` (used on the page): the band's share of the spectrum times the BP or RP photometry of the same pass. `outlier_visit` marks passes whose total flux is more than 5 sigma off (not used) |
| `asassn_g.csv` | ASAS-SN Sky Patrol V3, g: median flux of every night and camera, with the group (one camera, one season) used to remove slow drifts; MJD in TDB at the solar-system barycentre |
| `asassn_comparison.csv` | the same fit at the Gaia period for the neighbour 14 arcsec away (first row, blended with the star) and 24 other stars |
| `skymapper.csv` | SkyMapper DR4 PSF magnitudes from single images: the star, and a neighbour 15 arcsec away (Gaia DR4 5548080118369905280) |
| `published_field.csv` | Table 1 of Bagnulo et al. 2024 (ApJL 963, L22): field from the calcium lines, strength of the iron lines at 4357 to 4425 Angstrom, with our barycentric times (the printed UT is used as it stands; it is not stated whether it is the start or the middle) |
| `make_figure.py` | the figure |

Coordinates on the page are Gaia DR4, epoch 2017.5. The star moves 0.82 arcsec a year, so at the end of 2026 it is almost 8 arcsec from there.

## Two analyses

The second analysis read the raw Gaia file separately, with its own code, and did not see the first result.

| | first | second | `check.py` |
|---|---|---|---|
| period (days) | 8.9028 +- 0.0006 (G, two waves) | 8.9022 +- 0.0013 (G, BP, RP together, one wave) | 8.9027 +- 0.0006 (G, two waves), 8.9017 +- 0.0015 (G, one wave) |
| trial periods that fit field and lines as well | 0.01 per cent (2 to 14 days, drawn evenly in frequency, errors widened by 3 kG and 0.15 Angstrom) | 0.02 per cent evenly in frequency, 0.11 evenly in period (2 to 14 days, published errors) | 0.016 to 0.025 and 0.063 to 0.092 (2 to 16 days, the range in the 2024 paper; published errors) |
| field largest, in cycles after light minimum | 0.05 | 0.06 +- 0.04 | 0.04 |
| lines strongest | 0.06 before | 0.06 before | 0.07 before |

On 2026-12-26 a separate script with other fitting tools gave the same values from the same tables.

The light curve is not a pure wave: it has a flat top and a sharper dip, so two waves (the period and half of it) fit better than one. The bright half has a slight dent. The half-height of 0.0135 mag is that of the best single sine; the curve of two waves runs from 0.007 mag brighter to 0.023 fainter than the median. One sine lowers the scatter from 0.0107 to 0.0056 mag, which is 73 per cent of the variance.

Field and lines rise and fall together, and four of the seven spectra come from one run of four days, so they are not two independent confirmations. Without Gaia the seven spectra allow many periods: 13.40 (the best of all, chi-square 1.7), 9.02, 8.96 and 8.90 days fit as well, and at the 95 per cent limit (chi-square 15.5 for 8) there are 16 narrow windows between 2 and 20 days, also near 6.76, 8.85, 9.06 and 13.2 to 13.5.

Each half of the Gaia data gives the period separately: 8.902 and 8.904 days. What makes the spot region darker is not measured here.

## ASAS-SN

ASAS-SN observed the field from 2018 to 2026 in g (1,563 camera-nights, medians of 4,683 images, Sky Patrol V3 release 85548276addd484b). For each camera and season a second-order curve is removed together with the wave. Our written plan had said a straight line; with a straight line, or only a constant, the best period (8.90 days) and the phase (0.99) stay the same. We fixed the period and phase from Gaia, and wrote down what would count as success, before the download.

- Blind search from 2 to 40 days: best 8.905 days with a chi-square gain of 87. The next best is 4.777 days with 32, and the highest of 100 shuffles of the nights is 46.
- At the Gaia period: half-height 0.0116 +- 0.0015 mag, faintest at phase 0.99 +- 0.02 (ASAS-SN error alone; Gaia's own prediction is uncertain by about 0.02 cycle in 2022, together 0.03). The half-period wave that sharpens the dip in Gaia is there too (0.006 +- 0.002).
- Period from ASAS-SN alone: 8.904 +- 0.002 days.
- 24 comparison stars 50 to 230 arcsec away, treated the same way, brighten or dim by at most 0.005 mag at the Gaia period and phase; the largest wave at any phase is 0.006 mag (chi-square gain 14).
- The neighbour 14 arcsec away shows 0.005 +- 0.001 in the same phase because the two images overlap in ASAS-SN (8 arcsec pixels). Gaia separates them and puts the variation on the white dwarf. The overlap also dilutes the star's own wave, which is therefore probably larger in g than measured here.
- The older V data (2016 to 2018) are too few: 0.003 +- 0.004.

## Control on other stars (not in `check.py`)

For "a Gaia fault at this period" we took all white dwarfs with metals that we had light curves for: probability of being a white dwarf above 0.75 (Gentile Fusillo et al. 2021), RUWE below 1.4, at least 25 accepted passes, and a type with metal lines from an SDSS or DESI spectrum or, without one, from Gaia's low-resolution spectra (Vincent et al. 2024; Garcia-Zamora et al. 2025). That is 2,435 stars besides this one. Treated like this star (one sine in G, every pass counted equally, periods within 0.02 days of 8.90), the highest is Gaia DR4 2394366515727615104 with 29 per cent, next to it 671650799679920000, which has only 36 passes; this star has 73. With passes weighted by their errors, passes with five or more rejected CCDs left out, and twice that range, the highest is a faint star, 307110571349443584 (G 19.6), with 43 per cent; this star then has 76.

## Other published field values

The page uses Table 1 of the 2024 paper, measured in one way from the calcium lines. Other values exist for the same spectra:

- 2007: -21 +- 2 kG (Bagnulo and Landstreet 2019) and 26 +- 5 kG (Kawka et al. 2021, opposite sign convention), against -27 +- 3. All are negative in the convention used here, as the 8.90-day curve asks.
- 2019-04-19: about +19 +- 5 kG (Bagnulo and Landstreet 2019, a very noisy spectrum), against +43.8 +- 15. The 2019 value lies 4.7 sigma below the curve; with the two 2019 values the chi-square of the field is 29 instead of 4. The iron lines of that spectrum are strong, as the curve asks.
- 2023-02-24: +58 +- 3 kG from the lines at 4214 to 4415 Angstrom, against +47.9 +- 3.9 from calcium (2024 paper, appendix A).
- 2017-10-23: 92 +- 1 kG averaged over the visible surface (Kawka et al. 2021), a different quantity. No line-of-sight field was measured then.

## 17.8 days

The spectra do not rule this out. WD 1532+129 has metals at both poles, so its lines are strongest twice per turn. With that model (field one wave at 17.804 days, lines one wave at half of it, period within 3 sigma of twice 8.9027) the chi-square is 4.2 for the field and 2.4 for the lines, together 6.6 for 8 degrees of freedom, against 4 to 6 at 8.90 days. Only if the lines were strongest once per turn would it fit worse (10 and 23).

The argument against 17.8 days is the size of the field, which would run from about -59 to +60 kG. For a dipole the largest value along the line of sight is about 0.31 of the polar strength (formula in the 2024 paper), so 36 to 45 kG for the published 115 to 145 kG. That range comes from the surface average of 92 kG that Kawka et al. measured once, in 2017. With the field held within 45 kG the joint chi-square is 34, within 50 it is 18, within 55 it is 9; at 8.90 days it is 4 for each. The limit is soft: it depends on a pure dipole, and the star already shows +48 +- 4 kG from calcium and +58 +- 3 from other lines. So 8.90 days is the more likely rotation, and the data at hand do not exclude 17.8.

The light minima of even and odd cycles are equally deep: the difference is 2.1 +- 2.0 thousandths of a magnitude in Gaia and 4.0 +- 4.2 in ASAS-SN, which also shows no wave at 17.8 days (2.4 +- 1.5). Two equal poles would look the same. Counting cycles from MJD 57907.1, all line-of-sight field measurements near light minimum fall in odd cycles (77 and 235). The X-shooter spectrum of 2017 falls at the minimum of an even cycle (16) and has equally strong lines, but it was taken without polarisation, so the sign of the field is not known. A circular-polarisation spectrum at the minimum of an even cycle would decide: the same positive field means 8.9 days, a strong negative field 17.8 days.

## Colours

Kawka et al. (2021) predicted that the brightness would vary most in u and v, where the metal lines are strongest, and noted that the SkyMapper u and v magnitudes do not agree with their model of the 2017 spectrum. The single images confirm the prediction.

- Gaia's spectra come from the same passes as the G data, so they are not separate epochs. The total of a BP spectrum scatters from pass to pass three times as much as the BP photometry (0.047 against 0.016 mag), so we scale every spectrum to the photometry of its pass. Half-heights in magnitudes: 0.072 +- 0.019 (340 to 400 nm), 0.044 +- 0.005 (400 to 450), 0.016 +- 0.003 (450 to 500), 0.015 +- 0.003 (500 to 550), 0.005 +- 0.004 (550 to 640, not detected), about 0.010 +- 0.002 in each band from 640 to 900. Without the scaling the values are higher and less certain (0.083 +- 0.022 and 0.051 +- 0.008 in the two bluest bands), with the same trend. In every detected band up to 800 nm the star is faintest within 0.02 cycle of the G minimum.
- SkyMapper, star minus neighbour: half-height 0.17 +- 0.03 mag in u, 0.14 +- 0.04 in v, 0.03 +- 0.01 in g, faintest at phase 0.95, 0.87 and 0.02. The u nights cover only seven phases, five of them between 0.92 and 0.30, so the size is uncertain. It is more than twice Gaia's 0.07 +- 0.02 at 340 to 400 nm; we did not resolve that. About 1 per cent of other periods fit the u nights as well, so SkyMapper supports the colour and the timing but could not have found the period.
- In red light the precise value is Gaia's RP photometry, 0.0082 +- 0.0015 mag.

## Weaker checks, not used on the page

- ATLAS forced photometry (difference images, 2015 to 2022): at the Gaia period and phase 0.016 +- 0.006 mag in orange light and 0.005 +- 0.008 in cyan, where about 0.01 and 0.02 are expected. This is too noisy to test the wave. We had asked for one fixed position, and the star moves out of it: by 2022 less than half of its light is left there. No wave at 17.8 days is seen, with errors of about 0.007 mag. We changed the way of fitting twice before reaching these errors.
- Public SPECULOOS 1-m images in g' (ESO programme 0109.A-9012) show the star 0.03 mag brighter on 2022-04-12 and 2022-04-13/14 than on 2022-04-10, in the direction Gaia predicts (0.016 and 0.017 in G). But 8 of 211 comparison stars are also more than 0.02 brighter on both nights, so this is support only.
- A public X-shooter spectrum of 2017-10-23 (ESO programme 0100.D-0531) falls at phase 0.97. Its lines are strong, as expected there and as already published (Kawka et al. 2021).

## TESS

Kawka et al. (2021) found nothing above 1.2 per cent in one sector, the 2024 paper nothing above 0.58 per cent in five, and Farihi et al. (2024) no period in any metal-bearing white dwarf within 20 parsecs except WD 2138-332. Hernandez et al. (2024) list WD 0816-310 among stars whose TESS signal comes from another star in the field. The 2024 paper gives this star's share of the light as 10 to 15 per cent (a neighbour of similar brightness is 15 arcsec away, less than one TESS pixel). That does not hide the wave by itself: in the standard light curves (PDCSAP) the other stars' light has been subtracted (the file headers give this star's share, CROWDSAP, as 0.11 to 0.19 in the five sectors), so a wave of about 0.8 per cent in red light should appear at about that size, slightly above the limit of 0.58. The same processing also removes slow trends, and Farihi et al. call these light curves likely unreliable for periods longer than a few days. So we count TESS neither for nor against the cycle.

## Search

The star came up in a comparison of how often white dwarfs with and without metals flicker (1,503 with metals; no claim resulted). A G-only search of the three other white dwarfs we know of with published metal spots gives 6.196 hours for WD 2138-332 (published 6.19), 20.21 hours for LHS 2534 (published 20.22) and 144.9 days for WD 1532+129 (published light period 144.35 days; its rotation is twice that, 288.7 days). LHS 2534 was proposed as the fourth such star in October 2026.

## Papers

- Bagnulo and Landstreet 2019 (arXiv:1908.08418): discovery of the magnetic field
- Kawka et al. 2021, MNRAS 500, 2732 (arXiv:2010.15319): changing metal lines and abundances, suggested spots, surface field, predicted colours, TESS limit
- Bagnulo et al. 2024, ApJL 963, L22 (arXiv:2402.16526), "the 2024 paper": discovery of the metal spot; the field and line measurements used here
- Bagnulo et al. 2024b (arXiv:2407.17196): WD 2138-332
- Bagnulo and Landstreet 2024, A&A 692, A174 (arXiv:2411.10270): catalogue of magnetic white dwarfs, tentative period of about 10 days for this star
- Farihi et al. 2024, MNRAS 529, L164 (arXiv:2312.03845), and Hernandez et al. 2024, MNRAS 528, 6056 (arXiv:2401.15158): light curve of WD 2138-332, TESS searches
- Bagnulo et al. 2026 (arXiv:2607.21846): WD 1532+129
- Souchet et al. 2026 (arXiv:2610.40741): LHS 2534
