import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="work/muse_zpconsist/results"
c=pd.read_csv(R+"/cells.csv"); s=pd.read_csv(R+"/secondary.csv"); e=pd.read_csv(R+"/epoch_cells.csv")
os.makedirs("work/muse_zpconsist/figs",exist_ok=True)
meas=c[c.measurable==True]
# Fig1 two panels
fig,axes=plt.subplots(2,1,figsize=(9,6.5))
for ax,pairs,lab in [(axes[0],["f062-f158"],"F062-F158 pairs (locus MAD ~0.74 mag)"),(axes[1],["f087-f158","f106-f158","f129-f158","f184-f158"],"Other pairs vs F158")]:
    sub=c[c.pair.isin(pairs)]
    xs=[]; ys=[]; es=[]; cols=[]
    colmap={"1049":"tab:blue","1062":"tab:orange","1084":"tab:green"}
    for _,r in sub.iterrows():
        xs.append(int(r.det)); ys.append(r.offset); es.append(r.se); cols.append(colmap[str(r.prog)])
    ax.errorbar(xs,ys,yerr=es,fmt="none",ecolor="0.7",elinewidth=0.7)
    ax.scatter(xs,ys,c=cols,s=28,edgecolors="k",linewidths=0.3,zorder=3)
    ax.axhline(0,color="k",lw=0.8); ax.axhline(0.02,color="r",ls="--",lw=0.8); ax.axhline(-0.02,color="r",ls="--",lw=0.8)
    ax.set_title(lab); ax.set_xlabel("Detector"); ax.set_ylabel("Cell offset (mag)"); ax.set_xticks(range(1,19)); ax.grid(alpha=0.3)
fig.suptitle("Per-detector colour-cell offsets (epoch-demeaned median vs field), 0.02 mag frozen flag in red")
fig.tight_layout(); fig.savefig("work/muse_zpconsist/figs/cell_offsets.png",dpi=130); plt.close(fig)
# Fig2 secondary strip
fig,ax=plt.subplots(figsize=(9,4.2))
sm=s[s.measurable==True].copy(); sm["filt2"]=sm["prog"].astype(str)+"/"+sm["filt"]
groups=sorted(sm["filt2"].unique().tolist())
for i,g in enumerate(groups):
    sub=sm[sm["filt2"]==g]
    ax.scatter(sub["det"]+ (i%3-1)*0.12, sub["offset"], s=22, edgecolors="k", linewidths=0.3)
    ax.text(i,0.024,g,rotation=90,va="bottom",ha="center",fontsize=7)
ax.axhline(0,color="k"); ax.axhline(0.02,color="r",ls="--"); ax.axhline(-0.02,color="r",ls="--")
ax.set_xlabel("Detector (jittered by prog/filt group index offset)"); ax.set_ylabel("Same-star single-filter offset (mag)")
ax.set_title("Secondary same-star per-filter detector offsets: measurable cells, none beyond 0.02 mag")
ax.set_xticks(range(1,19)); ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig("work/muse_zpconsist/figs/secondary_offsets.png",dpi=130); plt.close(fig)
# summary tables
lines=[]
lines.append("PER-PAIR CELL SUMMARY (measurable=all 180 cells; min n frozen 50 star-epochs/30 stars)")
g=c.groupby(["prog","pair"]).agg(n=("offset","size"),flag=("flagged","sum"),medabs=("offset",lambda x: x.abs().median()),maxabs=("offset",lambda x: x.abs().max()),medse=("se","median"),medmad=("mad","median"))
lines.append(g.round(4).to_string())
lines.append("")
lines.append("SECONDARY SAME-STAR (measurable %d of %d cells; flagged>0.02: %d)" % (len(sm),len(s),int((sm.offset.abs()>0.02).sum())))
lines.append(sm.groupby(["prog","filt"]).agg(n=("offset","size"),medabs=("offset",lambda x: x.abs().median()),maxabs=("offset",lambda x: x.abs().max())).round(4).to_string())
lines.append("")
lines.append("GLOBAL controls (measurable colour cells): split-half median abs diff=%.4f mag; mag-split median abs diff=%.4f, signed median=%+.4f" % (meas.half_diff.median(),meas.mag_diff.median(),meas.mag_signed_diff.median()))
lines.append("Flagged cells reproducible (frozen split-half rule): %d of %d" % (int(meas[meas.flagged].reproducible.sum()),int(meas.flagged.sum())))
lines.append("Reproducible flagged cells:")
for _,r in meas[meas.flagged & meas.reproducible].iterrows():
    lines.append(" REPRO prog=%s pair=%s det=%d offset=%+.4f se=%.4f n=%d stars=%d bright=%+.4f faint=%+.4f" % (r.prog,r.pair,int(r.det),r.offset,r.se,int(r.n_se),int(r.n_stars),r.off_bright,r.off_faint))
lines.append("")
lines.append("PLAIN FLAGGED LIST (frozen: measurable and |offset|>0.02 mag), sorted by |offset| desc:")
for _,r in meas[meas.flagged].sort_values("offset",key=lambda x: x.abs(),ascending=False).iterrows():
    a=s[(s.prog==r.prog)&(s.filt==r.pair.split("-")[0])&(s.det==r.det)]
    b=s[(s.prog==r.prog)&(s.filt=="f158")&(s.det==r.det)]
    def fmt(d):
        return ("sec=%+.4f(n=%d,meas=%s)"%(d.offset.iloc[0],int(d.n_se.iloc[0]),bool(d.measurable.iloc[0]))) if len(d) else "sec=none"
    lines.append(" %s %s det%02d offset=%+.4f se=%.4f n=%d repro=%s | X %s | F158 %s" % (r.prog,r.pair,int(r.det),r.offset,r.se,int(r.n_se),bool(r.reproducible),fmt(a),fmt(b)))
txt=chr(10).join(lines)+chr(10)
open(R+"/summary2.txt","w").write(txt)
# tables.txt bundle (small)
bundle=[]
bundle.append("### cells.csv (prog,pair,det,offset,se,n_se,n_stars,half0,half1,half_diff,off_bright,off_faint,mag_diff,mag_signed_diff,measurable,flagged,strong,reproducible,mad)")
bundle.append(c.to_string(index=False))
bundle.append("\n### secondary.csv (prog,filt,det,offset,n_se,n_stars,se,measurable)")
bundle.append(s.to_string(index=False))
bundle.append("\n### epoch_cells.csv (prog,pair,epoch,det,offset,n_se,n_stars)")
bundle.append(e.to_string(index=False))
bundle.append("\n### summary2.txt")
bundle.append(txt)
open("work/muse_zpconsist/tables.txt","w").write(chr(10).join(bundle)+chr(10))
print(txt)
import os as _os
for f in ["work/muse_zpconsist/figs/cell_offsets.png","work/muse_zpconsist/figs/secondary_offsets.png","work/muse_zpconsist/tables.txt"]:
    print(f,_os.path.getsize(f))
