import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Repair FAILED IN-list subchunks from 02 (before outlier selection): refetch exact chunk ids, re-merge cones.
import io, time, datetime, glob
import numpy as np, pandas as pd, requests
from matplotlib.path import Path
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4lmcxp/raw"); RES=os.path.join(ROOT,"work/muse_gaiadr4lmcxp/results")
LOG=os.path.join(RAW,"query_log.txt"); TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4lmcxp/1.0 public-data research read-only TAP"}; Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=240):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out); log(name+" cached reuse n=%d"%len(df)); return df
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                log(name+" FAILED HTTP %d attempt %d"%(r.status_code,a)); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(out,index=False); log(name+" OK n=%d"%len(df)); return df
        except Exception as e:
            log(name+" FAILED %s attempt %d"%(e,a)); time.sleep(3*(a+1))
    return None
def load_sub(prefix,ra_c,dec_c,in_hull_flag):
    files=sorted(glob.glob(os.path.join(RAW,prefix+"_tile_*.csv")))
    df=pd.concat([pd.read_csv(f) for f in files],ignore_index=True).drop_duplicates("source_id",keep="first").reset_index(drop=True)
    ref=np.where(np.isfinite(pd.to_numeric(df.ref_epoch,errors="coerce").values),pd.to_numeric(df.ref_epoch,errors="coerce").values,np.nan)
    ref_med=float(np.nanmedian(ref)); ref=np.where(np.isfinite(ref),ref,ref_med)
    pmok=np.isfinite(df.ra.values)&np.isfinite(df.dec.values)&np.isfinite(df.pmra.values)&np.isfinite(df.pmdec.values)
    dt=2026.91-ref; cosd=np.cos(np.radians(df.dec.values))
    ra_p=df.ra.values+np.where(pmok,df.pmra.values*dt/3600000.0/np.where(cosd==0,np.nan,cosd),0.0)
    dec_p=df.dec.values+np.where(pmok,df.pmdec.values*dt/3600000.0,0.0)
    if in_hull_flag:
        cen=open(os.path.join(RES,"footprint_centre.txt")).read().split(); ra0,dec0=float(cen[0]),float(cen[1])
        path=Path(np.load(os.path.join(RES,"footprint_hull_proj.npy")))
        keep=path.contains_points(np.c_[(ra_p-ra0)*np.cos(np.radians(dec0)),dec_p-dec0])
    else:
        keep=np.hypot((ra_p-ra_c)*np.cos(np.radians(dec_c)),dec_p-dec_c)<=0.54
    sub=df[keep].copy().reset_index(drop=True); log("%s repair sub ids=%d"%(prefix,len(sub))); return sub
XP_COLS={
 "ap_xp":"source_id,teff_gspphot,logg_gspphot,mh_gspphot,feh_gspphot,libname_gspphot,teff_espucd,youthindex_espucd,spectraltype_espels,ew_espels_halpha,ew_espels_halpha_probability,flags_espels_halpha",
 "xp_summary":"source_id,bp_n_transits,rp_n_transits,bp_chi_squared,rp_chi_squared,bp_standard_deviation,rp_standard_deviation,bp_n_relevant_bases,rp_n_relevant_bases,bp_relative_shrinking,rp_relative_shrinking,bp_n_contaminated_transits,rp_n_contaminated_transits,bp_n_blended_transits,rp_n_blended_transits",
}
jobs=[("gaia_main",80.2826,-69.4822,True,"ap_xp",[(3,6),(3,9),(18,0),(18,5),(18,8)],"main"),
      ("gaia_control",80.2826,-68.1822,False,"xp_summary",[(3,1),(3,6),(18,1),(18,5),(18,6),(18,7),(22,2),(22,5),(22,6),(22,7)],"control")]
for prefix,ra_c,dec_c,inh,table,chunks,outname in jobs:
    sub=load_sub(prefix,ra_c,dec_c,inh); ids=sub.source_id.values.astype(np.int64)
    frames=[]
    for ci,si in chunks:
        chunk=ids[ci*2000:(ci+1)*2000]; subids=chunk[si*200:(si+1)*200]
        nm="xp_in_%s_%s_c%04d_s%03d"%(table,prefix,ci,si)
        adql="SELECT "+XP_COLS[table]+" FROM gaiadr4."+table+" WHERE source_id IN ("+",".join(str(int(x)) for x in subids)+")"
        df=tap(nm,adql)
        if df is not None: frames.append(df)
        else: log("REPAIR STILL FAILED %s c%d s%d"%(table,ci,si))
    allf=os.path.join(RAW,"xp_%s_%s_all.csv"%(table,prefix))
    old=pd.read_csv(allf) if os.path.exists(allf) else pd.DataFrame()
    if frames:
        new=pd.concat([old]+frames,ignore_index=True).drop_duplicates("source_id",keep="first")
        new.to_csv(allf,index=False); log("%s %s all rows now=%d (was %d)"%(prefix,table,len(new),len(old)))
    merged=sub
    for t in ["ap_xp","xp_summary","ap_class"]:
        xp=pd.read_csv(os.path.join(RAW,"xp_%s_%s_all.csv"%(t,prefix)))
        merged=merged.merge(xp,on="source_id",how="inner")
    merged.to_csv(os.path.join(RAW,"xp_%s_cone.csv"%outname),index=False)
    log("%s REMERGED n=%d -> xp_%s_cone.csv"%(prefix,len(merged),outname))
log("DONE02b repair")
