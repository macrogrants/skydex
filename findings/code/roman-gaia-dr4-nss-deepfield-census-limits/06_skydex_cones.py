import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Skydex index cones (frozen criterion a): 2 arcsec on flagged (characterized+pointlike)
# Roman positions, plus positive control (mass-gap BH pair must hit).
import subprocess, pandas as pd, os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work/muse_gaia4nss")
M=pd.read_csv(os.path.join(WORK,"matches_all.csv"))
F=M[M.characterized&M.pointlike].copy()
F["flag_id"]=F["list"]+"_"+F["field"].astype(str)+"_"+F.source_id.astype(str)
F[["roman_ra","roman_dec","flag_id"]].to_csv(os.path.join(WORK,"flagged_positions.csv"),index=False)
print("flagged rows",len(F),"unique sources",F.source_id.nunique(),flush=True)
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_gaia4nss/flagged_positions.csv",
                  "--ra-col","roman_ra","--dec-col","roman_dec","--id-col","flag_id","--radius","2",
                  "--out","work/muse_gaia4nss/skydex_cones_flagged.csv"],cwd=ROOT,capture_output=True,text=True)
print(r.stdout[-2000:]); print(r.stderr[-1000:])
c=subprocess.run([".venv/bin/python","code/skydex/match.py","120.159656","-68.682173","2"],cwd=ROOT,capture_output=True,text=True)
print("CONTROL mass-gap cone:\n",c.stdout[-1200:])
# summarized hits
try:
    hits=pd.read_csv(os.path.join(WORK,"skydex_cones_flagged.csv"))
    print("hits rows",len(hits))
    if len(hits): print(hits.head(30).to_string())
    open(os.path.join(WORK,"skydex_cones_summary.txt"),"w").write("flagged_rows=%d\nunique_sources=%d\nhit_rows=%d\n"%(len(F),F.source_id.nunique(),len(hits)))
except Exception as e:
    print("no hits file / empty:",e)
    open(os.path.join(WORK,"skydex_cones_summary.txt"),"w").write("flagged_rows=%d\nunique_sources=%d\nhit_rows=0 (no output file)\n"%(len(F),F.source_id.nunique()))
