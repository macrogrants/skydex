import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Matching + frozen tiers + shifted controls + PM scramble + unit check.
# roman_yr assert guards gaia4pm A3 trap.
import pandas as pd, numpy as np, json
from scipy.spatial import cKDTree
OUT="work/muse_gaiadr41026pm"
def vtan_func(mu_arcsec,d_pc):
    return 4.74047*mu_arcsec*d_pc
# planted synthetic unit check (frozen)
assert abs(vtan_func(1.0,100.0)-474.047)<1e-6, vtan_func(1.0,100.0)
print("UNITCHECK vtan(1arcsec/yr,100pc)=",vtan_func(1.0,100.0))
MJD=61336.17006; ROMAN_YR=2016.0+(MJD-57388.5)/365.25
assert 2026.7<ROMAN_YR<2026.9, ROMAN_YR
print("roman_yr",ROMAN_YR,"mjd",MJD)
parent=pd.read_parquet("work/muse_1026orphan/parent.parquet")
print("parent rows",len(parent),parent.parent.value_counts().to_dict())
G=pd.read_csv(f"{OUT}/gaia/gaia4_1026_padded.csv")
print("gaia padded rows",len(G),"cols",list(G.columns))
for c in ["pmra_error","pmdec_error","parallax_error","ruwe","ra_error","dec_error","phot_bp_mean_mag","phot_rp_mean_mag"]:
    if c not in G: G[c]=np.nan
ref_med=float(np.nanmedian(G.ref_epoch)) if "ref_epoch" in G else 2017.5
G["ref631"]=G["ref_epoch"] if "ref_epoch" in G else ref_med
n_ref_fallback=int((~np.isfinite(G.ref631)).sum()); G["ref631"]=G["ref631"].fillna(ref_med)
def propagate(G):
    dt=ROMAN_YR-G.ref631.values
    haspm=np.isfinite(G.pmra.values)&np.isfinite(G.pmdec.values)
    ra=G.ra.values.copy(); dec=G.dec.values.copy()
    ra[haspm]+= (G.pmra.values[haspm]*dt[haspm]/3.6e6)/np.cos(np.radians(G.dec.values[haspm]))
    dec[haspm]+= G.pmdec.values[haspm]*dt[haspm]/3.6e6
    return ra,dec,haspm
G["ra_p"],G["dec_p"],haspm=propagate(G); G["has_pm"]=haspm
print("gaia has_pm",int(haspm.sum()),"ref_med",ref_med,"ref_missing_filled",n_ref_fallback)
def match_all(P,shift_ra_as=0.0,shift_dec_as=0.0):
    # positions in degrees, tangent approx sep via KDTree on unit sphere scaled? Use local tangent plane arcsec coords.
    cosd=np.cos(np.radians(38.35))
    def xy(ra,dec):
        return np.column_stack([ra*cosd*3600.0,dec*3600.0])
    pra=P.ra.values+shift_ra_as/3600.0/cosd; pdec=P.dec.values+shift_dec_as/3600.0
    Pxy=xy(pra,pdec); Gxy=xy(G.ra_p.values,G.dec_p.values)
    treeG=cKDTree(Gxy); d,idx=treeG.query(Pxy,k=1)
    treeP=cKDTree(Pxy); d2,idx2=treeP.query(Gxy,k=1)
    both=np.array([idx2[idx[i]]==i for i in range(len(P))])
    primary=(d<=1.0)&both
    out=P[["rid","ra","dec","mag","snr","sharpness","det","x_psf","y_psf","nn_arcsec","parent","stratum"]].copy()
    out["d_prop"]=d; out["g_idx"]=idx; out["g_id"]=G.source_id.values[idx]
    out["both_ways"]=both; out["primary"]=primary
    for c in ["pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","ruwe","ra_error","dec_error","has_pm","ref631"]:
        out[c]=G[c].values[idx]
    out["d_cat"]=np.hypot((P.ra.values-G.ra.values[idx])*cosd*3600,(P.dec.values-G.dec.values[idx])*3600)
    return out
def add_tiers(df):
    df=df.copy()
    df["pm_tot"]=np.hypot(df.pmra,df.pmdec)
    with np.errstate(invalid="ignore",divide="ignore"):
        df["pm_snr"]=np.sqrt((df.pmra/df.pmra_error)**2+(df.pmdec/df.pmdec_error)**2)
        df["plx_snr"]=df.parallax/df.parallax_error
    df["tier"]=np.where((df.parallax>0)&(df.plx_snr>=5),"A",np.where((df.parallax>0)&(df.plx_snr>=3),"B","C"))
    df["dist_pc"]=np.where(df.tier.isin(["A","B"]),1000.0/df.parallax,np.nan)
    mu=df.pm_tot/1000.0
    # sigma_mu projected
    with np.errstate(invalid="ignore",divide="ignore"):
        df["sigma_mu"]=np.where(df.pm_tot>0,np.sqrt((df.pmra*df.pmra_error)**2+(df.pmdec*df.pmdec_error)**2)/df.pm_tot,np.nan)
    df["vtan"]=vtan_func(mu,df.dist_pc)
    with np.errstate(invalid="ignore",divide="ignore"):
        rel=np.sqrt((df.sigma_mu/df.pm_tot)**2+(df.parallax_error/df.parallax)**2)
    df["vtan_err"]=df.vtan*rel
    df["pmout100"]=df.primary&df.has_pm&(df.pm_tot>100)&(df.pm_snr>=5)
    df["pmout50"]=df.primary&df.has_pm&(df.pm_tot>50)&(df.pm_snr>=5)
    df["pmout200"]=df.primary&df.has_pm&(df.pm_tot>200)&(df.pm_snr>=5)
    df["runaway_prepix"]=(df.primary&df.has_pm&(df.tier=="A")&(df.vtan>=250)&(df.pm_snr>=5)&np.isfinite(df.ruwe)&(df.ruwe<=1.4))
    df["runaway400_prepix"]=df.runaway_prepix&(df.vtan>=400)
    df["margin200"]=df.primary&df.has_pm&(df.tier=="A")&(df.vtan>=200)&(df.vtan<250)&(df.pm_snr>=5)
    df["d_needed250"]=250.0/(4.74047*np.maximum(mu,1e-12))
    df["d_needed400"]=400.0/(4.74047*np.maximum(mu,1e-12))
    return df
def counts_for(df,label):
    rows=[]
    for strat,sub in [("bright_all",df[df.parent=="bright"]),("faint",df[df.parent=="faint"])]+[(s,df[df.stratum==s]) for s in sorted(df.stratum.unique())]:
        rows.append(dict(shift=label,stratum=strat,n=int(len(sub)),primary=int(sub.primary.sum()),
            pmout50=int(sub.pmout50.sum()),pmout100=int(sub.pmout100.sum()),pmout200=int(sub.pmout200.sum()),
            tierA_primary=int(((sub.tier=="A")&sub.primary).sum()),
            runaway_prepix=int(sub.runaway_prepix.sum()),runaway400_prepix=int(sub.runaway400_prepix.sum()),
            margin200=int(sub.margin200.sum()),
            vtan250_tierA=int((sub.primary&(sub.tier=="A")&(sub.vtan>=250)).sum()),
            vtan200_tierA=int((sub.primary&(sub.tier=="A")&(sub.vtan>=200)).sum())))
    return rows
allcounts=[]
results={}
for label,sra,sdec in [("real",0,0),("shift_ra_p60",60,0),("shift_ra_m60",-60,0),("shift_dec_p60",0,60),("shift_dec_m60",0,-60)]:
    m=add_tiers(match_all(parent,sra,sdec)); results[label]=m; allcounts+=counts_for(m,label)
    print(label, [r for r in allcounts if r["shift"]==label and r["stratum"]=="bright_all"])
C=pd.DataFrame(allcounts); C.to_csv(f"{OUT}/counts_real_vs_shifted.csv",index=False)
real=results["real"]
# frame offset
prim=real[real.primary]
cosd=np.cos(np.radians(38.35))
off_ra=float(np.median((prim.ra-G.ra_p.values[prim.g_idx.values])*cosd*3600)); off_dec=float(np.median((prim.dec-G.dec_p.values[prim.g_idx.values])*3600))
print("frame_offset_arcsec median ra dec",off_ra,off_dec,"n_primary",len(prim))
real.to_parquet(f"{OUT}/match_real.parquet",index=False)
# PMOUT + margin tables (real, bright headline + faint context flagged)
sel=real[real.pmout100|real.margin200|real.runaway_prepix].copy()
sel=sel.sort_values(["vtan","pm_tot"],ascending=False)
sel.to_csv(f"{OUT}/pmout_runaway_tables.csv",index=False)
json.dump({"roman_yr":ROMAN_YR,"ref_med":ref_med,"ref_missing_filled":n_ref_fallback,"n_gaia_padded":int(len(G)),"n_gaia_haspm":int(haspm.sum()),"frame_offset_ra_as":off_ra,"frame_offset_dec_as":off_dec,"n_primary_real_bright":int(((real.parent=="bright")&real.primary).sum())},open(f"{OUT}/match_summary.json","w"),indent=1,default=float)
# prepixed runaway list capped 40 frozen: bright only for headline (faint never headline per rules? parent: faint tallied separately never headline)
pre=real[(real.parent=="bright")&real.runaway_prepix].sort_values(["vtan","g_id"],ascending=[False,True])
pre40=pre.head(40); pre40.to_csv(f"{OUT}/runaway_prepixel.csv",index=False)
print("RUNAWAY_PREPIX bright n=",len(pre),"capped",len(pre40))
print(pre40[["rid","ra","dec","mag","g_id","pm_tot","pm_snr","parallax","plx_snr","vtan","vtan_err","ruwe","d_prop"]].to_string(index=False) if len(pre40) else "none")
# scrambles among Tier A primary bright
rng=np.random.default_rng(20261214)
TA=real[(real.parent=="bright")&real.primary&(real.tier=="A")&real.has_pm].copy()
scr=[]
if len(TA):
    pm=TA[["pmra","pmdec","pmra_error","pmdec_error"]].values; plx=TA.parallax.values; plxe=TA.parallax_error.values
    base_mu=np.hypot(TA.pmra,TA.pmdec).values/1000; base_v=vtan_func(base_mu,1000/plx)
    scr_counts=[]
    for i in range(200):
        perm=rng.permutation(len(TA)); mu_s=np.hypot(pm[perm,0],pm[perm,1])/1000
        v=vtan_func(mu_s,1000/plx); scr_counts.append((int((v>=250).sum()),int((v>=400).sum())))
    scr_counts=np.array(scr_counts)
    scr=[{"real250":int((base_v>=250).sum()),"real400":int((base_v>=400).sum()),"scr250_mean":float(scr_counts[:,0].mean()),"scr250_sd":float(scr_counts[:,0].std()),"scr250_max":int(scr_counts[:,0].max()),"scr400_mean":float(scr_counts[:,1].mean()),"scr400_sd":float(scr_counts[:,1].std()),"scr400_max":int(scr_counts[:,1].max()),"nTA":int(len(TA))}]
    print("SCRAMBLE",scr)
pd.DataFrame(scr).to_csv(f"{OUT}/scramble_pm.csv",index=False)
print("DONE 03")
