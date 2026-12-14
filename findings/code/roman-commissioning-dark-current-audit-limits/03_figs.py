import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import warnings; warnings.filterwarnings("ignore")
import csv, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
PROGS=["1049","1062","1084","1087","1054","1055"]
OUT="work/muse_darkcensus"; FIG="skydex/muse_darkcensus/roman-commissioning-dark-current-audit-limits/assets"
os.makedirs(FIG,exist_ok=True)
counts=[]
for r in csv.DictReader(open(OUT+"/audit2_counts.csv")): counts.append(r)
tot={r["prog"]:int(r["total_keys"]) for r in counts}
darkc={r["prog"]:int(r["dark_substring_keys"]) for r in counts}
# L2 distinct detector exposures by token class from audit_keys.csv
tokexp=collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(OUT+"/audit_keys.csv")):
    if r["level"]!="L2": continue
    t=r["token"].lower()
    cls="dark" if t=="dark" else ("prism" if t=="prism" else "filter")
    tokexp[r["prog"]][cls]+=int(r["nexposures"])
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
x=range(len(PROGS))
ax.bar(x,[tot[p] for p in PROGS],color="#2471a3")
ax.set_yscale("log"); ax.set_xticks(list(x)); ax.set_xticklabels(PROGS)
ax.set_xlabel("Roman program"); ax.set_ylabel("keys in release listing (log)")
ax.set_title("A: total keys per program, dark-substring keys = 0\nfor all six (annotated)",fontsize=10)
for i,p in enumerate(PROGS): ax.annotate("dark 0", (i,tot[p]), textcoords="offset points", xytext=(0,3), ha="center", fontsize=8, color="#c0392b")
ax=axes[1]
labels=["1025*","1039*","1051*"]+PROGS
vals=[1320,617,60]+[0]*6
cols=["#7d3c98"]*3+["#c0392b"]*6
ax.bar(range(len(vals)),vals,color=cols)
ax.set_xticks(range(len(vals))); ax.set_xticklabels(labels,fontsize=7)
ax.set_ylabel("distinct dark exposures (filename substring)")
ax.set_title("B: darks in dark programs (*), zero in targets",fontsize=10)
for i,v in enumerate(vals): ax.annotate(str(v),(i,v),textcoords="offset points",xytext=(0,3),ha="center",fontsize=8)
fig.tight_layout(); fig.savefig(FIG+"/fig_audit.png",dpi=170); plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
filt=[tokexp[p]["filter"] for p in PROGS]; prism=[tokexp[p]["prism"] for p in PROGS]; dark=[tokexp[p]["dark"] for p in PROGS]
ax.bar(PROGS,filt,color="#2471a3",label="filter tokens")
ax.bar(PROGS,prism,bottom=filt,color="#229954",label="prism token")
ax.bar(PROGS,dark,bottom=[a+b for a,b in zip(filt,prism)],color="#c0392b",label="dark token (=0)")
ax.legend(fontsize=8); ax.set_ylabel("distinct L2 detector exposures")
ax.set_title("A: L2 filename-token census per program",fontsize=10)
ax=axes[1]
import pandas as pd
d=pd.read_csv("work/transients/followup/third/roman_visit_index.csv",dtype=str)
s=d[d.prog.isin(PROGS)]
img=[]; spec=[]
for p in PROGS:
    sub=s[s.prog==p]
    img.append(int((sub.exposure_type=="WFI_IMAGE").sum())); spec.append(int((sub.exposure_type=="WFI_SPECTRAL").sum()))
ax.bar(PROGS,img,color="#2471a3",label="WFI_IMAGE")
ax.bar(PROGS,spec,bottom=img,color="#229954",label="WFI_SPECTRAL")
ax.annotate("dark type: 0 in all six",(0.5, max(img)*0.62),fontsize=9,color="#c0392b",ha="center")
ax.legend(fontsize=8); ax.set_ylabel("header-index rows")
ax.set_title("B: visit-index exposure_type census (2215 rows)",fontsize=10)
fig.tight_layout(); fig.savefig(FIG+"/fig_tokens.png",dpi=170); plt.close(fig)
print("FIGS DONE",os.listdir(FIG))
