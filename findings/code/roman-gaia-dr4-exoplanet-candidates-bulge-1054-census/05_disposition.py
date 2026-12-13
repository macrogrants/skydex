import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
# Known-object disposition per RULES s6: Skydex index cone, NEA TAP box (+controls),
# on-disk NEA bulge caches, SIMBAD TAP cone (+Algol control), gaiadr4bulgepm overlap.
import io, time, datetime, json, subprocess, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); W=os.path.join(ROOT,'work/muse_gaiadr4exobulge'); RAW=os.path.join(W,'raw')
os.makedirs(os.path.join(W,'tables'),exist_ok=True)
def log(m):
    line='['+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')+'] '+m
    print(line,flush=True); open(os.path.join(RAW,'disposition_log.txt'),'a').write(line+'\n')
def hav(ra1,dec1,ra2,dec2):
    r1,d1,r2,d2=[np.radians(np.asarray(x,float)) for x in (ra1,dec1,ra2,dec2)]
    h=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h,0,1))))*3600
hosts=pd.read_csv(os.path.join(W,'tables/hosts_union.csv'),dtype={'source_id':str})
lc=pd.read_csv(os.path.join(W,'tables/lc_verdicts.csv'),dtype={'source_id':str})
H=hosts.merge(lc[['source_id','lc_verdict']],on='source_id',how='left')
# --- Skydex ---
sky_log=[]
def skydex(ra,dec,r=10.0):
    cmd=[os.path.join(ROOT,'.venv/bin/python'),os.path.join(ROOT,'code/skydex/match.py'),repr(float(ra)),repr(float(dec)),repr(r)]
    env=dict(os.environ)
    p=subprocess.run(cmd,capture_output=True,text=True,env=env,cwd=ROOT)
    txt=p.stdout+p.stderr; sky_log.append(txt)
    return txt
ctrl_txt=skydex(263.03981,73.05540,10.0)
ctrl_ok=('AT 2026amvp' in ctrl_txt) or ('2026amvp' in ctrl_txt)
log('Skydex control AT2026amvp ok=%s'%ctrl_ok); print(ctrl_txt[:1500],flush=True)
open(os.path.join(RAW,'skydex_control.txt'),'w').write(ctrl_txt)
H['skydex_10arcsec']='NOT CHECKED (Skydex control failed; index not rebuilt by this agent)' if not ctrl_ok else ''
if ctrl_ok:
    for i,r in H.iterrows():
        t=skydex(r.ra_prop,r.dec_prop,10.0)
        # parse summary line
        summ=[l for l in t.splitlines() if 'match(es) in' in l]
        H.loc[i,'skydex_10arcsec']=(summ[0] if summ else t[:500])
        H.loc[i,'skydex_detail']=t
        log('skydex sid=%s %s'%(r.source_id,H.loc[i,'skydex_10arcsec']))
# --- NEA TAP box + controls (pattern copied from code/exoplanet/03_known_planets.py) ---
NEA='https://exoplanetarchive.ipac.caltech.edu/TAP/sync'; HDR={'User-Agent':'sky-gaiadr4exobulge/1.0 public-data research read-only TAP'}
def nea_tap(adql,timeout=180,retries=2):
    last='FAILED'
    for a in range(retries+1):
        try:
            r=requests.get(NEA,params=dict(query=adql,format='csv'),headers=HDR,timeout=timeout)
            if r.status_code==200 and not r.text.lstrip().startswith('<') and 'ERROR' not in r.text[:200] and 'QUERY_STATUS' not in r.text[:300]:
                return (pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()),'OK'
            last='FAILED HTTP %d %r'%(r.status_code,r.text[:200])
        except Exception as e: last='FAILED %r'%e
        time.sleep(4*(a+1))
    return None,last
def nea_cone(table,cols,ra,dec,rad):
    dra=rad/np.cos(np.radians(dec))
    df,st=nea_tap('select %s from %s where ra between %.5f and %.5f and dec between %.5f and %.5f'%(cols,table,ra-dra,ra+dra,dec-rad,dec+rad))
    if df is not None and len(df) and 'ra' in df:
        df=df.assign(sep_deg=hav(ra,dec,df.ra.values,df.dec.values)/3600); df=df[df.sep_deg<=rad].reset_index(drop=True)
    return df,st
nea_res={}
for table,cols,name,ra,dec in [('pscomppars','pl_name,hostname,ra,dec,pl_orbper,pl_trandep,discoverymethod','HAT-P-7 b',292.24730,47.96954),
                                ('toi','toi,tid,ra,dec,tfopwg_disp,pl_orbper,st_tmag','TOI-700',97.09683,-65.57866)]:
    df,st=nea_cone(table,cols,ra,dec,0.02)
    ok=bool(df is not None and len(df)>0)
    nea_res[table+'_control']={'status':st,'n':0 if df is None else len(df),'pass':ok,'first':(str(df.iloc[0,0]) if ok else '')}
    log('NEA control %s %s: %s n=%d'%(table,name,st,0 if df is None else len(df)))
BOXQ={'pscomppars':'select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_tranmid,discoverymethod,sy_vmag,sy_hmag,tran_flag from pscomppars where ra between 264.3 and 269.6 and dec between -31.6 and -26.8',
      'toi':'select toi,tid,ra,dec,tfopwg_disp,pl_orbper,pl_tranmid,pl_trandep,pl_trandurh,st_tmag from toi where ra between 264.3 and 269.6 and dec between -31.6 and -26.8'}
nea_box={}
for table,q in BOXQ.items():
    df,st=nea_tap(q); nea_res[table+'_box']={'status':st,'n':0 if df is None else len(df)}
    if df is not None: df.to_csv(os.path.join(RAW,'nea_%s_bulgebox.csv'%table),index=False); nea_box[table]=df
    log('NEA box %s: %s n=%d'%(table,st,0 if df is None else len(df)))
# on-disk NEA bulge caches (1.2-deg cone provenance)
ondisk={}
for table,fn in [('pscomppars','nea_pscomppars_bulge_1054.csv'),('toi','nea_toi_bulge_1054.csv')]:
    p=os.path.join(ROOT,'work/exoplanet/ext',fn)
    if os.path.exists(p): ondisk[table]=pd.read_csv(p)
H['nea_match']=''
for i,r in H.iterrows():
    hits=[]
    for table,df in nea_box.items():
        if len(df) and 'ra' in df:
            sep=hav(r.ra_prop,r.dec_prop,df.ra.values,df.dec.values); k=np.where(sep<2)[0]
            for j in k: hits.append('%s(TAPbox) %s sep=%.2f"'%(table,df.iloc[j,0],sep[j]))
    for table,df in ondisk.items():
        if len(df) and 'ra' in df:
            sep=hav(r.ra_prop,r.dec_prop,pd.to_numeric(df.ra,errors='coerce').values,pd.to_numeric(df.dec,errors='coerce').values); k=np.where(sep<2)[0]
            for j in k: hits.append('%s(ondisk1.2deg) %s sep=%.2f"'%(table,df.iloc[j,0],sep[j]))
    H.loc[i,'nea_match']='; '.join(hits) if hits else 'no NEA pscomppars/toi row within 2 arcsec (TAP box controls logged; on-disk cache covers only 1.2-deg cone)'
    if not all(nea_box.get(t) is not None and len(nea_box.get(t,[]))>=0 for t in BOXQ): pass
json.dump(nea_res,open(os.path.join(W,'tables/nea_summary.json'),'w'),indent=1,default=str)
# --- SIMBAD ---
def simbad_tap(url,adql,timeout=90):
    try:
        r=requests.get(url,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':adql},headers=HDR,timeout=timeout)
        if r.status_code==200 and 'QUERY_STATUS' not in r.text[:300] and not r.text.lstrip().startswith('<'):
            return pd.read_csv(io.StringIO(r.text)),'OK'
        return None,'HTTP %d'%r.status_code
    except Exception as e: return None,'%r'%e
def simbad(ra,dec,r_arcsec=10.0):
    # Amendment (2026-12-13, mechanics only): DISTANCE/ORDER BY form timed out on both
    # endpoints (first 05 run, disposition_log.txt); simple TOP5 circle query used instead,
    # separations computed locally. Harvard endpoint first (CDS sim-tap path returned 404).
    adql=("SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.7f,%.7f,%.7f))")%(ra,dec,r_arcsec/3600)
    for u in ['https://simbad.harvard.edu/simbad/sim-tap/sync','https://simbad.cds.unistra.fr/simbad/sim-tap/sync']:
        t_,st_=simbad_tap(u,adql)
        if t_ is not None:
            if len(t_) and 'ra' in t_: t_=t_.assign(sep=hav(ra,dec,t_.ra.values,t_.dec.values)).sort_values('sep')
            return t_,u,st_
    return None,None,'FAILED both endpoints'
def fmt_sim(t):
    if t is None: return 'NOT CHECKED (SIMBAD TAP failed both endpoints)'
    if len(t)==0: return 'no SIMBAD object within 10 arcsec'
    return '; '.join('%s [%s] sep=%.1farcsec'%(r.main_id,r.otype,r.sep) for r in t.itertuples())
ctrl,u,st=simbad(47.042226,40.955192,10.0); ctrl_ok=bool(ctrl is not None and len(ctrl)>0)
log('SIMBAD Algol control ok=%s endpoint=%s %s'%(ctrl_ok,u,fmt_sim(ctrl)[:300] if ctrl is not None else st))
H['simbad_10arcsec']='NOT CHECKED (SIMBAD Algol control failed)' if not ctrl_ok else ''
if ctrl_ok:
    for i,r in H.iterrows():
        t,u2,st2=simbad(r.ra_prop,r.dec_prop,10.0)
        H.loc[i,'simbad_10arcsec']=fmt_sim(t); log('SIMBAD sid=%s %s'%(r.source_id,H.loc[i,'simbad_10arcsec'][:300]))
# --- gaiadr4bulgepm overlap ---
over=[]
for sid in H.source_id:
    hits=[]
    for p in ['work/muse_gaiadr4bulgepm/tables/candidates_tier1_simbad.csv','work/muse_gaiadr4bulgepm/tables/candidates_precheck.csv']:
        pp=os.path.join(ROOT,p)
        if os.path.exists(pp):
            try:
                t=pd.read_csv(pp,dtype=str)
                if 'source_id' in t and str(sid) in set(t.source_id.astype(str)): hits.append(p)
            except Exception: pass
    over.append(';'.join(hits) if hits else 'not in gaiadr4bulgepm candidate tables present at disposition time (or tables absent)')
H['gaiadr4bulgepm_overlap']=over
H.to_csv(os.path.join(W,'tables/hosts_disposition.csv'),index=False)
json.dump({'skydex_control_pass':bool(ctrl_ok),'nea':nea_res,'simbad_control_pass':bool(ctrl_ok)},open(os.path.join(W,'tables/disposition_summary.json'),'w'),indent=1,default=str)
print(H[['source_id','lc_verdict','skydex_10arcsec','nea_match','simbad_10arcsec','gaiadr4bulgepm_overlap']].to_string(),flush=True)
print('DONE 05',flush=True)
