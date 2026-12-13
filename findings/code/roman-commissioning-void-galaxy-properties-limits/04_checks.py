import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Reconciliation + Skydex novelty re-check for muse_voidgal (RULES frozen 2026-12-13)."""
import subprocess, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
lines=[]
rec=pd.read_csv("work/muse_voidgal/reconciliation.csv")
exp={1049:(64073,11183,512,109),1062:(90041,15023,377,86),1084:(217586,11550,326,87)}
for _,r in rec.iterrows():
    e=exp[int(r.prog)]; ok=(int(r.n_parent),int(r.n_void_union),int(r.n_eligible),int(r.n_void_centres))==e
    lines.append(f"recon prog={int(r.prog)} parent={int(r.n_parent)} void_union={int(r.n_void_union)} eligible={int(r.n_eligible)} void_centres={int(r.n_void_centres)} expected={e} {'PASS' if ok else 'MISMATCH'} depth_lt2={int(r.depth_lt2)}")
print("\n".join(lines),flush=True)
# Skydex existing index (no rebuild): region centres, 600 arcsec cone
reg=pd.read_csv("work/muse_voids/regions_all.csv"); reg=reg[reg.limit=="full"]
hits=[]
for _,r in reg.iterrows():
    cmd=[".venv/bin/python","code/skydex/match.py",str(r.centre_ra),str(r.centre_dec),"600"]
    out=subprocess.run(cmd,capture_output=True,text=True)
    txt=(out.stdout+out.stderr).strip().replace("\n"," | ")[:400]
    hits.append(dict(prog=int(r.prog),region_id=int(r.region_id),centre_ra=float(r.centre_ra),centre_dec=float(r.centre_dec),match_output=txt))
    print("skydex",int(r.prog),int(r.region_id),txt[:200],flush=True)
pd.DataFrame(hits).to_csv("work/muse_voidgal/skydex_region_matches.csv",index=False)
open("work/muse_voidgal/checks.txt","w").write("\n".join(lines)+"\n\nSkydex region-centre cones (600 arcsec, existing index, no rebuild): see skydex_region_matches.csv\n")
print("DONE 04")
