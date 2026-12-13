# Work log: cold brown dwarfs in Euclid DR1 Wide

All times UTC, 2026-12-13.

- 12:09 Work started. Design from the 10 Dec ranked list (#1) / 13 Dec proposals (#3).
- 12:15 Novelty re-check (arXiv API, Skydex clone + PR search): no photometric late-T/Y search of Euclid DR1 Wide.
  Closest: arXiv:2611.35138 (spectral search, 2 known Y dwarfs, no new), 2611.34388 (141 spectroscopic T),
  2512.17494 (Q1 photometric+spectroscopic late T), 2612.17138 & 2611.36036 (WD companions), Skydex
  roman-wfi-t-dwarf-candidates (Roman fields, 6.4 deg2).
- 12:20 Both known DR1-Wide Y dwarfs found in the MER catalogue by cone search: vis_det = 0, J-H = -0.66 and -0.19.
- 12:25 IRSA TAP colour-cut query: 488 s for one tile -> ~45 days for the footprint. Switched to streaming
  IRSA's HATS Parquet copy on AWS S3 (25 columns).
- 12:28-12:41 Stage A over all 768 partitions, 888,152,165 rows, 0 failures: 15,053,807 kept.
- 12:55 PREREGISTRATION.md written (before stage-A output was inspected).
- 13:05 Stage B as pre-registered: 4,877 passers. Controls: T5-T6.5 49/57, T7-T9 6/7, Y 0/2.
  DEVIATION 1 (logged before candidates were inspected): fewer than 10 T7+ controls, so the compactness window
  was calibrated on T5+ (as the pre-registration allowed). Both known Y dwarfs fail cut B6 because
  `mumax_minus_mag` is measured in the detection image: the VIS image for VIS-detected sources (T-dwarf controls,
  window -3.09..-2.11) and the NIR stack for NIR-only sources (the Y dwarfs: -1.16, -0.98). The pre-registered
  cut therefore cannot select NIR-only objects at all, which is the target population.
  Fix: separate window for vis_det = 0, from the point-source locus of bright (J_E 19-21) NIR-only sources
  (mode -1.2..-1.0); set to -1.45..-0.75 (both Y dwarfs inside).
- 13:10 Aggregate counts only (no identities inspected): with that window, NIR-only sources passing B1-B5, B7 number
  ~1e5 at J_E 22-24, dominated by faint galaxies whose J-H is blue only within noise. DEVIATION 2: NIR-only
  objects need an extra, independent signature. Two channels:
  (Y channel) J_E-H_E <= 0.0 (the stage-A limit; Y1/Y2 dwarfs reach J-H ~ 0) plus a WISE counterpart: AllWISE W2 S/N >= 5 with W1-W2 >= 1.5 or W1 S/N < 3, within 6" (motion 2010.5->2024);
  (faint late-T channel) J_E-H_E <= -0.40 and (J_E-H_E) + 3 sigma <= 0, 0.1 <= Y_E-J_E <= 0.9 (Leggett T6.5-T9.5 locus).
  VIS-detected sources keep the pre-registered stage B unchanged.
- 13:25 Amended stage B (code/stage_b2.py): VIS channel 4,001; NIR-only base 148,632; faint late-T channel 31,611;
  Y channel (AllWISE red within 6") 142. WISEA J0302-5817 recovered in the Y channel; WISE J0350-5658 missed at 6"
  because it moved 8" since AllWISE.
- 13:35 NIR-only late-T channel: ~1,500 of its members are brighter than J_E = 21.5, where a real late-T dwarf must be
  detected by VIS (I_E - J_E ~ 4.5-5.5, VIS limit ~27). These are artefacts (persistence/ghosts), so the channel is
  artefact-dominated and is NOT vetted further: per-exposure NISP frames would be needed. Logged as a limitation.
- 13:40 Y channel widened to 15" with J_E - W2(AB) >= 3.0: 688 pairs, but 676 in a 1'-shifted control, i.e. no excess.
  Each pair with AllWISE W2 S/N >= 7, J-W2 3.3-5.5, ext_flg = 0 (183 Euclid sources) checked against CatWISE2020
  (proper motion propagated to 2024.5). 18 match within max(1.5", 3 sigma). Both known Y dwarfs match at 0.51" and 0.16".
  Best unknown lead (CatWISE J024548.03-633742.0, W1-W2 = 2.50) has no VIS coverage and is detected in DES i and z:
  not a brown dwarf. Next (J055942.59-321218.1) also DES-detected. Others have CatWISE W1-W2 < 1.8 or large offsets.
  Result: no new Y-dwarf candidate. The Y channel is limited by AllWISE W2 depth (~15.9), i.e. Y0 within ~15-20 pc.
  NOTE: stage-B cut B4 lets vis_det = 0 through even where VIS has no coverage; caught here by cutouts.
- 13:50 DEVIATION 3 (tiering of the VIS channel, decided from colours of known T dwarfs, before cutouts were viewed):
  tier 1 = J_E 21.5-23.5 (beyond the Euclid spectral search), I_E-J_E >= 4.5 or VIS S/N < 3, J-H <= -0.3 and 2 sigma
  below 0, 0.0 <= Y-J <= 0.9. 109 objects, none in the 2611.34388 list.
- 14:00 Visual vetting of all 109 (VIS, Y, J, H, DES z, DES i): 55 A, 6 B, 48 rejected (ghosts, persistence-like
  blobs, satellite trails, masked pixels, crowded fields, blends, VIS-bright galaxies). All J_E > 22.4 rejected.
  DES i forced aperture S/N at each position: one survivor at 3.6 sigma (No. 58 of the vetting list, also offset) dropped -> 60.
- 14:20 14 of the 60 have NISP red-grism combined spectra (S/N 3-9 at J). 9 clearly T-like (J peak, deep 1.4 um water,
  H peak at 1.58 um, CH4 drop), 4 inconclusive, 1 (Euclid J... list No. 59) rising red continuum: dropped -> 59.
  The two spectroscopic T7 controls give H2O ratio ~0.0 and CH4 ratio 0.11-0.16.
- 15:05 VizieR parsing fixed (count data rows per table; the asu-tsv reply lists every examined catalogue). All 59 checked:
  45 with no row anywhere; Legacy DR8 photo-z rows (detections) for 12; AllWISE + Assef+2018 WISE-AGN lists for No. 8 and 21;
  No. 20 rows belong to a G = 20.3 star 1.95" away. No brown-dwarf table returned a row. Skydex positions re-checked at
  upstream ba2d66d (201,027 positions): only No. 39 = Roman stage-A RUC J034053.2-472108.0.
- 15:30 CatWISE2020 within 10" of all 59 (offset with and without motion to 2024.5), plus 354 control positions 1-2' away.
  Within 1.5": candidates 11 (6 with W1-W2 >= 1.5), controls 11 (0 with W1-W2 >= 1.5). Red counterparts: Nos 3, 7, 8, 10, 21, 29.
- 15:35 No. 7 matches only after its CatWISE motion (-0.45, +0.68 "/yr) is applied. SIMBAD at 60" finds WISE J151620.55+721745.5
  = CWISEP J151620.00+721747.9 (BD?, Meisner+2020 Backyard Worlds). The 5" SIMBAD cone had missed it because of the motion.
  Re-ran SIMBAD at 60" for all 59: no other brown dwarf. No. 7 is reported as a blind recovery, not new -> 58 new candidates.
- 15:45 Skydex entry built (code/make_entry.py), validator passes.
- 16:00 Exhaustive prior-discovery check (requested): positions in the arXiv HTML of 17 Euclid/UCD papers (3,313 positions):
  No. 26 = E30733689 in arXiv:2611.35138 Table 3 (T3:) -> known. Backyard Worlds 3,000 L/T table (arXiv:2604.01323, 3,086 rows,
  motions applied): 0. UltracoolSheet (3,957, motions applied): only No. 7 (T9.0). 13 VizieR brown-dwarf catalogues at 60":
  only No. 7 (Meisner+2020). Skydex PRs: nothing new. Zooniverse Talk not reachable; web searches found nothing.
  Result: 57 new candidates, 2 known recovered. Of 275 same-colour objects at J_E < 21.5 not in 2611.34388, 21 are in 2611.35138.
