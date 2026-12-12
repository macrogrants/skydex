import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.spatial import cKDTree
TARGETS={
 "NGC1433":dict(ra=55.506354,dec=-47.222014,dist=9.04),
 "NGC3213":dict(ra=155.322197,dec=19.651721,dist=21.984),
 "NGC7145":dict(ra=328.334196,dec=-47.882563,dist=23.60),
 "PGC028923":dict(ra=150.043203,dec=2.155949,dist=27.79),
}
for v in TARGETS.values(): v["DM"]=5*np.log10(v["dist"]*1e6/10)
PR619=dict(ra=55.70085,dec=-47.53943)
def colour_err(M,a,b):
    ea=M[f"aper02_flux_err_{a}"].values; fa=M[f"aper02_flux_{a}"].values
    eb=M[f"aper02_flux_err_{b}"].values; fb=M[f"aper02_flux_{b}"].values
    sa=np.where((fa>0)&np.isfinite(ea),1.0857*np.abs(ea)/np.where(fa==0,np.nan,fa),np.nan)
    sb=np.where((fb>0)&np.isfinite(eb),1.0857*np.abs(eb)/np.where(fb==0,np.nan,fb),np.nan)
    return np.sqrt(sa**2+sb**2)

def analyse(name):
    cfg=TARGETS[name]; ra0,dec0=cfg["ra"],cfg["dec"]; DM=cfg["DM"]
    ka=206265.0/(cfg["dist"]*1e3)
    pc_per_as=(cfg["dist"]*1e6)/206265.0
    M=pd.read_parquet(f"work/muse_gc_outer/sample/{name}_matched.parquet")
    P=pd.read_parquet(f"work/muse_gc_outer/sample/{name}_f158pos.parquet")
    M["r_kpc"]=M.sep_arcsec.values/ka
    M["x_as"]=(M.ra.values-ra0)*np.cos(np.radians(dec0))*3600
    M["y_as"]=(M.dec.values-dec0)*3600
    M["col_062_158"]=M.mag_062.values-M.mag_158.values
    M["col_err"]=colour_err(M,"062","158")
    M["M158"]=M.mag_158.values-DM
    M["r50_pc"]=M.fluxfrac_radius_50_158.values*pc_per_as
    n0=len(M)
    base=np.isfinite(M.sn_158.values)&(M.sn_158.values>=8)&np.isfinite(M.sn_062.values)&(M.sn_062.values>=5)&np.isfinite(M.col_err.values)&(M.col_err.values<=0.40)&np.isfinite(M.nn_distance_158.values)&(M.nn_distance_158.values>=0.8)&np.isfinite(M.sharpness_158.values)&(np.abs(M.sharpness_158.values)<=2.0)
    colourmag=base&(M.col_062_158.values>=0.0)&(M.col_062_158.values<=3.0)&(M.M158.values>=-19.0)&(M.M158.values<=-9.0)
    r158=M.fluxfrac_radius_50_158.values; r062=M.fluxfrac_radius_50_062.values; ell=M.ellipticity_158.values
    ise=M.is_extended_158.values
    tierE=colourmag&np.isfinite(r158)&(r158>0.45)&(r158<=3.0)&np.isfinite(r062)&(r062>0.30)&np.isfinite(ell)&(ell<=0.75)&(ise==True)
    tierM=colourmag&np.isfinite(r158)&(r158>0.25)&(r158<=0.45)&np.isfinite(ell)&(ell<=0.75)&(~np.isfinite(r062)|(r062>0.20))
    brightcore=tierE&(M.M158.values>=-19.0)&(M.M158.values<=-13.0)
    print(f"\n=== {name} DM={DM:.2f} ka={ka:.2f}as/kpc pc/as={pc_per_as:.1f} matched={n0} base={int(base.sum())} colourmag={int(colourmag.sum())} TierE(allr)={int(tierE.sum())} TierM(allr)={int(tierM.sum())}",flush=True)
    px=(P.ra.values-ra0)*np.cos(np.radians(dec0))*3600; py=(P.dec.values-dec0)*3600
    tree=cKDTree(np.c_[px,py])
    step=float(np.clip(1.0*ka,8.0,30.0))
    Rmax=550*ka
    xs=np.arange(-Rmax,Rmax+step,step); ys=np.arange(-Rmax,Rmax+step,step)
    XX,YY=np.meshgrid(xs,ys); XX=XX.ravel(); YY=YY.ravel()
    print(f" coverage grid step={step:.1f}as npts={len(XX)} Rmax={Rmax/3600:.2f}deg",flush=True)
    d,_=tree.query(np.c_[XX,YY],k=2,workers=1)
    cov=(d[:,1]<=20.0)
    def area_frac(rin_kpc,rout_kpc,cx=0.0,cy=0.0):
        rr=np.hypot(XX-cx,YY-cy); sel=(rr>=rin_kpc*ka)&(rr<rout_kpc*ka)
        if not sel.any(): return 0.0,0.0
        geom=np.pi*((rout_kpc*ka)**2-(rin_kpc*ka)**2)
        A=cov[sel].sum()*step*step
        return float(A), float(A/geom if geom>0 else 0.0)
    bins=[(0,10),(10,25),(25,50),(50,100),(100,150),(150,250),(250,350)]
    bininfo={}
    for lo,hi in bins:
        A,f=area_frac(lo,hi); bininfo[(lo,hi)]=(A,f)
    A_P,f_P=area_frac(25,150); A_A,f_A=area_frac(175,275); A_ext,f_ext=area_frac(25,250)
    print(f" coverage P(25-150)={f_P:.3f} A(175-275)={f_A:.3f} ext(25-250)={f_ext:.3f}",flush=True)
    r=M.r_kpc.values
    def cnt(mask,lo,hi): return int((mask&(r>=lo)&(r<hi)).sum())
    nA_E=cnt(tierE,175,275)
    A_valid = (f_A>=0.10 and nA_E>=20)
    def excess(mask,label):
        n_in=cnt(mask,25,150); n_ann=cnt(mask,175,275)
        if A_A>0 and A_P>0:
            scale=A_P/A_A; exp=n_ann*scale; exc=n_in-exp; sig=np.sqrt(n_in+scale**2*n_ann)
        else:
            scale=np.nan; exp=np.nan; exc=np.nan; sig=np.nan
        nsig=float(exc/sig) if sig==sig and sig>0 else np.nan
        print(f"  {label}: P n={n_in} A n={n_ann} scale={scale:.3f} exp={exp:.1f} excess={exc:.1f} +- {sig:.1f} ({nsig:.2f}sig) Avald={A_valid}",flush=True)
        return dict(label=label,n_P=n_in,n_A=n_ann,scale=float(scale),expected=float(exp),excess=float(exc),sigma=float(sig),nsig=nsig)
    rows=[]
    rows.append(excess(tierE,"TierE primary"))
    rows.append(excess(tierM,"TierM secondary"))
    rows.append(excess(brightcore,"TierE brightcore M[-19,-13]"))
    rows.append(excess(colourmag,"colourmag any-size"))
    for lab,lo,hi in [("side_bright_M[-21,-19]",-21,-19),("side_faint_M[-9,-7]",-9,-7)]:
        sb=base&(M.col_062_158.values>=0.0)&(M.col_062_158.values<=3.0)&(M.M158.values>=lo)&(M.M158.values<hi)&np.isfinite(r158)&(r158>0.45)&(r158<=3.0)&np.isfinite(r062)&(r062>0.30)&np.isfinite(ell)&(ell<=0.75)&(ise==True)
        rows.append(excess(sb,lab))
    n_ext=cnt(tierE,25,250)
    if A_A>0:
        sc_ext=A_ext/A_A; exp_ext=nA_E*sc_ext; exc_ext=n_ext-exp_ext; sig_ext=np.sqrt(n_ext+sc_ext**2*nA_E)
    else:
        exp_ext=exc_ext=sig_ext=np.nan
    print(f"  TierE 25-250: n={n_ext} exp={exp_ext:.1f} excess={exc_ext:.1f} +- {sig_ext:.1f} cov={f_ext:.3f}",flush=True)
    binrows=[]
    for lo,hi in bins:
        Ab,fb=bininfo[(lo,hi)]
        nE=cnt(tierE,lo,hi); nM=cnt(tierM,lo,hi)
        expb=nA_E*(Ab/A_A) if A_A>0 else np.nan
        binrows.append(dict(target=name,bin=f"{lo}-{hi}kpc",n_tierE=nE,n_tierM=nM,covfrac=fb,expected_from_A=float(expb),excess_E=float(nE-expb)))
        print(f"  bin {lo}-{hi}: E={nE} M={nM} cov={fb:.3f} expA={expb:.1f}",flush=True)
    searched=0
    for (lo,hi),(Ab,fb) in bininfo.items():
        if fb>=0.5: searched=hi
    rng=np.random.default_rng(20261212)
    gx=M.x_as.values; gy=M.y_as.values
    geom_P=np.pi*((150*ka)**2-(25*ka)**2)
    offs=[]; offinfo=[]; tries=0
    while len(offs)<12 and tries<300:
        tries+=1
        ang=rng.uniform(0,2*np.pi); radk=rng.uniform(275,400); rad=radk*ka
        cx,cy=rad*np.cos(ang),rad*np.sin(ang)
        Aa,fa=area_frac(25,150,cx,cy)
        if fa<0.5: continue
        rr=np.hypot(gx-cx,gy-cy)/ka
        n1=int((tierE&(rr>=25)&(rr<150)).sum())
        ncorr=n1*(geom_P/Aa) if Aa>0 else np.nan
        offs.append(ncorr); offinfo.append(dict(cx_kpc=cx/ka,cy_kpc=cy/ka,covfrac=fa,n=n1,ncorr=ncorr))
        print(f"  offset {len(offs)} centre=({cx/ka:.0f},{cy/ka:.0f})kpc cov={fa:.2f} n={n1} ncorr={ncorr:.1f}",flush=True)
    offs=np.array(offs,float)
    off_mean=float(offs.mean()) if len(offs) else np.nan
    off_sd=float(offs.std(ddof=1)) if len(offs)>1 else np.nan
    real_corr=float(rows[0]["n_P"]*(geom_P/A_P)) if A_P>0 else np.nan
    print(f"  OFFSETS tries={tries} n={len(offs)} mean={off_mean:.1f} sd={off_sd:.1f} real_corr={real_corr:.1f} FAILED={len(offs)<8}",flush=True)
    pool=base&(r<350)&np.isfinite(M.col_062_158.values)
    idx=np.where(pool)[0]
    rr158=r158[idx]; rr062=r062[idx]; ee=ell[idx]; ii=ise[idx]
    morphmagE=(M.M158.values[idx]>=-19)&(M.M158.values[idx]<=-9)&np.isfinite(rr158)&(rr158>0.45)&(rr158<=3.0)&np.isfinite(rr062)&(rr062>0.30)&np.isfinite(ee)&(ee<=0.75)&(ii==True)
    inP=(r[idx]>=25)&(r[idx]<150)&morphmagE
    cols=M.col_062_158.values[idx]
    rng2=np.random.default_rng(20261212); scr=[]
    for it in range(50):
        pc=rng2.permutation(cols)
        scr.append(int((inP&(pc>=0.0)&(pc<=3.0)).sum()))
    scr=np.array(scr,float)
    print(f"  COLOUR-SCRAMBLE diag: mean={scr.mean():.1f} sd={scr.std(ddof=1):.1f} max={scr.max():.0f} realTierE_P={rows[0]['n_P']}",flush=True)
    pos=dict(pr619_in_sample=0,pr619_tierE=0,pr619_tierM=0,pr619_nearest_as=np.nan,pr619_r_kpc=np.nan)
    if name=="NGC1433":
        px0=(PR619["ra"]-ra0)*np.cos(np.radians(dec0))*3600; py0=(PR619["dec"]-dec0)*3600
        dd=np.hypot(gx-px0,gy-py0); j=int(np.argmin(dd))
        pos["pr619_nearest_as"]=float(dd[j]); pos["pr619_r_kpc"]=float(r[j])
        if dd[j]<=10.0:
            pos["pr619_in_sample"]=1; pos["pr619_tierE"]=int(bool(tierE[j])); pos["pr619_tierM"]=int(bool(tierM[j]))
            print(f"  PR619 nearest dist={dd[j]:.2f}as r={r[j]:.1f}kpc mag158={M.mag_158.values[j]:.2f} M158={M.M158.values[j]:.2f} col={M.col_062_158.values[j]:.2f} r50={r158[j]:.3f} ise={ise[j]} TierE={bool(tierE[j])}",flush=True)
        else:
            print(f"  PR619 nearest matched source {dd[j]:.1f}as away -> NOT in matched sample within 10as",flush=True)
    os.makedirs("work/muse_satellitehosts/results",exist_ok=True)
    cols_keep=[c for c in ["ra","dec","cell","sep_arcsec","r_kpc","x_as","y_as","mag_158","mag_062","M158","col_062_158","col_err","sn_158","sn_062","fluxfrac_radius_50_158","fluxfrac_radius_50_062","ellipticity_158","is_extended_158","r50_pc"] if c in M]
    for tier,mask,fn in [("E",tierE,"tierE"),("M",tierM,"tierM")]:
        sel=np.where(mask&(r>=25)&(r<150))[0]
        out=M.iloc[sel][cols_keep].copy(); out["target"]=name; out["tier"]=tier
        out.to_csv(f"work/muse_satellitehosts/results/{name}_{fn}_P.csv",index=False)
        print(f"  saved {name}_{fn}_P.csv n={len(out)}",flush=True)
    summ=dict(target=name,dist_mpc=cfg["dist"],DM=DM,pc_per_as=pc_per_as,n_matched=n0,n_base=int(base.sum()),
      cov_P=f_P,cov_A=f_A,cov_ext=f_ext,A_valid=int(A_valid),searched_kpc=searched,
      n_tierE_P=rows[0]["n_P"],n_tierE_A=rows[0]["n_A"],expected_E=rows[0]["expected"],excess_E=rows[0]["excess"],sigma_E=rows[0]["sigma"],nsig_E=rows[0]["nsig"],
      n_tierM_P=rows[1]["n_P"],excess_M=rows[1]["excess"],sigma_M=rows[1]["sigma"],
      n_bright_P=rows[2]["n_P"],excess_bright=rows[2]["excess"],sigma_bright=rows[2]["sigma"],nsig_bright=rows[2]["nsig"],
      side_bright_excess=rows[4]["excess"],side_faint_excess=rows[5]["excess"],
      n_ext_E=n_ext,excess_ext=float(exc_ext),sigma_ext=float(sig_ext),
      offset_n=len(offs),offset_mean=off_mean,offset_sd=off_sd,real_corr=real_corr,
      scramble_mean=float(scr.mean()),scramble_sd=float(scr.std(ddof=1)),scramble_max=float(scr.max()),**pos)
    pd.DataFrame([summ]).to_csv(f"work/muse_satellitehosts/results/{name}_summary.csv",index=False)
    pd.DataFrame(binrows).to_csv(f"work/muse_satellitehosts/results/{name}_bins.csv",index=False)
    pd.DataFrame(rows).to_csv(f"work/muse_satellitehosts/results/{name}_excess.csv",index=False)
    pd.DataFrame(offinfo).to_csv(f"work/muse_satellitehosts/results/{name}_offsets.csv",index=False)
    print(" summary:",summ,flush=True)
    return summ

if __name__=="__main__":
    infos=[analyse(n) for n in ["NGC1433","NGC3213","NGC7145","PGC028923"]]
    pd.DataFrame(infos).to_csv("work/muse_satellitehosts/results/summary_all.csv",index=False)
    print("done select")
