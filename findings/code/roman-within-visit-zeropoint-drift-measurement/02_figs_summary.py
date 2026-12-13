import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="work/muse_zpdrift/results"; FIG="work/muse_zpdrift/figs"; os.makedirs(FIG,exist_ok=True)
cells=pd.read_csv(R+"/pooled_cells.csv"); ser=pd.read_csv(R+"/series.csv"); pooled=pd.read_csv(R+"/pooled_series.csv")
try: swap=pd.read_csv(R+"/detector_swap.csv")
except Exception: swap=pd.DataFrame()
# Fig1 pooled offset vs time per program
fig,axes=plt.subplots(3,1,figsize=(9,7),sharex=False)
filts=sorted(cells.filt.unique().tolist()); cmap={f:plt.cm.tab10(i%10) for i,f in enumerate(filts)}
for ax,prog in zip(axes,["1049","1062","1084"]):
    sub=cells[cells.prog.astype(str)==prog]
    prow=pooled[pooled.prog.astype(str)==prog]
    for (ep,f),g in sub.groupby(["epoch","filt"]):
        g=g.sort_values("mjd"); x=(g.mjd.values-g.mjd.values.min())*24
        ax.plot(x,g.offset.values,"-",lw=0.7,alpha=0.55,color=cmap.get(str(f),"k"))
        ax.scatter(x,g.offset.values,s=10,color=cmap.get(str(f),"k"),alpha=0.8)
        pr=prow[(prow.epoch==ep)&(prow.filt==f)]
        if len(pr) and np.isfinite(pr.slope_mag_per_h.iloc[0]):
            xx=np.array([0,pr.span_h.iloc[0]]); ax.plot(xx,xx*pr.slope_mag_per_h.iloc[0],color=cmap.get(str(f),"k"),lw=1.6,alpha=0.9)
    ax.axhline(0,color="k",lw=0.8); ax.set_ylabel("pooled offset (mag)"); ax.set_xlabel("hours since first exposure in (epoch,filter)"); ax.grid(alpha=0.3)
    ax.set_title(f"Program {prog} pooled per-exposure offsets (lines=series, thick=slope fit; colour=filter)")
fig.suptitle("Within-visit pooled zeropoint offsets vs time")
fig.tight_layout(); fig.savefig(FIG+"/fig_pooled_offsets.png",dpi=82); plt.close(fig)
# Fig2 amplitudes
meas=ser[ser.measurable==True].copy()
fig,axes=plt.subplots(2,1,figsize=(9,6.5))
ax=axes[0]
groups=sorted(meas.groupby(["prog","filt"]).groups.keys())
for i,(prog,f) in enumerate(groups):
    g=meas[(meas.prog==prog)&(meas.filt==f)]
    fl=g[g.flagged==True]; un=g[g.flagged!=True]
    ax.scatter(un.det.values+i*0.0,un.amplitude_mag.values,s=16,alpha=0.7,edgecolors="k",linewidths=0.3,label="measurable" if i==0 else "")
    if len(fl): ax.scatter(fl.det.values,fl.amplitude_mag.values,s=70,marker="^",color="red",edgecolors="k",label="flagged (all rules)" if i==0 else "")
    ax.text(i*18+9.5,0.055,f"{prog}/{f}\nn={len(g)}",ha="center",va="bottom",fontsize=6.5,rotation=90)
ax.axhline(0,color="k",lw=0.8); ax.axhline(0.02,color="r",ls="--",lw=0.9); ax.axhline(-0.02,color="r",ls="--",lw=0.9)
# x axis is detector repeated per group: offset groups by shifting det by group*19 for readability
ax.clear()
for i,(prog,f) in enumerate(groups):
    g=meas[(meas.prog==prog)&(meas.filt==f)]; off=i*19
    un=g[g.flagged!=True]; fl=g[g.flagged==True]
    ax.scatter(un.det.values+off,un.amplitude_mag.values,s=16,alpha=0.7,edgecolors="k",linewidths=0.3)
    if len(fl): ax.scatter(fl.det.values+off,fl.amplitude_mag.values,s=80,marker="^",color="red",edgecolors="k")
    ax.text(off+9,ax.get_ylim()[1]*0.92 if ax.get_ylim()[1]>0 else 0.05,"",ha="center")
ax.axhline(0,color="k",lw=0.8); ax.axhline(0.02,color="r",ls="--",lw=0.9); ax.axhline(-0.02,color="r",ls="--",lw=0.9)
ax.set_ylabel("drift amplitude (mag)"); ax.set_title("Per-detector drift amplitude = slope x span (red dashed: 0.02 mag)")
ax.set_xlabel("program/filter group (each band: detectors 1-18)")
ax.set_xticks([i*19+9 for i in range(len(groups))]); ax.set_xticklabels([f"{p}/{f}" for p,f in groups],rotation=45,ha="right",fontsize=7); ax.grid(alpha=0.3)
# panel B: amp vs slope_se limit style: |amp| distribution by prog
ax=axes[1]
for prog,g in meas.groupby("prog"):
    y=np.sort(np.abs(g.amplitude_mag.values)); x=np.linspace(0,1,len(y))
    ax.plot(x,y,label=f"{prog} (n={len(g)}, max={y.max() if len(y) else np.nan:.3f})")
ax.axhline(0.02,color="r",ls="--"); ax.set_xlabel("rank fraction of measurable detector series"); ax.set_ylabel("|amplitude| (mag)")
ax.set_title("Sorted |amplitude| per program (limits envelope)"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(FIG+"/fig_amplitudes.png",dpi=82); plt.close(fig)
# tables bundle
lines=[]
s=open(R+"/summary.txt").read(); lines.append("### summary.txt\n"+s)
lines.append("### series.csv (measurable + flagged only, sorted by prog/epoch/filt/det)\n"+meas.sort_values(["prog","epoch","filt","det"]).to_string(index=False))
lines.append("### pooled_series.csv\n"+pooled.to_string(index=False))
if len(swap): lines.append("### detector_swap.csv\n"+swap.to_string(index=False))
try:
    col=pd.read_csv(R+"/colour_series.csv"); cm=col[col.measurable==True]
    lines.append("### colour_series.csv (measurable only)\n"+cm.to_string(index=False))
except Exception as e: lines.append(f"colour_series unavailable {e}")
try: lines.append("### planted.json\n"+open(R+"/planted.json").read())
except Exception: pass
lines.append("### per-program x filter limit envelope (measurable detector series)\n"+meas.groupby(["prog","filt"]).agg(n=("amplitude_mag","size"),med_abs_amp=("amplitude_mag",lambda x: x.abs().median()),p90_abs_amp=("amplitude_mag",lambda x: x.abs().quantile(0.9)),max_abs_amp=("amplitude_mag",lambda x: x.abs().max()),med_span_h=("span_h","median"),med_slope_se=("slope_se","median")).round(5).to_string())
open("work/muse_zpdrift/tables.txt","w").write("\n".join(lines)+"\n")
for f in ["fig_pooled_offsets.png","fig_amplitudes.png","tables.txt"]:
    p=(FIG+"/"+f) if f.endswith("png") else ("work/muse_zpdrift/"+f); print(f,os.path.getsize(p))
print("measurable",len(meas),"flagged",int((meas.flagged==True).sum()))
