import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_gaiadr4kepqso"); FIG=os.path.join(OUT,"figs"); os.makedirs(FIG,exist_ok=True)
A=pd.read_csv(os.path.join(OUT,"matched_all.csv"),dtype={"source_id":str})
def load(fn):
    p=os.path.join(OUT,fn)
    if not os.path.exists(p) or os.path.getsize(p)<=1: return pd.DataFrame()
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return pd.DataFrame()
P=load("headline_pool_pre.csv"); U=load("unknowns_final.csv")
pool_ids=set(P.source_id.astype(str)) if len(P) else set(); unk_ids=set(U.source_id.astype(str)) if len(U) else set()
if len(A)==0:
    for fn in ("fig_sky.png","fig_pmplane.png","fig_gvf146.png"):
        fig,ax=plt.subplots(figsize=(7,4)); ax.axis("off")
        ax.text(0.5,0.5,"NOT CHECKED: ESA Gaia TAP unavailable\n(no DSC cone counts; see RULES Amendment A2)",ha="center",va="center",fontsize=11)
        fig.savefig(os.path.join(FIG,fn),dpi=72); plt.close(fig)
        print(fn,os.path.getsize(os.path.join(FIG,fn)),"bytes (NOT CHECKED placeholder)")
    print("DONE04 (NOT CHECKED path)"); raise SystemExit(0)
def samp(d,n=5000):
    return d.sample(n=min(n,len(d)),random_state=7) if len(d)>n else d
def truth(s):
    return s.astype(str).isin(["True","true","1","1.0"]) if s.dtype!=bool else s
# fig1 sky
fig,ax=plt.subplots(figsize=(9,4.6))
d90=A[truth(A.DQ90)]
ax.scatter(samp(d90[~truth(d90.matched_1)],3000).ra_prop,samp(d90[~truth(d90.matched_1)],3000).dec_prop,s=5,marker="x",alpha=0.45,label="DQ90 no Roman<=1as")
mm=d90[truth(d90.matched_1)&~d90.source_id.isin(pool_ids)]
ax.scatter(samp(mm,3000).ra_prop,samp(mm,3000).dec_prop,s=8,alpha=0.65,label="DQ90 Roman matched")
if len(P): ax.scatter(P.ra_prop,P.dec_prop,s=60,facecolors="none",edgecolors="red",linewidths=1.1,label="headline pool pre-disposition")
if len(U): ax.scatter(U.ra_prop,U.dec_prop,s=120,marker="*",edgecolors="red",facecolors="yellow",label="UNKNOWN final")
ax.set_title("Kepler tile: DR4 DSC DQ90 n=%d matched=%d pool=%d unknown=%d"%(len(d90),int(truth(d90.matched_1).sum()),len(P),len(U)),fontsize=10)
ax.set_xlabel("RA deg"); ax.set_ylabel("Dec deg"); ax.tick_params(labelsize=8); ax.legend(fontsize=7,markerscale=1.4)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_sky.png"),dpi=58); plt.close(fig)
# fig2 PM plane
fig,ax=plt.subplots(figsize=(7,5))
d=d90.dropna(subset=["pmra","pmdec"]).copy()
d=d[(d.pmra.abs()<=12)&(d.pmdec.abs()<=12)]
for tier,col in (("PM-XGAL","tab:blue"),("PM-MOVING","tab:orange")):
    s=samp(d[d.pm_tier==tier],4000)
    if len(s): ax.scatter(s.pmra,s.pmdec,s=10,alpha=0.55,label="%s n=%d"%(tier,int((d90.pm_tier==tier).sum())))
ax.axhline(0,color="k",lw=1); ax.axvline(0,color="k",lw=1)
ax.scatter([0],[0],marker="+",s=220,color="red",linewidths=1.6,label="zero PM")
pp=P[(P.pmra.abs()<=12)&(P.pmdec.abs()<=12)] if len(P) else P
if len(pp): ax.scatter(pp.pmra,pp.pmdec,s=90,marker="*",edgecolors="red",facecolors="yellow",label="headline pool")
ax.set_xlim(-12,12); ax.set_ylim(-12,12)
ax.set_xlabel("pmra mas/yr"); ax.set_ylabel("pmdec mas/yr"); ax.set_title("Gaia DR4 PM plane, Kepler-tile DQ90 (clipped +-12)"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_pmplane.png"),dpi=72); plt.close(fig)
# fig3 G vs F146 photometric cross-check
fig,ax=plt.subplots(figsize=(7,5))
d=d90[truth(d90.roman_point)].dropna(subset=["phot_g_mean_mag","m_f146"])
ax.scatter(samp(d).phot_g_mean_mag,samp(d).m_f146,s=10,alpha=0.6,label="DQ90 ROMAN-POINT matched")
pp=P if len(P) else P
if len(pp): ax.scatter(pp.phot_g_mean_mag,pp.m_f146,s=110,marker="*",edgecolors="red",facecolors="yellow",label="headline pool")
if len(U): ax.scatter(U.phot_g_mean_mag,U.m_f146,s=170,facecolors="none",edgecolors="red",linewidths=1.4,label="UNKNOWN final")
ax.invert_yaxis(); ax.set_xlabel("Gaia G mag"); ax.set_ylabel("Roman F146 AB (1087 master)")
ax.set_title("Photometric cross-check: Gaia G vs Roman F146"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_gvf146.png"),dpi=72); plt.close(fig)
from PIL import Image
for fn in sorted(os.listdir(FIG)):
    p=os.path.join(FIG,fn); im=Image.open(p).convert("L"); arr=np.asarray(im)
    print(fn,os.path.getsize(p),"bytes std=%.2f uniq=%d"%(float(arr.std()),len(np.unique(arr[::7,::7]))))
    if os.path.getsize(p)>150*1024: print("WARNING >150KB",fn)
print("DONE04")
