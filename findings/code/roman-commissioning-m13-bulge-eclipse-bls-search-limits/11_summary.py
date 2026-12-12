"""Recompute headline counts from search JSONs, write summary tables/txt and screen-plane figure.
Usage: 11_summary.py  (reads search/*.json, results/stage_counts.csv if present, all_rows.csv pass rows only via chunks)
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK = os.path.join(ROOT, "work", "muse_eclipse")

def main():
    rows=[]
    for jf in sorted(glob.glob(os.path.join(WORK,"search","*.json"))):
        m=json.load(open(jf)); name=os.path.basename(jf)[:-5]
        for mode,c in m["counts"].items():
            rows.append(dict(set=name, src=m["src"], mode=mode, **c))
    cnt=pd.DataFrame(rows)
    cnt.to_csv(os.path.join(WORK,"results","stage_counts_recomputed.csv"),index=False)
    summ=cnt.groupby(["src","mode"])[["n_usable","n_trigger","n_A2","n_single","n_pass"]].sum().reset_index()
    summ.to_csv(os.path.join(WORK,"results","stage_totals.csv"),index=False)
    def get(src,mode,setname,col):
        r=cnt[(cnt.src==src)&(cnt["set"]==setname)&(cnt.mode==mode)]
        return int(r[col].iloc[0]) if len(r) else None
    lines=[]
    lines.append("muse_eclipse recomputed summary (from search/*.json, 2026-12-12 continuation)")
    lines.append(f"sets: {cnt['set'].nunique()} (M13 {cnt[cnt.src=='m13']['set'].nunique()}, bulge {cnt[cnt.src=='bulge1054']['set'].nunique()})")
    lines.append("")
    lines.append("Per-field check (HANDOFF pilot sets):")
    for src,setname in [("m13","m13_wfi18_d1"),("bulge1054","f0_n2_wfi01")]:
        for mode in ["real","inverted","scrambled"]:
            lines.append(f"{setname} {mode}: usable {get(src,mode,setname,'n_usable')} trigger {get(src,mode,setname,'n_trigger')} A2 {get(src,mode,setname,'n_A2')} single {get(src,mode,setname,'n_single')} pass {get(src,mode,setname,'n_pass')}")
    lines.append("")
    lines.append("Totals by src/mode:")
    lines.append(summ.to_string(index=False))
    # passers dedup
    pp=os.path.join(WORK,"results","passers_dedup.csv")
    if os.path.exists(pp):
        d=pd.read_csv(pp)
        lines.append("")
        lines.append(f"deduplicated real catalogue passers: {len(d)} (m13 {int((d.src=='m13').sum())}, bulge {int((d.src=='bulge1054').sum())})")
        if len(d):
            lines.append("passer period repeats (top): "+str(d.bls_period.round(6).value_counts().head(8).to_dict()))
    # pixel vet
    pv=os.path.join(WORK,"results","pixel_vet.csv")
    if os.path.exists(pv):
        d=pd.read_csv(pv)
        lines.append(f"pixel_vet rows {len(d)} pix_pass {int(d.get('pix_pass',0).sum()) if 'pix_pass' in d else '?'} statuses {d.get('pix_status',pd.Series(dtype=str)).value_counts().to_dict()}")
    # skydex
    sk=os.path.join(WORK,"results","skydex_matches.csv")
    if os.path.exists(sk):
        d=pd.read_csv(sk)
        lines.append(f"skydex_matches rows {len(d)} queries {sorted(d['query'].unique()) if len(d) else []}")
    # injections
    ic=os.path.join(WORK,"results","injection_cells.csv")
    if os.path.exists(ic):
        d=pd.read_csv(ic)
        lines.append("")
        lines.append("injection cells:")
        lines.append(d.to_string(index=False))
    else:
        lines.append("injection_cells.csv: MISSING (efficiency unmeasured)")
    txt="\n".join(lines)+"\n"
    open(os.path.join(WORK,"results","summary.txt"),"w").write(txt)
    print(txt)
    # screen plane from all_rows (only A2 rows have snr/depth; chunk to save memory)
    fig,axes=plt.subplots(1,2,figsize=(10,4),sharex=True,sharey=True)
    colors={"real":"#257de0","scrambled":"#e07b39","inverted":"#2ca02c"}
    anyfig=False
    path=os.path.join(WORK,"results","all_rows.csv")
    if os.path.exists(path):
        for ax,src in zip(axes,["m13","bulge1054"]):
            for mode in ["real","scrambled","inverted"]:
                xs=[];ys=[];ps=[]
                for ch in pd.read_csv(path,usecols=["src","mode","depth","snr","pass_all"],chunksize=200000):
                    s=ch[(ch.src==src)&(ch["mode"]==mode)]
                    if len(s):
                        s=s[np.isfinite(s.depth)&np.isfinite(s.snr)&(s.snr>0)]
                        xs.append(s.depth.values); ys.append(s.snr.values); ps.append((s.pass_all.values==1))
                if xs:
                    anyfig=True
                    x=np.concatenate(xs);y=np.concatenate(ys);p=np.concatenate(ps)
                    ax.plot(x[~p],y[~p],".",ms=2,alpha=0.35,color=colors[mode],label=f"{mode} n={len(x)} pass={int(p.sum())}")
                    if p.any():
                        ax.plot(x[p],y[p],"x",ms=6,color="red",label=f"{mode} pass")
            ax.set_xscale("log"); ax.set_yscale("log")
            ax.axhline(10,color="k",ls="--",lw=1); ax.axvline(0.10,color="k",ls="--",lw=1)
            ax.set_xlabel("folded depth (fraction)"); ax.set_title(src); ax.grid(alpha=0.3); ax.legend(fontsize=7,markerscale=2)
            ax.set_ylim(1,300)
        axes[0].set_ylabel("folded SNR")
        fig.suptitle("muse_eclipse frozen screen plane (A2 rows): real vs scrambled vs inverted")
        fig.tight_layout()
        out=os.path.join(WORK,"figs","screen_plane.png"); os.makedirs(os.path.dirname(out),exist_ok=True)
        fig.savefig(out,dpi=110); plt.close(fig)
        print("wrote",out,"any",anyfig)

if __name__=="__main__":
    main()
