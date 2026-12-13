import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
OUT="work/muse_bdseq/results"; FIG="work/muse_bdseq/figs"; os.makedirs(FIG,exist_ok=True)
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
counts=pd.read_csv(f"{OUT}/counts_by_tier.csv"); cut=pd.read_csv(f"{OUT}/cutflow.csv"); inj=pd.read_csv(f"{OUT}/injections.csv")
lines=[]
def pr(s=""): lines.append(str(s)); print(s,flush=True)
pr("counts_by_tier:"); pr(counts.to_string(index=False))
for _,r in counts.iterrows():
    meanctrl=(r.shift_p07+r.shift_m07)/2; ratio=r.real/meanctrl if meanctrl else np.nan
    sig=(r.real-meanctrl)/np.sqrt(r.real+meanctrl) if meanctrl else np.nan
    rscr=r.real/r.scramble_mean if r.scramble_mean else np.nan; sigscr=(r.real-r.scramble_mean)/np.sqrt(r.real+r.scramble_mean)
    pr(f"EXCESS {int(r.prog)} tier{r.tier} real={int(r.real)} mean_shiftctrl={meanctrl:.1f} ratio={ratio:.2f} sigma={sig:.2f} scramble={r.scramble_mean:.1f} ratio_scr={rscr:.2f} sigma_scr={sigscr:.2f} boxfrac_clean={r.real/r.clean_n:.4f} thr2.9={int(r.shift_p14)}")
pr("cutflow:"); pr(cut.to_string(index=False))
pr("injections:"); pr(inj.to_string(index=False))
try: pr(open(f"{OUT}/gaia_canary_log.txt").read())
except Exception as e: pr(f"gaia canary log missing {e}")
candrows=[]
for prog in (1062,1084):
    p=pd.read_parquet(f"{OUT}/passers_gaia_{prog}.parquet")
    pr(f"GAIA {prog} AB={len(p)} A={int((p.tier=="A").sum())} B={int((p.tier=="B").sum())} matchA={int(p[p.tier=="A"].gaia_sep.notna().sum())} supA={int(p[p.tier=="A"].gaia_support.sum())} refA={int(p[p.tier=="A"].gaia_refute.sum())} nnlt1_AB={int((p.nn_parent_arcsec<1).sum())}")
    mh=p[p.gaia_sep.notna()]
    amb=int(((mh.gaia_MG>12)&(mh.gaia_MG<14)&(mh.gaia_bp_rp>=2.0)&(mh.gaia_plx_snr>3)).sum()) if len(mh) else 0
    pr(f" GAIAVIS {prog} matched_AB={len(mh)} sup= {int(mh.gaia_support.sum()) if len(mh) else 0} ref={int(mh.gaia_refute.sum()) if len(mh) else 0} ambig_MG12_14_red={amb}")
    try:
        sky=pd.read_csv(f"{OUT}/skydex_{prog}.csv")
        pr(f"SKYDEX {prog} TierA queries distinct={sky["query"].nunique()} rows={len(sky)} findings={sky["finding_id"].nunique()}")
        pr(sky.groupby("finding_id")["query"].nunique().sort_values(ascending=False).to_string())
        sky_hit=set(sky["query"].astype(str).unique())
    except Exception as e:
        pr(f"SKYDEX {prog} FAILED {e}"); sky_hit=set()
    pa=p[p.tier=="A"].reset_index(drop=True); pa["skydex_hit"]=[str(i) in sky_hit for i in range(len(pa))]
    pr(f" SKYDEXHIT {prog} tierA_passers_with_entry_lt2as={int(pa.skydex_hit.sum())}")
    pix=pd.read_csv(f"{OUT}/pixel_{prog}.csv") if os.path.exists(f"{OUT}/pixel_{prog}.csv") else pd.DataFrame()
    if len(pix):
        ok=int((pix.status=="ok").sum())
        pr(f"PIXEL {prog} nrows={len(pix)} ok={ok} growth_range={pix.growth.min():.3f}-{pix.growth.max():.3f} centroid_max_px={pix.centroid_off_px.max():.3f} latent_max={pix.latent_frac_of_pixel_f4.max():.2e}")
        pr(pix[["ra","dec","sample_kind","m_f158","growth","growth_ratio_to_stars","centroid_off_px","latent_frac_of_pixel_f4","l4_dmag_vs_parent","status"]].to_string(index=False))
    sup=p[p.gaia_support].drop_duplicates("gaia_source_id").copy()
    sim=pd.read_csv(f"{OUT}/simbad_sample.csv"); sim=sim[sim.prog==prog]
    for _,r in sup.iterrows():
        insky=False
        if r.tier=="A":
            idxs=np.where((np.abs(pa.ra.values-r.ra)<1e-9)&(np.abs(pa.dec.values-r.dec)<1e-9))[0]
            insky=bool(idxs.size and pa.skydex_hit.values[idxs[0]])
        pr2=pix[(np.abs(pix.ra-r.ra)<1e-6)&(np.abs(pix.dec-r.dec)<1e-6)] if len(pix) else pix
        pixel_ok=bool(len(pr2) and (pr2.status.values[0]=="ok") and (pr2.latent_frac_of_pixel_f4.values[0]<0.2))
        simhit=sim[(np.abs(sim.ra-r.ra)<1e-6)&(np.abs(sim.dec-r.dec)<1e-6)]
        simtxt=simhit.simbad.values[0] if len(simhit) else "not in simbad sample"
        known_bd=("BD" in simtxt or "UCD" in simtxt)
        claimed=bool(pixel_ok and r.nn_parent_arcsec>=1.0 and not insky and not known_bd and not r.gaia_refute)
        candrows.append(dict(prog=prog,ra=r.ra,dec=r.dec,m_f158=r.m_f158,C1=r.C1,C2=r.C2,C3=r.C3,C4=r.C4,tier=r.tier,gaia_G=r.gaia_G,gaia_bp_rp=r.gaia_bp_rp,gaia_MG=r.gaia_MG,gaia_plx=r.gaia_plx,gaia_plx_snr=r.gaia_plx_snr,gaia_pmra=r.gaia_pmra,gaia_pmdec=r.gaia_pmdec,nn=r.nn_parent_arcsec,pixel_ok=pixel_ok,skydex_lt2as=insky,simbad_known_bd=known_bd,claimed_gaia_supported=claimed,simbad=simtxt))
    pr(f"SUPPORT {prog} unique={len(sup)}")
    if len(sup): pr(sup[["ra","dec","m_f158","C1","C2","C3","C4","tier","gaia_G","gaia_bp_rp","gaia_MG","gaia_plx","nn_parent_arcsec"]].to_string(index=False))
cand=pd.DataFrame(candrows); cand.to_csv(f"{OUT}/gaia_support_disposition.csv",index=False)
pr("CANDIDATE DISPOSITION (gaia_support unique):"); pr(cand.to_string(index=False) if len(cand) else "none")
pr(f"CLAIMED_GAIA_SUPPORTED total={int(cand.claimed_gaia_supported.sum()) if len(cand) else 0}")
def overlap(label,ra,dec,prog):
    try:
        a=pd.read_parquet(f"{OUT}/passers_gaia_{prog}.parquet")
        if len(a)==0 or len(ra)==0: pr(f"OVERLAP {label} {prog} n=0"); return
        tr=cKDTree(sph(a.ra.values,a.dec.values)); dd,_=tr.query(sph(np.asarray(ra),np.asarray(dec)),k=1)
        pr(f"OVERLAP {label} {prog} list_n={len(ra)} within2as_of_bdseq_tierAB={int((dd*206265<2).sum())}")
    except Exception as e: pr(f"OVERLAP {label} {prog} FAILED {e}")
try:
    carb=pd.read_csv("work/muse_carbonstars/candidates_carbon.csv"); pr(f"carbon candidates cols={list(carb.columns)[:12]} n={len(carb)}")
    rac="ra" if "ra" in carb else carb.columns[0]; decc="dec" if "dec" in carb else carb.columns[1]
    for prog in (1062,1084):
        sub=carb[carb.prog==prog] if "prog" in carb else carb
        overlap("carbonstars_candidates",sub[rac].values,sub[decc].values,prog)
except Exception as e: pr(f"carbon overlap FAILED {e}")
for prog in (1062,1084):
    for other in ("muse_wdseq","muse_wdcool"):
        fp=f"work/{other}/results/passers_{prog}.parquet"
        if os.path.exists(fp):
            try:
                b=pd.read_parquet(fp); overlap(other,b.ra.values,b.dec.values,prog)
            except Exception as e: pr(f"overlap {other} {prog} FAILED {e}")
try:
    pm=pd.read_csv("work/ucd/final/candidates_b1.csv")
    for field,prog in (("edfs1062",1062),("p1084_p00",1084)):
        sub=pm[pm.field==field]
        if len(sub): overlap(f"ucd_b1_{field}",sub.ra.values,sub.dec.values,prog)
except Exception as e: pr(f"ucd overlap FAILED {e}")
for prog in (1062,1084):
    d=pd.read_parquet(f"{OUT}/calib_{prog}.parquet")
    m=np.isfinite(d.m_f158)&(d.m_f158>=18)&(d.m_f158<26.5)&(d.ext_f158<0.2)&(d.ext_f106<0.2)&(d.sn_f158>=10)&(d.sn_f106>=8)&(d.sn_f129>=8)&(d.sn_f087>=5)&(d.sn_f184>=5)&np.isfinite(d.m_f087)&np.isfinite(d.m_f106)&np.isfinite(d.m_f129)&np.isfinite(d.m_f184)
    s=d[m]; C1=s.m_f087.values-s.m_f158.values; C2=s.m_f106.values-s.m_f158.values; C3=s.m_f129.values-s.m_f158.values; M=s.m_f158.values
    gw=pd.read_csv(f"{OUT}/gaia_controls_{prog}.csv"); ultra=gw[gw["sample"]=="ultracool_MG14"]
    uc1=ultra.m_f087_roman.values-ultra.m_f158_roman.values; uc2=ultra.m_f106_roman.values-ultra.m_f158_roman.values; uc3=ultra.m_f129_roman.values-ultra.m_f158_roman.values; um=ultra.m_f158_roman.values
    fig,axes=plt.subplots(1,2,figsize=(11,5),gridspec_kw={"width_ratios":[1.25,1]})
    ax=axes[0]
    h=ax.hist2d(C1,M,bins=[np.linspace(-1,4,101),np.linspace(18,26.5,86)],cmap="viridis",norm=matplotlib.colors.LogNorm(vmin=1))
    fig.colorbar(h[3],ax=ax,label="clean sources per bin")
    for thr,lab,col,ls in [(1.5,"frozen C1>=1.50","red","-"),(2.2,"shifted +0.7","0.35","--"),(0.8,"shifted -0.7","0.35","--")]:
        ax.axvline(thr,color=col,ls=ls,lw=1.5 if col=="red" else 1,label=lab)
    ax.axhline(23,color="0.35",ls=":",lw=1,label="tier A/B edge")
    ax.plot(uc1,um,"*",ms=13,mfc="red",mec="white",label="Gaia ultracool control (MG>=14)")
    sup=cand[cand.prog==prog] if len(cand) else cand
    if len(sup): ax.plot(sup.C1.values,sup.m_f158.values,"D",ms=7,mfc="none",mec="red",mew=1.8,label="Gaia-supported passers")
    ax.set_xlim(-1,4); ax.set_ylim(26.5,18); ax.set_xlabel("F087$-$F158"); ax.set_ylabel("F158 (AB mag)")
    ax.set_title(f"Program {prog} L/T CMD: frozen box vs shifted C1 controls"); ax.legend(fontsize=7,loc="lower right")
    ax2=axes[1]
    ax2.hist2d(C2,C3,bins=[np.linspace(-1.5,2.5,81),np.linspace(-2,2,81)],cmap="viridis",norm=matplotlib.colors.LogNorm(vmin=1))
    ax2.plot(uc2,uc3,"*",ms=12,mfc="red",mec="white",label="Gaia ultracool")
    ax2.axvspan(-0.8,1.3,color="red",alpha=0.12); ax2.axhspan(-1.3,0.9,color="red",alpha=0.12)
    ax2.set_xlim(-1.5,2.5); ax2.set_ylim(-2,2); ax2.set_xlabel("F106$-$F158"); ax2.set_ylabel("F129$-$F158"); ax2.set_title("Colour-colour: L/T locus box (shaded)"); ax2.legend(fontsize=7,loc="lower right")
    fig.tight_layout(); fn=f"{FIG}/cmd_{prog}.png"; fig.savefig(fn,dpi=110); plt.close(fig)
    from PIL import Image
    im=Image.open(fn); arr=np.array(im); shp=arr.shape
    nuniq=len(np.unique(arr.reshape(-1,shp[2]),axis=0)) if arr.ndim==3 else -1
    pr(f"FIG {fn} size={os.path.getsize(fn)} shape={shp} unique={nuniq}")
open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n")
print("DONE06")
