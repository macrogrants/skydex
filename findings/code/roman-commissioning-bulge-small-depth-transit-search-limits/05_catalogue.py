"""Catalogue/known checks for dedup passers (RULES s7): Skydex index (match.py
subprocess, control AT 2026amvp), on-disk bulge bycatch A/B/C, PR903 passers.
Writes results/passer_catalogue_checks.csv + skydex_matches.csv + notes txt."""
import os,sys,subprocess,glob
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np,pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.abspath(os.path.join(here,"..","..")); W=os.path.join(root,"work","muse_bulgetransit")
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((ra1-ra2)*np.cos(np.deg2rad(dec1)),dec1-dec2)
def main():
    pas=pd.read_csv(os.path.join(W,"results","passers_dedup.csv")) if os.path.exists(os.path.join(W,"results","passers_dedup.csv")) else pd.DataFrame()
    notes=[]
    # Skydex control + csv
    idxcommit="unknown"
    try:
        git=subprocess.run(["git","-C",os.path.join(root,"work","skydex_index"),"rev-parse","--short","HEAD"],capture_output=True,text=True,timeout=30)
        idxcommit=(git.stdout or "").strip() or "unknown"
    except Exception as e: notes.append(f"skydex index commit not checked: {e}")
    notes.append(f"skydex index commit (work/skydex_index): {idxcommit}")
    ctl=subprocess.run([os.path.join(root,".venv/bin/python"),os.path.join(root,"code/skydex/match.py"),"263.03981","73.05540","10"],capture_output=True,text=True,cwd=root,timeout=120)
    notes.append(f"Skydex control cone 263.03981 73.05540 -> rc={ctl.returncode} out={ctl.stdout.strip()[:200]} err={ctl.stderr.strip()[:200]}")
    sm=pd.DataFrame()
    if len(pas):
        tmp=os.path.join(W,"results","passer_positions.csv"); pas.assign(pid=[f"P{i}" for i in range(len(pas))]).to_csv(tmp,index=False,columns=["pid","ra","dec"] if False else None)
        # match.py --csv expects ra/dec/id cols; write explicit
        pd.DataFrame(dict(pid=[f"P{i}" for i in range(len(pas))],ra=pas.ra,dec=pas.dec)).to_csv(tmp,index=False)
        out=os.path.join(W,"results","skydex_matches.csv")
        r=subprocess.run([os.path.join(root,".venv/bin/python"),os.path.join(root,"code/skydex/match.py"),"--csv",tmp,"--ra-col","ra","--dec-col","dec","--id-col","pid","--radius","10","--out",out],capture_output=True,text=True,cwd=root,timeout=600)
        notes.append(f"Skydex --csv rc={r.returncode} err={r.stderr.strip()[:300]}")
        if os.path.exists(out): sm=pd.read_csv(out)
    notes.append(f"Skydex matches rows={len(sm)}")
    # on-disk tables
    tabs={}
    for nm in ["A","B","C"]:
        p=os.path.join(root,"work","bulge",f"bycatch_{nm}.csv")
        if os.path.exists(p):
            try: tabs[f"bycatch_{nm}"]=pd.read_csv(p)
            except Exception as e: notes.append(f"bycatch_{nm} read failed {e}")
    p903=os.path.join(root,"work","muse_eclipse","results","passers_dedup.csv")
    if os.path.exists(p903):
        try: tabs["pr903_passers"]=pd.read_csv(p903)
        except Exception as e: notes.append(f"pr903 read failed {e}")
    def raccol(df):
        for c in df.columns:
            lc=c.lower()
            if lc in ("ra","ra_psf","raj2000","ra_j2000"): return c
        return None
    def deccol(df):
        for c in df.columns:
            lc=c.lower()
            if lc in ("dec","dec_psf","dej2000","dec_j2000"): return c
        return None
    rows=[]
    for i,r in (pas.iterrows() if len(pas) else []):
        rec=dict(det=r["det"],sid=int(r["sid"]),ra=float(r["ra"]),dec=float(r["dec"]),bls_period=float(r["bls_period"]),depth=float(r["depth"]),snr=float(r["snr"]))
        for nm,df in tabs.items():
            rc,dcc=raccol(df),deccol(df)
            if rc is None or dcc is None: rec[nm+"_nearest_as"]=np.nan; rec[nm+"_match2"]=0; continue
            d=sep(float(r["ra"]),float(r["dec"]),pd.to_numeric(df[rc],errors="coerce").values,pd.to_numeric(df[dcc],errors="coerce").values)
            j=int(np.nanargmin(d)) if np.isfinite(d).any() else -1
            rec[nm+"_nearest_as"]=float(d[j]) if j>=0 else np.nan; rec[nm+"_match2"]=int(j>=0 and d[j]<2.0)
            if j>=0 and d[j]<10:
                for c in df.columns:
                    if c.lower() in ("period","per","p") or "period" in c.lower(): rec[nm+"_period"]=df[c].iloc[j]
        # skydex count
        if len(sm):
            c1=[c for c in sm.columns if c.lower() in ("pid","id","query")]; c2=[c for c in sm.columns if "finding" in c.lower() or "slug" in c.lower() or "entry" in c.lower()]
            if c1: rec["skydex_n"]=int((sm[c1[0]].astype(str)==f"P{i}").sum())
        rows.append(rec)
    out=pd.DataFrame(rows); out.to_csv(os.path.join(W,"results","passer_catalogue_checks.csv"),index=False)
    open(os.path.join(W,"results","catalogue_notes.txt"),"w").write("\n".join(notes)+"\n")
    print("\n".join(notes)); print(f"passers {len(pas)} checks rows {len(out)}")
    if len(out): print(out.to_string())
if __name__=="__main__": main()
