import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, math
from scipy.spatial import cKDTree
OUT="work/muse_fgstars/results"
EPOCH=2026.8; RADIUS=1.0/3600.0
def sep_arcsec(ra1,dec1,ra2,dec2):
    dra=(np.asarray(ra1)-np.asarray(ra2)+180)%360-180
    return np.hypot(dra*np.cos(np.radians((np.asarray(dec1)+np.asarray(dec2))/2)), np.asarray(dec1)-np.asarray(dec2))*3600.0
# --- synthetic known-pair unit test BEFORE any real matching ---
for dec0 in (2.0,-49.0,73.0):
    dra_as=10.0/math.cos(math.radians(dec0))
    d=float(sep_arcsec(100.0,dec0,100.0+dra_as/3600.0,dec0))
    print(f"UNIT pair dec={dec0} recovered {d:.3f} arcsec (expect 10.0)",flush=True)
    assert abs(d-10.0)<0.05, "arcsec unit test FAILED"
print("UNIT TEST PASSED",flush=True)
def propagate(G):
    ref=np.where(np.isfinite(G.ref_epoch.values),G.ref_epoch.values,2016.0)
    dt=EPOCH-ref
    pmra=np.where(np.isfinite(G.pmra.values),G.pmra.values,0.0)
    pmdec=np.where(np.isfinite(G.pmdec.values),G.pmdec.values,0.0)
    decr=np.radians(G.dec.values)
    ra_p=G.ra.values+(pmra*dt/3.6e6)/np.cos(decr)
    dec_p=G.dec.values+pmdec*dt/3.6e6
    return ra_p,dec_p
def xy(ra,dec,dec0):
    return np.column_stack([ra*np.cos(np.radians(dec0)),dec])
def load_roman(prog):
    cols=["ra","dec","m158","sn158","pf158","r50158","fwhm158","kron062","kron062_e","kron106","kron106_e"]
    R=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=cols)
    # R_ALL_MATCH
    rall=R[np.isfinite(R.ra)&np.isfinite(R.dec)&np.isfinite(R.m158)&(R.sn158>=5)].copy()
    # R_BRIGHT
    rb=R[np.isfinite(R.ra)&np.isfinite(R.dec)&np.isfinite(R.m158)&(R.sn158>=10)&(R.m158>=17.0)&(R.m158<=21.0)&(R.pf158==0)&(R.r50158<0.15)&(R.fwhm158<0.22)].copy()
    other="kron062" if prog in ("1049","1062") else "kron106"
    fl=rb[other].values; fle=rb[other+"_e"].values
    with np.errstate(invalid="ignore",divide="ignore"):
        moth=np.where((fl>0)&np.isfinite(fl),31.4-2.5*np.log10(np.where(fl>0,fl,np.nan)),np.nan)
        ok=(fl>0)&np.isfinite(fl)&np.isfinite(fle)&(fle>0)&(fl/np.where(fle>0,fle,np.nan)>=3)
    rb["colour"]=np.where(ok,moth-rb.m158.values,np.nan)
    print(prog,"R_ALL_MATCH",len(rall),"R_BRIGHT",len(rb),flush=True)
    return rall,rb
summary=[]; r2gbins=[]; matched_rows=[]
SHIFTS=[("E+60",60/3600.0,0.0),("W-60",-60/3600.0,0.0),("N+60",0.0,60/3600.0),("S-60",0.0,-60/3600.0),("real",0.0,0.0)]
for prog in ("1049","1062","1084"):
    G=pd.read_parquet(f"{OUT}/gaia_tiers_{prog}.parquet")
    G=G[np.isfinite(G.ra.values)&np.isfinite(G.dec.values)].copy()
    ra_p,dec_p=propagate(G); G["ra_p"]=ra_p; G["dec_p"]=dec_p
    dec0=float(np.median(G.dec.values))
    gxy=xy(ra_p,dec_p,dec0)
    rall,rb=load_roman(prog)
    rxy=xy(rall.ra.values,rall.dec.values,dec0)
    rtree=cKDTree(rxy)
    rbxy=xy(rb.ra.values,rb.dec.values,dec0)
    ptlike_counter=(rall.r50158.values<0.15)&(rall.fwhm158.values<0.22)
    tiers={"GQ21":G.GQ21.values,"PLX3":G.PLX3.values&G.GQ21.values,"PLX5":G.PLX5.values&G.GQ21.values,
           "PLX5_CLEAN":G.PLX5_CLEAN.values&G.GQ21.values,"NEAR1K":G.NEAR1K.values&G.GQ21.values,
           "PM20":G.PM20.values&G.GQ21.values}
    for sname,sx,sy in SHIFTS:
        dist,idx=rtree.query(gxy+np.array([sx,sy]),k=1,workers=1)
        hit=dist<=RADIUS
        for tname,mask in tiers.items():
            n=int(mask.sum()); nh=int((mask&hit).sum())
            row=dict(prog=prog,shift=sname,tier=tname,n_gaia=n,n_match=nh,frac=(nh/n if n else np.nan))
            if sname=="real":
                row["n_match_pointlike_counterpart"]=int((mask&hit&ptlike_counter[idx]).sum())
                sub=mask&hit
                row["med_sep_arcsec"]=float(np.median(dist[sub]*3600.0)) if sub.sum() else np.nan
                row["p90_sep_arcsec"]=float(np.percentile(dist[sub]*3600.0,90)) if sub.sum() else np.nan
                if tname=="PLX5":
                    mm=G[sub].copy(); mm["sep_as"]=dist[sub]*3600.0
                    mm["roman_m158"]=rall.m158.values[idx[sub]]; mm["roman_ra"]=rall.ra.values[idx[sub]]; mm["roman_dec"]=rall.dec.values[idx[sub]]
                    matched_rows.append(mm[["source_id","ra","dec","ra_p","dec_p","phot_g_mean_mag","bp_rp","parallax","parallax_error","dist_pc","pm_tot","sep_as","roman_m158","roman_ra","roman_dec","prog"]])
            summary.append(row)
        # R2G for this shift: match Roman bright sample to (shifted) Gaia
        gtree=cKDTree(gxy+np.array([sx,sy]))
        d2,i2=gtree.query(rbxy,k=1,workers=1); h2=d2<=RADIUS
        g_any=np.ones(len(G),dtype=bool); g_plx3=G.PLX3.values; g_plx5=G.PLX5.values; g_clean=G.PLX5_CLEAN.values
        rrow=dict(prog=prog,shift=sname,n_RBRIGHT=int(len(rb)),n_any=int(h2.sum()),
                  n_PLX3=int((h2&g_plx3[i2]).sum()),n_PLX5=int((h2&g_plx5[i2]).sum()),n_PLX5_CLEAN=int((h2&g_clean[i2]).sum()))
        print(rrow,flush=True); summary.append(rrow) if False else None
        r2gbins.append(rrow)
        if sname=="real":
            rb2=rb.copy(); rb2["gaia_any"]=h2; rb2["gaia_PLX3"]=h2&g_plx3[i2]; rb2["gaia_PLX5"]=h2&g_plx5[i2]; rb2["gaia_PLX5_CLEAN"]=h2&g_clean[i2]
            rb2["gaia_G"]=np.where(h2,G.phot_g_mean_mag.values[i2],np.nan)
            rb2.to_parquet(f"{OUT}/rbright_matched_{prog}.parquet",index=False)
            # bins by m158 and colour
            for dim,col,edges,labels in [("m158","m158",[17,18,19,20,21],["17-18","18-19","19-20","20-21"]),("colour","colour",[-np.inf,0,0.5,1.0,1.5,np.inf],["<0","0-0.5","0.5-1.0","1.0-1.5",">=1.5"])]:
                lab=pd.cut(rb2[col],bins=edges,labels=labels,include_lowest=True)
                lab=np.array([x if pd.notna(x) else "missing" for x in lab])
                rb2["_lab"]=lab
                for L in labels+["missing"]:
                    m=rb2["_lab"]==L
                    if m.sum()==0: continue
                    r2gbins.append(dict(prog=prog,shift="real_bin:"+dim+":"+L,n_RBRIGHT=int(m.sum()),n_any=int(rb2.gaia_any[m].sum()),n_PLX3=int(rb2.gaia_PLX3[m].sum()),n_PLX5=int(rb2.gaia_PLX5[m].sum()),n_PLX5_CLEAN=int(rb2.gaia_PLX5_CLEAN[m].sum())))
    del G,rall,rb,rtree
pd.DataFrame(summary).to_csv(f"{OUT}/g2r_match_summary.csv",index=False)
pd.DataFrame(r2gbins).to_csv(f"{OUT}/r2g_match_summary.csv",index=False)
if matched_rows:
    pd.concat(matched_rows,ignore_index=True).to_parquet(f"{OUT}/plx5_roman_matched_allfields.parquet",index=False)
print("MATCH DONE")
