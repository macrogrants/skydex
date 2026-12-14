import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Audit + dedup (no Gaia query, no matching): sibling folders, parent
# footprint/sample files, Skydex program listings recorded by match.py.
import glob, json, subprocess, pathlib
import pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[2]
W=ROOT/"work/muse_gaiadr4eclipticspec"; W.mkdir(parents=True,exist_ok=True)
out={}
out["own_folders_pre"]={d: os.path.exists(ROOT/d/"muse_gaiadr4eclipticspec") for d in ["code","work","skydex"]}
out["sibling_folders"]={}
for name in ["muse_gaia4spec","muse_gaiadr4ecliptic","muse_gaiadr4eclipticxp"]:
    out["sibling_folders"][name]={d: sorted(glob.glob(str(ROOT/d/name/"*")))[:5] for d in ["code","work"]}
foot=pd.read_csv(ROOT/"work/muse_gaiadr4ecliptic/footprint_audit.csv")
meta=pd.read_csv(ROOT/"work/muse_gaiadr4ecliptic/roman_sample_meta.csv")
out["footprint_fields"]=foot["field"].tolist()
out["meta_fields"]=meta["field"].tolist()
out["sample_files"]={}
tot=0
import pyarrow.parquet as pq
for f in sorted(glob.glob(str(ROOT/"work/muse_gaiadr4ecliptic/roman/sample_*.parquet"))):
    pf=pq.ParquetFile(f); out["sample_files"][pathlib.Path(f).name]=int(pf.metadata.num_rows); tot+=pf.metadata.num_rows
out["sample_rows_total"]=tot
for prog in ["1020","1083"]:
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--program",prog],capture_output=True,text=True,cwd=str(ROOT))
    out[f"skydex_program_{prog}_rc"]=r.returncode
    out[f"skydex_program_{prog}_head"]=r.stdout[:4000]
    print(prog, r.returncode, r.stdout[:500], r.stderr[:200], flush=True)
(W/"audit.json").write_text(json.dumps(out,indent=1,default=str))
print(json.dumps({"sample_rows_total":tot,"nfields":len(out["footprint_fields"])},indent=1))
