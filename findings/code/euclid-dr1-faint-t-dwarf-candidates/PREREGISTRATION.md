# Pre-registration: cold brown dwarfs too faint for Euclid's spectra (Euclid DR1 Wide)

Written 2026-12-13 ~12:55 UTC, while the stage-A scan was running and before any stage-A output was inspected.
Design: #1 in "New-object experiments for Skydex: ranked designs" (10 Dec 2026).

## Data
- Euclid DR1 MER Wide-Survey catalogue, IRSA HATS/Parquet copy on AWS open data
  (`s3://nasa-irsa-euclid-dr1/contributed/dr1/hats/.../mer_catalogue_wide_survey`, 888,152,165 rows).
  The IRSA TAP service needed ~8 min per tile for a colour cut (≈8,000 tiles), so the full catalogue is streamed
  column-wise from S3 instead (25 columns read).
- Photometry: TPHOT template-fit fluxes for Y_E, J_E, H_E (`*_templfit`), VIS PSF flux (`flux_vis_psf`); AB, zp 23.9 for µJy.
- Colour templates: Leggett et al. 2025 (arXiv:2509.05514) Table 3 (synthesised Euclid YJH for 44 T/Y dwarfs) and Table 4 (I_E).
- Positive controls: the two known Y dwarfs in DR1 Wide (WISEA J030237.52−581740.3, Y0:; WISE J035000.32−565830.2, Y1),
  and the spectroscopic T dwarfs of arXiv:2611.34388 (141) that fall in the Wide survey.

## Stage A (loose; implemented in code/scan_hats.py)
J S/N ≥ 8; 16 ≤ J_E ≤ 25; H S/N ≥ 3; J_E − H_E ≤ 0.0; Y_E − J_E ≤ 1.2; vis_det = 0 or I_E − J_E ≥ 2.5.

## Stage B (defines the photometric candidate list)
1. J S/N ≥ 10, Y S/N ≥ 5, H S/N ≥ 5 (templfit).
2. J_E − H_E ≤ −0.15 (templfit) and 2-FWHM-aperture J − H ≤ 0.0 (the two photometry methods must agree in sign).
3. −0.6 ≤ Y_E − J_E ≤ 1.0.
4. VIS dropout: VIS PSF flux S/N < 3, or I_E − J_E ≥ 3.5.
5. spurious_prob < 0.2.
6. Compactness: mumax_minus_mag within the range that keeps 95% of the known T7-and-later controls (rule fixed now;
   the numerical value is set from the controls only, before candidates are examined).
7. Not flagged in J or H (flag_j = flag_h = 0) unless that would remove more than 10% of controls, in which case
   this cut is dropped and the fact is logged.

## Stage C (classification and novelty)
- Type: nearest Leggett-2025 template in (Y−J, J−H); "late-T" = T6.5–T9.5 match, "Y" = Y0 or later match.
- W2: CatWISE2020 within 10″ (proper motion allowed for), or AllWISE; Y-dwarf candidate requires either
  J_E − W2(AB) ≥ 3.3 or a W2 non-detection that is still consistent with that colour, plus a Y-type colour match.
- Known-object check: SIMBAD, the Euclid DR1 UCD tables (arXiv:2611.34388, 2611.35138 where tabulated,
  2612.17138, 2611.36036), Euclid Q1 late-T list (arXiv:2512.17494), Skydex findings and open PRs
  (including the Roman 145-T-dwarf list), the 20-pc census (Kirkpatrick+2024), and VizieR cone search.
- Image vetting: Euclid MER cutouts in all four bands (no VIS counterpart, point-like in NIR, not on a bright-star
  halo or detector artefact); Legacy Surveys DR10 for optical non-detection.

## Controls
- Recovery: fraction of control T dwarfs (T6.5+) and both Y dwarfs that pass stage B.
- Catalogue-level injection: Leggett-2025 colours placed at J_E = 21–24.5 with noise drawn from real catalogue
  errors at the same magnitude, to give completeness vs J_E per type.
- Contamination estimate: count of stage-B passers with clear VIS detections in deeper optical data (Legacy Surveys).

## Reporting
Every passing object goes in the results table with its vetting outcome. An object is called a candidate, never a
confirmed brown dwarf; confirmation needs a spectrum or a parallax/proper motion. A null result is reported as one.
Deviations from this plan are logged in logs/LOG.md with time stamps.
