import pandas as pd,numpy as np,os,sys
for s in sys.argv[1:] or 'AB':
    o=pd.read_csv(f'out/lc_{s}_i.csv'); d=pd.concat([pd.read_pickle(f'out/phot_{s}_i_{t}.pkl') for t in sorted({x[:6] for x in o.img}) if os.path.exists(f'out/phot_{s}_i_{t}.pkl')]); SID={'A':5339891817928969728,'B':5333664562011214208}[s]; d=d[d.source_id==SID]; d['k']=d.img.str[4:17]; d=d.set_index('k'); o=o.set_index('img'); f0=d.flux*10**(0.4*o.zp); base=f0[[k for k in f0.index if k[:2]=='16']].mean(); print(s,'base',round(base))
    for k in o.index:
        p=f'out/faint_{s}_{k[:6]}.txt'
        if os.path.exists(p):
            ft,med,sd=map(float,open(p).read().split()); c=10**(0.4*o.zp[k]); x=(ft-med)*c; e=sd*c; print(o.date[k],'fraction of 2016 level %.4f +- %.4f'%(x/base,e/base),'dimmer by %s (best), at least %.2f mag (3 sd)'%('%.2f'%(-2.5*np.log10(x/base)) if x>0 else 'inf',-2.5*np.log10((max(x,0)+3*e)/base)))
        else: print(o.date[k],'dmag %+.3f'%(-2.5*np.log10(f0[k]/base)),'N cal',o.ncal[k])
