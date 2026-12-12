import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Gaia DR3 checks for components of primary-passing pairs (RULES sec5). Control first.
import csv, math, pathlib, requests, time
ROOT=pathlib.Path("the project root"); W=ROOT/"work/muse_widepairs"; T=W/"tables"
UA={"User-Agent":"muse-widepairs/1.0"}
def tap(adql):
    url="https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers=UA,timeout=120); r.raise_for_status(); return r.text
def fl(x):
    try: return float(x)
    except: return float('nan')
pairs=list(csv.DictReader(open(T/"pairs_passing_primary.csv")))
comps={}
for p in pairs:
    for suf in ('a','b'):
        key=(p[f'name_{suf}'],fl(p[f'ra_{suf}']),fl(p[f'dec_{suf}']))
        comps[key]=dict(name=p[f'name_{suf}'],sample=p['sample'],ra=fl(p[f'ra_{suf}']),dec=fl(p[f'dec_{suf}']),t=fl(p[f't_{suf}']),
                        pmra=fl(p[f'pmra_{suf}']),pmdec=fl(p[f'pmdec_{suf}']),era=fl(p[f'err_{suf}_ra']),edec=fl(p[f'err_{suf}_dec']))
print(f"unique components: {len(comps)} from {len(pairs)} pairs")
ctrl=tap("SELECT TOP 5 source_id, ra, dec, parallax FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',150.0,2.0,0.1))=1 AND parallax > 2")
print("GAIA_CONTROL:\n",ctrl[:800])
(T/"gaia_control.txt").write_text(ctrl)
ctrl_ok=("source_id" in ctrl and len(ctrl.strip().splitlines())>=2)
results={}
for key,c in comps.items():
    if not ctrl_ok:
        results[key]=dict(match=False,note="control failed"); continue
    dt=c['t']-2016.0
    ra16=c['ra']-(c['pmra']/math.cos(math.radians(c['dec'])))*dt/3.6e6
    dec16=c['dec']-c['pmdec']*dt/3.6e6
    adql=(f"SELECT TOP 5 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, pmra_error, pmdec_error, phot_g_mean_mag "
          f"FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra16:.6f},{dec16:.6f},0.000556))=1")
    try:
        txt=tap(adql)
    except Exception as e:
        results[key]=dict(match=False,note=f"query error: {e}"); continue
    rows=list(csv.DictReader(txt.strip().splitlines())) if txt.strip() else []
    if not rows:
        results[key]=dict(match=False,note="no Gaia source within 2 arcsec of propagated position",ra16=ra16,dec16=dec16); time.sleep(0.2); continue
    # nearest to propagated position
    def sep(r):
        return math.hypot((fl(r['ra'])-ra16)*math.cos(math.radians(dec16)),fl(r['dec'])-dec16)*3600
    rows.sort(key=sep); r=rows[0]
    results[key]=dict(match=True,source_id=r['source_id'],ra16=ra16,dec16=dec16,sep_arcsec=sep(r),
        parallax=fl(r['parallax']),plx_err=fl(r['parallax_error']),g_pmra=fl(r['pmra']),g_pmdec=fl(r['pmdec']),
        g_pmra_err=fl(r['pmra_error']),g_pmdec_err=fl(r['pmdec_error']),G=fl(r['phot_g_mean_mag']),note="")
    time.sleep(0.2)
# per-component table
out=[]
for key,c in comps.items():
    r=results[key]; rec=dict(name=c['name'],sample=c['sample'],ra=c['ra'],dec=c['dec'],pmra=c['pmra'],pmdec=c['pmdec'])
    rec.update(r); out.append(rec)
_fields=[]
for _r in out:
    for _k in _r:
        if _k not in _fields: _fields.append(_k)
with open(T/"gaia_components.csv","w",newline='') as f:
    w=csv.DictWriter(f,fieldnames=_fields or ["name"]); w.writeheader(); w.writerows(out)
# per-pair tiers
def tier(p):
    A=results[(p['name_a'],fl(p['ra_a']),fl(p['dec_a']))]; B=results[(p['name_b'],fl(p['ra_b']),fl(p['dec_b']))]
    def snr(X): return (X['parallax']/X['plx_err']) if X.get('match') and X.get('plx_err')==X.get('plx_err') and X['plx_err']>0 else float('nan')
    def contra(X,c_pmra,c_pmdec,c_era,c_edec):
        # wrong-counterpart: Gaia pm vs Roman pm >5 sigma_vec AND >20 mas/yr
        if not X.get('match'): return False
        if not (X['g_pmra']==X['g_pmra'] and X['g_pmra_err']==X['g_pmra_err']): return False
        dmu=math.hypot(X['g_pmra']-c_pmra,X['g_pmdec']-c_pmdec)
        sg=math.sqrt(c_era**2+c_edec**2+X['g_pmra_err']**2+X['g_pmdec_err']**2)
        return (dmu>5*sg and dmu>20)
    ca=contra(A,fl(p['pmra_a']),fl(p['pmdec_a']),fl(p['err_a_ra']),fl(p['err_a_dec']))
    cb=contra(B,fl(p['pmra_b']),fl(p['pmdec_b']),fl(p['err_b_ra']),fl(p['err_b_dec']))
    sa,sb=snr(A),snr(B)
    if ca or cb: return "gaia_refuted","wrong-counterpart Gaia pm",sa,sb
    if A.get('match') and B.get('match') and sa>=3 and sb>=3:
        d=abs(A['parallax']-B['parallax']); sd=math.sqrt(A['plx_err']**2+B['plx_err']**2)
        if d<=3*sd: return "gaia_confirmed",f"plx {A['parallax']:.3f}+-{A['plx_err']:.3f} vs {B['parallax']:.3f}+-{B['plx_err']:.3f} consistent {d:.3f}<=3sigma {3*sd:.3f}",sa,sb
        return "gaia_refuted",f"plx inconsistent {d:.3f} > 3sigma {3*sd:.3f}",sa,sb
    if (sa>=3) or (sb>=3): return "gaia_consistent",f"one parallax SNR>=3 (snr_a={sa:.1f} snr_b={sb:.1f} if matched)",sa,sb
    if A.get('match') or B.get('match'): return "gaia_consistent",f"Gaia match(es) present but no parallax SNR>=3 (snr_a={sa} snr_b={sb}); no contradiction",sa,sb
    return "unchecked","no Gaia match for either component within 2 arcsec propagated",sa,sb
pro=[]
for p in pairs:
    t,note,sa,sb=tier(p)
    q=dict(p); q['gaia_tier']=t; q['gaia_note']=note; q['plx_snr_a']=sa; q['plx_snr_b']=sb
    A=results[(p['name_a'],fl(p['ra_a']),fl(p['dec_a']))]; B=results[(p['name_b'],fl(p['ra_b']),fl(p['dec_b']))]
    q['gaia_id_a']=A.get('source_id','') if A.get('match') else ''; q['gaia_id_b']=B.get('source_id','') if B.get('match') else ''
    q['plx_a']=A.get('parallax','') if A.get('match') else ''; q['plx_b']=B.get('parallax','') if B.get('match') else ''
    q['plx_err_a']=A.get('plx_err','') if A.get('match') else ''; q['plx_err_b']=B.get('plx_err','') if B.get('match') else ''
    q['gaia_G_a']=A.get('G','') if A.get('match') else ''; q['gaia_G_b']=B.get('G','') if B.get('match') else ''
    pro.append(q); print(p['sample'],p['name_a'],"/",p['name_b'],"sep",p['sep_arcsec'],"->",t,"|",note)
with open(T/"pairs_with_gaia.csv","w",newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(pro[0].keys())); w.writeheader(); w.writerows(pro)
print("control_ok",ctrl_ok)
