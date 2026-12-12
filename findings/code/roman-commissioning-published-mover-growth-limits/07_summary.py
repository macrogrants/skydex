import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, subprocess, json
OUT="work/muse_activeast"
L=[]
def P(s): print(s,flush=True); L.append(s)
agg=pd.read_csv(f"{OUT}/object_aggregate.csv")
M=pd.read_csv(f"{OUT}/measurements_cat.csv")
pc=pd.read_csv(f"{OUT}/positive_control_r4.csv") if os.path.exists(f"{OUT}/positive_control_r4.csv") else pd.DataFrame()
# verdicts
pix=pd.read_csv(f"{OUT}/pixel_measurements.csv") if os.path.exists(f"{OUT}/pixel_measurements.csv") else pd.DataFrame()
lat=None
if os.path.exists(f"{OUT}/latent_summary.txt"): lat=open(f"{OUT}/latent_summary.txt").read()
objs=[]
for r in agg.itertuples():
    pixrow=None
    if len(pix) and "object" in pix:
        pp=pix[pix.object==r.object]
        if len(pp): pixrow=pp.iloc[0]
    verdict="limit"
    if bool(r.screen_pass) and pixrow is not None and np.isfinite(pixrow.G_excess) and pixrow.G_excess>=0.20:
        verdict="PIXEL-CONFIRMED CANDIDATE (check latent/known-object in summary)"
    elif bool(r.screen_pass):
        verdict="screen pass, pixel NOT confirmed -> limit"
    objs.append(dict(object=r.object,tier=r.tier,mean_ra=r.mean_ra,mean_dec=r.mean_dec,n_det=r.n_det,n_match=r.n_match,prim=r.prim,
        prim_mean=r.prim_mean,prim_sig=r.prim_sig,prim_z=r.prim_z,prim_lim3=r.prim_lim3,G84_mean=r.G84_mean,G84_z=r.G84_z,
        screen_pass=bool(r.screen_pass),
        pix_G_excess=float(pixrow.G_excess) if pixrow is not None else np.nan,
        pix_G_z=float(pixrow.G_z) if pixrow is not None else np.nan,
        pix_F8_SN=float(pixrow.F8_SN) if pixrow is not None else np.nan,
        verdict=verdict,rate_arcsec_h=r.rate_arcsec_h))
V=pd.DataFrame(objs); V.to_csv(f"{OUT}/verdicts.csv",index=False)
P("VERDICTS:"); P(V.to_string(index=False))
P(f"n objects {len(V)} screen passers {int(V.screen_pass.sum())} pixel-confirmed candidates {int((V.verdict.str.startswith('PIXEL')).sum())}")
if len(pc): P("R4 positive control:"); P(pc.to_string(index=False))
# skydex matches (existing index, no rebuild)
P("SKYDEX index matches (existing index, match.py per object mean position, 60 arcsec):")
sky=[]
for r in V.itertuples():
    if not (np.isfinite(r.mean_ra) and np.isfinite(r.mean_dec)): continue
    try:
        out=subprocess.run([".venv/bin/python","code/skydex/match.py",str(float(r.mean_ra)),str(float(r.mean_dec)),"60"],capture_output=True,text=True,timeout=120)
        txt=(out.stdout+out.stderr).strip().replace("\n"," | ")[:300]
    except Exception as e: txt=f"FAILED {e!r}"
    sky.append(dict(object=r.object,ra=r.mean_ra,dec=r.mean_dec,match_output=txt))
    P(f" {r.object} ra={r.mean_ra:.5f} dec={r.mean_dec:.5f}: {txt[:200]}")
pd.DataFrame(sky).to_csv(f"{OUT}/skydex_matches.csv",index=False)
# control z subsample stats
try:
    cz=pd.read_csv(f"{OUT}/control_z_subsample.csv")
    for w_,gg in cz.groupby("which"):
        P(f"control-star z ({w_}, every 20th control): n={len(gg)} frac>=3 {(gg.z_ctrl>=3).mean():.4f} frac>=5 {(gg.z_ctrl>=5).mean():.4f} rms {np.sqrt(np.nanmean(gg.z_ctrl**2)):.2f}")
except Exception as e: P(f"control z: {e}")
if lat: P("LATENT:\n"+lat)
# figures
def jitter(g):
    return np.linspace(-0.4,0.4,len(g)) if len(g)>1 else np.array([0.0])
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    V2=V.sort_values("prim_mean")
    fig,ax=plt.subplots(figsize=(6.5, max(3.0,0.28*len(V2)+1)))
    y=np.arange(len(V2))
    ax.errorbar(V2.prim_mean.values,y,xerr=V2.prim_sig.values,fmt="o",ms=4,color="k")
    ax.axvline(0,color="gray",lw=1); ax.axvline(0.20,color="r",ls="--",lw=1,label="frozen 0.20 screen threshold")
    ax.set_yticks(y); ax.set_yticklabels(V2.object,fontsize=7); ax.set_xlabel("aggregate G excess (primary, vs same-exposure stars) +- sigma")
    ax.set_title("Published-mover growth excess per object",fontsize=9); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{OUT}/figures/forest_growth.png",dpi=120); plt.close(fig)
    # per-exposure growth scatter for top-3 prim_z objects + R4
    fig,axes=plt.subplots(1,4,figsize=(10,2.8),sharey=True)
    top=V.sort_values("prim_z",ascending=False).object.head(3).tolist()
    for ax,oid in zip(axes[:3],top):
        g=M[(M.object==oid)&(M.match_ok==1)]
        ax.errorbar(g.mjd.values,g.G16_excess.values,yerr=g.G16_excess_sig.values,fmt=".",ms=5)
        ax.axhline(0,color="gray",lw=1); ax.axhline(0.20,color="r",ls="--",lw=1)
        ax.set_title(oid[:22],fontsize=8); ax.set_xlabel("MJD",fontsize=8)
    axes[0].set_ylabel("G16 excess",fontsize=8)
    ax=axes[3]
    if len(pc):
        ax.errorbar(pc.exp.values,pc.G16_excess.values,yerr=pc.G16_excess_sig.values,fmt="*",ms=9,color="darkred")
        ax.axhline(0,color="gray",lw=1); ax.axhline(0.20,color="r",ls="--",lw=1)
    ax.set_title("C/2024 R4 positive control",fontsize=8); ax.tick_params(labelsize=6)
    try:
        for lab in ax.get_xticklabels(): lab.set_rotation(35)
    except Exception: pass
    fig.tight_layout(); fig.savefig(f"{OUT}/figures/per_exposure_growth.png",dpi=120); plt.close(fig)
    # control z histogram
    try:
        cz=pd.read_csv(f"{OUT}/control_z_subsample.csv")
        fig,ax=plt.subplots(figsize=(5,3))
        for w_,gg in cz.groupby("which"): ax.hist(gg.z_ctrl.clip(-8,8),bins=40,alpha=0.6,label=w_)
        ax.set_xlabel("control-star z (vs other stars, same exposure)"); ax.set_ylabel("count (every 20th)"); ax.legend(fontsize=8)
        fig.tight_layout(); fig.savefig(f"{OUT}/figures/control_z.png",dpi=120); plt.close(fig)
    except Exception as e: P(f"control z fig fail {e}")
    # injections figure
    if os.path.exists(f"{OUT}/injections.csv"):
        inj=pd.read_csv(f"{OUT}/injections.csv"); inj=inj[inj.config!="blank_null"]
        if len(inj):
            fig,ax=plt.subplots(figsize=(5.5,3.2))
            for (cfg,fac),g in inj.groupby(["config","flux_factor"]):
                ax.errorbar(g.h_px.fillna(0).values+jitter(g),g.G_excess_vs_ctrl.values,yerr=g.ctrl_mad.values,fmt="o",label=f"{cfg} x{fac:g}",ms=5)
            ax.axhline(0,color="gray",lw=1); ax.set_xlabel("coma scale h (px); point-only at 0"); ax.set_ylabel("recovered G excess vs stars")
            ax.set_title("Pixel injections (measured minus control-star median G)",fontsize=9); ax.legend(fontsize=7)
            fig.tight_layout(); fig.savefig(f"{OUT}/figures/injections_recovery.png",dpi=120); plt.close(fig)
except Exception as e:
    import traceback; P(f"figure fail: {e!r}"); traceback.print_exc()
open(f"{OUT}/summary.txt","w").write("\n".join(L)+"\n")
import os as _os
for f in sorted(_os.listdir(f"{OUT}/figures")):
    p=f"{OUT}/figures/{f}"; P(f"figure {f} {_os.path.getsize(p)} bytes")
open(f"{OUT}/summary.txt","w").write("\n".join(L)+"\n")
