import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import io, time, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"work/muse_wdbulge/results")
UA={"User-Agent":"muse-wdbulge/1.0"}
def tap(adql):
    url="https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers=UA,timeout=600); r.raise_for_status(); return r.text
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
# canary: Sirius cone must return a high-parallax row
can=tap("SELECT TOP 10 source_id, ra, dec, parallax FROM gaiadr3.gaia_source WHERE ra BETWEEN 101.26 AND 101.31 AND dec BETWEEN -16.74 AND -16.70")
cr=pd.read_csv(io.StringIO(can)); print("CANARY Sirius:\n",can,flush=True)
assert len(cr) and (cr.parallax.max()>300), "CANARY FAILED -> Gaia recorded as not checked"
open(f"{OUT}/gaia_canary.txt","w").write(can); time.sleep(1.0)
frames=[]
for lo,hi in [(264.8,265.9),(265.9,267.0),(267.0,268.1),(268.1,269.1)]:
    adql=(f"SELECT TOP 300000 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
          f"phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag FROM gaiadr3.gaia_source "
          f"WHERE ra BETWEEN {lo} AND {hi} AND dec BETWEEN -31.0 AND -27.3 AND phot_g_mean_mag<21 AND parallax>1.0")
    txt=tap(adql); time.sleep(1.0)
    fr=pd.read_csv(io.StringIO(txt)); print(f"slice ra {lo}-{hi}: rows {len(fr)} sat300k={len(fr)>=300000}",flush=True)
    frames.append(fr)
g=pd.concat(frames,ignore_index=True).drop_duplicates("source_id")
g.to_csv(f"{OUT}/gaia_box.csv",index=False)
print("gaia box total rows",len(g),flush=True)
dt=10.8
ra26=g.ra.values+(np.nan_to_num(g.pmra.values)*dt/3.6e6)/np.cos(np.radians(g.dec.values)); dec26=g.dec.values+np.nan_to_num(g.pmdec.values)*dt/3.6e6
g["ra26"]=ra26; g["dec26"]=dec26
tree=cKDTree(sph(ra26,dec26))
def attach(df,tag):
    dist,idx=tree.query(sph(df.ra.values,df.dec.values),k=1); sep=dist*206265; hit=sep<2.0
    gg=g.iloc[idx].reset_index(drop=True)
    df=df.copy()
    df["gaia_sep"]=np.where(hit,sep,np.nan); df["gaia_source_id"]=np.where(hit,gg.source_id.values,np.nan)
    df["gaia_G"]=np.where(hit,gg.phot_g_mean_mag.values,np.nan); df["gaia_plx"]=np.where(hit,gg.parallax.values,np.nan)
    df["gaia_plxerr"]=np.where(hit,gg.parallax_error.values,np.nan); df["gaia_bp_rp"]=np.where(hit,(gg.phot_bp_mean_mag-gg.phot_rp_mean_mag).values,np.nan)
    with np.errstate(invalid="ignore",divide="ignore"): MG=df.gaia_G.values+5*np.log10(df.gaia_plx.values/1000.0)+5
    df["gaia_MG"]=MG; snr=df.gaia_plx.values/df.gaia_plxerr.values
    sup=np.zeros(len(df),bool); ref=np.zeros(len(df),bool)
    mh=hit&np.isfinite(df.gaia_plx.values)&(df.gaia_plxerr.values>0)
    ii=np.nonzero(mh)[0]
    sup[ii]=(snr[ii]>3)&(MG[ii]>9.5)&(df.gaia_bp_rp.values[ii]<1.0)&(df.gaia_plx.values[ii]>3)
    ref[ii]=(((MG[ii]<6)&(df.gaia_bp_rp.values[ii]<0.8))|((df.gaia_bp_rp.values[ii]>1.2)&(MG[ii]<8)))&(snr[ii]>3)
    df["gaia_support"]=sup; df["gaia_refute"]=ref
    print(f"{tag}: n={len(df)} match<2as={int(hit.sum())} support={int(sup.sum())} (unique {df[df.gaia_support].gaia_source_id.nunique()}) refute={int(ref.sum())}",flush=True)
    return df
L=[]
p1=pd.read_parquet(f"{OUT}/passers_p1.parquet"); p1g=attach(p1,"P1 passers"); p1g.to_parquet(f"{OUT}/passers_gaia_p1.parquet",index=False)
p2=pd.read_parquet(f"{OUT}/passers_p2.parquet"); p2g=attach(p2,"P2 passers"); p2g.to_parquet(f"{OUT}/passers_gaia_p2.parquet",index=False)
# strict Gaia WD positive control: recovery into clean catalogues + box
strict=g[(g.parallax>3)&(g.parallax/g.parallax_error>5)&(g.phot_g_mean_mag<21)&((g.phot_bp_mean_mag-g.phot_rp_mean_mag)<1.0)].copy()
with np.errstate(invalid="ignore",divide="ignore"):
    MGs=strict.phot_g_mean_mag.values+5*np.log10(strict.parallax.values/1000.0)+5
strict=strict[MGs>9.5].copy(); strict["MG"]=MGs[MGs>9.5]
print(f"strict Gaia WD subset in box footprint (plx>1 query): n={len(strict)}",flush=True)
strict.to_csv(f"{OUT}/gaia_strict_subset.csv",index=False)
for tag,cf in [("P1","clean_p1.parquet"),("P2","clean_p2.parquet")]:
    cl=pd.read_parquet(f"{OUT}/{cf}")
    t2=cKDTree(sph(cl.ra.values,cl.dec.values)); dist,idx=t2.query(sph(strict.ra26.values if "ra26" in strict else strict.ra.values, strict.dec26.values if "dec26" in strict else strict.dec.values),k=1)
    hit=dist*206265<2.0
    print(f"strict recovery {tag}: {int(hit.sum())}/{len(strict)} matched into clean; of matched in-box(catalogue C1 in frozen box) computed in summary from passers match",flush=True)
    L.append(f"strict->{tag} clean match {int(hit.sum())}/{len(strict)}")
# in-box among strict matched: match strict ids to passers_gaia source ids
for tag,pg in [("P1",p1g),("P2",p2g)]:
    ins=set(pg.gaia_source_id.dropna().astype("int64")) if len(pg) else set()
    sids=set(strict.source_id.astype("int64"))
    L.append(f"strict {tag}: strict ids appearing among gaia-matched passers = {len(sids&ins)}")
open(f"{OUT}/gaia_summary.txt","w").write("\n".join(L)+"\n")
print("DONE05")
