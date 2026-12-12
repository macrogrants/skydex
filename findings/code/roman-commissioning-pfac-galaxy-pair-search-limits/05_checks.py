import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, requests, csv, io, urllib.parse, time, subprocess, sys
# input: pixel_verdicts.csv (created after visual inspection) with columns sysidx,sid,ra,dec,verdict_system
V=pd.read_csv('work/muse_galaxypairs/pixel_verdicts.csv')
def sep_as(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(np.asarray(dec2))), np.asarray(dec1)-np.asarray(dec2))
# muse_mergers dedupe (1084 subset + clear)
M=pd.read_csv('work/muse_mergers/classifications.csv'); M=M[M.prog==1084]
C=pd.read_csv('work/muse_mergers/clear.csv')
hits=[]
for r in V.itertuples():
    d=sep_as(r.ra,r.dec,M.ra.values,M.dec.values); j=int(np.argmin(d)) if len(d) else -1
    h=f"{M.code.values[j]}@{d[j]:.1f}as" if j>=0 and d[j]<10 else f"none<10as nearest {d[j]:.1f}as" if j>=0 else "no1084rows"
    dc=sep_as(r.ra,r.dec,C.ra.values,C.dec.values); jc=int(np.argmin(dc))
    h+=f" | clear:{C.code.values[jc]}@{dc[jc]:.0f}as" if dc[jc]<10 else ""
    hits.append(h)
V['mergers_match_10as']=hits
# Skydex index
V.rename(columns={'sid':'id'})[['id','ra','dec']].to_csv('work/muse_galaxypairs/skydex_input.csv',index=False)
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_galaxypairs/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","id","--radius","10","--out","work/muse_galaxypairs/skydex_matches.csv"],capture_output=True,text=True)
print('skydex rc',r.returncode); print(r.stdout[-3000:]); print(r.stderr[-1000:])
sky=""
try: sky=open('work/muse_galaxypairs/skydex_matches.csv').read()
except Exception as e: sky=f'FAIL {e}'
V['skydex_10as_raw']='see skydex_matches.csv'
# SIMBAD Harvard TAP control first
H={"User-Agent":"astro-catalog-client/1.0"}
def tap(q):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    rr=requests.get(url,headers=H,timeout=120)
    if rr.status_code!=200: return f"HTTP {rr.status_code}"
    txt=rr.text.strip()
    return list(csv.DictReader(io.StringIO(txt))) if txt else []
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print('SIMBAD CONTROL',ctrl,flush=True)
srows=[]
for r in V.itertuples():
    q=f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{10/3600}))"
    try: res=tap(q)
    except Exception as e: res=f'FAIL {e}'
    srows.append(dict(sid=int(r.sid),sysidx=int(r.sysidx),simbad_10as=str(res))); print(int(r.sid),res,flush=True); time.sleep(0.3)
V['simbad_10as']=[x['simbad_10as'] for x in srows]
V.to_csv('work/muse_galaxypairs/pixel_verdicts_checked.csv',index=False)
with open('work/muse_galaxypairs/simbad_log.txt','w') as f:
    f.write(f'control NGC6543 2026-12-12: {ctrl}\nskydex_matches.csv---\n{sky}\n')
    for x in srows: f.write(f"{x['sid']}: {x['simbad_10as']}\n")
print('done',len(V))
