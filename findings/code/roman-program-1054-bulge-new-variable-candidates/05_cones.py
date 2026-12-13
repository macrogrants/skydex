import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Fresh disposition cones for pixel-selected finalists (RULES + A2): VSX (VizieR TAP),
SIMBAD (CDS/Harvard TAP), Gaia DR4 (ESA TAP gaia_source cone then vari tables by
source_id), Skydex index (match.py). Controls first per service; control failure =
NOT CHECKED for that service. Generic client name; nothing submitted."""
import io, time, subprocess, requests, pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
Q=chr(39); DQ=chr(34)
UA={"User-Agent":"sky-bulgevarnew/1.0"}
DATE="2026-12-13"
def tap_get(url,adql,timeout=120,tries=2):
    last=None
    for a in range(tries):
        try:
            r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
            if r.status_code==200 and "QUERY_STATUS" not in r.text[:400] and "ERROR" not in r.text[:200]:
                return pd.read_csv(io.StringIO(r.text),low_memory=False),r.status_code
            last="HTTP %d head %s"%(r.status_code,r.text[:200].replace(chr(10)," "))
        except Exception as e:
            last="FAIL %r"%e
        print(" tapfail",url,a,last,flush=True)
        time.sleep(5)
    return None,last
def simbad_cone(ra,dec,r=5.0):
    adql=("SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", %.5f, %.5f, %.6f)) = 1"%(ra,dec,r/3600.0))
    for u in ["https://simbad.cds.unistra.fr/simbad/sim-tap/sync","https://simbad.harvard.edu/simbad/sim-tap/sync"]:
        t,st=tap_get(u,adql)
        if t is not None: return t,u
    return None,None
def vsx_cone(ra,dec,r=5.0):
    tbl=DQ+"B/vsx/vsx"+DQ
    adql=("SELECT TOP 5 OID, Name, Type, RAJ2000, DEJ2000, Period FROM "+tbl+" WHERE 1=CONE("+DQ+"RAJ2000"+DQ+","+DQ+"DEJ2000"+DQ+", %.6f, %.6f, %.6f)"%(ra,dec,r/3600.0))
    t,st=tap_get("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",adql)
    return t
def gaia_cone(ra,dec,r=5.0):
    adql=("SELECT TOP 20 source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",%.6f,%.6f,%.6f))=1"%(ra,dec,r/3600.0))
    t,st=tap_get("https://gea.esac.esa.int/tap-server/tap/sync",adql,timeout=180)
    return t
def gaia_vari(sids):
    if not len(sids): return {}
    out={}
    idlist=",".join(str(int(s)) for s in sids)
    for tbl in ["gaiadr4.vari_classifier_result","gaiadr4.vari_summary","gaiadr4.vari_psf_light_curve"]:
        adql="SELECT TOP 50 source_id FROM "+tbl+" WHERE source_id IN ("+idlist+")"
        t,st=tap_get("https://gea.esac.esa.int/tap-server/tap/sync",adql,timeout=180,tries=1)
        if t is not None and len(t):
            out[tbl]=[int(x) for x in t.source_id.values]
    return out
def sep_as(ra1,dec1,ra2,dec2):
    return float(np.hypot((ra1-ra2)*np.cos(np.radians(dec1)),dec1-dec2)*3600)
def fmt_df(t,ra,dec,namecol,extracols):
    if t is None: return "NOT CHECKED"
    if len(t)==0: return "none within 5 arcsec"
    parts=[]
    for _,r in t.iterrows():
        s=sep_as(float(r.ra) if "ra" in t.columns else float(r.RAJ2000),float(r.dec) if "dec" in t.columns else float(r.DEJ2000),ra,dec)
        ex=" ".join(str(r[c]) for c in extracols if c in t.columns)
        parts.append("%s sep=%.1f %s"%(str(r[namecol]),s,ex))
    return "; ".join(parts)
def main():
    P0=pd.read_csv(os.path.join(WORK,"pixel_results.csv"),low_memory=False)
    log=open(os.path.join(WORK,"cones_log.txt"),"w")
    def L(s):
        print(s,flush=True); log.write(str(s)+"\n"); log.flush()
    cra,cdec=268.597577,-29.020003
    L("date "+DATE)
    t_s,u_s=simbad_cone(266.15201,-29.0055,10.0)
    sim_ok=t_s is not None and len(t_s)>0
    L("SIMBAD control (Sgr A region cone) ok=%s endpoint=%s rows=%s"%(sim_ok,u_s,None if t_s is None else len(t_s)))
    t_v=vsx_cone(cra,cdec,5.0)
    vsx_ok=t_v is not None and len(t_v)>0 and any("172899" in str(x) for x in t_v.Name.values) if t_v is not None else False
    L("VSX control OGLE-BLG-ECL-172899 ok=%s rows=%s"%(vsx_ok,None if t_v is None else len(t_v)))
    if t_v is not None: L("VSX control rows: "+fmt_df(t_v,cra,cdec,"Name",["Type","Period"]))
    t_g=gaia_cone(cra,cdec,5.0)
    gaia_ok=t_g is not None and len(t_g)>0
    L("Gaia DR4 gaia_source control cone ok=%s rows=%s"%(gaia_ok,None if t_g is None else len(t_g)))
    gv={}
    if gaia_ok: gv=gaia_vari(t_g.source_id.values)
    L("Gaia control vari lookup (by source_id): %s"%str(gv))
    rows=[]
    for _,r in P0.iterrows():
        ra,dec=float(r.ra),float(r.dec)
        rec=dict(unit=r.unit,star=int(r.star),pixel_pass=bool(r.pixel_pass))
        if sim_ok:
            t,u=simbad_cone(ra,dec,5.0); rec["simbad"]=fmt_df(t,ra,dec,"main_id",["otype"]) if t is not None else "NOT CHECKED (query failed)"; time.sleep(1)
        else: rec["simbad"]="NOT CHECKED (SIMBAD control failed)"
        if vsx_ok:
            t=vsx_cone(ra,dec,5.0); rec["vsx"]=fmt_df(t,ra,dec,"Name",["Type","Period"]) if t is not None else "NOT CHECKED (query failed)"; time.sleep(1)
        else: rec["vsx"]="NOT CHECKED (VSX control failed)"
        if gaia_ok:
            t=gaia_cone(ra,dec,5.0)
            if t is None or len(t)==0: rec["gaia_dr4"]="no gaiadr4.gaia_source within 5 arcsec" if t is not None else "NOT CHECKED (query failed)"
            else:
                vv=gaia_vari(t.source_id.values)
                rec["gaia_dr4"]="gaia_source %d row(s); vari tables containing a cone source_id: %s"%(len(t),str(vv) if vv else "none")
            time.sleep(1)
        else: rec["gaia_dr4"]="NOT CHECKED (Gaia control failed)"
        rows.append(rec); L("%s_%d pixpass=%s simbad=%s | vsx=%s | gaia=%s"%(r.unit,int(r.star),r.pixel_pass,rec["simbad"],rec["vsx"],rec["gaia_dr4"]))
    D=pd.DataFrame(rows)
    D.to_csv(os.path.join(WORK,"cones.csv"),index=False)
    P0[["unit","star","ra","dec"]].to_csv(os.path.join(WORK,"skydex_query.csv"),index=False)
    outp=os.path.join(WORK,"skydex_matches.csv")
    cmd=[".venv/bin/python","code/skydex/match.py","--csv",os.path.join(WORK,"skydex_query.csv"),"--id-col","star","--radius","10","--out",outp]
    res=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
    L("Skydex match.py stdout:\n"+res.stdout[-4000:])
    L("Skydex match.py stderr:\n"+res.stderr[-1000:])
    log.close()
if __name__=="__main__":
    main()
