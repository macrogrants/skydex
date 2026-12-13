import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, math, subprocess, time
import numpy as np, pandas as pd, requests
ROOT="."; RES=ROOT+"/work/muse_deepcolvar/results"
Q=chr(39); TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-research-client/1.0 public-data research read-only TAP"}
def tap(adql,timeout=180):
    r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="50000",QUERY=adql),headers=HDR,timeout=timeout)
    if r.status_code!=200 or r.text.lstrip().startswith("<"): raise RuntimeError("HTTP "+str(r.status_code)+" "+r.text[:200])
    return pd.read_csv(io.StringIO(r.text),dtype={"source_id":str})
def sep_as(ra1,dec1,ra2,dec2):
    ra1,dec1,ra2,dec2=map(math.radians,[ra1,dec1,ra2,dec2])
    c=max(-1,min(1,math.sin(dec1)*math.sin(dec2)+math.cos(dec1)*math.cos(dec2)*math.cos(ra1-ra2)))
    return math.degrees(math.acos(c))*3600
lines=[]
def say(s): print(s,flush=True); lines.append(str(s))
ROMAN_MJD={}
for prog,path in [("1049","work/pm/cosmos/exposures.csv"),("1062","work/ucd/edfs1062/exposures.csv"),("1084","work/ucd/p1084_p00/exposures.csv")]:
    e=pd.read_csv(ROOT+"/"+path); ROMAN_MJD[prog]=float(e.mjd.median())
say("roman_median_mjd "+str(ROMAN_MJD))
gaia_ok=True
try:
    c1=tap("SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",101.287,-16.716,0.1))")
    say("GAIA_CTRL_Sirius rows="+str(len(c1))); gaia_ok=len(c1)>0
except Exception as e: say("GAIA_CTRL_Sirius FAILED "+repr(e)[:200]); gaia_ok=False
if gaia_ok:
    try:
        c2=tap("SELECT g.source_id,g.ra,g.dec FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",250.42,36.46,0.1))")
        say("GAIA_CTRL_M13vari rows="+str(len(c2))); gaia_ok=len(c2)>0
    except Exception as e: say("GAIA_CTRL_M13 FAILED "+repr(e)[:200]); gaia_ok=False
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"; UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
def simcone(ra,dec,rad=60.0):
    q=("SELECT TOP 50 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+format(ra,".6f")+", "+format(dec,".6f")+", "+format(rad/3600,".6f")+") ) = 1")
    r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
    if r.status_code!=200 or r.text.lstrip().startswith("<"): raise RuntimeError("HTTP "+str(r.status_code))
    return pd.read_csv(io.StringIO(r.text))
simbad_ok=False
try:
    sc=simcone(101.287,-16.716,60); hit=sc.main_id.astype(str).str.contains("alf CMa").any() if len(sc) else False
    say("SIMBAD_CTRL_Sirius rows="+str(len(sc))+" alfCMa="+str(hit)); simbad_ok=bool(hit)
except Exception as e: say("SIMBAD_CTRL FAILED "+repr(e)[:200])
rows=[]
pv=pd.read_csv(RES+"/pixel_vet.csv") if os.path.exists(RES+"/pixel_vet.csv") else pd.DataFrame()
cache={}
for prog in ["1049","1062","1084"]:
    p=ROOT+"/work/muse_gaia4var/raw/summary_"+prog+".csv"
    cache[prog]=pd.read_csv(p,dtype={"source_id":str}) if os.path.exists(p) else pd.DataFrame()
    say("cache_summary_"+prog+" rows="+str(len(cache[prog])))
for _,r in pv.iterrows():
    prog=str(r.prog); ra=float(r.ra); dec=float(r.dec)
    rec=dict(prog=prog,lab=int(r.lab),ra=ra,dec=dec,pixel_pass=str(r.pixel_pass),gaia_status="NOT_CHECKED",gaia_nearest_id="",gaia_sep_prop=np.nan,gaia_sep_cat=np.nan,gaia_G=np.nan,gaia_range=np.nan,gaia_flags="",cache_match_rows=0,simbad_status="NOT_CHECKED",simbad_nearest="",simbad_sep=np.nan,simbad_otype="")
    if gaia_ok:
        try:
            cols="g.source_id,g.ra,g.dec,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,g.ref_epoch,s.range_mag_g_fov,s.in_vari_agn,s.in_vari_cepheid,s.in_vari_eclipsing_binary,s.in_vari_flaring_star,s.in_vari_long_period_variable,s.in_vari_rrlyrae,s.in_vari_short_timescale,s.in_vari_rotation_modulation,s.in_vari_yso"
            adql="SELECT "+cols+" FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+","+format(ra,".6f")+","+format(dec,".6f")+",0.0014))"
            G=tap(adql)
            if len(G)==0: rec["gaia_status"]="NO_MATCH_5arcsec"
            else:
                roman_yr=2000.0+(ROMAN_MJD[prog]-51544.5)/365.25; best=None
                for _,g in G.iterrows():
                    dt=roman_yr-float(g.ref_epoch) if np.isfinite(g.ref_epoch) else 0.0
                    pra=float(g.ra)+(float(g.pmra)*dt/3600000.0)/max(math.cos(math.radians(dec)),0.05) if np.isfinite(g.pmra) else float(g.ra)
                    pdec=float(g.dec)+(float(g.pmdec)*dt/3600000.0) if np.isfinite(g.pmdec) else float(g.dec)
                    sp=sep_as(ra,dec,pra,pdec); sc2=sep_as(ra,dec,float(g.ra),float(g.dec))
                    if best is None or sp<best[0]: best=(sp,sc2,g)
                sp,sc2,g=best; rec["gaia_nearest_id"]=str(g.source_id); rec["gaia_sep_prop"]=sp; rec["gaia_sep_cat"]=sc2; rec["gaia_G"]=float(g.phot_g_mean_mag); rec["gaia_range"]=float(g.range_mag_g_fov)
                rec["gaia_flags"]=",".join([c for c in G.columns if c.startswith("in_vari_") and str(g[c]).lower() in ("true","1")])
                rec["gaia_status"]="MATCH_prop_lt1arcsec" if sp<1.0 else "cone_hit_prop_ge1arcsec"
            say("GAIA "+prog+" lab"+str(int(r.lab))+" "+rec["gaia_status"]+" ncone="+str(len(G)))
        except Exception as e: rec["gaia_status"]="FAILED_"+type(e).__name__; say("GAIA FAILED "+repr(e)[:200])
    try:
        C=cache.get(prog,pd.DataFrame())
        if len(C):
            dd=np.hypot((C.ra.values-ra)*np.cos(np.radians(dec))*3600,(C.dec.values-dec)*3600); rec["cache_match_rows"]=int((dd<5).sum())
    except Exception: pass
    if simbad_ok:
        try:
            H=simcone(ra,dec,60)
            if len(H)==0: rec["simbad_status"]="NO_HIT_60arcsec"
            else:
                seps=[sep_as(ra,dec,float(h.ra),float(h.dec)) for _,h in H.iterrows()]; k=int(np.argmin(seps))
                rec["simbad_nearest"]=str(H.main_id.iloc[k]); rec["simbad_sep"]=float(seps[k]); rec["simbad_otype"]=str(H.otype.iloc[k])
                rec["simbad_status"]="COUNTERPART_lt2arcsec" if seps[k]<2 else "field_neighbours_only"
            say("SIMBAD "+prog+" lab"+str(int(r.lab))+" "+rec["simbad_status"]+" "+rec["simbad_nearest"]+" sep="+str(rec["simbad_sep"]))
        except Exception as e: rec["simbad_status"]="FAILED_"+type(e).__name__; say("SIMBAD FAILED "+repr(e)[:200])
    time.sleep(1); rows.append(rec)
D=pd.DataFrame(rows); D.to_csv(RES+"/disposition.csv",index=False)
if len(D):
    D[["ra","dec","lab"]].to_csv(RES+"/skydex_in.csv",index=False)
    try:
        cp=subprocess.run([ROOT+"/.venv/bin/python","code/skydex/match.py","--csv","work/muse_deepcolvar/results/skydex_in.csv","--ra-col","ra","--dec-col","dec","--id-col","lab","--radius","5","--out","work/muse_deepcolvar/results/skydex_out.csv"],cwd=ROOT,capture_output=True,text=True,timeout=300)
        say("SKYDEX rc="+str(cp.returncode)+" "+cp.stdout[:800]+" "+cp.stderr[:400])
    except Exception as e: say("SKYDEX FAILED "+repr(e)[:200])
open(RES+"/04_log.txt","w").write("\n".join(lines)+"\n")
say("DONE rows="+str(len(D)))
