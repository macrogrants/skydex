# Five known or candidate eROSITA variable AGN: verification bundle

Run `python3 -I verify.py` (Python 3, standard library only, no network). It recomputes the summary-row numbers, redshifts, instrument counts and flux ratios quoted in the
entry from the CSVs in this folder and exits 0 with "ALL CHECKS PASS" only if all agree.

## Files
- `members.csv`: one row per member (role, redshift, the instruments that observe it, first and last X-ray year).
  The first and last X-ray years give the 1990-2021 span: ROSAT (1990-1991) to the end of the eROSITA DR2 window
  (2021-06) and the XMMSL3 detection of Z 8-14 (2021-12).
- `erass_fluxes.csv`: eROSITA 0.2-2.3 keV fluxes (fixed conversion factor, Gamma = 2.0) for eRASS:1 (DR1) and the
  cumulative eRASS:1-3 window (DR2) of each member, which are the values plotted in the entry, plus the ROSAT 2RXS
  and XMMSL3 fluxes used for the LEDA 125590 ratio and the 1eRASS J222636.1-444057 2RXS baseline.
  DR2 includes the DR1 photons, so a plotted point below the 1:1 line means a fade after eRASS:1 and above it a
  re-brightening. Errors are blank where the program tables do not give them.
- `searches.json`: the literature, catalogue and Skydex checks, with what was not checked.

## Not in this bundle
The per-member infrared, radio and optical light curves behind the entry's table (NEOWISE-R, VLASS, ZTF, Gaia) and
the fade factors from likelihood-ratio tests on raw eROSITA counts are not bundled; they are in the program notes
and are not recomputed here.
