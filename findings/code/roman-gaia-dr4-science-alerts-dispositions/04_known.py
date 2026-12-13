import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io,time,subprocess,requests,pandas as pd,numpy as np
W='work/muse_gaiadr4alert'; K=f'{W}/known'; os.makedirs(K,exist_ok=True)
UA={'User-Agent':'sky-muse_gaiadr4alert/1.0 public-data research read-only'}
SIM=['https://simbad.harvard.edu/simbad/sim-tap/sync','https://simbad.cds.unistra.fr/simbad/sim-tap/sync']
NED=['https://ned.ipac.caltech.edu/tap/sync']
def post_q(eps,adql):
    for ep in eps:
        for a in range(3):
            try:
                r=requests.post(ep,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=adql,request='doQuery',lang='adql',format='csv',query=adql),headers=UA,timeout=120)
                if r.status_code==200 and not r.text.lstrip().startswith('<') and 'ERROR' not in r.text[:200].upper():
                    return pd.read_csv(io.StringIO(r.text)),ep,r.text
            except Exception as e: pass
            time.sleep(3)
    return None,None,None
def cone_sim(ra,dec,rad=10):
    q=f"SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad/3600:.6f})) = 1"
    return post_q(SIM,q),q
def cone_ned(ra,dec,rad=10):
    q=f"SELECT prefname, ra, dec, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {ra:.6f}, {dec:.6f}, {rad/3600:.6f})) = 1"
    return post_q(NED,q),q
log=[]
(d,ep,_),q=cone_sim(101.287,-16.716,600); sim_ok=d is not None and len(d)>0
log.append(f'SIMBAD control Sirius-field 600arcsec: {"OK "+str(len(d)) if sim_ok else "FAILED"}')
(d2,ep2,_),q2=cone_ned(101.287,-16.716,600); ned_ok=d2 is not None and len(d2)>0
log.append(f'NED control Sirius-field 600arcsec: {"OK "+str(len(d2)) if ned_ok else "FAILED"}')
# TNS mirror control (must return AT 2026amvp at 263.03981 73.05540)
tns_ok=False; tns_log=''
try:
    r=subprocess.run(['.venv/bin/python','code/skydex/tns_mirror.py','cone','263.03981','73.05540','10'],capture_output=True,text=True,timeout=300)
    tns_log=r.stdout+r.stderr; tns_ok=('AT 2026amvp' in tns_log) or ('2026amvp' in tns_log)
except Exception as e: tns_log=repr(e)
open(f'{K}/tns_control.txt','w').write(tns_log)
log.append(f'TNS-mirror control: {"PASS" if tns_ok else "FAILED (see tns_control.txt)"}')
A=pd.read_csv(f'{W}/alerts_real.csv',dtype={'source_id':str})
rows=[]
for _,r in A.iterrows():
    rec=dict(name=r['name'],source_id=r.source_id,ra=r.ra,dec=r.dec)
    tag=''.join(ch if ch.isalnum() else '_' for ch in str(r['name']))
    if sim_ok:
        (d,_,txt),qq=cone_sim(float(r.ra),float(r.dec))
        if d is None: rec.update(simbad='NOT CHECKED (query failed)',simbad_id='',simbad_sep='')
        elif len(d)==0: rec.update(simbad='no match within 10 arcsec',simbad_id='',simbad_sep='')
        else:
            sep=np.hypot((d.ra.values-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec.values-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(simbad=f"{d.main_id.iloc[j]} ({d.otype.iloc[j]})",simbad_id=d.main_id.iloc[j],simbad_sep=float(sep[j])); open(f'{K}/{tag}_simbad.csv','w').write(txt)
        time.sleep(0.5)
    else: rec.update(simbad='NOT CHECKED (control failed)',simbad_id='',simbad_sep='')
    if ned_ok:
        (d,_,txt),qq=cone_ned(float(r.ra),float(r.dec))
        if d is None: rec.update(ned='NOT CHECKED (query failed)',ned_id='',ned_sep='')
        elif len(d)==0: rec.update(ned='no match within 10 arcsec',ned_id='',ned_sep='')
        else:
            sep=np.hypot((d.ra.values-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec.values-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(ned=f"{d.prefname.iloc[j]} ({d.prefphytype.iloc[j]})",ned_id=d.prefname.iloc[j],ned_sep=float(sep[j])); open(f'{K}/{tag}_ned.csv','w').write(txt)
        time.sleep(0.5)
    else: rec.update(ned='NOT CHECKED (control failed)',ned_id='',ned_sep='')
    if tns_ok:
        try:
            rr=subprocess.run(['.venv/bin/python','code/skydex/tns_mirror.py','cone',str(r.ra),str(r.dec),'10'],capture_output=True,text=True,timeout=300)
            out=rr.stdout+rr.stderr; open(f'{K}/{tag}_tns.txt','w').write(out)
            rec.update(tns_mirror=out.strip().split(chr(10))[0][-200:] if out.strip() else 'no output (see file)')
        except Exception as e: rec.update(tns_mirror=f'NOT CHECKED ({e})')
    else: rec.update(tns_mirror='NOT CHECKED (control failed)')
    rows.append(rec); print(rec,flush=True)
pd.DataFrame(rows).to_csv(f'{W}/known_dispositions.csv',index=False)
# Skydex index match on alert list
try:
    rr=subprocess.run(['.venv/bin/python','code/skydex/match.py','--csv',f'{W}/alerts_real.csv'],capture_output=True,text=True,timeout=600)
    open(f'{K}/skydex_match.txt','w').write(rr.stdout+rr.stderr)
    log.append('skydex match.py --csv: exit '+str(rr.returncode)+' (see known/skydex_match.txt)')
except Exception as e: log.append(f'skydex match FAILED {e}')
open(f'{W}/known_log.txt','w').write(chr(10).join(log)+chr(10))
print(chr(10).join(log))
