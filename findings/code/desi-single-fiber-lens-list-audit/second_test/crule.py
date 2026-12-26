# (c) sharpened after the first rule gave more scrambled hits (3.1%) than real ones (1.3%): within 100 km/s, and for a weak line the foreground's main line (Ha, [OIII] or [OII]) must have S/N > 10 and at least 3 times the claimed flux
import sys; sys.path.insert(0,'code')
from summary import *
P,_=pickle.load(open('out/cls.pkl','rb')); s,d=spectra(); w=d['wave']; FL=np.array(list(FORE.values())); N=list(FORE); out={}; rate=[]; pos=[]
for i,o in P.items():
    iv=d['ivar'][i].astype(float)/o['k']; mf=MF(w,np.where(iv>0,d['flux'][i],np.interp(w,w[iv>0],d['flux'][i][iv>0])).astype(float),iv,120.,.68)
    best=(0,0)
    for l in (6564.61,5008.24,3728.6):
        a,e=mf.at(l*(1+o['zf'])*(1+np.arange(-200,201,50)/C)); k=np.argmax(a/e); best=max(best,(float(a[k]),float(a[k]/e[k])))
    ok=best[1]>10 and best[0]>3*o['flux']; n,dv=o['c']; hit=abs(dv)<100 and (n in STRONG or ok); out[i]=(hit,n,dv,best)
    st=np.array([N[k] in STRONG for k in o['c_scrname']]); rate.append(((o['c_scr']<100)&(st|ok)).mean()); pos.append(abs(dv)<100)
print('c',wil(sum(v[0] for v in out.values()),len(out)),'scrambled',round(100*np.mean(rate),2),'% ; within 100 km/s of any listed line, no strength rule',sum(pos)); [print(i,P[i]['name'],P[i]['zf'],v,round(P[i]['flux'],1),'dl',round(P[i]['dchi_line']),'D-S',round(P[i]['dchi_d']-P[i]['dchi_s'])) for i,v in out.items() if abs(v[2])<100]
pickle.dump((out,np.mean(rate)),open('out/c.pkl','wb'))
