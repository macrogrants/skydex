#!/bin/sh
# Rebuild the measurements behind roman-old-claims-modern-verdicts. Run from a directory that holds this folder as code/oldpapers
# and a work/oldpapers/ output folder (the scripts locate both relative to themselves). Inputs are public: the Roman bucket
# (stpubdata, anonymous HTTPS), Gaia DR3 (ESA TAP), VizieR, SIMBAD, the Digitized Sky Survey and the MAST Pan-STARRS1 API.
# 11_hodge_allstar.py also reads an eight-band LMC photometry table built from program 1006 catalogues (work/lmcvar/colors.parquet),
# and sheetlib.latent_check reads a release-wide exposure list; both are built by other scripts of the same project and not included.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=python3; C=code/oldpapers; W=work/oldpapers
$PY $C/22_phot.py $W/phl/positions.csv $W/phl/phot.csv 1
$PY $C/22_phot.py $W/luyten/positions_c8.csv $W/luyten/phot_c8.csv 3
$PY $C/22_phot.py $W/luyten/positions_c10.csv $W/luyten/phot_c10.csv 3
$PY $C/32_roman_motion.py $W/luyten/phot_c8.csv $W/luyten/positions_c8.csv C8 257 215 $W/luyten/roman_motion_C8.csv
$PY $C/32_roman_motion.py $W/luyten/phot_c10.csv $W/luyten/positions_c10.csv C10 205 259 $W/luyten/roman_motion_C10.csv
$PY $C/23_dss_motion.py C8_LP182-39 285.433124 47.750395 0.257 215 -132 -217
$PY $C/23_dss_motion.py C10_LP938-40 13.718436 -37.404456 0.205 259 -22.65 -36.13 poss2ukstu_blue
$PY $C/11_hodge_allstar.py deep
$PY $C/34_latent_all.py $W/latent_check_draft.csv $W/phl/phot.csv:PHL269_chart_star_87520,PHL284_blue_gaia_93952 $W/luyten/phot_c10.csv:C10_target $W/luyten/phot_c8.csv:C8_target
$PY $C/30_verdicts.py
