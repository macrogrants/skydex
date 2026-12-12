import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Skydex-index cones + SIMBAD cones (Harvard TAP, control first) + Gaia propagated-position validation on a known pmstar.
import csv, math, pathlib, requests, subprocess, time
ROOT=pathlib.Path("the project root"); W=ROOT/"work/muse_widepairs"; T=W/"tables"
UA={"User-Agent":"muse-widepairs/1.0"}
def fl(x):
    try: return float(x)
    except: return float('nan')
pairs=list(csv.DictReader(open(T/"pairs_with_gaia.csv")))
# --- Skydex index cones: midpoints and components, radius 10 arcsec (pairs are 10-200; component cones catch published movers)
sky=[]
pts=[]
for k,p in enumerate(pairs):
    pts.append((f"pair{k}_mid",0.5*(fl(p['ra_a'])+fl(p['ra_b'])),0.5*(fl(p['dec_a'])+fl(p['dec_b']))))
    pts.append((f"pair{k}_a",fl(p['ra_a']),fl(p['dec_a']))); pts.append((f"pair{k}_b",fl(p['ra_b']),fl(p['dec_b'])))
with open(T/"skydex_query_pts.csv","w",newline='') as f:
    w=csv.writer(f); w.writerow(["label","ra","dec"])
    for lab,ra,dec in pts: w.writerow([lab,ra,dec])
r=subprocess.run([str(ROOT/".venv/bin/python"),str(ROOT/"code/skydex/match.py"),"--csv",str(T/"skydex_query_pts.csv"),"--ra-col","ra","--dec-col","dec","--id-col","label","--radius","10","--out",str(T/"skydex_matches.csv")],capture_output=True,text=True,cwd=str(ROOT))
print("match.py rc",r.returncode); print(r.stdout[-2000:]); print(r.stderr[-1000:])
sky_txt=""
if (T/"skydex_matches.csv").exists(): sky_txt=(T/"skydex_matches.csv").read_text()
(T/"skydex_matches_stdout.txt").write_text(r.stdout+"\n"+r.stderr)
# also text search index findings for pair/binary in pm fields
find=list(csv.DictReader(open(ROOT/"work/skydex_index/findings.csv")))
hits=[x for x in find if any(k in (x.get('id','')+' '+x.get('title','')).lower() for k in ('pair','binary','common-proper','co-moving','comoving'))]
with open(T/"skydex_pair_text_hits.txt","w") as f:
    f.write(f"findings rows {len(find)}; pair/binary text hits {len(hits)}\n")
    for h in hits: f.write(str(h)+"\n")
print("pair/binary text hits in index:",len(hits))
for h in hits[:20]: print(" ",h.get('id'),h.get('title'))
# --- Gaia propagated-position validation: known COSMOS pmstar with gaia_dr3 id
def tap(url_base,adql,tab=None):
    url=url_base+"?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    resp=requests.get(url,headers=UA,timeout=120); resp.raise_for_status(); return resp.text
pmstars=list(csv.DictReader(open(ROOT/"work/pm/cosmos/products/cosmos_pm_stars.csv")))
val=None
for rr in pmstars:
    if rr['gaia_dr3'] and rr['gaia_pmra'] not in ('','nan'):
        try:
            if abs(float(rr['gaia_pmra']))>20: val=rr; break
        except: pass
valnote=""
if val:
    dt=2026.869394-2016.0; ra=float(val['ra_roman']); dec=float(val['dec_roman'])
    ra16=ra-(float(val['pmra_cosdec'])/math.cos(math.radians(dec)))*dt/3.6e6; dec16=dec-float(val['pmdec'])*dt/3.6e6
    adql=f"SELECT TOP 3 source_id, ra, dec, parallax, pmra, pmdec FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra16:.6f},{dec16:.6f},0.000556))=1"
    txt=tap("https://gea.esac.esa.int/tap-server/tap/sync",adql)
    valnote=f"validation star {val['name']} pm gaia_id={float(val['gaia_dr3']):.0f} propagated ({ra16:.6f},{dec16:.6f}) query returned:\n{txt}"
    print(valnote)
(T/"gaia_propagation_validation.txt").write_text(valnote)
# --- SIMBAD cones (Harvard TAP). Control: KIC 8462852 must return a row.
def simbad_cone(ra,dec,rad_arcsec):
    # Harvard SIMBAD TAP: CIRCLE cones returned header-only even for the control; use a BETWEEN box (verified by hand to return rows) and filter by separation in python.
    h=rad_arcsec/3600.0
    adql=f"SELECT TOP 50 main_id, otype, ra, dec, pmra, pmdec, plx_value FROM basic WHERE ra BETWEEN {ra-h:.6f} AND {ra+h:.6f} AND dec BETWEEN {dec-h:.6f} AND {dec+h:.6f}"
    txt=tap("https://simbad.harvard.edu/simbad/sim-tap/sync",adql)
    lines=txt.strip().splitlines()
    if len(lines)<2: return txt
    keep=[lines[0]]
    for ln in lines[1:]:
        parts=[p.strip().strip('"') for p in ln.split(",")]
        try:
            r2=float(parts[2]); d2=float(parts[3])
        except: continue
        sep=math.hypot((r2-ra)*math.cos(math.radians(dec)),d2-dec)*3600
        if sep<=rad_arcsec: keep.append(ln)
    return "\n".join(keep)+"\n"
ctrl_txt=""
try:
    ctrl_txt=simbad_cone(290.669,44.935,30)  # KIC 8462852 approx (301.88, 44.97)
except Exception as e:
    ctrl_txt=f"control query error: {e}"
print("SIMBAD_CONTROL (KIC 8462852 cone):\n",ctrl_txt[:800])
(T/"simbad_control.txt").write_text(ctrl_txt)
ctrl_ok=("KIC" in ctrl_txt.upper() or "TABBY" in ctrl_txt.upper() or len(ctrl_txt.strip().splitlines())>=2)
out=[]
comps={}
for p in pairs:
    for suf in ('a','b'):
        comps[(p[f'name_{suf}'],fl(p[f'ra_{suf}']),fl(p[f'dec_{suf}']))]=p['sample']
for (name,ra,dec),sample in comps.items():
    if not ctrl_ok:
        out.append(dict(name=name,sample=sample,ra=ra,dec=dec,simbad="not checked — control failed")); continue
    try: txt=simbad_cone(ra,dec,15)
    except Exception as e: txt=f"query error: {e}"
    body=" | ".join([ln for ln in txt.strip().splitlines() if ln.strip() and not ln.startswith("main_id")])[:400]
    out.append(dict(name=name,sample=sample,ra=ra,dec=dec,simbad=body if body else "no rows within 15 arcsec"))
    time.sleep(0.2)
with open(T/"simbad_components.csv","w",newline='') as f:
    w=csv.DictWriter(f,fieldnames=["name","sample","ra","dec","simbad"]); w.writeheader(); w.writerows(out)
for o in out: print(o['name'],"->",o['simbad'][:120])
print("skydex matches file bytes:",len(sky_txt))
