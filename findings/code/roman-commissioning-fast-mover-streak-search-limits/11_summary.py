import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W="work/muse_streaks"; S={}
def rd(p):
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()
for prog in ("1020","1084"):
    C=rd(f"{W}/{prog}_counts.csv"); Scr=rd(f"{W}/{prog}_scramble.csv"); MB=rd(f"{W}/{prog}_magbin.csv")
    cand=pd.read_parquet(f"{W}/{prog}_candidates.parquet") if os.path.exists(f"{W}/{prog}_candidates.parquet") else pd.DataFrame()
    pfile=f"{W}/{prog}_passers.parquet"; npass=len(pd.read_parquet(pfile)) if os.path.exists(pfile) else 0
    S[prog]=dict(n_exp_files=len(C), n_slim=int(C["n_slim"].sum()) if len(C) else 0, n_basic=int(C["n_basic"].sum()) if len(C) else 0,
        n_pass=int(npass), n_static=int(cand["is_static"].sum()) if len(cand) and "is_static" in cand else 0,
        n_nonstatic=int((~cand["is_static"]).sum()) if len(cand) and "is_static" in cand else 0,
        scramble_mean_per30=float(Scr.groupby("exp")["n_scramble_pass"].sum().mean()) if len(Scr) else np.nan,
        scramble_total_mean=float(Scr.groupby("seed")["n_scramble_pass"].sum().mean()) if len(Scr) else np.nan,
        stellar_shapepass=int(C["n_stellar_shapepass"].sum()) if len(C) else 0,
        bright_shapepass=int(C["n_bright_shapepass"].sum()) if len(C) else 0)
    if len(MB):
        g=MB.groupby(["maglo","maghi"])[["n_basic","n_shapepass"]].sum().reset_index(); g["prog"]=prog
        S[prog]["magbin"]=g.to_dict("records")
pos=rd(f"{W}/positive_control.csv")
if len(pos):
    m=pos.get("matched",pd.Series(False,index=pos.index)).fillna(False).astype(bool)
    S["positive"]=dict(n_candidate_objects=int(pos["id"].nunique()) if "id" in pos else 0,n_det_rows=len(pos),n_matched=int(m.sum()),n_pass=int(pos.get("trail_cuts_pass",pd.Series(False,index=pos.index)).fillna(False).astype(bool).sum()),
        trail_pred_median=float(pos.get("trail_pred_arcsec",pd.Series(dtype=float)).median()))
pix=rd(f"{W}/pixel_results.csv")
if len(pix):
    S["pixels"]=dict(n=len(pix),n_pixel_pass=int(pix.get("pixel_pass",pd.Series(False,index=pix.index)).fillna(False).astype(bool).sum()),n_all_pass=int(pix.get("passed_all",pd.Series(False,index=pix.index)).fillna(False).astype(bool).sum()))
lat=rd(f"{W}/latent_results.csv")
if len(lat): S["latent"]=dict(n=len(lat),hits=int(lat["latent_hits"].sum()) if "latent_hits" in lat else 0)
inj=rd(f"{W}/injections_pixel.csv")
if len(inj): S["injections"]=inj.groupby(["length_arcsec","mag"])["pixel_pass"].agg(["sum","count"]).reset_index().to_dict("records")
json.dump(S,open(f"{W}/summary.json","w"),indent=1,default=str); print(json.dumps(S,indent=1,default=str))
# figures
try:
    fig,axes=plt.subplots(1,2,figsize=(8,3.2))
    progs=[p for p in ("1020","1084") if p in S and S[p].get("n_exp_files",0)>0]
    if progs:
        x=np.arange(len(progs)); wdt=0.25
        axes[0].bar(x-wdt,[S[p]["n_pass"] for p in progs],wdt,label="real trail-cut passers")
        axes[0].bar(x,[S[p]["scramble_total_mean"] for p in progs],wdt,label="scrambled-shape mean")
        axes[0].bar(x+wdt,[S[p]["n_nonstatic"] for p in progs],wdt,label="after static veto")
        axes[0].set_xticks(x,progs); axes[0].set_yscale("symlog",linthresh=1); axes[0].legend(fontsize=7); axes[0].set_title("Catalogue trail cuts: real vs controls",fontsize=9)
    if len(inj):
        g=inj.groupby(["length_arcsec","mag"])["pixel_pass"].mean().unstack()
        for c in g.columns: axes[1].plot(g.index,g[c],marker="o",label=f"AB {c:g}")
        axes[1].set_xlabel("injected trail length (arcsec)"); axes[1].set_ylabel("pixel verifier pass fraction"); axes[1].legend(fontsize=7); axes[1].set_title("Pixel trail injections",fontsize=9); axes[1].set_ylim(-0.05,1.05)
    fig.tight_layout(); fig.savefig(f"{W}/fig_counts.png",dpi=110); plt.close(fig)
    # stamps montage top 6 by score
    if len(pix):
        top=pix.sort_values("score",ascending=False).head(6)
        fig,axes=plt.subplots(2,3,figsize=(7,4.5))
        for ax,(_,r) in zip(axes.flat,top.iterrows()):
            ii=int(r['idx']); p=f"{W}/pixels/stamps/stamp_{ii:03d}.png"
            if os.path.exists(p): ax.imshow(plt.imread(p))
            ax.set_title('idx %d ax=%.1f L=%.1f'%(ii,r.get('axis',float('nan')),r.get('length4_arcsec',float('nan'))),fontsize=7); ax.axis('off')
        for ax in axes.flat[len(top):]: ax.axis("off")
        fig.tight_layout(); fig.savefig(f"{W}/fig_stamps.png",dpi=100); plt.close(fig)
except Exception as e: print("fig fail",e)
print("summary done")
