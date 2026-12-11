# Search stage (how candidates.csv was chosen)

Run before `../analyze.py`; kept for the record. Inputs and outputs are included, so `analyze.py` does not need to re-run these.

1. `pull.py astro` / `pull.py orbital`: Gaia DR4 `nss_two_body_orbit` (AstroSpectroSB1 with |i-90| < 6 deg, P 2-600 d;
   Orbital/OrbitalAlternative with |i-90| < 3 deg, P 5-400 d; G < 13.5), excluding sources with a Gaia DR4 eclipsing-binary
   solution. 21,590 orbits.
2. `sb_rank.py`: geometric eclipse probability and predicted eclipse windows. The 1,500 most probable are in `ranked_top1500.csv`.
3. `sb_tess_check.py`: TESS FFI light curves around the predicted windows -> `tess_scan.csv` (1,500 rows).
4. `sb_select.py`: coherent dips at predicted windows -> 474 selected.
5. `batch_known.py`: VizieR catalogue check of the 474 (10" radius, target-list tables skipped) -> `selected_known_check.csv`.
   331 had no catalogue entry; 3 of these were already in Skydex, leaving the 328 in `../candidates.csv`.

The inclination cut means the edge-on geometry of the final systems is a selection effect, not an independent test.
