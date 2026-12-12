import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.spatial import cKDTree
TARGETS={
 "NGC1433":dict(ra=55.506354,dec=-47.222014,dist=9.04,peak=21.28),
 "NGC3213":dict(ra=155.322197,dec=19.651721,dist=21.984,peak=23.21),
 "NGC7145":dict(ra=328.334196,dec=-47.882563,dist=23.60,peak=23.36),
 "PGC028923":dict(ra=150.043203,dec=2.155949,dist=27.79,peak=23.72),
}
# peak = DM + (-8.5); DM=5log10(dist_Mpc*1e6/10)
for v in TARGETS.values(): v["peak"]=5*np.log10(v["dist"]*1e6/10)-8.5
def point_mask(M):
    m=np.ones(len(M),bool)
    m&=np.isfinite(M.sn_158.values)&(M.sn_158.values>=8)
    m&=np.isfinite(M.sn_062.values)&(M.sn_062.values>=5)
    m&=np.isfinite(M.fluxfrac_radius_50_158.values)&(M.fluxfrac_radius_50_158.values<=0.22)
    m&=np.isfinite(M.fluxfrac_radius_50_062.values)&(M.fluxfrac_radius_50_062.values<=0.20)
    m&=np.isfinite(M.sharpness_158.values)&(np.abs(M.sharpness_158.values)<=2.0)
    m&=np.isfinite(M.ellipticity_158.values)&(M.ellipticity_158.values<=0.5)
    m&=np.isfinite(M.is_extended_158.values)&(M.is_extended_158.values==0)
    m&=np.isfinite(M.nn_distance_158.values)&(M.nn_distance_158.values>=0.8)
    return m
def covered_area_arcsec2(tree,cx,cy,r_in,r_out,step=8.0):
    # grid in tangent plane rel target centre (arcsec); centre (cx,cy)
    R=r_out
    xs=np.arange(cx-R,cx+R+step,step); ys=np.arange(cy-R,cy+R+step,step)
    XX,YY=np.meshgrid(xs,ys); XX=XX.ravel(); YY=YY.ravel()
    rr=np.hypot(XX-cx,YY-cy); sel=(rr>=r_in)&(rr<r_out)
    XX,YY=XX[sel],YY[sel]
    if not len(XX): return 0.0,0.0
    d,_=tree.query(np.c_[XX,YY],k=2)
    cov=np.sum(d[:,1]<=20.0)
    frac=cov/len(XX)
    geom=np.pi*(r_out**2-r_in**2)
    return frac*geom,frac
def analyse(name):
    cfg=TARGETS[name]; ra0,dec0=cfg["ra"],cfg["dec"]
    ka=206265.0/(cfg["dist"]*1e3)  # arcsec per kpc
    M=pd.read_parquet(f"work/muse_gc/sample/{name}_matched.parquet")
    P=pd.read_parquet(f"work/muse_gc/sample/{name}_f158pos.parquet")
    print(f"\n=== {name} dist={cfg['dist']} Mpc peakF158={cfg['peak']:.2f} window={cfg['peak']-1.5:.2f}-{cfg['peak']+1.5:.2f} matched={len(M)}",flush=True)
    M["r_kpc"]=M.sep_arcsec.values/ka
    M["x_as"]=(M.ra.values-ra0)*np.cos(np.radians(dec0))*3600
    M["y_as"]=(M.dec.values-dec0)*3600
    M["col_062_158"]=M.mag_062.values-M.mag_158.values
    pm=point_mask(M)
    print(f" point-like sample: {pm.sum()} / {len(M)}",flush=True)
    gcmag=(M.mag_158.values>=cfg["peak"]-1.5)&(M.mag_158.values<=cfg["peak"]+1.5)
    gccol=(M.col_062_158.values>=0.7)&(M.col_062_158.values<=2.8)
    gc=pm&gcmag&gccol
    print(f" GC-box (point+colour+magwin): {gc.sum()} (all radii in build)",flush=True)
    # coverage tree from all f158 positions (tangent rel target)
    px=(P.ra.values-ra0)*np.cos(np.radians(dec0))*3600; py=(P.dec.values-dec0)*3600
    tree=cKDTree(np.c_[px,py])
    def area(rin_kpc,rout_kpc,cx=0.0,cy=0.0):
        return covered_area_arcsec2(tree,cx,cy,rin_kpc*ka,rout_kpc*ka)
    A_in,frac_in=area(2,35); A_ann,frac_ann=area(50,90)
    print(f" covered area primary 2-35kpc {A_in:.3e} as2 frac={frac_in:.3f}; annulus 50-90 {A_ann:.3e} frac={frac_ann:.3f}",flush=True)
    bins=[(0,2),(2,5),(5,10),(10,20),(20,35),(35,50)]
    rows=[]; summ=[]
    for lo,hi in bins:
        inn=gc&(M.r_kpc.values>=lo)&(M.r_kpc.values<hi)
        n=int(inn.sum())
        Ab,fb=area(lo,hi) if hi<=35 else (np.pi*((hi*ka)**2-(lo*ka)**2),np.nan)
        scale=Ab/A_ann if A_ann>0 else np.nan
        nann=int((gc&(M.r_kpc.values>=50)&(M.r_kpc.values<90)).sum())
        exp=nann*scale; exc=n-exp
        sig=np.sqrt(n+ (scale**2)*nann) if nann>=0 else np.nan
        rows.append(dict(target=name,bin=f"{lo}-{hi}kpc",n=n,covered_frac=fb,expected_ann=exp,excess=exc,sigma=exc/sig if sig>0 else np.nan))
        print(f"  bin {lo}-{hi}: n={n} covfrac={fb:.3f} expected={exp:.1f} excess={exc:.1f} ({exc/sig if sig>0 else 0:.2f} sigma)",flush=True)
    summ_rows=pd.DataFrame(rows)
    # primary totals
    n_in=int((gc&(M.r_kpc.values>=2)&(M.r_kpc.values<35)).sum())
    n_ann=int((gc&(M.r_kpc.values>=50)&(M.r_kpc.values<90)).sum())
    scale=A_in/A_ann; exp=n_ann*scale; exc=n_in-exp; sig=np.sqrt(n_in+scale**2*n_ann)
    print(f" PRIMARY 2-35kpc: n={n_in} annulus_n={n_ann} scale={scale:.4f} expected={exp:.1f} excess={exc:.1f} +- {sig:.1f} ({exc/sig:.2f} sigma)",flush=True)
    # peak +-1 mag
    pk=(M.mag_158.values>=cfg["peak"]-1.0)&(M.mag_158.values<=cfg["peak"]+1.0)
    gpk=pm&pk&gccol
    npk=int((gpk&(M.r_kpc.values>=2)&(M.r_kpc.values<35)).sum()); npka=int((gpk&(M.r_kpc.values>=50)&(M.r_kpc.values<90)).sum())
    epk=npk-npka*scale; spk=np.sqrt(npk+scale**2*npka)
    print(f" PEAK+-1mag: n={npk} expected={npka*scale:.1f} excess={epk:.1f} +- {spk:.1f} ({epk/spk if spk else 0:.2f} sigma)",flush=True)
    # magnitude profile (1-mag bins peak-2..+3), primary aperture vs annulus scaled
    magrows=[]
    for off in range(-2,3):
        lo=cfg["peak"]+off; hi=lo+1
        mb=(M.mag_158.values>=lo)&(M.mag_158.values<hi)
        mm=pm&mb&gccol
        n1=int((mm&(M.r_kpc.values>=2)&(M.r_kpc.values<35)).sum()); na=int((mm&(M.r_kpc.values>=50)&(M.r_kpc.values<90)).sum())
        e=n1-na*scale; s=np.sqrt(n1+scale**2*na)
        magrows.append(dict(target=name,mag_lo=lo,mag_hi=hi,n=n1,n_ann=na,expected=na*scale,excess=e,sigma=e/s if s>0 else np.nan))
        print(f"  mag {lo:.2f}-{hi:.2f}: n={n1} exp={na*scale:.1f} excess={e:.1f} ({e/s if s>0 else 0:.2f}s)",flush=True)
    # sidebands (adjacent 1.5 mag windows)
    for lab,lo,hi in [("bright_side",cfg["peak"]-3.0,cfg["peak"]-1.5),("faint_side",cfg["peak"]+1.5,cfg["peak"]+3.0)]:
        mb=(M.mag_158.values>=lo)&(M.mag_158.values<hi); mm=pm&mb&gccol
        n1=int((mm&(M.r_kpc.values>=2)&(M.r_kpc.values<35)).sum()); na=int((mm&(M.r_kpc.values>=50)&(M.r_kpc.values<90)).sum())
        e=n1-na*scale; s=np.sqrt(n1+scale**2*na)
        print(f"  {lab} {lo:.2f}-{hi:.2f}: n={n1} exp={na*scale:.1f} excess={e:.1f} ({e/s if s>0 else 0:.2f}s)",flush=True)
        magrows.append(dict(target=name,mag_lo=lo,mag_hi=hi,n=n1,n_ann=na,expected=na*scale,excess=e,sigma=e/s if s>0 else np.nan))
    # offset centres (frozen algorithm, seed 12345)
    rng=np.random.default_rng(12345)
    r35=35*ka
    off_counts=[]; off_info=[]
    tries=0
    gx=M.x_as.values; gy=M.y_as.values
    while len(off_counts)<12 and tries<300:
        tries+=1
        ang=rng.uniform(0,2*np.pi); rad=rng.uniform(2*r35,4*r35)
        cx,cy=rad*np.cos(ang),rad*np.sin(ang)
        Aa,fa=area(2,35,cx,cy)
        if fa<0.8: 
            continue
        if np.hypot(cx,cy)<r35+2*ka: continue
        rr=np.hypot(gx-cx,gy-cy)/ka
        n1=int((gc&(rr>=2)&(rr<35)).sum())
        # coverage-correct count to full aperture area
        geom=np.pi*((35*ka)**2-(2*ka)**2)
        ncorr=n1*(geom/Aa) if Aa>0 else np.nan
        off_counts.append(ncorr); off_info.append((cx/ka,cy/ka,fa,n1,ncorr))
        print(f"  offset {len(off_counts)}: centre_kpc=({cx/ka:.0f},{cy/ka:.0f}) covfrac={fa:.2f} n={n1} ncorr={ncorr:.1f}",flush=True)
    off_counts=np.array(off_counts,float)
    if len(off_counts):
        print(f" OFFSETS: n={len(off_counts)} mean={off_counts.mean():.1f} sd={off_counts.std(ddof=1) if len(off_counts)>1 else 0:.1f} real_n_corrected={n_in*(np.pi*((35*ka)**2-(2*ka)**2)/A_in) if A_in>0 else np.nan:.1f} (raw real {n_in}, primary covfrac {frac_in:.2f})",flush=True)
    # colour scramble control C: point sources r<90kpc, permute colours
    pool=pm&(M.r_kpc.values<90)&np.isfinite(M.col_062_158.values)&np.isfinite(M.mag_158.values)
    idx=np.where(pool)[0]
    cols=M.col_062_158.values[idx]; inprim=(M.r_kpc.values[idx]>=2)&(M.r_kpc.values[idx]<35)
    inmag=gcmag[idx]
    scr=[]
    rng2=np.random.default_rng(12345)
    for it in range(50):
        pc=rng2.permutation(cols)
        scr.append(int((inprim&inmag&(pc>=0.7)&(pc<=2.8)).sum()))
    scr=np.array(scr,float)
    print(f" COLOUR-SCRAMBLE (50): mean={scr.mean():.1f} sd={scr.std(ddof=1):.1f} max={scr.max():.0f} vs real_primary={n_in}",flush=True)
    # save
    os.makedirs("work/muse_gc/results",exist_ok=True)
    summ_rows.to_csv(f"work/muse_gc/results/{name}_radial_bins.csv",index=False)
    pd.DataFrame(magrows).to_csv(f"work/muse_gc/results/{name}_mag_profile.csv",index=False)
    cand=M[gc].copy()
    cand["target"]=name
    cand.to_csv(f"work/muse_gc/results/{name}_gcbox_allradii.csv",index=False)
    prim=M[gc&(M.r_kpc.values>=2)&(M.r_kpc.values<35)].copy()
    prim.to_csv(f"work/muse_gc/results/{name}_gcbox_primary.csv",index=False)
    info=dict(target=name,dist_mpc=cfg["dist"],peak=cfg["peak"],n_point=int(pm.sum()),n_gcbox_all=int(gc.sum()),
      A_primary=A_in,frac_primary=frac_in,A_annulus=A_ann,frac_annulus=frac_ann,
      n_primary=n_in,n_annulus=n_ann,expected=exp,excess=exc,sigma_primary=float(exc/sig) if sig>0 else np.nan,
      n_peak1=npk,excess_peak1=float(epk),sigma_peak1=float(epk/spk) if spk>0 else np.nan,
      offset_mean=float(off_counts.mean()) if len(off_counts) else np.nan,
      offset_sd=float(off_counts.std(ddof=1)) if len(off_counts)>1 else np.nan,
      offset_n=int(len(off_counts)),
      scramble_mean=float(scr.mean()),scramble_sd=float(scr.std(ddof=1)),scramble_max=float(scr.max()),
      real_corr=float(n_in*(np.pi*((35*ka)**2-(2*ka)**2)/A_in)) if A_in>0 else np.nan)
    pd.DataFrame([info]).to_csv(f"work/muse_gc/results/{name}_summary.csv",index=False)
    pd.DataFrame(off_info,columns=["cx_kpc","cy_kpc","covfrac","n","ncorr"]).to_csv(f"work/muse_gc/results/{name}_offsets.csv",index=False)
    print(" summary:",info,flush=True)
    return info
if __name__=="__main__":
    names=sys.argv[1:] or list(TARGETS)
    infos=[analyse(n) for n in names]
    pd.concat([pd.read_csv(f"work/muse_gc/results/{n}_summary.csv") for n in names]).to_csv("work/muse_gc/results/summary_all.csv",index=False)
    print("done")
