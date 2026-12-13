#!/bin/sh
# muse_starcounts pipeline in order (1 worker; see RULES.md machine discipline).
# F158 pooled catalogues are read-only reuse from work/muse_faintcounts/cat/;
# areas are documented reuse (RULES.md Areas). Pixel bins frozen in
# work/muse_starcounts/pixel_bins.json under RULES Amendment A2.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
$P code/muse_starcounts/01_bright_diag.py
$P code/muse_starcounts/02_inject.py 1049
$P code/muse_starcounts/02_inject.py 1062
$P code/muse_starcounts/02_inject.py 1084
$P code/muse_starcounts/03_inject1087.py
$P code/muse_starcounts/04_counts.py
$P code/muse_starcounts/05_counts1087.py
$P code/muse_starcounts/06_colour_multifilter.py
$P code/muse_starcounts/07_model.py
$P code/muse_starcounts/09_pixel.py
$P code/muse_starcounts/09b_pixel_control.py
$P code/muse_starcounts/09c_pixel_diag.py
$P code/muse_starcounts/09d_coord_test.py
$P code/muse_starcounts/09e_cell_test.py
$P code/muse_starcounts/09f_visit_test.py
$P code/muse_starcounts/10_pixel1087.py
$P code/muse_starcounts/08_plots.py
$P code/muse_starcounts/11_make_entry.py
