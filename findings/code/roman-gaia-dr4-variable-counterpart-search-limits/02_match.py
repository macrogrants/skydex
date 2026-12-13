import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Match DR4 vari_summary rows (per RULES sec.3-4) to Roman masters; shifted controls; characterisation merge.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4var/raw"); OUT=os.path.join(ROOT,"work/muse_gaia4var/results"); os.makedirs(OUT,exist_ok=True)
def ab(fl): return 31.4-2.5*np.log10(np.where(np.asarray(fl)>0,fl,np.nan))
def yr_of_mjd(mjd): return 2000.0+(np.asarray(mjd)-51544.5)/365.25

MASTERS={
 "1049":("work/pm/cosmos/roman_master.parquet","pm"),
 "1062":("work/pm/edfs1062/roman_master.parquet","pm"),
 "1084":("work/ucd/p1084_p00/master.parquet","ucd"),
}
def load_master(prog,kind):
    import pyarrow.parquet as pq
    p=os.path.join(ROOT,MASTERS[prog][0]); names=[f.name for f in pq.ParquetFile(p).schema_arrow]
    core=["rid","ra","dec","mjd","nep","nexp","nn","edge_min"]+[c for c in names if c.startswith(("mag_","sn_","n_","magstd_","ext_","sharp_","fwhm_","f_","e_f","nrow_","r50","ell_","chi2_","ap2_","ap4_","kron_")) and not c.startswith("n_ep")]
    core=[c for c in dict.fromkeys(core) if c in names]
    return pd.read_parquet(p,columns=core)

PERIOD_TABLES=[("rrlyrae",lambda r: r.pf if np.isfinite(r.get("pf",np.nan)) else r.get("p1_o",np.nan)),
 ("cepheid",lambda r: r.pf if np.isfinite(r.get("pf",np.nan)) else r.get("p1_o",np.nan)),
 ("eclipsing",lambda r: 1.0/r.frequency if np.isfinite(r.get("frequency",np.nan)) and r.frequency>0 else np.nan),
 ("long_period",lambda r: 1.0/r.model_phot_frequency if np.isfinite(r.get("model_phot_frequency",np.nan)) and r.model_phot_frequency>0 else np.nan),
 ("short_timescale",lambda r: 1.0/r.frequency if np.isfinite(r.get("frequency",np.nan)) and r.frequency>0 else np.nan),
 ("rotation",lambda r: r.best_rotation_period)]
def assemble(prog,G):
    g=G.copy(); g["source_id"]=g.source_id.astype(str)
    def load(name):
        p=os.path.join(RAW,f"{name}_{prog}.csv")
        try: d=pd.read_csv(p,dtype={"source_id":str}); return d if len(d) else pd.DataFrame(columns=["source_id"])
        except Exception as e: print(prog,name,"loadfail",e); return pd.DataFrame(columns=["source_id"])
    cls=load("classifier")
    if len(cls): g=g.merge(cls,on="source_id",how="left")
    per={}; psrc={}
    for lab,fn in PERIOD_TABLES:
        d=load(lab)
        if not len(d): continue
        for _,r in d.iterrows():
            try: v=float(fn(r))
            except Exception: v=np.nan
            sid=str(r.source_id)
            if sid not in per and np.isfinite(v) and v>0: per[sid]=v; psrc[sid]=lab
    g["period_d"]=g.source_id.map(lambda x: per.get(str(x),np.nan))
    g["period_src"]=g.source_id.map(lambda x: psrc.get(str(x),"missing"))
    for lab in ["flaring","yso","agn","pms_oscillator"]:
        d=load(lab); g[f"in_{lab}_table"]=g.source_id.isin(set(d.source_id.astype(str))) if len(d) else False
    return g

stats=[]; allmatched=[]
for prog in ("1049","1062","1084"):
    G=pd.read_csv(os.path.join(RAW,f"summary_{prog}.csv"),dtype={"source_id":str})
    G=assemble(prog,G)
    M=load_master(prog,MASTERS[prog][1])
    med_mjd=float(np.nanmedian(M.mjd.values)); med_yr=float(yr_of_mjd(med_mjd))
    dec0=np.radians(float(np.median(M.dec.values))); cosd=np.cos(dec0)
    ref=np.where(np.isfinite(G.ref_epoch.values),G.ref_epoch.values,2017.5)
    dt=med_yr-ref
    haspm=np.isfinite(G.pmra.values)&np.isfinite(G.pmdec.values)
    gra=G.ra.values.copy(); gdec=G.dec.values.copy()
    gra[haspm]+=(G.pmra.values[haspm]*dt[haspm]/3.6e6)/np.cos(np.radians(G.dec.values[haspm]))
    gdec[haspm]+=G.pmdec.values[haspm]*dt[haspm]/3.6e6
    G["ra_prop"]=gra; G["dec_prop"]=gdec; G["pm_ok"]=haspm; G["roman_med_yr"]=med_yr; G["dt_yr"]=dt
    tree=cKDTree(np.column_stack([M.ra.values*cosd,M.dec.values]))
    def nn(qra,qdec):
        d,i=tree.query(np.column_stack([np.asarray(qra)*cosd,np.asarray(qdec)])); return d*3600.0,i
    d_prop,i_prop=nn(gra,gdec); d_cat,i_cat=nn(G.ra.values,G.dec.values)
    G["sep_prop"]=d_prop; G["sep_cat"]=d_cat
    G["tier"]="unmatched"
    mprim=haspm&(d_prop<=0.3); G.loc[mprim,"tier"]="primary_pm"
    msec=(~haspm)&(d_cat<=0.3); G.loc[msec,"tier"]="secondary_nopm_cat"
    near=(G.tier=="unmatched")&(np.where(haspm,d_prop,d_cat)<=2.0); G.loc[near,"tier"]="near_0p3_2"
    idx=np.where(mprim,i_prop,np.where(msec,i_cat,-1))
    G["master_rid"]=np.where(idx>=0,M.rid.values[np.maximum(idx,0)],np.nan)
    G.loc[idx<0,"master_rid"]=np.nan
    # characterisation for matched rows
    char_cols=[c for c in M.columns if c not in ("ra","dec")]
    Mc=M.iloc[np.maximum(idx,0)].copy(); Mc.index=range(len(Mc))
    for c in char_cols:
        if c=="rid": continue
        G[f"roman_{c}"]=np.where(idx>=0,Mc[c].values,np.nan)
    if "roman_f_f158" in G: G["roman_mag_f158"]=ab(G.roman_f_f158.values)
    elif "roman_mag_f158" in G: pass
    G["g_bp_rp"]=G.phot_bp_mean_mag-G.phot_rp_mean_mag
    G["prog"]=prog
    G.to_csv(os.path.join(OUT,f"gaia_dr4_assembled_{prog}.csv"),index=False)
    print(prog,f"DR4rows={len(G)} pm_ok={int(haspm.sum())} med_yr={med_yr:.3f} primary={int(mprim.sum())} secondary={int(msec.sum())} near={int(near.sum())}",flush=True)
    if mprim.sum(): print("  primary sep pct",np.percentile(d_prop[mprim],[0,50,90,100]).round(4),flush=True)
    base=dict(prog=prog,n_dr4=len(G),n_pmok=int(haspm.sum()))
    for lab,dra,ddec in [("real",0,0),("shiftRA10",10,0),("shiftDec10",0,10),("shiftRA60",60,0),("shiftDec60",0,60),("shiftRAm60",-60,0)]:
        dd,ii=nn(gra+dra/3600.0/cosd,gdec+ddec/3600.0)
        nprim=int((mprim&(dd<=0.3)).sum()) if lab=="real" else int((haspm&(dd<=0.3)).sum())
        stats.append(dict(base,control=lab,n_matched_pm03=nprim,
                          n_matched_pm03_periodknown=int((haspm&(dd<=0.3)&np.isfinite(G.period_d.values)).sum())))
        print(" ",lab,stats[-1],flush=True)
    allmatched.append(G)
pd.DataFrame(stats).to_csv(os.path.join(OUT,"match_stats.csv"),index=False)
print(pd.DataFrame(stats).to_string(index=False))
