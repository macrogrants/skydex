import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Skydex cones (frozen criterion): 2 arcsec on characterized+point-like Roman positions.
# Positive control: mass-gap BH pair (120.159656,-68.682173) must hit.
# Also dedupe vs muse_gaia4nss matched source_ids (disjoint footprints expected).
import subprocess, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work/muse_kepnss4")
M=pd.read_csv(os.path.join(WORK,"matches_all.csv"))
F=M[M.characterized&M.pointlike].copy()
F["flag_id"]=F["list"]+"_"+F.source_id.astype(str)
F[["roman_ra","roman_dec","flag_id"]].to_csv(os.path.join(WORK,"flagged_positions.csv"),index=False)
print("flagged rows",len(F),"unique",F.source_id.nunique(),flush=True)
try:
    prior=pd.read_csv(os.path.join(ROOT,"work/muse_gaia4nss/matches_all.csv"))
    ov=sorted(set(F.source_id)&set(prior.source_id))
    print("overlap vs gaia4nss matched source_ids:",ov,flush=True)
    open(os.path.join(WORK,"dedupe_gaia4nss.txt"),"w").write("overlap_source_ids=%s\n"%ov)
except Exception as e:
    print("dedupe read failed",e)
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_kepnss4/flagged_positions.csv",
                  "--ra-col","roman_ra","--dec-col","roman_dec","--id-col","flag_id","--radius","2",
                  "--out","work/muse_kepnss4/skydex_cones_flagged.csv"],cwd=ROOT,capture_output=True,text=True)
print(r.stdout[-2500:]); print(r.stderr[-800:])
c=subprocess.run([".venv/bin/python","code/skydex/match.py","120.159656","-68.682173","2"],cwd=ROOT,capture_output=True,text=True)
print("CONTROL mass-gap cone:\n",c.stdout[-1000:])
lines=["flagged_rows=%d"%len(F),"unique_sources=%d"%F.source_id.nunique()]
try:
    hits=pd.read_csv(os.path.join(WORK,"skydex_cones_flagged.csv"))
    lines.append("hit_rows=%d"%len(hits))
    if len(hits): lines.append(hits.to_string(index=False))
    print("hits rows",len(hits)); print(hits.head(40).to_string() if len(hits) else "none")
except Exception as e:
    lines.append("hit_rows=0 (no output file: %s)"%e)
open(os.path.join(WORK,"skydex_cones_summary.txt"),"w").write("\n".join(lines)+"\n")
print("DONE")
