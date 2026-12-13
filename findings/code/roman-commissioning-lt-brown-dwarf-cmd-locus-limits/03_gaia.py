import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree
OUT="work/muse_bdseq/results"
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
# Fresh Gaia TAP canary (read-only, generic UA, sequential): must return expected source_id
log=[]
try:
    adql="SELECT TOP 1 source_id, ra, dec, parallax FROM gaiadr3.gaia_source WHERE source_id = 2119732696070830464"
    url="https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers={"User-Agent":"muse-bdseq/1.0"},timeout=120)
    log.append(f"CANARY status={r.status_code} body_head={r.text[:300]!r}")
    canary_ok=("2119732696070830464" in r.text)
except Exception as e:
    log.append(f"CANARY FAILED {type(e).__name__}: {e}"); canary_ok=False
log.append(f"CANARY_OK={canary_ok} (cached gaiaorphans boxes used regardless; their TAP controls passed 2026-12-12)")
print("\n".join(log),flush=True)
open(f"{OUT}/gaia_canary_log.txt","w").write("\n".join(log)+"\n")
for prog in (1062,1084):
    p=pd.read_parquet(f"{OUT}/passers_{prog}.parquet")
    p=p[p.tier.isin(["A","B"])].copy()
    g=pd.read_csv(f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv")
    dt=10.8
    ra26=g.ra.values+(np.nan_to_num(g.pmra.values)*dt/3.6e6)/np.cos(np.radians(g.dec.values)); dec26=g.dec.values+np.nan_to_num(g.pmdec.values)*dt/3.6e6
    tree=cKDTree(sph(ra26,dec26)); dist,idx=tree.query(sph(p.ra.values,p.dec.values),k=1); sep=dist*206265; hit=sep<2.0
    gg=g.iloc[idx].reset_index(drop=True)
    p["gaia_sep"]=np.where(hit,sep,np.nan); p["gaia_source_id"]=np.where(hit,gg.source_id.values,np.nan)
    p["gaia_G"]=np.where(hit,gg.phot_g_mean_mag.values,np.nan); p["gaia_plx"]=np.where(hit,gg.parallax.values,np.nan); p["gaia_plxerr"]=np.where(hit,gg.parallax_error.values,np.nan)
    p["gaia_pmra"]=np.where(hit,gg.pmra.values,np.nan); p["gaia_pmdec"]=np.where(hit,gg.pmdec.values,np.nan)
    p["gaia_bp_rp"]=np.where(hit,(gg.phot_bp_mean_mag-gg.phot_rp_mean_mag).values,np.nan)
    plx=p.gaia_plx.values; G=p.gaia_G.values
    with np.errstate(invalid="ignore",divide="ignore"): MG=G+5*np.log10(plx/1000.0)+5
    p["gaia_MG"]=MG; snr=plx/p.gaia_plxerr.values; p["gaia_plx_snr"]=snr
    p["gaia_pm_tot"]=np.hypot(p.gaia_pmra.values,p.gaia_pmdec.values)
    support=np.zeros(len(p),bool); refute=np.zeros(len(p),bool)
    mh=hit&np.isfinite(plx)&(p.gaia_plxerr.values>0)&np.isfinite(p.gaia_bp_rp.values)
    support[mh]=(snr[mh]>3)&(plx[mh]>2)&(MG[mh]>=14.0)&(p.gaia_bp_rp.values[mh]>=2.0)
    refute[mh]=(snr[mh]>3)&(MG[mh]<=12.0)&(p.gaia_bp_rp.values[mh]>=1.5)
    p["gaia_support"]=support; p["gaia_refute"]=refute
    p.to_parquet(f"{OUT}/passers_gaia_{prog}.parquet",index=False)
    print(prog,"TierAB passers",len(p),"match",int(hit.sum()),"support",int(support.sum()),"support_unique",int(p.loc[support,"gaia_source_id"].nunique()) if support.any() else 0,"refute",int(refute.sum()),flush=True)
    for t in "AB":
        q=p[p.tier==t]; print(f" tier{t} n={len(q)} match={int(q.gaia_sep.notna().sum())} sup={int(q.gaia_support.sum())} ref={int(q.gaia_refute.sum())} nn<1={int((q.nn_parent_arcsec<1).sum())}")
    sup=p[p.gaia_support]
    if len(sup): print(sup[["ra","dec","m_f158","C1","C2","C3","C4","tier","gaia_G","gaia_bp_rp","gaia_MG","gaia_plx","gaia_pmra","gaia_pmdec","nn_parent_arcsec"]].to_string())
print("DONE03")
