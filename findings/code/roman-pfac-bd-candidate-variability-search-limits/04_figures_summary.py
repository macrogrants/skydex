import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="."; DV=f"{ROOT}/work/muse_deepvar/results"; OUT=f"{ROOT}/work/muse_bddvar/results"; FIG=f"{ROOT}/work/muse_bddvar/figs"
os.makedirs(FIG,exist_ok=True)
loc=pd.read_csv(f"{OUT}/locus_colours.csv"); loc["c087_106"]=loc.m_f087-loc.m_f106
bd=pd.read_csv(f"{OUT}/bd_candidates.csv"); ctl=pd.read_csv(f"{OUT}/controls.csv"); adj=pd.read_csv(f"{OUT}/box_adjacent.csv")
res=pd.read_csv(f"{OUT}/screen_all.csv"); inj=pd.read_csv(f"{OUT}/injections_subset.csv")
# Fig1 locus
fig,ax=plt.subplots(figsize=(6.4,4.6))
ax.scatter(loc.c087_184,loc.c087_106,s=4,c="0.75",label=f"deepvar sample ({len(loc)})")
ax.scatter(ctl.c087_184,ctl.c087_106,s=22,c="#257de0",label=f"red-shoulder controls ({len(ctl)})")
ax.scatter(bd.c087_184,bd.c087_106,s=42,c="#d23b2e",edgecolors="k",linewidths=0.4,label=f"BD box ({len(bd)})")
ax.scatter(adj.c087_184,adj.c087_106,s=70,marker="x",c="k",label="box-adjacent artefact rid61772")
ax.axvline(1.5,color="#d23b2e",ls="--",lw=1); ax.axhline(0.8,color="#d23b2e",ls="--",lw=1)
ax.set_xlabel("F087-F184 (mag)"); ax.set_ylabel("F087-F106 (mag)")
ax.set_title("PFAC deepvar colour locus and frozen BD box"); ax.legend(fontsize=7,frameon=False); ax.set_xlim(-0.6,2.8); ax.set_ylim(-0.4,2.0)
ax.annotate("rid61772 at (4.61, 4.53): off scale", xy=(2.75,1.9), fontsize=7, ha="right")
fig.tight_layout(); fig.savefig(f"{FIG}/locus_colours.png",dpi=110); plt.close(fig)
# Fig2 screen plane
fig,ax=plt.subplots(figsize=(6.4,4.6))
for grp,col,lab in [("CTL","#257de0","controls (40)"),("BD","#d23b2e","BD candidates (12)"),("ADJ61772","k","rid61772 (artefact)")]:
    d=res[res.group==grp]; ax.scatter(d.power,d.amp,s=34,c=col,label=lab,edgecolors="k",linewidths=0.3)
ax.axhline(0.15,color="#d23b2e",ls="--",lw=1); ax.axvline(0.30,color="#d23b2e",ls="--",lw=1)
ax.set_xlim(0,0.55); ax.set_ylim(0,0.20); ax.set_yscale("symlog",linthresh=0.005)
ax.set_xlabel("Lomb-Scargle power (best)"); ax.set_ylabel("semi-amplitude A (fractional, symlog)")
ax.set_title("Frozen LS screen: BD candidates vs red-shoulder controls (0 passes)"); ax.legend(fontsize=8,frameon=False)
fig.tight_layout(); fig.savefig(f"{FIG}/screen_plane.png",dpi=110); plt.close(fig)
# Fig3 injections
fig,axes=plt.subplots(1,2,figsize=(6.8,3.8))
sine=inj[inj.type=="sine"]
for ax,(P,lab) in zip(axes,[(0.5,"P=0.5 d"),(3.5,"P=3.5 d")]):
    pass
ax=axes[0]
for grp,col in [("BD","#d23b2e"),("CTL","#257de0")]:
    d=sine[sine.group==grp].groupby("A_inj")["screen_pass"].mean()
    ax.plot(d.index*100,d.values*100,"o-",color=col,label=grp)
ax.set_xlabel("injected semi-amplitude (%)"); ax.set_ylabel("screen pass fraction (%)"); ax.set_title("Sine injections, all P pooled"); ax.legend(); ax.set_ylim(-5,105); ax.grid(alpha=0.3)
ax=axes[1]
ecl=inj[inj.type=="eclipse"]
for grp,col in [("BD","#d23b2e"),("CTL","#257de0")]:
    d=ecl[ecl.group==grp].groupby("A_inj")["screen_pass"].mean()
    ax.plot(d.index*100,d.values*100,"o-",color=col,label=grp)
ax.set_xlabel("injected eclipse depth (%)"); ax.set_ylabel("screen pass fraction (%)"); ax.set_title("Box eclipses P=3.5 d (never at right P)"); ax.legend(); ax.set_ylim(-5,105); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{FIG}/injection_recovery.png",dpi=110); plt.close(fig)
# Fig4 diagnostics: 72523 per-cell medians + 100020 folded
lc=pd.read_parquet(f"{DV}/lightcurves.parquet")
fig,axes=plt.subplots(1,2,figsize=(6.8,3.8))
g=lc[lc.rid==72523].copy()
med=g.groupby("filt")["flux"].transform("median"); g["y"]=g.flux.values/med.values-1
cells=g.groupby(["date","filt"])["y"].median().reset_index()
for f,cc in cells.groupby("filt"):
    axes[0].scatter(cc.date,cc.y,s=18,label=f)
axes[0].axhline(0,color="k",lw=0.7); axes[0].set_title("rid72523 per-date/filter medians\nwild cell 2026-12-06/F087 -0.78 (n=3)",fontsize=9)
axes[0].tick_params(axis="x",rotation=45,labelsize=6); axes[0].legend(fontsize=6)
g=lc[lc.rid==100020].copy(); med=g.groupby("filt")["flux"].transform("median"); g["y"]=g.flux.values/med.values-1
P=float(res[res.rid==100020].P_best.iloc[0]); g["ph"]=(g.mjd.values/P)%1
axes[1].scatter(g.ph,g.y,s=6,alpha=0.6); axes[1].set_title(f"rid100020 folded P={P:.2f} d\npower 0.38, A=0.014: no waveform",fontsize=9); axes[1].set_xlabel("phase"); axes[1].set_ylabel("y")
fig.tight_layout(); fig.savefig(f"{FIG}/diagnostics.png",dpi=110); plt.close(fig)
# summary
lines=[]
def say(s): print(s); lines.append(str(s))
say("muse_bddvar summary (2026-12-13)")
say(f"BD box: {len(bd)} candidates; controls red shoulder: {len(ctl)}; box-adjacent artefact: {len(adj)} (rid {adj.rid.tolist()})")
for grp in ["BD","CTL","ADJ61772"]:
    d=res[res.group==grp]
    say(f"{grp}: n={len(d)} screen_pass={int(d.screen_pass.sum())} maxpower={d.power.max():.3f} maxamp={d.amp.max():.4f} ep_filt_pass(>=1)={int((d.ep_nfilt_pass>=1).sum())}")
scr=pd.read_csv(f"{OUT}/scrambles.csv")
for grp,gg in scr.groupby("group"):
    say(f"scrambles {grp}: {len(gg)} trials passes={int(gg.screen_pass.sum())} maxpower={gg.power.max():.3f}")
say("injections subset (BD n=12, CTL n=40):")
say(inj.groupby(["group","type","P_inj","A_inj"]).agg(n=("screen_pass","size"),passfrac=("screen_pass","mean"),prec=("period_recovered","mean"),harm=("harmonic_recovered","mean")).to_string())
say("limits: 0/12 BD pass; sine A>=0.20 recovery BD 12/12 at P=0.5,3.5,20 d -> 95% fraction limit <3.0/12 = 25% (weak, small N); eclipse depth0.5 BD recovery 0.25 -> no useful limit (<100%)")
say("pixel/latent triggers: none fired (0 primary passers; secondary >=2-filter passers: BD-excluded ADJ rid61772 only; BD rid72523 epoch pass in F087 only, single wild cell 2026-12-06/F087 -0.78 n=3, all other cells ~0.00)")
open(f"{OUT}/summary.txt","w").write("\n".join(lines))
print("DONE")
