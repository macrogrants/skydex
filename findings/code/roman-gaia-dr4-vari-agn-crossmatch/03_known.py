import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, datetime, subprocess, sys, time
import pandas as pd, numpy as np, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_gaiadr4agnvar")
U=pd.read_csv(os.path.join(OUT,"unknowns_pre_simbad.csv"),dtype={"source_id":str})
S=requests.Session(); S.headers["User-Agent"]="sky-gaiadr4agnvar/1.0"
SIM=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://tap.cds.unistra.fr/TAPVizieR/tap/sync"]
NED=["https://ned.ipac.caltech.edu/tap/sync"]
def q(adql,eps):
    for ep in eps:
        for form in ("lower","both"):
            try:
                if form=="lower": data=dict(request="doQuery",lang="adql",format="csv",query=adql)
                else: data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql)
                r=S.post(ep,data=data,timeout=90)
                if r.status_code==200 and not r.text.lstrip().startswith("<"):
                    return pd.read_csv(io.StringIO(r.text)),ep
            except Exception: pass
    return None,None
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log=["SIMBAD/NED cones for unknowns n=%d ; queries %s UTC"%(len(U),now)]
c,ep=q("SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 101.287, -16.716, 0.05)) = 1",SIM)
sim_ok=c is not None and len(c)>0 and c.main_id.astype(str).str.contains("alf CMa").any()
log.append("SIMBAD canary Sirius: %s via %s rows=%s"%("PASS" if sim_ok else "FAIL",ep,None if c is None else len(c)))
c2,ep2=q("SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 170.0062, 6.6901, 0.2)) = 1",NED)
ned_ok=c2 is not None and len(c2)>0
log.append("NED canary ULAS field: %s via %s rows=%s"%("PASS" if ned_ok else "FAIL",ep2,None if c2 is None else len(c2)))
rows=[]
for _,r in U.iterrows():
    rec=dict(source_id=str(r.source_id),field=r.field,prog=r.prog,ra=float(r.roman_ra),dec=float(r.roman_dec))
    Rr=10/3600.0; time.sleep(0.3); hits=[]
    if sim_ok:
        d,_=q("SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %r, %r, %r)) = 1"%(r.roman_ra,r.roman_dec,Rr),SIM)
        if d is None: rec.update(simbad="NOT CHECKED (query failed)",simbad_id="",simbad_sep=np.nan,simbad_type="")
        elif len(d)==0: rec.update(simbad="no match within 10as",simbad_id="",simbad_sep=np.nan,simbad_type="")
        else:
            sep=np.hypot((d.ra-r.roman_ra)*np.cos(np.deg2rad(r.roman_dec)),d.dec-r.roman_dec)*3600; j=int(np.argmin(sep))
            zc=d.rvz_redshift.iloc[j] if "rvz_redshift" in d else ""
            rec.update(simbad="%s type=%s z=%s"%(d.main_id.iloc[j],d.otype.iloc[j],zc),simbad_id=str(d.main_id.iloc[j]),simbad_sep=float(sep.iloc[j]),simbad_type=str(d.otype.iloc[j]))
            hits.append((float(sep.iloc[j]),str(d.otype.iloc[j]),"SIMBAD"))
    else: rec.update(simbad="NOT CHECKED (canary failed)",simbad_id="",simbad_sep=np.nan,simbad_type="")
    if ned_ok:
        d,_=q("SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %r, %r, %r)) = 1"%(r.roman_ra,r.roman_dec,Rr),NED)
        if d is None: rec.update(ned="NOT CHECKED (query failed)",ned_id="",ned_sep=np.nan,ned_type="")
        elif len(d)==0: rec.update(ned="no match within 10as",ned_id="",ned_sep=np.nan,ned_type="")
        else:
            sep=np.hypot((d.ra-r.roman_ra)*np.cos(np.deg2rad(r.roman_dec)),d.dec-r.roman_dec)*3600; j=int(np.argmin(sep))
            rec.update(ned="%s type=%s z=%s"%(d.prefname.iloc[j],d.prefphytype.iloc[j],d.z.iloc[j]),ned_id=str(d.prefname.iloc[j]),ned_sep=float(sep.iloc[j]),ned_type=str(d.prefphytype.iloc[j]))
            hits.append((float(sep.iloc[j]),str(d.prefphytype.iloc[j]),"NED"))
    else: rec.update(ned="NOT CHECKED (canary failed)",ned_id="",ned_sep=np.nan,ned_type="")
    up=" ".join(h[1].upper() for h in hits if h[0]<=2.0)
    simup=" ".join(h[1].upper() for h in hits if h[0]<=2.0 and h[2]=="SIMBAD")
    def is_qso(t): return any(k in t for k in ("QSO","AGN","SEYFERT","BL LAC","BLAZAR"))
    def is_gal(t): return any(k in t for k in ("GALAXY","SFG","ELG","LRG")) or t.strip()=="G"
    def is_star(t): return any(k in t for k in ("STAR","WD ")) or t.strip().startswith("*")
    disp="UNCATALOGUED-CANDIDATE"
    if not sim_ok and not ned_ok: disp="NOT-CHECKED"
    elif any(h[0]<=2.0 for h in hits):
        if is_qso(up): disp="KNOWN-QSO/AGN"
        elif is_gal(up): disp="KNOWN-GALAXY"
        elif is_star(simup): disp="KNOWN-STAR"
        else: disp="KNOWN-OTHER<=2as"
    elif hits: disp="FIELD-NEIGHBOUR (>2as only)"
    rec["disposition"]=disp; rows.append(rec)
    log.append("%s %s disp=%s SIMBAD[%s] NED[%s]"%(r.field,r.source_id,disp,rec["simbad"],rec["ned"]))
K=pd.DataFrame(rows); K.to_csv(os.path.join(OUT,"known_unknowns.csv"),index=False)
if len(U):
    inp=os.path.join(OUT,"unknowns_skydex_input.csv"); outp=os.path.join(OUT,"unknowns_skydex_matches.csv")
    U2=U.copy(); U2["idx"]=range(len(U2)); U2[["idx","roman_ra","roman_dec"]].rename(columns={"roman_ra":"ra","roman_dec":"dec"}).to_csv(inp,index=False)
    subprocess.run([sys.executable,"code/skydex/match.py","--csv",inp,"--id-col","idx","--ra-col","ra","--dec-col","dec","--radius","5","--out",outp],cwd=ROOT,capture_output=True,text=True)
    try:
        M=pd.read_csv(outp); log.append("Skydex matches file rows=%d"%len(M))
    except Exception as e: log.append("Skydex NOT CHECKED %r"%e)
open(os.path.join(OUT,"known_log.txt"),"w").write("\n".join(log)+"\n")
print("\n".join(log))
if len(K): print(K.disposition.value_counts().to_string())
