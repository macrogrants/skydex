import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""VSX retry (2026-12-13): main 05_cones VSX control failed (rows=None, VizieR TAP
timeout). Retry control with CONE_EQ and CONTAINS syntaxes; if a control passes,
query all pixel-selected finalists and update cones.csv + cones_log.txt."""
import io, time, requests, pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgeebnative")
Q=chr(39); DQ=chr(34); UA={"User-Agent":"sky-bulgeebnative/1.0"}
def tap_get(adql,timeout=180):
    try:
        r=requests.get("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
        if r.status_code==200 and "ERROR" not in r.text[:300]:
            return pd.read_csv(io.StringIO(r.text),low_memory=False)
        print("vsx http",r.status_code,r.text[:200],flush=True)
    except Exception as e:
        print("vsx fail",repr(e)[:200],flush=True)
    return None
def cone_eq(ra,dec,r=5.0):
    tbl=DQ+"B/vsx/vsx"+DQ
    return tap_get("SELECT TOP 5 OID, Name, Type, RAJ2000, DEJ2000, Period FROM "+tbl+" WHERE 1=CONE("+DQ+"RAJ2000"+DQ+","+DQ+"DEJ2000"+DQ+", %.6f, %.6f, %.6f)"%(ra,dec,r/3600.0))
def cone_contains(ra,dec,r=5.0):
    return tap_get("SELECT TOP 5 \"Name\", \"Type\", \"RAJ2000\", \"DEJ2000\", \"Period\" FROM \"B/vsx/vsx\" WHERE CONTAINS(POINT('ICRS',\"RAJ2000\",\"DEJ2000\"),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1"%(ra,dec,r/3600.0))
def sep_as(ra1,dec1,ra2,dec2): return float(np.hypot((ra1-ra2)*np.cos(np.radians(dec1)),dec1-dec2)*3600)
def fmt(t,ra,dec):
    if t is None: return "NOT CHECKED"
    if len(t)==0: return "none within 5 arcsec"
    out=[]
    for _,r in t.iterrows():
        out.append("%s sep=%.1f type=%s period=%s"%(r.Name,sep_as(float(r.RAJ2000),float(r.DEJ2000),ra,dec),r.Type,r.Period if "Period" in t.columns else "?"))
    return "; ".join(out)
def main():
    log=open(os.path.join(WORK,"cones_log.txt"),"a")
    def L(s): print(s,flush=True); log.write(str(s)+"\n"); log.flush()
    L("05b VSX retry 2026-12-13")
    cra,cdec=268.597577,-29.020003
    ok=False; fn=None
    for name,f in (("CONE_EQ",cone_eq),("CONTAINS",cone_contains)):
        t=f(cra,cdec,5.0); time.sleep(2)
        good = t is not None and len(t)>0 and any("172899" in str(x) for x in t.Name.values)
        L("VSX control %s ok=%s rows=%s"%(name,good,None if t is None else len(t)))
        if t is not None: L(" control rows: "+fmt(t,cra,cdec))
        if good: ok=True; fn=f; break
    # Algol alternative control
    if not ok:
        t=cone_contains(47.042226,40.955192,10.0)
        good=t is not None and len(t)>0
        L("VSX Algol CONTAINS control ok=%s rows=%s"%(good,None if t is None else len(t)))
        if good: ok=True; fn=cone_contains
    if not ok:
        L("VSX retry: control still failed -> VSX remains NOT CHECKED")
        log.close(); return
    PX=pd.read_csv(os.path.join(WORK,"pixel_results.csv"),low_memory=False)
    cones=pd.read_csv(os.path.join(WORK,"cones.csv"),low_memory=False)
    for _,r in PX.iterrows():
        ra,dec=float(r.ra),float(r.dec)
        t=fn(ra,dec,5.0); txt=fmt(t,ra,dec); time.sleep(1)
        m=(cones.unit==r.unit)&(cones.star==int(r.star))
        if m.any(): cones.loc[m,"vsx"]=txt
        L("%s_%d vsx_retry: %s"%(r.unit,int(r.star),txt))
    cones.to_csv(os.path.join(WORK,"cones.csv"),index=False)
    log.close()
if __name__=="__main__": main()
