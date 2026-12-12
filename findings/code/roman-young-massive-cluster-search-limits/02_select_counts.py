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
def colour_err(M,a,b):
    # sigma(mag_a-mag_b) from aper02 flux errs: 1.0857*err/flux
    ea=M[f"aper02_flux_err_{a}"].values; fa=M[f"aper02_flux_{a}"].values
    eb=M[f"aper02_flux_err_{b}"].values; fb=M[f"aper02_flux_{b}"].values
    sa=np.where((fa>0)&np.isfinite(ea),1.0857*np.abs(ea)/np.where(fa==0,np.nan,fa),np.nan)
    sb=np.where((fb>0)&np.isfinite(eb),1.0857*np.abs(eb)/np.where(fb==0,np.nan,fb),np.nan)
    return np.sqrt(sa**2+sb**2)

def analyse(name):
    cfg=TARGETS[name]; ra0,dec0=cfg["ra"],cfg["dec"]; DM=cfg["DM"]
    ka=206265.0/(cfg["dist"]*1e3)
    M=pd.read_parquet(f"work/muse_gc/sample/{name}_matched.parquet")
    P=pd.read_parquet(f"work/muse_gc/sample/{name}_f158pos.parquet")
    M["r_kpc"]=M.sep_arcsec.values/ka
    M["x_as"]=(M.ra.values-ra0)*np.cos(np.radians(dec0))*3600
    M["y_as"]=(M.dec.values-dec0)*3600
    M["col_062_158"]=M.mag_062.values-M.mag_158.values
    M["col_err"]=colour_err(M,"062","158")
    M["M158"]=M.mag_158.values-DM
    n0=len(M)
    base=np.isfinite(M.sn_158.values)&(M.sn_158.values>=8)&np.isfinite(M.sn_062.values)&(M.sn_062.values>=5)&np.isfinite(M.col_err.values)&(M.col_err.values<=0.35)&np.isfinite(M.nn_distance_158.values)&(M.nn_distance_158.values>=0.8)&np.isfinite(M.sharpness_158.values)&(np.abs(M.sharpness_158.values)<=2.0)
    blue=base&(M.col_062_158.values>=-0.6)&(M.col_062_158.values<=0.9)
    magm=blue&(M.M158.values>=-15.0)&(M.M158.values<=-8.5)
    tierA=magm&np.isfinite(M.fluxfrac_radius_50_158.values)&(M.fluxfrac_radius_50_158.values>0.18)&(M.fluxfrac_radius_50_158.values<=0.45)&np.isfinite(M.fluxfrac_radius_50_062.values)&(M.fluxfrac_radius_50_062.values<=0.40)&np.isfinite(M.ellipticity_158.values)&(M.ellipticity_158.values<=0.45)
    # ell062 where finite
    if "ellipticity_062" in M:
        e=M.ellipticity_062.values; tierA=tierA&(~np.isfinite(e)|(e<=0.55))
    tierB=magm&np.isfinite(M.fluxfrac_radius_50_158.values)&(M.fluxfrac_radius_50_158.values>=0.08)&(M.fluxfrac_radius_50_158.values<=0.18)&np.isfinite(M.ellipticity_158.values)&(M.ellipticity_158.values<=0.45)
    print(f"\n=== {name} DM={DM:.2f} ka={ka:.2f}as/kpc matched={n0} base={base.sum()} blue={blue.sum()} blue+mag={magm.sum()} TierA(allr)={tierA.sum()} TierB(allr)={tierB.sum()}",flush=True)
    # coverage grid once, radius 115 kpc
    px=(P.ra.values-ra0)*np.cos(np.radians(dec0))*3600; py=(P.dec.values-dec0)*3600
    tree=cKDTree(np.c_[px,py])
    Rmax=115*ka; step=8.0
    xs=np.arange(-Rmax,Rmax+step,step); ys=np.arange(-Rmax,Rmax+step,step)
    XX,YY=np.meshgrid(xs,ys); XX=XX.ravel(); YY=YY.ravel()
    d,_=tree.query(np.c_[XX,YY],k=2)
    cov=(d[:,1]<=20.0)
    def area_frac(rin_kpc,rout_kpc,cx=0.0,cy=0.0):
        rr=np.hypot(XX-cx,YY-cy); sel=(rr>=rin_kpc*ka)&(rr<rout_kpc*ka)
        if not sel.any(): return 0.0,0.0
        geom=np.pi*((rout_kpc*ka)**2-(rin_kpc*ka)**2)
        A=cov[sel].sum()*step*step
        return A, A/geom if geom>0 else 0.0
    A_disc,f_disc=area_frac(1,20); A_ann,f_ann=area_frac(30,60)
    print(f" coverage disc(1-20) frac={f_disc:.3f} annulus(30-60) frac={f_ann:.3f}",flush=True)
    def excess(mask,label):
        n_in=int((mask&(M.r_kpc.values>=1)&(M.r_kpc.values<20)).sum())
        n_ann=int((mask&(M.r_kpc.values>=30)&(M.r_kpc.values<60)).sum())
        scale=A_disc/A_ann if A_ann>0 else np.nan
        exp=n_ann*scale; exc=n_in-exp; sig=np.sqrt(n_in+scale**2*n_ann) if np.isfinite(scale) else np.nan
        print(f"  {label}: disc n={n_in} ann n={n_ann} scale={scale:.3f} exp={exp:.1f} excess={exc:.1f} +- {sig:.1f} ({exc/sig if sig else 0:.2f}sig)",flush=True)
        return dict(label=label,n_disc=n_in,n_ann=n_ann,scale=scale,expected=exp,excess=exc,sigma=sig,nsig=float(exc/sig) if sig else np.nan)
    rows=[]
    rows.append(excess(tierA,"TierA primary"))
    rows.append(excess(tierB,"TierB point-blue"))
    rows.append(excess(magm,"blue+mag any-size"))
    bright=tierA&(M.M158.values>=-13.0)
    rows.append(excess(bright,"TierA bright-core M[-13,-8.5]"))
    # sidebands
    for lab,lo,hi in [("bright_side_M[-17,-15]",-17,-15),("faint_side_M[-8.5,-6.5]",-8.5,-6.5)]:
        sb=base&(M.col_062_158.values>=-0.6)&(M.col_062_158.values<=0.9)&(M.M158.values>=lo)&(M.M158.values<hi)&np.isfinite(M.fluxfrac_radius_50_158.values)&(M.fluxfrac_radius_50_158.values>0.18)&(M.fluxfrac_radius_50_158.values<=0.45)&np.isfinite(M.fluxfrac_radius_50_062.values)&(M.fluxfrac_radius_50_062.values<=0.40)&np.isfinite(M.ellipticity_158.values)&(M.ellipticity_158.values<=0.45)
        rows.append(excess(sb,lab))
    # radial bins TierA
    binrows=[]
    scale=A_disc/A_ann if A_ann>0 else np.nan
    for lo,hi in [(0,1),(1,5),(5,10),(10,20),(20,30),(30,60)]:
        Ab,fb=area_frac(lo,hi) if hi<=60 else (np.nan,np.nan)
        n=int((tierA&(M.r_kpc.values>=lo)&(M.r_kpc.values<hi)).sum())
        nb=int((tierB&(M.r_kpc.values>=lo)&(M.r_kpc.values<hi)).sum())
        nann=int((tierA&(M.r_kpc.values>=30)&(M.r_kpc.values<60)).sum())
        exp=nann*(Ab/A_ann) if A_ann>0 else np.nan
        exc=n-exp; sig=np.sqrt(n+(Ab/A_ann)**2*nann) if A_ann>0 else np.nan
        binrows.append(dict(target=name,bin=f"{lo}-{hi}kpc",n_tierA=n,n_tierB=nb,covfrac=fb,expected_from_ann=exp,excess=exc,sigma_pool=sig))
        print(f"  bin {lo}-{hi}: TierA={n} TierB={nb} cov={fb:.3f} expA={exp:.1f} excA={exc:.1f}",flush=True)
    # offsets
    rng=np.random.default_rng(20261212)
    offs=[]; offinfo=[]
    gx=M.x_as.values; gy=M.y_as.values
    geom_disc=np.pi*((20*ka)**2-(1*ka)**2)
    tries=0
    while len(offs)<12 and tries<300:
        tries+=1
        ang=rng.uniform(0,2*np.pi); radk=rng.uniform(45,90); rad=radk*ka
        cx,cy=rad*np.cos(ang),rad*np.sin(ang)
        Aa,fa=area_frac(1,20,cx,cy)
        if fa<0.5: continue
        rr=np.hypot(gx-cx,gy-cy)/ka
        n1=int((tierA&(rr>=1)&(rr<20)).sum())
        ncorr=n1*(geom_disc/Aa) if Aa>0 else np.nan
        offs.append(ncorr); offinfo.append(dict(cx_kpc=cx/ka,cy_kpc=cy/ka,covfrac=fa,n=n1,ncorr=ncorr))
        print(f"  offset {len(offs)} centre=({cx/ka:.0f},{cy/ka:.0f})kpc cov={fa:.2f} n={n1} ncorr={ncorr:.1f}",flush=True)
    offs=np.array(offs,float)
    off_mean=float(offs.mean()) if len(offs) else np.nan
    off_sd=float(offs.std(ddof=1)) if len(offs)>1 else np.nan
    real_corr=float(rows[0]["n_disc"]*(geom_disc/A_disc)) if A_disc>0 else np.nan
    print(f"  OFFSETS n={len(offs)} mean={off_mean:.1f} sd={off_sd:.1f} real_disc={rows[0]['n_disc']} real_corr={real_corr:.1f}",flush=True)
    # colour scramble diagnostic: pool base r<90, permute colour among TierA-morphology+mag sources?
    # Frozen: permute F062-F158 among base sources r<90; count sources with mag+TierA morph (colour originally on source) in disc whose permuted colour in blue box.
    pool=base&(M.r_kpc.values<90)&np.isfinite(M.col_062_158.values)
    idx=np.where(pool)[0]
    morphmag=(M.M158.values[idx]>=-15)&(M.M158.values[idx]<=-8.5)&np.isfinite(M.fluxfrac_radius_50_158.values[idx])&(M.fluxfrac_radius_50_158.values[idx]>0.18)&(M.fluxfrac_radius_50_158.values[idx]<=0.45)&np.isfinite(M.fluxfrac_radius_50_062.values[idx])&(M.fluxfrac_radius_50_062.values[idx]<=0.40)&np.isfinite(M.ellipticity_158.values[idx])&(M.ellipticity_158.values[idx]<=0.45)
    ind=(M.r_kpc.values[idx]>=1)&(M.r_kpc.values[idx]<20)&morphmag
    cols=M.col_062_158.values[idx]
    rng2=np.random.default_rng(20261212); scr=[]
    for it in range(50):
        pc=rng2.permutation(cols)
        scr.append(int((ind&(pc>=-0.6)&(pc<=0.9)).sum()))
    scr=np.array(scr,float)
    print(f"  COLOUR-SCRAMBLE diag: mean={scr.mean():.1f} sd={scr.std(ddof=1):.1f} max={scr.max():.0f} real={rows[0]['n_disc']}",flush=True)
    # positive-control recovery: SIMBAD known cluster/HII in disc vs TierA/B
    posrec=dict(n_known=0,n_tierA=0,n_tierB=0)
    try:
        K=pd.read_csv("work/muse_ymclusters/results/simbad_known_cluster_hii.csv")
        K=K[K.target==name]
        posrec["n_known"]=len(K)
        if len(K):
            # match within 2 arcsec to matched sample rows
            from scipy.spatial import cKDTree as KD
            tree2=KD(np.c_[M.x_as.values,M.y_as.values])
            for _,kr in K.iterrows():
                kx=(kr.ra-ra0)*np.cos(np.radians(dec0))*3600; ky=(kr.dec-dec0)*3600
                dd,ii=tree2.query([kx,ky])
                if dd<=2.0:
                    if tierA[ii]: posrec["n_tierA"]+=1
                    if tierB[ii]: posrec["n_tierB"]+=1
        print(f"  POSITIVE-CONTROL known Cl/HII in disc cone: {posrec}",flush=True)
    except Exception as e:
        print(f"  positive-control recovery unavailable: {e!r}",flush=True)
    # secondary colour flags for disc TierA
    def sec_flag(rowidx):
        flags=[]
        for suf,lo,hi in [("106",-0.8,1.0),("129",-0.8,0.9)]:
            if f"mag_{suf}" in M and f"sn_{suf}" in M:
                if np.isfinite(M[f"mag_{suf}"].values[rowidx]) and M[f"sn_{suf}"].values[rowidx]>=5:
                    c=M[f"mag_{suf}"].values[rowidx]-M.mag_158.values[rowidx]
                    ce=colour_err(M.iloc[[rowidx]],suf,"158")[0]
                    if c<lo-2*ce or c>hi+2*ce: flags.append(f"{suf}out")
        if "mag_184" in M and "sn_184" in M:
            ri=rowidx
            if np.isfinite(M.mag_184.values[ri]) and M.sn_184.values[ri]>=5:
                c=M.mag_158.values[ri]-M.mag_184.values[ri]; ce=colour_err(M.iloc[[ri]],"158","184")[0]
                if c<-1.0-2*ce or c>1.0+2*ce: flags.append("184out")
        return ";".join(flags)
    os.makedirs("work/muse_ymclusters/results",exist_ok=True)
    cols_keep=[c for c in ["ra","dec","cell","sep_arcsec","r_kpc","x_as","y_as","mag_158","mag_062","M158","col_062_158","col_err","sn_158","sn_062","fluxfrac_radius_50_158","fluxfrac_radius_50_062","ellipticity_158","ellipticity_062","sharpness_158","nn_distance_158"] if c in M]
    for tier,mask,fn in [("A",tierA,"tierA"),("B",tierB,"tierB")]:
        sel=np.where(mask&(M.r_kpc.values>=1)&(M.r_kpc.values<20))[0]
        out=M.iloc[sel][cols_keep].copy()
        out["target"]=name; out["tier"]=tier
        out["sec_flag"]=[sec_flag(i) for i in sel]
        # extra secondary colours
        for suf in ["106","129","184","087","213"]:
            if f"mag_{suf}" in M: out[f"col_{suf}_158"]=M[f"mag_{suf}"].values[sel]-M.mag_158.values[sel]
        out.to_csv(f"work/muse_ymclusters/results/{name}_{fn}_disc.csv",index=False)
        print(f"  saved {name}_{fn}_disc.csv n={len(out)}",flush=True)
    summ=dict(target=name,dist_mpc=cfg["dist"],DM=DM,n_matched=n0,n_base=int(base.sum()),
      f_disc=f_disc,f_ann=f_ann,A_disc=A_disc,A_ann=A_ann,
      n_tierA_disc=rows[0]["n_disc"],n_tierA_ann=rows[0]["n_ann"],excess_tierA=rows[0]["excess"],sigma_tierA=rows[0]["sigma"],nsig_tierA=rows[0]["nsig"],
      n_tierB_disc=rows[1]["n_disc"],n_tierB_ann=rows[1]["n_ann"],excess_tierB=rows[1]["excess"],
      n_brightcore_disc=rows[3]["n_disc"],excess_brightcore=rows[3]["excess"],nsig_brightcore=rows[3]["nsig"],
      offset_n=len(offs),offset_mean=off_mean,offset_sd=off_sd,real_corr=real_corr,
      scramble_mean=float(scr.mean()),scramble_sd=float(scr.std(ddof=1)),scramble_max=float(scr.max()),
      pos_known=posrec["n_known"],pos_tierA=posrec["n_tierA"],pos_tierB=posrec["n_tierB"])
    # attach sideband excesses
    summ["excess_bright_side"]=rows[4]["excess"]; summ["excess_faint_side"]=rows[5]["excess"]
    pd.DataFrame([summ]).to_csv(f"work/muse_ymclusters/results/{name}_summary.csv",index=False)
    pd.DataFrame(binrows).to_csv(f"work/muse_ymclusters/results/{name}_bins.csv",index=False)
    pd.DataFrame(rows).to_csv(f"work/muse_ymclusters/results/{name}_excess.csv",index=False)
    pd.DataFrame(offinfo).to_csv(f"work/muse_ymclusters/results/{name}_offsets.csv",index=False)
    print(" summary:",summ,flush=True)
    return summ

if __name__=="__main__":
    names=["NGC1433","NGC3213","NGC7145","PGC028923"]
    infos=[analyse(n) for n in names]
    pd.DataFrame(infos).to_csv("work/muse_ymclusters/results/summary_all.csv",index=False)
    print("done select")
