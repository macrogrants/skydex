import os, sys
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import subprocess, glob, io
import numpy as np, pandas as pd, requests
ROOT="."; OUT="work/muse_miradeep/results"
res=pd.read_csv(f"{OUT}/search_all.csv"); vet=pd.read_csv(f"{OUT}/vet_passers.csv")
pool=res[(res.red_primary)&(res.screen_pass==1)]
targets=res[res.rid.isin(vet.rid)].copy()  # diagnostics (pool is empty, so diagnostics only)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
say(f"screen passers red_primary={len(pool)}; catalogue targets (vet diagnostics)={len(targets)}")
# Skydex via match.py csv
targets[["ra","dec","rid"]].to_csv(f"{OUT}/catalogue_targets.csv",index=False)
for rad in (10,60):
    try:
        o=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",f"{OUT}/catalogue_targets.csv","--ra-col","ra","--dec-col","dec","--id-col","rid","--radius",str(rad)],capture_output=True,text=True,timeout=300)
        say(f"SKYDEX radius {rad}arcsec csv:\n{o.stdout}\n{o.stderr[-500:] if o.stderr else ''}")
    except Exception as e:
        say(f"SKYDEX radius {rad}: FAILED {type(e).__name__} {e}")
# VSX on-disk bycatch coverage
def sep_as(ra1,dec1,ra2,dec2):
    a1,d1,a2,d2=map(np.radians,(np.asarray(ra1,float),np.asarray(dec1,float),np.asarray(ra2,float),np.asarray(dec2,float)))
    h=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((a2-a1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h,0,1))))*3600
tables=sorted(glob.glob("work/bulge/ext/vsx_*.tsv"))+["work/lmcvar/ext/vsx.tsv"]
for tf in tables:
    if not os.path.exists(tf): say(f"VSX {tf}: absent (not checked via this table)"); continue
    try:
        cols=[]
        with open(tf) as fh:
            for ln in fh:
                if ln.startswith("#Column\t"): cols.append(ln.split("\t")[1].strip())
                elif cols and not ln.startswith("#"): break
        d=pd.read_csv(tf,sep="\t",comment="#",header=None,dtype=str,low_memory=False)
        if len(cols)!=d.shape[1]: say(f"VSX {tf}: column mismatch -> skipped"); continue
        d.columns=cols
        rac=[c for c in cols if c in ("RAJ2000","_RAJ2000")][0]; decc=[c for c in cols if c in ("DEJ2000","_DEJ2000")][0]
        ra=pd.to_numeric(d[rac],errors="coerce").values; dec=pd.to_numeric(d[decc],errors="coerce").values
        ok=np.isfinite(ra)&np.isfinite(dec); infield=ok&(ra>260)&(ra<268)&(dec>71)&(dec<75)
        say(f"VSX {tf}: ra[{np.nanmin(ra[ok]):.1f},{np.nanmax(ra[ok]):.1f}] dec[{np.nanmin(dec[ok]):.1f},{np.nanmax(dec[ok]):.1f}] n={int(ok.sum())}; rows in PFAC box={int(infield.sum())}")
        if infield.sum():
            for r in targets.itertuples():
                s=sep_as(r.ra,r.dec,ra[infield],dec[infield]); k=int(np.argmin(s))
                if s[k]<10: say(f"  VSX hit rid {r.rid} @{s[k]:.1f}arcsec")
    except Exception as e: say(f"VSX {tf}: FAILED {type(e).__name__} (not checked via this table)")
# SIMBAD TAP Harvard, control first, generic UA
UA={"User-Agent":"miradeep-search/1.0 (read-only cone checks)"}
def simbad_cone(ra,dec,rad_as):
    q=(f"SELECT TOP 50 main_id, ra, dec, otype FROM basic JOIN CPTLIST ON oid=id_ref "
       f"WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra},{dec},{rad_as/3600.0}))=1")
    r=requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",params=dict(query=q,format="csv"),headers=UA,timeout=60)
    r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
simbad_ok=False
try:
    ctl=simbad_cone(264.25,73.13,3600)
    say(f"SIMBAD control 1deg cone at PFAC centre: rows={len(ctl)} -> {'PASS' if len(ctl)>0 else 'FAILED empty'}")
    simbad_ok=len(ctl)>0
except Exception as e: say(f"SIMBAD control FAILED {type(e).__name__}: {e} -> SIMBAD not checked")
if simbad_ok:
    for r in targets.itertuples():
        try:
            c=simbad_cone(r.ra,r.dec,10); say(f"SIMBAD rid {r.rid}: {len(c)} rows within 10arcsec" + (f" {c.main_id.tolist()[:5]}" if len(c) else ""))
        except Exception as e: say(f"SIMBAD rid {r.rid}: FAILED {type(e).__name__} (not checked for this target)")
else:
    say("SIMBAD: not checked (control failed)")
# VSX VizieR cone attempt with control star (OGLE-BLG-ECL-082612 at 266.02917,-29.40933)
def vsx_cone(ra,dec,rad_as):
    # CDS VizieR TAP nominal
    q=(f"SELECT TOP 20 \"Name\", \"RAJ2000\", \"DEJ2000\" FROM \"B/vsx/vsx\" WHERE "
       f"CONTAINS(POINT('ICRS',\"RAJ2000\",\"DEJ2000\"), CIRCLE('ICRS',{ra},{dec},{rad_as/3600.0}))=1")
    r=requests.get("https://vizier.cds.unistra.fr/viz-bin/tap.pl",params=dict(query=q,format="csv",REQUEST="doQuery",LANG="ADQL"),headers=UA,timeout=60)
    r.raise_for_status(); return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
try:
    ctl=vsx_cone(266.02917,-29.40933,60)
    ok_ctl = len(ctl)>0 and ctl.astype(str).apply(lambda col: col.str.contains("082612")).any().any()
    say(f"VSX VizieR control OGLE-BLG-ECL-082612: rows={len(ctl)} control_present={bool(ok_ctl)}")
    if ok_ctl:
        for r in targets.itertuples():
            try:
                c=vsx_cone(r.ra,r.dec,10); say(f"VSX rid {r.rid}: {len(c)} rows within 10arcsec")
            except Exception as e: say(f"VSX rid {r.rid}: FAILED {type(e).__name__} (not checked)")
    else: say("VSX: not checked (control absent)")
except Exception as e: say(f"VSX VizieR control FAILED {type(e).__name__}: {e} -> VSX not checked")
with open(f"{OUT}/catalogue_checks.log","w") as f: f.write("\n".join(log)+"\n")
print("DONE04")
