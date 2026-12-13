"""SIMBAD (Harvard mirror) direct check for PIXEL passers only (RULES s7).
Control Algol first. VSX direct NOT attempted (on-disk bycatch only, stated)."""
import os,sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np,pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(here,"..","..")); sys.path.insert(0,here)
import vizier_copy as VZ
SIMBAD="https://simbad.harvard.edu/simbad/sim-tap/sync"; R=10.0/3600.0; ALGOL=(47.042226,40.955192); lines=[]
def log(s): lines.append(s); print(s,flush=True)
def q(adql,label):
    df,st=VZ.tap(SIMBAD,adql,timeout=90,retries=1); log(f"[{VZ.now()}] {label} -> {st} rows={0 if df is None else len(df)}"); return df
def main():
    pvf=os.path.join(ROOT,"work/muse_bulgetransit/results/pixel_vet.csv")
    pv=pd.read_csv(pvf) if os.path.exists(pvf) else pd.DataFrame()
    if "pix_pass" in pv: pv=pv[pv["pix_pass"]==1]
    c=q(f"SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(ICRS,ra,dec),CIRCLE(ICRS,{ALGOL[0]},{ALGOL[1]},{R}))=1","SIMBAD control Algol")
    log(str(c.to_string()) if c is not None else "control FAILED"); ok=c is not None and len(c)>0
    rows=[]
    for _,r in pv.iterrows() if len(pv) else []:
        ra,dec=float(r["ra"]),float(r["dec"]); tag=f"{r[det]} sid{int(r[sid])}"
        txt="not checked (SIMBAD control failed)"
        if ok:
            sim=q(f"SELECT TOP 20 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(ICRS,ra,dec),CIRCLE(ICRS,{ra},{dec},{R}))=1",f"SIMBAD {tag}")
            txt="FAILED query" if sim is None else (f"{len(sim)} object(s): "+"; ".join(f"{a} [{b}]" for a,b in zip(sim.main_id,sim.otype)) if len(sim) else "no match")
        log(f"{tag} SIMBAD: {txt}"); rows.append(dict(det=r["det"],sid=int(r["sid"]),ra=ra,dec=dec,simbad=txt,vsx_direct="not checked (not attempted per RULES s7; on-disk bycatch only)"))
    od=os.path.join(ROOT,"work/muse_bulgetransit/results"); pd.DataFrame(rows).to_csv(os.path.join(od,"simbad_checks.csv"),index=False)
    open(os.path.join(od,"simbad_checks.txt"),"w").write("\n".join(lines)+"\n"); log("wrote simbad_checks")
if __name__=="__main__": main()
