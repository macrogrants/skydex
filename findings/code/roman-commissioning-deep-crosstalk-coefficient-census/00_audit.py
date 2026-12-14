import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, subprocess, sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_commissioningcrosstalk")+os.sep; os.makedirs(W,exist_ok=True)
out={}
out["crosstalk_folders_kurn"]=sorted(glob.glob(os.path.join(ROOT,"code","*crosstalk*"))+glob.glob(os.path.join(ROOT,"code","muse_*crosstalk*"))+glob.glob(os.path.join(ROOT,"work","muse_*crosstalk*"))+glob.glob(os.path.join(ROOT,"skydex","muse_*crosstalk*"))+glob.glob(os.path.join(ROOT,"work","*cross*"))+glob.glob(os.path.join(ROOT,"skydex","*cross*")))
out["own_folders_exist"]={d:os.path.isdir(os.path.join(ROOT,d)) for d in ["code/muse_commissioningcrosstalk","work/muse_commissioningcrosstalk","skydex/muse_commissioningcrosstalk"]}
out["plan_progress"]={p:os.path.exists(os.path.join(ROOT,p)) for p in ["PLAN_BACKGROUND.md","progress-muse.md","progress.md","AGENTS_COMMON.md"]}
for p in ["1049","1062","1084"]:
    f=os.path.join(ROOT,"data","index","exposures_%s.csv"%p)
    out["exposures_"+p]={"exists":os.path.exists(f)}
    if os.path.exists(f):
        import pandas as pd
        e=pd.read_csv(f); out["exposures_"+p].update(n=len(e),filters=e.filt.value_counts().to_dict(),quality=e.quality.value_counts().to_dict(),date_min=str(e.start.min()),date_max=str(e.start.max()))
hits=[]
for pat in ["work/skydex_index/*.txt","work/skydex_index/*.csv","work/skydex_index/*.md"]:
    for f in glob.glob(os.path.join(ROOT,pat)):
        try:
            txt=open(f,errors="ignore").read()
            if "crosstalk" in txt.lower(): hits.append(f)
        except Exception: pass
out["skydex_index_files_with_crosstalk"]=hits
out["skydex_repo_crosstalk_names"]=sorted(glob.glob(os.path.join(ROOT,"skydex_repo","findings","*cross*"))+glob.glob(os.path.join(ROOT,"skydex_repo","*cross*")))
for prog in ["1049","1062","1084","1061"]:
    try:
        r=subprocess.run([sys.executable,os.path.join(ROOT,"code","skydex","match.py"),"--program",prog],capture_output=True,text=True,timeout=120,cwd=ROOT)
        out["skydex_match_program_"+prog]={"rc":r.returncode,"stdout_tail":r.stdout[-2000:],"stderr_tail":r.stderr[-500:]}
    except Exception as e:
        out["skydex_match_program_"+prog]={"error":repr(e)}
json.dump(out,open(W+"audit.json","w"),indent=1)
print(json.dumps(out,indent=1)[:6000]); print("DONE audit")
