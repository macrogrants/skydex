import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
OUT="work/muse_wdcool/results"; FIG="work/muse_wdcool/figs"
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
counts=pd.read_csv(f"{OUT}/counts_by_tier.csv"); cut=pd.read_csv(f"{OUT}/cutflow.csv")
lines=[]
def pr(s=""): lines.append(str(s)); print(s,flush=True)
pr("counts_by_tier:"); pr(counts.to_string(index=False))
for _,r in counts.iterrows():
    meanctrl=(r.shift_p07+r.shift_m07)/2; ratio=r.real/meanctrl if meanctrl else np.nan
    sig=(r.real-meanctrl)/np.sqrt(r.real+meanctrl) if meanctrl else np.nan
    rscr=r.real/r.scramble_mean if r.scramble_mean else np.nan; sigscr=(r.real-r.scramble_mean)/np.sqrt(r.real+r.scramble_mean)
    pr(f"EXCESS {int(r.prog)} tier{r.tier} real={int(r.real)} mean_shiftctrl={meanctrl:.1f} ratio={ratio:.2f} sigma={sig:.2f} scramble={r.scramble_mean:.1f} ratio_scr={rscr:.2f} sigma_scr={sigscr:.2f} boxfrac_clean={r.real/r.clean_n:.3f} shift+1.4={int(r.shift_p14)}")
pr("cutflow:"); pr(cut.to_string(index=False))
# Gaia + Skydex + pixel + simbad
candrows=[]
for prog in (1062,1084):
    p=pd.read_parquet(f"{OUT}/passers_gaia_{prog}.parquet")
    pr(f"GAIA {prog} AB={len(p)} A={int((p.tier=='A').sum())} B={int((p.tier=='B').sum())} matchA={int(p[p.tier=='A'].gaia_sep.notna().sum())} supA={int(p[p.tier=='A'].gaia_support.sum())} refA={int(p[p.tier=='A'].gaia_refute.sum())} nnlt1_AB={int((p.nn_parent_arcsec<1).sum())}")
    sky=pd.read_csv(f"{OUT}/skydex_{prog}.csv")
    pr(f"SKYDEX {prog} TierA queries distinct={sky['query'].nunique()} rows={len(sky)} findings={sky['finding_id'].nunique()}")
    pr(sky.groupby("finding_id")["query"].nunique().sort_values(ascending=False).to_string())
    pix=pd.read_csv(f"{OUT}/pixel_{prog}.csv")
    pr(f"PIXEL {prog} nrows={len(pix)} ok={int((pix.status=='ok').sum())} growth_range={pix.growth.min():.3f}-{pix.growth.max():.3f} centroid_max_px={pix.centroid_off_px.max():.3f} latent_max={pix.latent_frac_of_pixel_f4.max():.2e}")
    pr(pix[["ra","dec","sample_kind","m_f158","growth","growth_ratio_to_stars","centroid_off_px","latent_frac_of_pixel_f4","l4_dmag_vs_parent","status"]].to_string(index=False))
    # candidate disposition for support
    sup=p[p.gaia_support].drop_duplicates("gaia_source_id").copy()
    sim=pd.read_csv(f"{OUT}/simbad_sample.csv"); sim=sim[sim.prog==prog]
    for _,r in sup.iterrows():
        pr2=pix[(np.abs(pix.ra-r.ra)<1e-6)&(np.abs(pix.dec-r.dec)<1e-6)]
        simhit=sim[(np.abs(sim.ra-r.ra)<1e-6)&(np.abs(sim.dec-r.dec)<1e-6)]
        simtxt=simhit.simbad.values[0] if len(simhit) else "not in simbad sample"
        candrows.append(dict(prog=prog,ra=r.ra,dec=r.dec,m_f158=r.m_f158,C1=r.C1,C2=r.C2,tier=r.tier,gaia_G=r.gaia_G,gaia_bp_rp=r.gaia_bp_rp,gaia_MG=r.gaia_MG,gaia_plx=r.gaia_plx,gaia_pmra=r.gaia_pmra,gaia_pmdec=r.gaia_pmdec,nn=r.nn_parent_arcsec,pixel_ok=bool(len(pr2) and (pr2.status.values[0]=="ok")),growth=float(pr2.growth.values[0]) if len(pr2) else np.nan,latent=float(pr2.latent_frac_of_pixel_f4.values[0]) if len(pr2) else np.nan,simbad=simtxt))
    pr(f"SUPPORT {prog} unique={len(sup)}")
    if len(sup): pr(sup[["ra","dec","m_f158","C1","C2","gaia_G","gaia_bp_rp","gaia_MG","gaia_plx","nn_parent_arcsec"]].to_string(index=False))
cand=pd.DataFrame(candrows); cand.to_csv(f"{OUT}/gaia_support_disposition.csv",index=False)
pr("CANDIDATE DISPOSITION (gaia_support unique):"); pr(cand.to_string(index=False) if len(cand) else "none")
# pm cool comparison 1062
pm=pd.read_csv("work/pm/edfs1062/products/edfs_candidates.csv")
coolpm=pm[pm.cls.str.contains("halo subdwarf or cool",case=False,na=False)]
p1062=pd.read_parquet(f"{OUT}/passers_gaia_1062.parquet")
tree=cKDTree(sph(p1062.ra.values,p1062.dec.values)); dist,idx=tree.query(sph(coolpm.ra_roman.values,coolpm.dec_roman.values),k=1)
pr(f"PMCOOL1062 n={len(coolpm)} in_cool_passersAB={int((dist*206265<2).sum())}")
for i,(_,r) in enumerate(coolpm.iterrows()):
    hit=dist[i]*206265<2
    pr(f" pmcool {r['name']} ra={r.ra_roman:.5f} dec={r.dec_roman:.5f} F062-F158_pm={r.F062-r.F158:.2f} F106-F158_pm={r.F106-r.F158:.2f} sep_to_coolpasser={dist[i]*206265:.2f} hit={hit}")
# overlap with wdseq passers (coordinate)
for prog in (1062,1084):
    a=pd.read_parquet(f"{OUT}/passers_gaia_{prog}.parquet"); b=pd.read_parquet(f"work/muse_wdseq/results/passers_{prog}.parquet")
    tr=cKDTree(sph(b.ra.values,b.dec.values)); dd,_=tr.query(sph(a.ra.values,a.dec.values),k=1)
    pr(f"WDSOVERLAP {prog} coolAB={len(a)} within2as_of_wdseq_passers={int((dd*206265<2).sum())}")
# figures
for prog in (1062,1084):
    d=pd.read_parquet(f"{OUT}/calib_{prog}.parquet")
    if prog==1062:
        m=np.isfinite(d.m_f158)&(d.m_f158>=18)&(d.m_f158<26.5)&(d.ext_f158<0.2)&(d.ext_f062<0.2)&(d.sn_f158>=10)&(d.sn_f062>=10)&(d.sn_f106>=8)&np.isfinite(d.m_f062)&np.isfinite(d.m_f106)
        c1f="f062"; box=(0.30,2.00); xlabel="F062$-$F158"; xr=(-2,4)
    else:
        m=np.isfinite(d.m_f158)&(d.m_f158>=18)&(d.m_f158<26.5)&(d.ext_f158<0.2)&(d.ext_f087<0.2)&(d.sn_f158>=10)&(d.sn_f087>=10)&np.isfinite(d.m_f087)
        c1f="f087"; box=(0.30,1.30); xlabel="F087$-$F158"; xr=(-1,3)
    s=d[m]; C1=s[f"m_{c1f}"].values-s.m_f158.values; M=s.m_f158.values
    gw=pd.read_csv(f"{OUT}/gaia_coolwd_calib_{prog}.csv"); strict=gw[(gw.MG>13)&(gw.bp_rp>=0.8)&(gw.bp_rp<=2.2)]
    sc1=strict[f"m_{c1f}_roman"].values-strict["m_f158_roman"].values; sm=strict["m_f158_roman"].values
    fig,ax=plt.subplots(figsize=(7,5))
    h=ax.hist2d(C1,M,bins=[np.linspace(xr[0],xr[1],81),np.linspace(18,26.5,86)],cmap="viridis",norm=matplotlib.colors.LogNorm(vmin=1))
    cb=fig.colorbar(h[3],ax=ax,label="clean sources per bin")
    for sh,ls in [(0,"-"),(0.7,"--"),(-0.7,"--")]:
        lo,hi=box[0]+sh,box[1]+sh
        ax.plot([lo,hi,hi,lo,lo],[18,18,23,23,18],color="red" if sh==0 else "0.35",ls=ls,lw=1.5 if sh==0 else 1)
    ax.plot(sc1,sm,"*",ms=14,mfc="red",mec="white",label="strict Gaia cool-WD control (M_G>13)")
    sup=cand[cand.prog==prog] if len(cand) else cand
    if len(sup):
        ax.plot(sup.C1.values,sup.m_f158.values,"D",ms=7,mfc="none",mec="red",mew=1.8,label="Gaia-supported passers")
    ax.set_xlim(xr); ax.set_ylim(26.5,18); ax.set_xlabel(xlabel); ax.set_ylabel("F158 (AB mag)")
    ax.set_title(f"Program {prog} cool-WD CMD: frozen box (red, tier A) vs shifted controls")
    ax.legend(fontsize=8,loc="lower right"); fig.tight_layout()
    fn=f"{FIG}/cmd_{prog}.png"; fig.savefig(fn,dpi=110); plt.close(fig)
    import os as _os; from PIL import Image
    im=Image.open(fn); arr=np.array(im)
    pr(f"FIG {fn} size={_os.path.getsize(fn)} shape={arr.shape} unique={len(np.unique(arr.reshape(-1,arr.shape[2] if arr.ndim==3 else 1),axis=0)) if arr.ndim==3 else 'gray'}")
open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n")
print("DONE06")
