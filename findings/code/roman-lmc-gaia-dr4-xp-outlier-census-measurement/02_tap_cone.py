import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Amendment A1 fallback retrieval (frozen RULES + A1 2026-12-13T06:32Z): gaia_source cone tiles (G<=21.5, bp_rp finite),
# then ap_xp/xp_summary/ap_class by source_id IN-lists (chunk 2000, split-on-failure), merged to xp_<main|control>_cone.csv.
# The 4-table JOIN form timed out (408) in 01 CANARY-E; see raw/query_log.txt.
import io, time, datetime, sys
import numpy as np, pandas as pd, requests
from matplotlib.path import Path
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4lmcxp/raw"); RES=os.path.join(ROOT,"work/muse_gaiadr4lmcxp/results")
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4lmcxp/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=300):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out); log(name+" cached reuse n=%d"%len(df)); return df,"CACHED"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            t0=time.time()
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d elapsed=%.0fs head=%r"%(r.status_code,time.time()-t0,r.text[:200]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            if len(df)>=500000:
                log(name+" TRUNCATED MAXREC elapsed=%.0fs"%(time.time()-t0)); last="FAILED TRUNCATED"; time.sleep(3*(a+1)); continue
            df.to_csv(out,index=False); log("%s OK n=%d elapsed=%.0fs"%(name,len(df),time.time()-t0)); return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1)); continue
    log(name+" "+last); return None,last
GCOLS="source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe"
def gaia_tiles(prefix,ra_c,dec_c,half):
    cos0=np.cos(np.radians(dec_c))
    vals=np.arange(-half,half+0.001,0.30)
    ok=0
    for y in vals:
        for x in vals:
            ra_t=ra_c+x/cos0; dec_t=dec_c+y
            nm="%s_tile_x%+d_y%+d"%(prefix,int(round(x*100)),int(round(y*100)))
            adql="SELECT "+GCOLS+" FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+","+format(float(ra_t),".6f")+","+format(float(dec_t),".6f")+",0.24)) AND phot_g_mean_mag<=21.5 AND bp_rp IS NOT NULL"
            df,st=tap(nm,adql)
            if df is not None: ok+=1
    log("%s gaia tiles ok=%d/%d"%(prefix,ok,len(vals)*len(vals)))
    return ok
def load_tiles(prefix):
    import glob
    files=sorted(glob.glob(os.path.join(RAW,prefix+"_tile_*.csv")))
    if not files: return None
    df=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
    nd=int(df.source_id.duplicated().sum()); df=df.drop_duplicates("source_id",keep="first").reset_index(drop=True)
    log("%s merged tiles=%d rows=%d dedup_dropped=%d"%(prefix,len(files),len(df),nd)); return df
def propagate(df):
    ref=np.where(np.isfinite(pd.to_numeric(df.ref_epoch,errors="coerce").values),pd.to_numeric(df.ref_epoch,errors="coerce").values,np.nan)
    ref_med=float(np.nanmedian(ref)) if np.isfinite(ref).any() else 2017.5
    ref=np.where(np.isfinite(ref),ref,ref_med)
    pmok=np.isfinite(df.ra.values)&np.isfinite(df.dec.values)&np.isfinite(df.pmra.values)&np.isfinite(df.pmdec.values)
    dt=2026.91-ref; cosd=np.cos(np.radians(df.dec.values))
    return df.ra.values+np.where(pmok,df.pmra.values*dt/3600000.0/np.where(cosd==0,np.nan,cosd),0.0), df.dec.values+np.where(pmok,df.pmdec.values*dt/3600000.0,0.0)
XP_COLS={
 "ap_xp":"source_id,teff_gspphot,logg_gspphot,mh_gspphot,feh_gspphot,libname_gspphot,teff_espucd,youthindex_espucd,spectraltype_espels,ew_espels_halpha,ew_espels_halpha_probability,flags_espels_halpha",
 "xp_summary":"source_id,bp_n_transits,rp_n_transits,bp_chi_squared,rp_chi_squared,bp_standard_deviation,rp_standard_deviation,bp_n_relevant_bases,rp_n_relevant_bases,bp_relative_shrinking,rp_relative_shrinking,bp_n_contaminated_transits,rp_n_contaminated_transits,bp_n_blended_transits,rp_n_blended_transits",
 "ap_class":"source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,classprob_dsc_specmod_star,classprob_dsc_specmod_galaxy,classprob_dsc_specmod_quasar,classlabel_dsc_joint,classlabel_oa,neuron_oa_dist,neuron_oa_dist_percentile_rank,classlabel_uca,neuron_uca_dist",
}
def fetch_table(table,ids,label):
    frames=[]; failed=[]
    # cached chunks naming by index over sorted ids (deterministic)
    CH=2000
    def do_chunk(ci,chunk):
        nm="xp_in_%s_%s_c%04d"%(table,label,ci)
        adql="SELECT "+XP_COLS[table]+" FROM gaiadr4."+table+" WHERE source_id IN ("+",".join(str(int(x)) for x in chunk)+")"
        df,st=tap(nm,adql,tries=2,timeout=240)
        return df
    for ci in range(0, (len(ids)+CH-1)//CH):
        chunk=ids[ci*CH:(ci+1)*CH]
        df=do_chunk(ci,chunk)
        if df is None and len(chunk)>200:
            # split-on-failure (mechanics only): halves with subchunk cache names via tap direct
            log("SPLIT chunk %s/%d n=%d"%(label,ci,len(chunk)))
            for si in range(0,len(chunk),200):
                sub=chunk[si:si+200]
                nm="xp_in_%s_%s_c%04d_s%03d"%(table,label,ci,si//200)
                adql="SELECT "+XP_COLS[table]+" FROM gaiadr4."+table+" WHERE source_id IN ("+",".join(str(int(x)) for x in sub)+")"
                d2,st=tap(nm,adql,tries=2,timeout=240)
                if d2 is None: failed.append((ci,si//200,len(sub)))
                else: frames.append(d2)
        elif df is None:
            failed.append((ci,-1,len(chunk)))
        else:
            frames.append(df)
        if ci%10==0: log("fetch %s %s chunk %d/%d frames=%d failed=%d"%(table,label,ci,(len(ids)+CH-1)//CH,len(frames),len(failed)))
    out=pd.concat(frames,ignore_index=True) if frames else pd.DataFrame()
    log("fetch done %s %s rows=%d failed_chunks=%s"%(table,label,len(out),failed[:10]))
    return out,failed
def process(prefix,centre,ra_c,dec_c,half,in_hull_flag):
    df=load_tiles(prefix)
    if df is None: log(prefix+" NO TILES"); return
    ra_p,dec_p=propagate(df)
    if in_hull_flag:
        cen=open(os.path.join(RES,"footprint_centre.txt")).read().split(); ra0,dec0=float(cen[0]),float(cen[1])
        path=Path(np.load(os.path.join(RES,"footprint_hull_proj.npy")))
        proj=np.c_[(ra_p-ra0)*np.cos(np.radians(dec0)),dec_p-dec0]
        keep=path.contains_points(proj)
    else:
        projr=np.hypot((ra_p-ra_c)*np.cos(np.radians(dec_c)),dec_p-dec_c)
        keep=projr<=0.54
    sub=df[keep].copy().reset_index(drop=True)
    log("%s in-footprint prefiltered ids=%d of %d"%(prefix,len(sub),len(df)))
    ids=sub.source_id.values.astype(np.int64)
    merged=sub
    for table in ["ap_xp","xp_summary","ap_class"]:
        xp,failed=fetch_table(table,ids,prefix)
        xp.to_csv(os.path.join(RAW,"xp_%s_%s_all.csv"%(table,prefix)),index=False)
        merged=merged.merge(xp,on="source_id",how="inner")
        log("%s after %s inner join n=%d"%(prefix,table,len(merged)))
    outname="main" if prefix=="gaia_main" else "control"
    merged.to_csv(os.path.join(RAW,"xp_%s_cone.csv"%outname),index=False)
    log("%s MERGED final n=%d -> xp_%s_cone.csv"%(prefix,len(merged),outname))
gaia_tiles("gaia_main",80.2826,-69.4822,0.60)
gaia_tiles("gaia_control",80.2826,-68.1822,0.30)
process("gaia_main",(80.2826,-69.4822),80.2826,-69.4822,0.60,True)
process("gaia_control",(80.2826,-68.1822),80.2826,-68.1822,0.30,False)
log("DONE02 fallback retrieval")
