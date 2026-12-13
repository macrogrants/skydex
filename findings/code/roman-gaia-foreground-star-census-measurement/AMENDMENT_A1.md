# Amendment A1 — 2026-12-13 (after G2R matching, before corrected R2G fractions)

## What was seen
- G2R matching (frozen tiers/radius/epoch) completed and is sound:
  PLX5 real match fractions 0.158/0.098/0.284 (1049/1062/1084) against
  coverage 0.159/0.089/0.337, median separations 0.015-0.021 arcsec,
  shifted controls at chance level (tables in results/g2r_match_summary.csv).
- The frozen R_BRIGHT reverse denominator is void at m158 17-21:
  0 of 3653 (1049) R_BRIGHT rows match any Gaia row within 1 arcsec
  (1st percentile nearest distance 4.3 arcsec), while shifted controls
  give 1-5 chance matches. Of the 856 Roman counterparts of G2R PLX5
  matches in 1049, median m158=15.83, median fwhm158=0.904, and
  0.0% pass fwhm158<0.22. R_BRIGHT rows are dominated by
  single-exposure rows (n158 median 1; 3171/3653) with kron_psf
  median 2.76 (real counterparts: 1.05). The starcounts morphology
  cuts (r50158<0.15, fwhm158<0.22), calibrated there at faint mags,
  select spikes/saturated-excluded artefacts at 17-21, not stars.
  This is a denominator-definition failure, not a threshold tune:
  no R2G fraction from the frozen definition is reported anywhere.

## Amendment (R2G denominator only; G2R census unchanged)
- R_BRIGHT is replaced by the gaiaorphans bright point-like samples
  work/muse_gaiaorphans/sample_{1049,1062,1084}.parquet (their frozen
  definition: mag_f158<=20, sn_f158>=10, point-like via ext/sharp/ell
  cuts in code/muse_gaiaorphans/01_build_samples.py; sizes
  3372/2902/14100, Gaia-matched fractions 74-83% in PR825).
- Same matching as frozen: Gaia propagated to 2026.8, nearest within
  1.0 arcsec, four +-60 arcsec shifts. Fractions any/PLX3/PLX5/
  PLX5_CLEAN overall and by mag_f158 bins (<17,17-18,18-19,19-20)
  and by Roman colour bin (first available of mag_f062-mag_f158 for
  1049/1062, mag_f106-mag_f158 for 1084; bins as frozen).
- The G2R "point-like counterpart" diagnostic column (same flawed
  morph cuts) is void and is not interpreted in the entry; it remains
  in the raw g2r CSV in tables.txt with this amendment as its label.
- No tier, bin edge (G/BP-RP/distance/pm), radius, epoch, shift or
  area changes. Summary keys unchanged so 04/05 need only text updates.
