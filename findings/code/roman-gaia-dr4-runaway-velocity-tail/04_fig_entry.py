import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

M=pd.read_parquet("work/muse_hvsdr4/tables/match_all.parquet")
H=pd.read_csv("work/muse_hvsdr4/tables/headline_prepixel.csv")
PL=pd.read_csv("work/muse_hvsdr4/tables/pixel_log.csv")
SK=pd.read_csv("work/muse_hvsdr4/tables/skydex_matches.csv") if os.path.exists("work/muse_hvsdr4/tables/skydex_matches.csv") else pd.DataFrame()
TB=pd.read_csv("work/muse_hvsdr4/tables/traceback_headline.csv")
TC=pd.read_csv("work/muse_hvsdr4/tables/tail_counts.csv")

# latent screen for 1084 (pop_sky, read-only)
lat_note={}
try:
    L=pd.read_csv("work/transients2/p1084_x/pop_sky.csv")
    print("pop_sky cols",L.columns.tolist(),"rows",len(L),flush=True)
    rac=[c for c in L.columns if c.lower() in ("ra","ra_deg")][0]; dcc=[c for c in L.columns if c.lower() in ("dec","dec_deg")][0]
    tree=cKDTree(np.column_stack([L[rac].values*np.cos(np.radians(73)),L[dcc].values]))
    for r in H[H.prog.astype(str)=="1084"].itertuples():
        d,i=tree.query([r.ra*np.cos(np.radians(73)),r.dec]); lat_note[int(r.rid)]=float(d*3600)
except Exception as e:
    print("latent screen FAIL",e,flush=True)

# skydex nearest sep per qid
skmin={}
if len(SK):
    SK["qid"]=SK["query"].astype(str)
    for q,g in SK.groupby("qid"): skmin[q]=float(g.sep_arcsec.min())

pix={(str(r.prog),int(r.rid)):(r.verdict,getattr(r,"peak_off_px",np.nan),getattr(r,"file","")) for r in PL.itertuples()}
rows=[]
for r in H.itertuples():
    key=(str(r.prog),int(r.rid)); qid=f"{r.prog}_{int(r.rid)}"
    v,po,f=pix.get(key,("NOT_CHECKED",np.nan,""))
    rows.append(dict(prog=str(r.prog),rid=int(r.rid),ra=r.ra,dec=r.dec,mag_f158=r.mag_f158,
        g_id=int(r.g_id),pmra=r.g_pmra,pmdec=r.g_pmdec,pm_tot=r.pm_tot,pm_snr=r.pm_snr,pm_err=r.sigma_mu_masyr,
        plx=r.g_plx,plx_err=r.g_plx_err,plx_snr=r.g_plx_snr,dist_pc=r.dist_pc,vtan=r.vtan,vtan_err=r.vtan_err,
        robust2s=bool(r.vtan-2*r.vtan_err>=250),hyper=bool(r.vtan>=400),G=r.g_gmag,bp_rp=r.g_bprp,ruwe=r.g_ruwe,
        d_prop=r.d_prop,nexp=r.nexp,nep=r.nep,
        in_gaia4pm=bool(r.in_gaia4pm),in_runaway698=bool(r.in_runaway698),in_pm_lists=bool(r.in_pm_lists),
        skydex_min_sep=skmin.get(qid,np.nan),
        pixel_verdict=v,pixel_peak_off_px=po,pixel_file=f,
        latent_popsky_sep=lat_note.get(int(r.rid),np.nan)))
C=pd.DataFrame(rows).sort_values("vtan",ascending=False)
C["skydex_known_le2"]=C.skydex_min_sep<=2.0
C["claimed"]=C.pixel_verdict.str.startswith("PASS")&(~C.skydex_known_le2)
C["claimed_new_object"]=C.claimed&(~C.in_gaia4pm)&(~C.in_runaway698)&(~C.in_pm_lists)
C["velocity_update_gaia4pm"]=C.claimed&C.in_gaia4pm
C.to_csv("work/muse_hvsdr4/tables/candidates_final.csv",index=False)
print("final candidates",len(C),"claimed(PASS & not skydex-known)",int(C.claimed.sum()),flush=True)
print(C.groupby(["prog","claimed"]).size().to_string())
print(C[["prog","rid","vtan","vtan_err","pixel_verdict","in_gaia4pm","skydex_min_sep","claimed"]].head(70).to_string(index=False))

# figure: Tier A vtan histograms per field (log y), 250/400 lines; Tier B faint overlay
fig,axes=plt.subplots(1,3,figsize=(11,3.4),sharey=True)
for ax,prog in zip(axes,("1049","1062","1084")):
    A=M[M.primary_pm&(M.prog.astype(str)==prog)&(M.plx_tier=="A_supported")].vtan.values
    B=M[M.primary_pm&(M.prog.astype(str)==prog)&(M.plx_tier=="B_weak")].vtan.values
    bins=np.concatenate([[0,25,50,75,100,125,150,175,200,225,250,275,300,350,400,500,700]])
    ax.hist(A[ np.isfinite(A)],bins=bins,color="#1f77b4",alpha=0.85,label=f"Tier A (n={np.isfinite(A).sum()})")
    ax.hist(B[np.isfinite(B)],bins=bins,color="#ff7f0e",alpha=0.6,label=f"Tier B weak (n={np.isfinite(B).sum()})")
    ax.axvline(250,color="red",ls="--",lw=1); ax.axvline(400,color="purple",ls=":",lw=1)
    ax.set_yscale("log"); ax.set_title(f"Program {prog}"); ax.set_xlabel("vtan [km/s]"); ax.legend(fontsize=7)
axes[0].set_ylabel("count (log)")
fig.tight_layout()
os.makedirs("work/muse_hvsdr4/figs",exist_ok=True)
fig.savefig("work/muse_hvsdr4/figs/vtan_tiers.png",dpi=150,bbox_inches="tight"); plt.close(fig)
print("fig saved",flush=True)

# summary text for entry builder
sc=TC[TC.label.str.contains("scramble")]
summ=[]
for prog in ("1049","1062","1084"):
    s=sc[sc.prog.astype(str)==prog]
    summ.append(dict(prog=prog,scr_ge250_mean=float(s.vtan_ge250.mean()),scr_ge250_sd=float(s.vtan_ge250.std()),
                       scr_ge400_mean=float(s.vtan_ge400.mean()),scr_ge400_sd=float(s.vtan_ge400.std())))
pd.DataFrame(summ).to_csv("work/muse_hvsdr4/tables/scramble_summary.csv",index=False)
print(pd.DataFrame(summ).to_string(index=False))
