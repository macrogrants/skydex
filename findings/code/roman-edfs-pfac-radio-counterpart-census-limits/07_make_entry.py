import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import json, subprocess, sys, re, shutil
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="work/muse_radiocounter"; ID="roman-edfs-pfac-radio-counterpart-census-limits"
SD=f"skydex/muse_radiocounter/{ID}"; os.makedirs(SD,exist_ok=True)
S=json.load(open(f"{OUT}/04_summary.json")); C25=json.load(open(f"{OUT}/02_clean_summary.json"))
lines=[]
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); lines.append(s)
try:
    BC=pd.read_csv(f"{OUT}/bright_classification.csv")
    BC[["roman_ra","roman_dec"]].assign(id=BC.radio_id).to_csv(f"{OUT}/bright_pos.csv",index=False)
    r=subprocess.run([sys.executable,"code/skydex/match.py","--csv",f"{OUT}/bright_pos.csv","--ra-col","roman_ra","--dec-col","roman_dec","--id-col","id","--radius","10","--out",f"{OUT}/skydex_match.csv"],capture_output=True,text=True,timeout=180)
    open(f"{OUT}/skydex_match_log.txt","w").write(r.stdout+"\n"+r.stderr)
    say("skydex match bright:", (r.stdout.strip().splitlines() or [""])[0])
except Exception as e:
    say("skydex match FAILED",repr(e)[:200])
for prog in ["1062","1084"]:
    say(f"=== {prog} area {C25[prog]['area_deg2']:.3f} deg2 cells {C25[prog]['n_cells']}")
    O=pd.read_csv(f"{OUT}/match_all_{prog}.csv"); bins=[0,1,2,3,5,10,20]
    for sh in range(9):
        sub=O[(O["shift"]==sh)&(O.in_footprint)]; h,_=np.histogram(sub.sep_nearest,bins=bins)
        say(f" shift{sh} n={len(sub)} hist {h.tolist()}")
    for k,v in S[prog]["radio_start"].items(): say(" radio-start",k,v)
    rr=list(S[prog]["roman_start"].values())[0]
    say(" roman mag",rr["mag"]); say(" roman colour",rr["colour"],"nan",rr["colour_n_nan"]); say(" extended",rr["extended"])
    say(" n_f158_denom",S[prog]["n_f158_denom"])
fig,axes=plt.subplots(1,2,figsize=(10,4))
for ax,prog in zip(axes,["1084","1062"]):
    O=pd.read_csv(f"{OUT}/match_all_{prog}.csv"); bins=[0,1,2,3,5,10,20]
    def hist(sh,O=O,bins=bins):
        sub=O[(O["shift"]==sh)&(O.in_footprint)]; h,_=np.histogram(sub.sep_nearest,bins=bins); return h
    real=hist(0); shs=np.array([hist(s) for s in range(1,9)]); sm=shs.mean(axis=0); se=shs.std(axis=0)
    x=np.arange(len(bins)-1); w=0.38
    ax.bar(x-w/2,real,w,label="real"); ax.bar(x+w/2,sm,w,yerr=se,capsize=3,label="shifted mean+-sd (8)")
    ax.set_xticks(x); ax.set_xticklabels([f"{bins[i]}-{bins[i+1]}" for i in range(len(bins)-1)])
    ax.set_xlabel("sep to nearest dedup Roman source (arcsec)"); ax.set_ylabel("count"); ax.set_title(f"{prog} radio sources"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_sep_hist.png",dpi=110); plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
for ax,prog in zip(axes,["1062","1084"]):
    rr=list(S[prog]["roman_start"].values())[0]; mag=rr["mag"]; labels=list(mag.keys())
    real=[mag[k]["frac_real"]*100 for k in labels]; shm=[mag[k]["shifted_mean"]/mag[k]["n"]*100 if mag[k]["n"] else 0 for k in labels]
    x=np.arange(len(labels)); w=0.38
    ax.bar(x-w/2,real,w,label="real %"); ax.bar(x+w/2,shm,w,label="shifted mean %")
    ax.set_xticks(x); ax.set_xticklabels(labels,rotation=30,ha="right",fontsize=8); ax.set_xlabel("F158 AB mag bin"); ax.set_title(f"{prog} Roman F158"); ax.legend(fontsize=8)
axes[0].set_ylabel("radio-matched fraction (%)")
fig.suptitle("Roman-start counterpart fraction vs F158 magnitude (primary radius)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig_frac_mag.png",dpi=110); plt.close(fig)
say("figs",os.path.getsize(f"{OUT}/fig_sep_hist.png"),os.path.getsize(f"{OUT}/fig_frac_mag.png"))
BC=pd.read_csv(f"{OUT}/bright_classification.csv")
def disp(r):
    if str(r.class_frozen)=="uncatalogued": return "uncatalogued (no SIMBAD/NED object in cone)"
    sim=str(r.simbad_cone)
    if "(Rad," in sim: return "known radio source (SIMBAD Rad nearest)"
    if "(BLL," in sim or "QSO" in str(r.ned_cone)[:200]: return "known AGN/QSO-like"
    if "(X," in sim: return "SIMBAD X-ray source nearest"
    if "(rG," in sim or "(G," in str(r.ned_cone) or "galaxy-host" in str(r.class_frozen): return "galaxy host"
    return "catalogued IR/radio object (NED WISEA/SUMSS/4C etc)"
BC["disposition"]=BC.apply(disp,axis=1); BC.to_csv(f"{OUT}/bright_classification.csv",index=False)
say("bright dispositions")
for (p,d),g in BC.groupby(["prog","disposition"]): say(p,d,len(g))
PX=pd.read_csv(f"{OUT}/pixel_checks.csv") if os.path.exists(f"{OUT}/pixel_checks.csv") else pd.DataFrame()
say("pixel checks"); say(PX.to_string() if len(PX) else "none")
open(f"{OUT}/summary.txt","w").write("\n".join(lines))
T=[]
T.append("### 04_summary.json\n"+json.dumps(S,indent=1))
T.append("### bright_classification.csv\n"+BC.to_csv(index=False))
T.append("### pixel_checks.csv\n"+(PX.to_csv(index=False) if len(PX) else "none\n"))
T.append("### 02_clean_summary.json\n"+json.dumps(C25,indent=1))
T.append("### fetch/canary logs: 00_canary_log.txt 00b_canary_log.txt 01_log.txt 01b_log.txt 05_log.txt 06_log.txt (work outputs)\n")
open(f"{SD}/tables.txt","w").write("\n".join(T))
shutil.copy(f"{OUT}/fig_sep_hist.png",f"{SD}/fig_sep_hist.png"); shutil.copy(f"{OUT}/fig_frac_mag.png",f"{SD}/fig_frac_mag.png")
entry=open(f"{OUT}/entry_template.md").read()
open(f"{SD}/{ID}.md","w").write(entry)
say("entry written",ID,os.path.getsize(f"{SD}/{ID}.md"))
