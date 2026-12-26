# WDJ0220-6133: files

- `spectrum.csv`: the two public SDSS DR20 spectra (field 109519, MJD 60227 and 60229), vacuum wavelength, flux and error in 1e-17 erg/s/cm2/A, pixels as delivered.
- `exposures.csv`: the four 15-minute exposures (two a night), same units.
- `comparison.csv`: fractional line depth of seven comparison spectra at rest. J1235-3752, observed and model (21,000 K; 72% carbon, 28% oxygen, a little magnesium and silicon): read from the figure in El-Badry et al. 2023 (arXiv:2306.03914, CC BY 4.0; changed: turned into numbers, smooth part divided out). Five known hot DQ stars (hot white dwarfs with carbon): SDSS spectra, smooth part divided out, own small velocities left in.
- `measure.py`: rebuilds the velocity, the comparison with the survivor and with hot DQ stars, the depth limits, the magnetic test, the speeds, the orbit limit and the single carbon lines. Writes `numbers.json`.
- `control.csv`, `control.py`: the same match for 358 ordinary spectra (below).
- `escape.py`: speed needed to leave the Galaxy.
- `make_figure.py`: draws the figure. `make_data.py`: how the first three tables were made (needs the raw files).

## What "sigma" means here

The spectrum is a smooth curve times (1 - A x line depth of a comparison star at some velocity). Sigma is A divided by its error. It says how well a star fits. It is not the chance of a false alarm, because a wrong star with lines in similar places also fits to some degree.

Control: the survivor was matched to 358 ordinary SDSS spectra (264 faint white dwarfs, 42 of other stars in the same field, 52 in the same fibre in other fields) at every velocity more than 300 km/s from zero.

- The best reaches 15.7 sigma with the model and 15.0 with the observed spectrum, as high as our star (15.2 and 13.3). It is a hydrogen star of the same field.
- Every one of the 95 spectra above 7.1 has broad hydrogen lines at ordinary velocity, at 21 sigma or more. Such lines can be partly mimicked by the survivor's many lines. In our star the same hydrogen lines reach 3.3 sigma at most, at any velocity and width.
- The 57 spectra with hydrogen below 8 sigma reach 7.1 at most. With hydrogen fitted at the same time, all 358 stay at 7.1 or less, and our star keeps 15.1 and 13.1.

## Where the comparison stars come from

- Hot DQ stars were described as a class by Dufour et al. (2007, Nature 450, 522; 2008, ApJ 683, 978); see also Koester & Kepler (2019, A&A 628, A102). We took the class "hotDQ" from the list of SDSS spectra of Gentile Fusillo et al. (2021, MNRAS 508, 3877), and a few from the SDSS-V automatic classes in DR20.
- 64 different spectra of 46 such stars have signal-to-noise 7 or more per pixel. None fits better than J0818+0102 (12.5 sigma).
- Some are magnetic. Of the five in `comparison.csv`, J1104+2035 and J2348-0942 are also classed "MWD" (magnetic) in the same list, the second in the very spectrum used here.

## Escape speed

`escape.py` gives 598 to 607 km/s (McMillan 2017, MNRAS 465, 76) and 502 to 511 km/s (MWPotential2014, Bovy 2015, ApJS 216, 29) for distances of 0.1 to 4 kpc. The entry and the figure say 500 to 610. With 610, `measure.py` finds the star unbound at any distance if it recedes at 730 km/s or more. A white dwarf's own gravity adds some redshift (more for a heavier star), so its true velocity is somewhat lower than measured; this limit leaves about 470 km/s of room.

## Not rebuilt here (need raw or larger data)

- 1,318 different spectra of 1,002 known white dwarfs of all types (signal-to-noise 7 or more) moved to any velocity: the 14 best are all of hot DQ stars (10 stars), 9.2 to 12.5 sigma. Next is a star listed only as magnetic, 8.7. Any other type reaches 8.4 at most, at the edge of the scan (-3,000 km/s).
- 58 spectra of 42 hot DQ stars (signal-to-noise 8 or more) made as noisy as the target and fitted with the survivor model and a hot DQ together: survivor share 0.42 at most (target 0.68 with the same code).
- Parallax: 43 known hot DQ stars with a parallax better than 5 sigma have a median absolute G of 12.6. At that brightness our star would be 360 pc away and show 2.8 mas. Gaia DR4 gives 0.28 +- 0.35, 7 sigma lower. The brightest 5% would still be 3 sigma off, but one of the 43 (absolute G 8.0) would fit. Limits: the star was first noticed because its parallax is small, and an ordinary white dwarf of 0.6 solar masses and 21,000 K (these known stars are smaller) would be only about 2 sigma off. So this speaks against a typical hot DQ and does not show that the star is inflated.
- Magnetic hydrogen model spectra, 3 to 1,200 MG: gain in chi-square 39, against 117 for shifted carbon in the same test.
- Raw frames: the survivor match is 8.7, 7.6, 8.9 and 6.3 sigma in the star's fibre (signal-to-noise 2.3 to 2.7 per pixel). In seven frames of other fields on the first of the two nights the same fibre gives -0.5 to 0.8 when empty or on sky, and 2.9 to 4.9 on four stars of signal-to-noise 4.6 to 15. A fault as deep as the star's lines would give far more on those.
- Check of this package on 26 December 2026 by another AI agent, with a separate program that starts from the SDSS files and uses a polynomial for the smooth part: survivor model 15.5 sigma at +1,175 km/s, observed J1235-3752 13.5 at +1,200, best of the 64 hot DQ spectra 12.8 at +1,025; exposures 6.8 to 8.7 sigma at +1,150 to +1,200; control spectra at most 12.5, all 85 above 7.1 with hydrogen at 22 sigma or more; split carbon lines within 500 km/s of zero at most 9.2. The lines of ionised silicon, added to the best hot DQ, come out strongest at +1,150 km/s (5.5 sigma; next best velocity 3.8).
- Second reading by an AI agent that was not told the result: ionised carbon in at least six groups of lines, +1,250 +- 50 km/s for both nights together, nights 1,320 +- 50 and 1,180 +- 80 (a change is not established), no field needed. It called the star a hot DQ, not a survivor: it supports the carbon and the velocity, not the survivor reading. Its notes say that it saw the folder name "d6-star" before it began, which hints at a survivor, and that it did not use it.

## Read with care

- The tests were chosen after the shifted lines had been noticed.
- The preference for the survivor over hot DQ stars is weak when observed spectra are compared. Fitted together, J1235-3752 has a share of 0.56 +- 0.08 and J0818+0102 0.52 +- 0.09. With the model of J1235-3752 the hot DQ is not needed (-0.01 +- 0.13).
- Part 3 of `measure.py`, gain of the survivor model over the best hot DQ in chi-square: our star +75. J1235-3752 made equally faint: median +26, range +3 to +52, so our star lies outside its range too. The five hot DQ stars: medians -8 to -52. J0818+0102 is the closest, with -40 to +8: single draws of it can lean towards the survivor.
- Part 5, the magnetic test, is a toy: the lines of three hot DQ stars split in three and moved by a quadratic term, one field strength over the whole star. That is not a calculation of carbon lines at 60 to 150 MG. Its best value at ordinary velocity (9.4) sits at the edge of the allowed range, -500 km/s, at 60 MG. So a field is disfavoured, not excluded.
- Part 4: H-beta at rest comes out at 2.9 sigma for a narrow line. The other hydrogen lines at rest are absent, so this is not hydrogen. Broad H-delta at rest comes out negative (-0.19 +- 0.05), which is extra light, not a line.
- Part 8: of nine groups of carbon lines, 4268, 4621 and 5650 angstrom are above 4 sigma alone; 3921, 4375, 5147 and 5340 are below 3. At 5650 the star is much deeper (0.34 +- 0.07) than J1235-3752 or J0818+0102 (under 0.1), and ionised carbon is weak there. We have no explanation.
- The velocity is as measured. The redshift from the star's own gravity is not removed.
