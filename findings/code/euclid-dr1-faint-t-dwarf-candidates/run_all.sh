#!/bin/sh
# Order of the steps (Python 3, pandas, pyarrow, astropy, fsspec, s3fs, matplotlib, Pillow, reproject). Anonymous S3 and IRSA TAP.
set -e
python scan_hats.py work/scanA 8                                  # stage A over the 768 HATS partitions of the DR1 MER Wide catalogue (~15 min)
python stage_b.py work/scanA work/stageB                          # pre-registered stage B and the known-T-dwarf controls
python explore_mm.py                                              # compactness of NIR-only sources (deviation 1 in analysis_log.md)
python wise_red.py work/scanA work/allwise_red.csv                # red AllWISE sources in the DR1 footprint
python stage_b2.py work/scanA work/allwise_red.csv work/stageB2   # amended stage B: VIS channel, NIR-only late-T and Y channels
python catwise_check.py work/Ych15_prior.csv work/Ych15_prior_catwise.csv 15 2024.5   # Y channel: CatWISE2020 with motion propagation
python vetgrid.py work/tier1_vis.csv work/vet/t1 40 12            # cutout sheets for the visual check (VIS, Y, J, H, DES z, DES i)
python final_select.py work                                       # tier 1, visual verdicts (visual_vetting.csv), DES i, spectra -> 59
python get_designations.py work/final_T_candidates.csv work/final_T_mer_full.csv   # official designations
python spectra.py work/final_T59.csv work/spec work/dropped_spectrum.csv
python novelty.py work/final_T59.csv work/novelty_T59.csv both
python catwise_check.py work/final_T59.csv work/cw_T59.csv 10 2024.5
python known_lists.py work/final_T59.csv work
python vizier_bd_lists.py work/final_T59.csv work/vizier_bdlists_T59.csv
python make_assets.py work/final_T59.csv work/assets 4
python make_entry.py work /path/to/skydex
