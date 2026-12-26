# applies the rules of TEST.md to the pickled fits
import sys; sys.path.insert(0,'code')
from analyse import *
def wil(k,n,z=1.96):
    p=k/n; c=(p+z*z/2/n)/(1+z*z/n); h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return f'{k}/{n} = {100*p:.1f}% ({100*(c-h):.1f}-{100*(c+h):.1f})'
def isc(o):
    n,dv=o['c']
    if abs(dv)>250: return False
    if n in STRONG: return True
    return max(o['fsn'].values())>4
def c_scr(o):
    ok=o['c_scr']<=250; nm=np.array([list(FORE)[k] in STRONG for k in o['c_scrname']]); return ok&(nm|(max(o['fsn'].values())>4))
def bbest(o):
    if not o['b']: return 0,'-',0
    n=max(o['b'],key=lambda k:o['b'][k][0]); return o['b'][n][0],n,o['b'][n][1]
def guard(o,score):  # the [OII] reading is itself better supported
    return (o['oii'][1]<0.01 and o['oii'][0]>score) or (o['dchi_d']-o['dchi_s']>16)
def isb(o,p=0.01,smin=20):
    sc,n,z=bbest(o); pv=(1+(o['b_scr']>=sc).sum())/(1+len(o['b_scr'])); return sc>smin and pv<p+1e-3 and not guard(o,sc)
def b_scrfrac(o,p=0.01,smin=20):  # a scrambled draw treated as if it were the real one
    s=np.sort(o['b_scr']); t=max(smin,s[int(np.ceil(len(s)*(1-p)))-1]); h=o['b_scr']>t; return np.mean([x and not guard(o,sc) for x,sc in zip(h,o['b_scr'])]) if h.any() else 0.
def abest(o):
    if not o['a']: return -np.inf,'-',0
    n=max(o['a'],key=lambda k:o['a'][k][0]); return o['a'][n][0],n,o['a'][n][1]
if __name__=='__main__':
    P={}; [P.update(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('out/res_*.pkl'))]; pickle.dump(P,open('out/all.pkl','wb')); s,d=spectra(); N=len(P); print('fitted',N,'of',len(s))
    sc=np.load('out/scan.npz'); Z=sc['Z']; ch=sc['chi2']
    cls={}
    for i,o in sorted(P.items()):
        A=abest(o); c='c' if isc(o) else 'a' if A[0]>0 else 'b' if isb(o) else 'd'; cls[i]=c
        k=ch[i].argmin(); far=np.abs(Z-o['zf'])>0.003*(1+o['zf']); o['zc']=Z[k]; o['dz_other']=(ch[i][far].min()-ch[i][~far].min())/o['k']; o['z_other']=Z[far][ch[i][far].argmin()]
    for c in 'abcd': print(c,wil(sum(v==c for v in cls.values()),N))
    print('undecided between a and d (-25<D<0)',sum(-25<abest(o)[0]<=0 for o in P.values()),' D>-100',sum(-100<abest(o)[0]<=0 for o in P.values()))
    print('line not confirmed (dchi2<25)',sum(o['dchi_line']<25 for o in P.values()),'  25-50',sum(25<=o['dchi_line']<50 for o in P.values()))
    print('continuum: another redshift fits better than zf',sum(o['dz_other']<0 for o in P.values()),' within 9',sum(0<=o['dz_other']<9 for o in P.values()),' within 25',sum(0<=o['dz_other']<25 for o in P.values()))
    print('SCRAMBLED c',100*np.mean([c_scr(o).mean() for o in P.values()]),'%  a',100*np.mean([np.mean(np.array(o['a_scr'])>0) for o in P.values()]),'%  a>-25',100*np.mean([np.mean(np.array(o['a_scr'])>-25) for o in P.values()]),'% b',100*np.mean([b_scrfrac(o) for o in P.values()]),'%')
    for p,sm in ((0.002,30),(0.01,20),(0.05,12)): print('b thresholds',p,sm,wil(sum(isb(o,p,sm) for o in P.values()),N),'scrambled',round(100*np.mean([b_scrfrac(o,p,sm) for o in P.values()]),2))
    print('[OII] reading supported by own partners p<0.01',wil(sum(o['oii'][1]<0.01 for o in P.values()),N),' doublet preferred >16',sum(o['dchi_d']-o['dchi_s']>16 for o in P.values()),' >9',sum(o['dchi_d']-o['dchi_s']>9 for o in P.values()))
    pickle.dump((P,cls),open('out/cls.pkl','wb'))
    for c in 'cab':
        print('==',c)
        for i,o in P.items():
            if cls[i]!=c: continue
            b=bbest(o); a=abest(o); print(i,o['name'],f"zf={o['zf']:.4f} zb={o['zb']:.4f} dl={o['dchi_line']:.0f} D-S={o['dchi_d']-o['dchi_s']:.0f} c={o['c'][0]} {o['c'][1]:.0f} | a D={a[0]:.0f} {a[1]} z={a[2]:.4f} | b {b[0]:.0f} {b[1]} z={b[2]:.4f} {o['b'][b[1]][2] if b[1]!='-' else ''} | oii {o['oii'][0]:.0f} p={o['oii'][1]:.3f} {o['oii'][2]} | cont other z={o['z_other']:.4f} d={o['dz_other']:.0f} fsn {max(o['fsn'].values()):.0f}")
