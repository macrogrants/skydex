import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, pathlib, subprocess
OUT=pathlib.Path("work/muse_gaiadr41007xp")
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
sets={
 "claimed_nonoverlap":U[U.claimed_unusual&(~U.overlap_any_prior)],
 "strongHR_nonoverlap":U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)],
}
try:
    PX=pd.read_csv(OUT/"pixel_verdicts.csv"); sets["pixel_pass"]=PX[PX.pixel_pass==True]
except Exception: pass
for name,df in sets.items():
    if not len(df): print(name,"empty",flush=True); continue
    q=df[["ra","dec"]].copy(); q["sid"]=df.gaia_source_id.astype(str) if "gaia_source_id" in df else name
    q.to_csv(OUT/f"skydex_query_{name}.csv",index=False)
    try:
        r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",str(OUT/f"skydex_query_{name}.csv"),"--ra-col","ra","--dec-col","dec","--id-col","sid","--radius","2","--out",str(OUT/f"skydex_matches_{name}.csv")],capture_output=True,text=True,timeout=600)
        print(name,len(df),"rc",r.returncode,r.stdout[-500:],r.stderr[-500:],flush=True)
        (OUT/f"skydex_log_{name}.txt").write_text(r.stdout[-2000:]+"\n"+r.stderr[-2000:]+f"\nrc={r.returncode}\n")
    except Exception as e:
        print(name,"SKYDEX_NOT_CHECKED",e,flush=True); (OUT/f"skydex_log_{name}.txt").write_text(f"SKYDEX_NOT_CHECKED {e}\n")
print("done")
