import pandas as pd, numpy as np, subprocess, io, json, sys, os, time
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv('data/dcrfree3.csv',dtype={'oid':str})
def tap(url,q,fmt='FORMAT',tries=4):
    for k in range(tries):
        p=subprocess.run(['curl','-s','-m','150',url,'--data-urlencode','REQUEST=doQuery','--data-urlencode','LANG=ADQL','--data-urlencode',f'{fmt}=csv','--data-urlencode','QUERY='+q],capture_output=True,text=True)
        if 'QUERY_STATUS' not in p.stdout[:2000]:
            try: return pd.read_csv(io.StringIO(p.stdout),dtype={'source_id':str})
            except Exception: pass
        time.sleep(5+10*k)
    return None
def prop(s,t,ra0,dec0,ep):
    dt=(t-ep)/365.25
    ra2=s.ra+s.pmra.fillna(0)/3.6e6*dt/np.cos(np.radians(s.dec)); de2=s.dec+s.pmdec.fillna(0)/3.6e6*dt
    return np.hypot((ra2-ra0)*np.cos(np.radians(dec0)),de2-dec0)*3600
def pmstat(s,ang):
    pm=np.hypot(s.pmra,s.pmdec); pa=np.degrees(np.arctan2(s.pmra,s.pmdec)); return pm, np.abs((pa-ang+180)%360-180)
def work(row):
    o,ra,dec,ang,t=row; out=dict(oid=o); cosd=np.cos(np.radians(dec))
    g3=tap('https://gea.esac.esa.int/tap-server/tap/sync',f"SELECT source_id,ra,dec,pmra,pmdec,parallax,parallax_error,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{15/3600}))")
    if g3 is not None and len(g3):
        g3['sep']=prop(g3,t,ra,dec,57388.0); g3['pm'],g3['dpa']=pmstat(g3,ang); b=g3.sort_values('sep').iloc[0]
        out.update(g3_id=str(b.source_id),g3_sep=b.sep,g3_pm=b.pm,g3_dpa=b.dpa,g3_plx=b.parallax,g3_plxe=b.parallax_error,g3_G=b.phot_g_mean_mag,g3_bprp=b.bp_rp)
    if out.get('g3_sep',9)<2 and out.get('g3_pm',0)>40 and out.get('g3_dpa',180)<30:
        out['skipped']=True; return out
    g4=tap('https://gea.esac.esa.int/tap-server/tap/sync',f"SELECT source_id,ra,dec,pmra,pmdec,parallax,parallax_error,phot_g_mean_mag,bp_rp FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{15/3600}))")
    if g4 is not None and len(g4):
        g4['sep']=prop(g4,t,ra,dec,58119.0); g4['pm'],g4['dpa']=pmstat(g4,ang); b=g4.sort_values('sep').iloc[0]
        out.update(g4_id=str(b.source_id),g4_sep=b.sep,g4_pm=b.pm,g4_dpa=b.dpa,g4_plx=b.parallax,g4_plxe=b.parallax_error,g4_G=b.phot_g_mean_mag,g4_bprp=b.bp_rp)
    w=tap('https://irsa.ipac.caltech.edu/TAP/sync',f"SELECT source_name,ra,dec,w1mpro,w2mpro,pmra,pmdec,sigpmra,sigpmdec FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{8/3600}))=1")
    if w is not None and len(w) and 'pmra' in w:
        w['pmra']*=1000; w['pmdec']*=1000; w['sep']=prop(w,t,ra,dec,57170.0); w['pm'],w['dpa']=pmstat(w,ang); w['snr']=w.pm/np.hypot(w.sigpmra*1000,w.sigpmdec*1000)
        b=w.sort_values('sep').iloc[0]; out.update(cw_name=b.source_name,cw_sep=b.sep,cw_pm=b.pm,cw_snr=b.snr,cw_dpa=b.dpa,w1=b.w1mpro,w2=b.w2mpro)
    else: out.update(cw_name=None)
    r=0.0035
    n=tap('https://datalab.noirlab.edu/tap/sync',f"SELECT ra,dec,pmra,pmraerr,pmdec,pmdecerr,mjd,ndet,gmag,rmag,imag,zmag,ymag,class_star FROM nsc_dr2.object WHERE dec BETWEEN {dec-r} AND {dec+r} AND ra BETWEEN {ra-r/cosd} AND {ra+r/cosd}",tries=6)
    if n is not None and len(n):
        n['sep']=np.hypot((n.ra-ra)*cosd,n.dec-dec)*3600
        n['pm'],n['dpa']=pmstat(n,ang); n['snr']=n.pm/np.hypot(n.pmraerr,n.pmdecerr)
        n['psep']=[prop(n.iloc[[i]],t,ra,dec,n.mjd.iloc[i]).iloc[0] for i in range(len(n))]
        b=n.sort_values('psep').iloc[0]
        out.update(nsc_psep=b.psep,nsc_pm=b.pm,nsc_snr=b.snr,nsc_dpa=b.dpa,nsc_ndet=b.ndet,ng=b.gmag,nr=b.rmag,ni=b.imag,nz=b.zmag,ny=b.ymag,nsc_cls=b.class_star)
    elif n is None: out.update(nsc_fail=True)
    return out
import threading
lock=threading.Lock(); J='data/screen3.jsonl'
done=set()
if os.path.exists(J):
    for l in open(J):
        try: done.add(json.loads(l)['oid'])
        except Exception: pass
def safe(row):
    out=work(row)
    out={k:(None if (isinstance(v,float) and np.isnan(v)) else (v.item() if hasattr(v,'item') else v)) for k,v in out.items()}
    with lock:
        open(J,'a').write(json.dumps(out)+'\n'); print(len(done)+1, flush=True); done.add(out['oid'])
    return out
rows=[r for r in d[['oid','ra','dec','ang','mjd']].itertuples(index=False) if r.oid not in done]
with ThreadPoolExecutor(6) as ex: list(ex.map(safe,rows))
res=[json.loads(l) for l in open(J)]
s=d.merge(pd.DataFrame(res).drop_duplicates('oid'),on='oid'); s.to_csv('data/screen3.csv',index=False); print('done',len(s))
