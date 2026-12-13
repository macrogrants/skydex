import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, math, time, shutil
import numpy as np, pandas as pd, requests
ROOT="."; RES=ROOT+"/work/muse_bulgecolvar/results"
Q=chr(39); TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-research-client/1.0 public-data research read-only TAP"}
def tap(adql,timeout=180):
    r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="50000",QUERY=adql),headers=HDR,timeout=timeout)
    if r.status_code!=200 or r.text.lstrip().startswith("<"): raise RuntimeError("HTTP "+str(r.status_code))
    return pd.read_csv(io.StringIO(r.text),dtype={"source_id":str})
def sep_as(ra1,dec1,ra2,dec2):
    ra1,dec1,ra2,dec2=map(math.radians,[ra1,dec1,ra2,dec2])
    c=max(-1,min(1,math.sin(dec1)*math.sin(dec2)+math.cos(dec1)*math.cos(dec2)*math.cos(ra1-ra2)))
    return math.degrees(math.acos(c))*3600
lines=[]
def say(s): print(s,flush=True); lines.append(str(s))
ex=pd.read_csv(ROOT+"/data/index/exposures_1054.csv"); ROMAN_MJD=float(ex.mjd_mid.median())
D=pd.read_csv(RES+"/disposition.csv",dtype={"gaia_nearest_id":str})
shutil.copy(RES+"/disposition.csv",RES+"/disposition_pre_retry.csv")
todo=D[D.gaia_status.astype(str).str.startswith("FAILED")]
say("retry rows "+str(len(todo))+" roman_mjd "+str(ROMAN_MJD))
for idx,r in todo.iterrows():
    ra=float(r.ra); dec=float(r.dec); done=False
    for attempt in range(1,5):
        try:
            q1=("SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,ref_epoch FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+","+format(ra,".6f")+","+format(dec,".6f")+",0.0014))")
            G=tap(q1)
            if len(G)==0:
                D.loc[idx,"gaia_status"]="NO_MATCH_5arcsec"; say(f"RETRY {r.tile}_{int(r.row)} attempt{attempt} NO_MATCH source_cone=0"); done=True; break
            ids=",".join(G.source_id.astype(str).tolist())
            q2=("SELECT source_id,range_mag_g_fov,in_vari_agn,in_vari_cepheid,in_vari_eclipsing_binary,in_vari_flaring_star,in_vari_long_period_variable,in_vari_rrlyrae,in_vari_short_timescale,in_vari_rotation_modulation,in_vari_yso FROM gaiadr4.vari_summary WHERE source_id IN ("+ids+")")
            V=tap(q2)
            if len(V)==0:
                D.loc[idx,"gaia_status"]="NO_MATCH_5arcsec"; say(f"RETRY {r.tile}_{int(r.row)} attempt{attempt} NO_VARI_ROWS source_cone={len(G)}"); done=True; break
            M=G.merge(V,on="source_id",how="inner")
            roman_yr=2000.0+(ROMAN_MJD-51544.5)/365.25; best=None
            for _,g in M.iterrows():
                dt=roman_yr-float(g.ref_epoch) if np.isfinite(g.ref_epoch) else 0.0
                pra=float(g.ra)+(float(g.pmra)*dt/3600000.0)/max(math.cos(math.radians(dec)),0.05) if np.isfinite(g.pmra) else float(g.ra)
                pdec=float(g.dec)+(float(g.pmdec)*dt/3600000.0) if np.isfinite(g.pmdec) else float(g.dec)
                sp=sep_as(ra,dec,pra,pdec); sc2=sep_as(ra,dec,float(g.ra),float(g.dec))
                if best is None or sp<best[0]: best=(sp,sc2,g)
            sp,sc2,g=best
            D.loc[idx,"gaia_nearest_id"]=str(g.source_id); D.loc[idx,"gaia_sep_prop"]=sp; D.loc[idx,"gaia_sep_cat"]=sc2
            D.loc[idx,"gaia_G"]=float(g.phot_g_mean_mag); D.loc[idx,"gaia_range"]=float(g.range_mag_g_fov)
            D.loc[idx,"gaia_flags"]=",".join([c for c in V.columns if c.startswith("in_vari_") and str(g[c]).lower() in ("true","1")])
            D.loc[idx,"gaia_status"]="MATCH_prop_lt1arcsec" if sp<1.0 else "cone_hit_prop_ge1arcsec"
            say(f"RETRY {r.tile}_{int(r.row)} attempt{attempt} {D.loc[idx,'gaia_status']} sep_prop={sp:.3f} source_cone={len(G)} vari={len(V)}")
            done=True; break
        except Exception as e:
            say(f"RETRY {r.tile}_{int(r.row)} attempt{attempt} FAILED {type(e).__name__} {str(e)[:80]}")
            time.sleep(10*attempt)
    if not done: say(f"RETRY {r.tile}_{int(r.row)} STILL_FAILED after 4 attempts (status unchanged)")
    time.sleep(3)
D.to_csv(RES+"/disposition.csv",index=False)
open(RES+"/04b_log.txt","w").write("\n".join(lines)+"\n")
say("DONE")
