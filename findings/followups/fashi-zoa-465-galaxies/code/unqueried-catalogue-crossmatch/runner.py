import sys,json,os,re,time,requests,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(__file__))
import vz
def tables_of(cat,mirror):
    r=requests.get(vz.MIRRORS[mirror],params={'-source':cat,'-meta.all':''},headers=vz.H,timeout=240)
    names=re.findall(r'^#Name: (\S+)',r.text,re.M)
    return [n for n in names if n.count('/')>cat.count('/')]
cat=vz.load()
GAL=[(float(x['RA_gal']),float(x['Dec_gal'])) for x in cat]
HI=[(float(x['RA_HI']),float(x['Dec_HI'])) for x in cat]
OFF=float(os.environ.get('OFFSET_ARCSEC','0'))
if OFF: GAL=[(a,d+OFF/3600.) for a,d in GAL]
TAG='_off%d'%OFF if OFF else ''
jobs=[l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
mirror=sys.argv[2] if len(sys.argv)>2 else 'idia'
outd=os.path.join(vz.W,'out','res'); os.makedirs(outd,exist_ok=True)
for j in jobs:
    src,which,rad=j[0],j[1],float(j[2])
    try:
        tabs=[src] if src.count('/')>=(4 if src.startswith('J/') else 2) else tables_of(src,mirror)
    except Exception as e:
        print('ENUMFAIL',src,repr(e)[:100],flush=True); tabs=[]
    if not tabs: print('NOTABLES',src,flush=True)
    for t in tabs:
        fn=os.path.join(outd,t.replace('/','_')+'__'+which+'_'+mirror+TAG+'.json')
        if os.path.exists(fn):
            d=json.load(open(fn))
            if d.get('n_ok')==len(cat): print('skip',t,flush=True); continue
        try:
            ctrl=None
            for mm in (mirror,'idia','cfa'):
                f0=os.path.join(outd,t.replace('/','_')+'__'+which+'_'+mm+'.json')
                if os.path.exists(f0):
                    c0=json.load(open(f0)).get('controls')
                    if c0: ctrl=[tuple(c) for c in c0]; break
            res=vz.run(t,GAL if which=='gal' else HI,rad,mirror=mirror,ctrl=ctrl,chunk=int(os.environ.get('CHUNK','80')),label=t.replace('/','_')+'__'+which+TAG)
        except Exception as e:
            res={'table':t,'error':repr(e)[:300]}
        res['which']=which; res['date']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
        json.dump(res,open(fn,'w'))
        print(t,which,rad,'n_ok',res.get('n_ok'),'rows',len(res.get('rows',[])),res.get('error',''),[c for c in res.get('chunks',[]) if c.get('fail') or not c.get('ctrl_ok',True) or c.get('errs')][:2],flush=True)
