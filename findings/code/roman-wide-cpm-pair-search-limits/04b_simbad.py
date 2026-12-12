import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# SIMBAD cones only (04_checks.py Gaia validation hit a transient ESA 500 on rerun; its first-run validation file is retained).
import csv, math, pathlib, requests, time
ROOT=pathlib.Path("the project root"); W=ROOT/"work/muse_widepairs"; T=W/"tables"
UA={"User-Agent":"muse-widepairs/1.0"}
def fl(x):
    try: return float(x)
    except: return float('nan')
def tap(adql):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers=UA,timeout=120); r.raise_for_status(); return r.text
def cone(ra,dec,rad):
    h=rad/3600.0
    adql=f"SELECT TOP 50 main_id, otype, ra, dec, pmra, pmdec, plx_value FROM basic WHERE ra BETWEEN {ra-h:.6f} AND {ra+h:.6f} AND dec BETWEEN {dec-h:.6f} AND {dec+h:.6f}"
    txt=tap(adql); lines=txt.strip().splitlines()
    if len(lines)<2: return ""
    keep=[]
    for ln in lines[1:]:
        parts=[p.strip().strip('"') for p in ln.split(",")]
        try: r2=float(parts[2]); d2=float(parts[3])
        except: continue
        if math.hypot((r2-ra)*math.cos(math.radians(dec)),d2-dec)*3600<=rad: keep.append(ln)
    return " | ".join(keep)[:500]
ctrl=cone(290.6801,44.9150,30)
print("SIMBAD_CONTROL 2MASS J19224321+4454542 (Tabby) cone30:",ctrl[:500] if ctrl else "EMPTY")
(T/"simbad_control.txt").write_text(ctrl or "EMPTY\n")
ok=bool(ctrl)
pairs=list(csv.DictReader(open(T/"pairs_with_gaia.csv")))
comps={}
for p in pairs:
    for suf in ('a','b'): comps[(p[f'name_{suf}'],fl(p[f'ra_{suf}']),fl(p[f'dec_{suf}']))]=p['sample']
out=[]
for (name,ra,dec),sample in comps.items():
    if not ok: s="not checked — control failed/empty"
    else:
        try: s=cone(ra,dec,15) or "no rows within 15 arcsec"
        except Exception as e: s=f"query error: {e}"
    out.append(dict(name=name,sample=sample,ra=ra,dec=dec,simbad=s)); time.sleep(0.2)
    print(name,"->",s[:160])
with open(T/"simbad_components.csv","w",newline='') as f:
    w=csv.DictWriter(f,fieldnames=["name","sample","ra","dec","simbad"]); w.writeheader(); w.writerows(out)
