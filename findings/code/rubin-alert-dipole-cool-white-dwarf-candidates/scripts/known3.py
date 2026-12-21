import pandas as pd, numpy as np, subprocess, io, json
from concurrent.futures import ThreadPoolExecutor
w=pd.read_csv('data/wdcands3.csv',dtype={'oid':str})
extra=['170028497655824484','170587106428584261','170587112205189176','170587114946166915','170591526780928324','170604731666268281','170446339036938459']
s=pd.read_csv('data/screen3.csv',dtype={'oid':str})
c=pd.concat([w[['oid','ra','dec','ang','mjd']],s[s.oid.isin(extra)][['oid','ra','dec','ang','mjd']]]).drop_duplicates('oid')
def run(args):
    p=subprocess.run(['curl','-s','-m','120']+args,capture_output=True,text=True); return p.stdout
def tapq(url,q):
    for k in range(3):
        o=run([url,'--data-urlencode','REQUEST=doQuery','--data-urlencode','LANG=ADQL','--data-urlencode','FORMAT=csv','--data-urlencode','QUERY='+q])
        try: return pd.read_csv(io.StringIO(o),dtype={'source_id':str})
        except Exception: pass
def work(r):
    o,ra,dec,ang,t=r; out={'oid':o}
    sb=None if True else tapq('https://simbad.cfa.harvard.edu/simbad/sim-tap/sync',f"SELECT main_id,otype,ra,dec FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{10/3600}))=1")
    out['simbad']='; '.join(f"{a} [{b}]" for a,b in zip(sb.main_id,sb.otype)) if sb is not None and 'main_id' in sb and len(sb) else ('' if (sb is not None and 'main_id' in sb) else 'FAIL')
    viz=run([f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/508/3877/maincat&-c={ra}%20{dec}&-c.rs=10&-out=WDJname,Pwd,Gmag&-out.add=_r"])
    rows=[l for l in viz.splitlines() if l and not l.startswith('#') and 'WDJ' in l]
    out['gf21']=' | '.join(rows) if rows else ('' if 'VizieR' in viz or viz.strip()=='' or '#' in viz else 'FAIL?')
    g3=tapq('https://gea.esac.esa.int/tap-server/tap/sync',f"SELECT source_id,ra,dec,pmra,pmdec,parallax,parallax_error,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{12/3600}))")
    if g3 is not None and len(g3):
        dt=(t-57388)/365.25
        ra2=g3.ra+g3.pmra.fillna(0)/3.6e6*dt/np.cos(np.radians(g3.dec)); de2=g3.dec+g3.pmdec.fillna(0)/3.6e6*dt
        g3['sep']=np.hypot((ra2-ra)*np.cos(np.radians(dec)),de2-dec)*3600; b=g3.sort_values('sep').iloc[0]
        out.update(dr3=f"{b.source_id} sep{b.sep:.2f} pm({b.pmra:.0f},{b.pmdec:.0f}) plx {b.parallax:.2f}+/-{b.parallax_error:.2f} G{b.phot_g_mean_mag:.2f} bprp{b.bp_rp:.2f}")
    else: out['dr3']='none' if g3 is not None else 'FAIL'
    return out
with ThreadPoolExecutor(5) as ex: res=list(ex.map(work,c.itertuples(index=False)))
k=pd.DataFrame(res); k.to_csv('data/known3.csv',index=False)
pd.set_option('display.width',300); pd.set_option('display.max_colwidth',120)
print(k.to_string())
