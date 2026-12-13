import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); W=os.path.join(ROOT,"work/muse_lmcceph"); FIG=os.path.join(W,"fig"); os.makedirs(FIG,exist_ok=True)
C106_LO=-0.45; C106_HI=0.10; C129_LO=-0.28; C129_HI=0.06
tp=pd.read_parquet(os.path.join(W,"tierP_box.parquet"))
cmd=pd.read_csv(os.path.join(W,"cmd_counts_by_mag.csv"))
sat=pd.read_csv(os.path.join(W,"saturation_by_mag.csv"))
print("tierP rows",len(tp),"inStrip",int(tp.inStrip.sum()),"inRGB",int(tp.inRGB.sum()),flush=True)
# OGLE Cepheid common-matched points (position only; recomputed for overlay, periods not plotted/used)
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def sex2dec_hms(hms,dms):
    h,m,s=[float(x) for x in hms.split(":")]; ra=15*(h+m/60+s/3600)
    sign=-1 if dms.strip().startswith("-") else 1
    d,mm,ss=[float(x) for x in dms.replace("-","+").split(":")]; dec=sign*(d+mm/60+ss/3600)
    return ra,dec
def load_ogle(pat_files,ident_path):
    ident={}
    for line in open(ident_path):
        t=line.split()
        if len(t)>=5 and ":" in t[2] and ":" in t[3]:
            try: ident[t[0]]=(t[1],)+sex2dec_hms(t[2],t[3])
            except Exception: pass
    rows=[]
    for fp in pat_files:
        for line in open(fp):
            t=line.split()
            if len(t)<5 or t[0] not in ident: continue
            md,ra,dec=ident[t[0]]; rows.append(dict(name=t[0],ra=ra,dec=dec))
    return pd.DataFrame(rows)
EXT=os.path.join(ROOT,"work/lmcvar/ext/ogle4")
cepF=load_ogle([f"{EXT}/cep_cepF.dat"],f"{EXT}/cep_ident.dat").assign(grp="CEP-F")
cep1O=load_ogle([f"{EXT}/cep_cep1O.dat"],f"{EXT}/cep_ident.dat").assign(grp="CEP-1O")
t2=load_ogle([f"{EXT}/t2cep_t2cep.dat"],f"{EXT}/t2cep_ident.dat").assign(grp="T2CEP")
acF=load_ogle([f"{EXT}/acep_acepF.dat"],f"{EXT}/acep_ident.dat").assign(grp="ACEP-F")
ac1O=load_ogle([f"{EXT}/acep_acep1O.dat"],f"{EXT}/acep_ident.dat").assign(grp="ACEP-1O")
allg=pd.concat([cepF,cep1O,t2,acF,ac1O],ignore_index=True)
# match to TierS parent sky (bright end included) for CMD overlay at all mags
ts=pd.read_parquet(os.path.join(W,"tierS_box.parquet"))
tree=cKDTree(unit(ts.ra.values,ts.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
d,j=tree.query(unit(allg.ra.values,allg.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
pts=ts.iloc[j[ok]].copy(); pts["grp"]=allg.grp.values[ok]
print("OGLE Cep matched to TierS sky:",len(pts),pts.grp.value_counts().to_dict(),flush=True)
pts.to_parquet(os.path.join(W,"ogle_cep_tierS_points.parquet"))
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
rng=np.random.default_rng(20261212); idx=rng.choice(len(tp),min(250000,len(tp)),replace=False); s=tp.iloc[idx]
h,xe,ye,im=ax[0].hist2d(s.c106_158.values,s.m_f158.values,bins=[np.linspace(-1.4,1.6,61),np.linspace(17.8,23.2,55)],cmin=1,cmap="viridis")
ax[0].set_xlim(-1.4,1.6); ax[0].set_ylim(23.2,17.8)
ax[0].plot([C106_LO,C106_HI,C106_HI,C106_LO,C106_LO],[18,18,23,23,18],color="red",lw=1.6,label="frozen strip box")
ax[0].plot([0.15,0.70,0.70,0.15,0.15],[18,18,23,23,18],color="white",lw=1.0,ls="--",label="lmcrgb RGB box")
ax[0].set_xlabel("F106-F158 (1006 colour, mag)"); ax[0].set_ylabel("m_F158 (1006, mag)")
ax[0].set_title("Tier P unsaturated CMD (strip=red box)")
ax[0].legend(fontsize=7,loc="lower left")
fig.colorbar(im,ax=ax[0],label="sources per bin (sampled)")
# right: OGLE Cep points in TierS sky CMD (all mags, saturated bright end included as points only)
ax[1].scatter(s.c106_158.values,s.m_f158.values,s=1,alpha=0.25,c="lightgrey",label="Tier P sample")
cols={"CEP-F":"red","CEP-1O":"darkorange","T2CEP":"purple","ACEP-F":"blue","ACEP-1O":"cyan"}
for gname,cc in cols.items():
    gg=pts[pts.grp==gname]
    if len(gg): ax[1].scatter(gg.c106_158.values,gg.m_f158.values,s=14,alpha=0.85,c=cc,label="%s n=%d"%(gname,len(gg)))
ax[1].plot([C106_LO,C106_HI,C106_HI,C106_LO,C106_LO],[13,13,23,23,13],color="red",lw=1.4)
ax[1].set_xlim(-1.4,1.6); ax[1].set_ylim(23.2,13.0)
ax[1].set_xlabel("F106-F158"); ax[1].set_ylabel("m_F158"); ax[1].set_title("OGLE Cepheids matched to Tier S sky (CMD only, no periods)")
ax[1].legend(fontsize=7,loc="lower left",markerscale=1.5)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"cmd_overview.png"),dpi=130); plt.close(fig)
sv=sat[sat.variant=="common_valid"].copy()
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
ax[0].plot((sv.lo.values+sv.hi.values)/2,sv.frac_both_le02.values,marker="o",ms=3)
ax[0].axvline(18.0,color="red",ls="--",lw=1); ax[0].axvspan(14,18,color="red",alpha=0.08)
ax[0].set_xlabel("mean 1018 F146 mag bin centre"); ax[0].set_ylabel("fraction both epochs sat<=0.2")
ax[0].set_title("Measured saturation vs magnitude (common_valid)"); ax[0].set_ylim(-0.05,1.05); ax[0].grid(alpha=0.3)
ax[0].text(15.2,0.55,"classical Cepheids\nmostly here:\nsaturated",fontsize=8,color="red")
tp_c=cmd[cmd.tier=="P"].copy(); tp_c=tp_c[tp_c.n_parent>0]
ax[1].plot(tp_c.mag_lo.values+0.25,tp_c.frac_strip.values*100,marker="o",ms=3,label="Tier P strip-box fraction (%)")
cc=pd.read_csv(os.path.join(W,"control_counts.csv"))
for tier in ["P"]:
    g=cc[(cc.tier==tier)&cc.mag_lo.notna()]
    if len(g): ax[1].plot(g.mag_lo.values+0.5,100*g.n_shift_m030.values/g.n_parent.values,marker="s",ms=3,label="shift-0.30 (%)")
    if len(g): ax[1].plot(g.mag_lo.values+0.5,100*g.n_rgbbox.values/g.n_parent.values,marker="^",ms=3,label="RGB box (%)")
ax[1].set_xlabel("m_F158 bin centre"); ax[1].set_ylabel("Tier P fraction (%)")
ax[1].set_title("Strip fraction vs mag (Tier P) vs controls"); ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"saturation_overview.png"),dpi=130); plt.close(fig)
for f in ["cmd_overview.png","saturation_overview.png"]:
    fp=os.path.join(FIG,f); print(f,os.path.getsize(fp),flush=True)
print("DONE02 figs")
