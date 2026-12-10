"""Download whole (small) VizieR tables and match locally. Control = table row count vs VizieR metadata, plus a
self-test (a row of the table itself, offset by 5", must be re-found by the same matcher)."""
import sys,os,re,json,time,requests,warnings,math
warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(__file__)); import vz
import numpy as np
mirror=os.environ.get('MIRROR','idia')
cat=vz.load()
G=np.array([(float(x['RA_gal']),float(x['Dec_gal'])) for x in cat]); Hh=np.array([(float(x['RA_HI']),float(x['Dec_HI'])) for x in cat])
def seps(p,ra,de):
    r=np.radians; a=np.sin(r(de-p[:,1])/2)**2+np.cos(r(p[:,1]))*np.cos(r(de))*np.sin(r(ra-p[:,0])/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(a,0,1))))*3600
def meta(c):
    r=requests.get(vz.MIRRORS[mirror],params={'-source':c,'-meta.all':''},headers=vz.H,timeout=240); t=r.text
    out=[]
    for b in t.split('#Table')[1:]:
        n=re.search(r'#Name: (\S+)',b); nr=re.search(r'nrows=(\d+)',b)
        if n: out.append((n.group(1),int(nr.group(1)) if nr else None))
    return out
def fetch(t):
    r=requests.get(vz.MIRRORS[mirror],params={'-source':t,'-out.max':'unlimited','-out':'**','-out.add':'_RAJ,_DEJ'},headers=vz.H,timeout=600)
    return r.text
outd=os.path.join(vz.W,'out','whole'); os.makedirs(outd,exist_ok=True)
resd=os.path.join(vz.W,'out','res')
for line in open(sys.argv[1]):
    if not line.strip() or line.startswith('#'): continue
    c,rad=line.split()[0],float(line.split()[1])
    try: tabs=meta(c)
    except Exception as e: print('METAFAIL',c,repr(e)[:100],flush=True); json.dump({'table':c,'error':'meta failed '+repr(e)[:100]},open(os.path.join(resd,c.replace('/','_')+'__whole.json'),'w')); continue
    if not tabs: print('NOTABLES',c,flush=True); json.dump({'table':c,'error':'catalogue not served by mirror'},open(os.path.join(resd,c.replace('/','_')+'__whole.json'),'w'))
    for t,nmeta in tabs:
        fn=os.path.join(resd,t.replace('/','_')+'__whole.json')
        res={'table':t,'nrows_meta':nmeta,'radius':rad,'mirror':mirror,'date':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
        try:
            txt=fetch(t); open(os.path.join(outd,t.replace('/','_')+'.tsv'),'w').write(txt)
            rows,_,errs=vz.parse(txt)
            res['nrows_got']=len(rows); res['errs']=errs
            pos=[]
            for i,r in enumerate(rows):
                try: pos.append((i,float(r['_RAJ2000']),float(r['_DEJ2000'])))
                except Exception: pass
            res['nrows_with_pos']=len(pos)
            res['complete']= (nmeta is None or len(rows)==nmeta) and not errs
            m=[]
            if pos:
                P=np.array([(a,d) for _,a,d in pos])
                # self-test: first row shifted 5 arcsec north must match
                st=seps(P,P[0,0],P[0,1]+5/3600.); res['selftest_ok']=bool(st.min()<6)
                res['dec_range']=[float(P[:,1].min()),float(P[:,1].max())]
                for k in range(len(cat)):
                    sg=seps(P,G[k,0],G[k,1]); sh=seps(P,Hh[k,0],Hh[k,1])
                    for j in np.where((sg<rad)|(sh<rad))[0]:
                        rr=dict(rows[pos[j][0]]); rr['_idx']=k; rr['_sep_gal']=round(float(sg[j]),1); rr['_sep_hi']=round(float(sh[j]),1); m.append(rr)
            res['rows']=m
        except Exception as e:
            res['error']=repr(e)[:200]
        json.dump(res,open(fn,'w'))
        print(t,'meta',nmeta,'got',res.get('nrows_got'),'pos',res.get('nrows_with_pos'),'complete',res.get('complete'),'self',res.get('selftest_ok'),'matches',len(res.get('rows',[])),res.get('error',''),flush=True)
        time.sleep(0.5)
