"""Summary tables + figures for galasym (RULES.md frozen reporting). usage: 05_summary_figs.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
TH=[0.35,0.50,0.75,1.0]
def wilson(k,n):
    if n==0: return (0.0,0.0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0.0,c-h),min(1.0,c+h)
def spearman(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); m=np.isfinite(x)&np.isfinite(y); x,y=x[m],y[m]
    if len(x)<3: return float("nan")
    rx=pd.Series(x).rank().values; ry=pd.Series(y).rank().values
    return float(np.corrcoef(rx,ry)[0,1])
M=pd.read_csv("work/muse_galasym/measure.csv",dtype={"prog":str})
EL=json.load(open("work/muse_galasym/eligible_counts.json"))
ok=M[(M.status=="OK")&np.isfinite(M.A)].copy()
lines=[]
lines.append(f"attempted 144, stamps OK {int((M.status==chr(79)+chr(75)).sum())}, measurable A {len(ok)}")
lines.append(f"status counts: {M.status.value_counts().to_dict()}")
lines.append(f"nvis158 distribution (measurable): {ok.nvis158.value_counts().sort_index().to_dict()}")
def block(sub,label):
    out=[f"== {label} n={len(sub)} =="]
    for col in ("A","A_raw","A_bkg"):
        q=np.nanpercentile(sub[col],[10,25,50,75,90]) if len(sub) else [np.nan]*5
        out.append(f"  {col} p10/25/50/75/90 = " + "/".join(f"{v:.3f}" for v in q))
    for t in TH:
        k=int((sub.A>=t).sum()); lo,hi=wilson(k,len(sub))
        out.append(f"  A>={t:.2f}: {k}/{len(sub)} = {100*k/max(len(sub),1):.1f}% Wilson95 {100*lo:.1f}-{100*hi:.1f}%")
    return out
for prog in ["1049","1062","1084"]:
    lines+=block(ok[ok.prog==prog],f"field {prog}")
lines+=block(ok,"POOLED")
lines.append("")
lines.append("A vs magnitude (magbin, pooled fields):")
for mb in ["18-20","20-21","21-22","22-23"]:
    sub=ok[ok.magbin==mb]; k=int((sub.A>=0.50).sum()); lo,hi=wilson(k,len(sub))
    lines.append(f"  {mb}: n={len(sub)} A_med={sub.A.median():.3f} A>=0.50 {k}/{len(sub)}={100*k/max(len(sub),1):.1f}% Wilson95 {100*lo:.1f}-{100*hi:.1f}%")
lines.append("A vs magnitude per field (A>=0.50):")
for prog in ["1049","1062","1084"]:
    for mb in ["18-20","20-21","21-22","22-23"]:
        sub=ok[(ok.prog==prog)&(ok.magbin==mb)]; k=int((sub.A>=0.50).sum())
        lines.append(f"  {prog} {mb}: n={len(sub)} A_med={sub.A.median() if len(sub) else float(chr(110)+chr(97)+chr(110)):.3f} {k}/{len(sub)}")
lines.append(f"Spearman pooled: A vs m158 {spearman(ok.m158,ok.A):.3f}; A vs r50 {spearman(ok.r50,ok.A):.3f}; A vs semimajor {spearman(ok.semimajor,ok.A):.3f}")
for prog in ["1049","1062","1084"]:
    sub=ok[ok.prog==prog]
    lines.append(f"  {prog}: A vs m158 {spearman(sub.m158,sub.A):.3f}; A vs r50 {spearman(sub.r50,sub.A):.3f}")
lines.append("A vs size bins (r50, pooled):")
for lo,hi,lab in [(0,0.35,"<0.35"),(0.35,0.60,"0.35-0.60"),(0.60,99,">=0.60")]:
    sub=ok[(ok.r50>=lo)&(ok.r50<hi)]; k=int((sub.A>=0.50).sum()); lo2,hi2=wilson(k,len(sub))
    lines.append(f"  r50 {lab} arcsec: n={len(sub)} A_med={sub.A.median() if len(sub) else float(chr(110)+chr(97)+chr(110)):.3f} A>=0.50 {k}/{len(sub)}={100*k/max(len(sub),1):.1f}% Wilson95 {100*lo2:.1f}-{100*hi2:.1f}%")
# eligible-population weighted fraction at 0.50
lines.append("Eligible-population weighted A>=0.50 (eligible = m158<=23, semimajor>=0.20, r50>=0.20, nn>=3; strata weights from eligible_counts.json):")
for prog in ["1049","1062","1084"]:
    tot=0; hit=0.0
    for mb in ["18-20","20-21","21-22","22-23"]:
        N=EL[prog][mb]; sub=ok[(ok.prog==prog)&(ok.magbin==mb)]
        if len(sub): hit+=N*float((sub.A>=0.50).mean()); tot+=N
    lines.append(f"  {prog}: weighted {100*hit/max(tot,1):.1f}% over eligible {tot}")
tot=0; hit=0.0
for prog in ["1049","1062","1084"]:
    for mb in ["18-20","20-21","21-22","22-23"]:
        N=EL[prog][mb]; sub=ok[(ok.prog==prog)&(ok.magbin==mb)]
        if len(sub): hit+=N*float((sub.A>=0.50).mean()); tot+=N
lines.append(f"  POOLED weighted {100*hit/max(tot,1):.1f}% over eligible {tot}")
lines.append("")
lines.append("Highest-A measurable examples (illustration only, no candidate claimed):")
top=ok.sort_values("A",ascending=False).head(10)
for r in top.itertuples():
    lines.append(f"  {r.code} prog={r.prog} RA={r.ra:.6f} Dec={r.dec:+.6f} m158={r.m158:.2f} r50={r.r50:.3f} A={r.A:.3f} Araw={r.A_raw:.3f} Abkg={r.A_bkg:.3f} nvis={int(r.nvis158)}")
open("work/muse_galasym/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
# ---- figures ----
os.makedirs("work/muse_galasym/figs",exist_ok=True)
cols={"1049":"#257de0","1062":"#f47230","1084":"#2ca02c"}
fig,axes=plt.subplots(1,3,figsize=(13,4.2),sharex=True,sharey=True)
for ax,prog in zip(axes,["1049","1062","1084"]):
    sub=ok[ok.prog==prog]
    ax.hist(sub.A,bins=np.arange(-0.2,2.21,0.1),color=cols[prog],alpha=0.85,edgecolor="white",lw=0.3)
    for t,c in [(0.35,"k"),(0.5,"red"),(0.75,"k"),(1.0,"k")]:
        ax.axvline(t,color=c,lw=1.2 if t==0.5 else 0.8,ls="-" if t==0.5 else "--")
    ax.axvline(0,color="gray",lw=0.8)
    ax.set_title(f"Program {prog} (n={len(sub)})"); ax.set_xlabel("CAS-type A (background-corrected)"); ax.set_xlim(-0.2,2.2)
axes[0].set_ylabel("Galaxies")
fig.suptitle("Galaxy asymmetry A distributions - F158, 144-galaxy stratified sample (red solid = frozen threshold 0.50)")
fig.tight_layout(); fig.savefig("work/muse_galasym/figs/fig_A_histograms.png",dpi=130); plt.close(fig)
# fraction vs threshold + A vs mag/size
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
ts=np.arange(0,1.61,0.05)
for prog in ["1049","1062","1084"]:
    sub=ok[ok.prog==prog]; fr=[float((sub.A>=t).mean()) if len(sub) else np.nan for t in ts]
    axes[0].plot(ts,fr,"o-",ms=3,color=cols[prog],label=prog)
axes[0].axvline(0.5,color="red",lw=1.2); axes[0].set_xlabel("A threshold"); axes[0].set_ylabel("Fraction A >= threshold"); axes[0].legend(title="Program"); axes[0].grid(alpha=0.3)
axes[0].set_title("Disturbed fraction vs threshold")
rng=np.random.default_rng(7)
for prog in ["1049","1062","1084"]:
    sub=ok[ok.prog==prog]
    axes[1].scatter(sub.m158+rng.normal(0,0.05,len(sub)),sub.A,s=18,color=cols[prog],alpha=0.7,label=prog)
axes[1].axhline(0.5,color="red",lw=1.2); axes[1].set_xlabel("F158 magnitude"); axes[1].set_ylabel("A"); axes[1].set_ylim(-0.3,2.2); axes[1].grid(alpha=0.3); axes[1].legend(); axes[1].set_title("A vs magnitude")
for prog in ["1049","1062","1084"]:
    sub=ok[ok.prog==prog]
    axes[2].scatter(sub.r50+rng.normal(0,0.02,len(sub)),sub.A,s=18,color=cols[prog],alpha=0.7,label=prog)
axes[2].axhline(0.5,color="red",lw=1.2); axes[2].set_xlabel("Catalogue r50 (arcsec)"); axes[2].set_xlim(0,1.6); axes[2].set_ylim(-0.3,2.2); axes[2].grid(alpha=0.3); axes[2].legend(); axes[2].set_title("A vs size")
fig.tight_layout(); fig.savefig("work/muse_galasym/figs/fig_A_vs_mag_size_threshold.png",dpi=130); plt.close(fig)
# synthetics figure if available
try:
    S=pd.read_csv("work/muse_galasym/synthetics.csv")
    fig,axes=plt.subplots(1,3,figsize=(13,4.2),sharex=True,sharey=True)
    for ax,kind,lab in zip(axes,["sym","asym0.30","asym0.60"],["Symmetric (null)","Asymmetric ratio 0.30","Asymmetric ratio 0.60"]):
        sub=S[S.kind==kind]
        ax.hist(sub.A,bins=np.arange(-0.2,2.21,0.1),color="#257de0" if kind=="sym" else "#f47230",alpha=0.85,edgecolor="white",lw=0.3)
        ax.axvline(0.5,color="red",lw=1.4); ax.set_title(f"{lab} (n={len(sub)})"); ax.set_xlabel("A"); ax.set_xlim(-0.2,2.2)
    axes[0].set_ylabel("Synthetic stamps")
    fig.suptitle("Synthetic recovery through the identical A code (red = 0.50)")
    fig.tight_layout(); fig.savefig("work/muse_galasym/figs/fig_synthetics.png",dpi=130); plt.close(fig)
    print("synthetics figure written",len(S))
except Exception as e:
    print("synthetics figure skipped:",repr(e))
print("figures done")
