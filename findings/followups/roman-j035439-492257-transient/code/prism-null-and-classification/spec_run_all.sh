#!/bin/bash
# Task 8 (spectra): order of the spec_* scripts.  Run from the project root.  Network-bound steps are marked; everything is nice'd.
# Outputs: work/transients2/spec/ (tables, figures), skydex/t03/followup/spec_* (T03 follow-up draft).
set -e; cd "$(dirname "$0")/../.."; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P="nice -n 19 ionice -c3 .venv/bin/python -u"; C=code/transients2; W=work/transients2/spec
# --- coverage tool (deliverable 1)
$P $C/spec_caom_dump.py                      # [network] all-sky MAST CAOM rows for PRISM/GRISM with footprints
$P $C/spec_build_index.py                    # [network] footprints of every dispersed exposure in the public bucket
$P $C/spec_probe_1062.py                     # [network] program-1062 prism Level-1 exposures at MAST missing from CAOM
$P $C/spec_coverage.py work/transients2/known/known_transients.csv $W/coverage_known.csv
# --- T03 (program 1062 prism, Level-1 only): 12 x 2 GB raw ramps streamed from MAST, only rate images kept (~70 MB each)
for v in 01001001:01 01002001:01 02001001:01 02002001:10; do e=${v%%:*}; d=${v##*:}
  $P $C/spec_uncal_rate.py r01062${e}004002_0001_wfi${d}_prism r01062${e}004002_0002_wfi${d}_prism r01062${e}004002_0003_wfi${d}_prism   # [network]
done
# detector calibration arrays $W/mask/calib_wfi01.npz, calib_wfi10.npz (CRDS dark slope 0632/0636, F158 flat 0507/1149, static dq from
# three imaging L2 cals) were built inline; see the docstring of spec_lib.load_stack.
ef() { b=r01062$1; echo "f062:${b}001001_0001,f087:${b}007001_0001,f106:${b}002002_0001,f129:${b}003001_0001,f158:${b}005001_0001,f184:${b}006002_0001"; }
pr() { echo "r01062${1}004002_0001_wfi${2}_prism,r01062${1}004002_0002_wfi${2}_prism,r01062${1}004002_0003_wfi${2}_prism"; }
$P $C/spec_t03_cal.py wfi01_e1a 1 $(pr 01001001 01) $(ef 01001001)
$P $C/spec_t03_cal.py wfi01_e1b 1 $(pr 01002001 01) $(ef 01002001)
$P $C/spec_t03_cal.py wfi01_e2 1 $(pr 02001001 01) $(ef 02001001)
$P $C/spec_t03_cal.py wfi10_e2 10 $(pr 02002001 10) $(ef 02002001) -25
$P $C/spec_t03_extract.py                    # per-visit extraction + blank / known-brightness / galaxy-difference controls
$P $C/spec_t03_report.py                     # combination, expected S/N, line search, figures, summary
$P $C/spec_t03_followup.py                   # follow-up draft into skydex/t03/followup/
# --- H-F (programs 1042 and 1028, Level-2 prism cals in the bucket, WFI05)
$P $C/spec_hf_fetch.py                       # [network] 20 cal images -> $W/hf/img (1.3 GB; delete after use)
$P $C/spec_hf_extract.py                     # needs $W/hf/cat/f146_cat.parquet (L4 catalogue r0104206003001003002_0001_wfi05_f146) [network: prism wcs files]
rm -rf $W/hf/img
