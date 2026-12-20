# Fairall 0867 changing-look turn-on: verification bundle

Run `python3 -I verify.py` (Python 3, standard library only, no network). It recomputes the numbers quoted in the
entry's claim and summary rows from the CSVs in this folder and exits 0 with "ALL CHECKS PASS" only if all agree.

## Files
- `neowise_w1w2.csv`: the WISE 2010 single epoch (W1 = 11.838, W2 = 11.155) and the 20 NEOWISE-R visits
  (2014-10 to 2024-04). NEOWISE-R W1 and W2 are the 3-star differential magnitudes (the visit-mean magnitude with the
  offset of three simultaneous comparison stars removed). These are the values plotted in the entry.
- `xray_fluxes.csv`: XMM-Newton Slew (XMMSL1/2/3) fluxes scaled to 0.2-2.3 keV and eROSITA 0.2-2.3 keV fluxes from
  eRASS:1 (DR1) and the cumulative eRASS:1-3 window (DR2). The eRASS:1 flux error is the catalogue count-rate error
  scaled to flux; fixed conversion factor. DR2 has no single epoch, only its window (2019-12 to 2021-06).
- `spectral_inputs.csv`: the 6dFGS (2004) and OzSSy1 (2023) line measurements as quoted in the program notes. These
  come from the two published spectral catalogues, not from a measurement made here. The 2004 broad H-alpha
  luminosity is an approximate estimate (equivalent width times continuum at d_L = 274.1 Mpc), so the luminosity
  rise carries about 0.19 dex of uncertainty. The 2004 broad H-beta/[O III] value (0.199 +/- 0.083) is this
  program's own fit (a fixed-width, 3622 km/s Gaussian to the public 6dFGS spectrum), not a published number; its
  3-sigma upper limit (0.448) is what the 2023 OzSSy1 ratio (3.29) is compared with.
- `searches.json`: the literature, catalogue and Skydex checks, with what was not checked.

## Method notes
- The luminosity distance is recomputed with Planck18 (flat LCDM) at the 6dFGS redshift 0.05923.
- OzSSy1 equivalent widths use the AGN-only continuum, 6dFGS uses the total continuum, so the entry relies on the
  continuum-independent broad-to-narrow H-alpha ratio and on line luminosity, not on the raw equivalent widths.
