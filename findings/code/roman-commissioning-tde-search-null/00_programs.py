"""Title and investigator of the Roman programs used here, read from the metadata of one public *_wcs.asdf file per program
(files already present under data/index/wcs_first/, fetched from the public bucket by code/02_program_titles.py).
Output: work/tde/programs.csv"""
import os, glob, warnings
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import asdf, pandas as pd
warnings.simplefilter("ignore"); rows = []
for f in sorted(glob.glob("data/index/wcs_first/*_wcs.asdf")):
    p = os.path.basename(f)[1:6].lstrip("0")
    if p not in ("1049", "1020", "1062", "1084", "1009"): continue
    m = asdf.open(f)["roman"]["meta"]; rows.append(dict(program=p, title=str(m["program"]["title"]), investigator=str(m["program"]["investigator_name"]), category=str(m["program"]["category"]), file=os.path.basename(f)))
pd.DataFrame(rows).to_csv("work/tde/programs.csv", index=False); print(pd.DataFrame(rows).to_string(index=False))
