import csv,numpy as np,nifty_ls,json
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import median_filter
yy,xx=np.mgrid[:9,:9]; ap=(abs(yy-4)<=1)&(abs(xx-4)<=1)
def lc(tic,s):
    z=np.load(f'lc/{tic}_{s}.npz');t,F=z['t'],z['F'].astype('f8')
    o=F[:,~ap];bk=np.median(np.sort(o,1)[:,:int(o.shape[1]*.4)],1)
    f=F[:,ap].sum(1)-9*bk
    def clean(y,rel):
        tr=np.empty_like(y)
        # smooth trend: 1-day running median per continuous chunk (keeps >4 c/d)
        cut=np.r_[0,np.where(np.diff(t)>.3)[0]+1,len(t)]
        for a,b in zip(cut[:-1],cut[1:]): tr[a:b]=median_filter(y[a:b],min(181,max(3,(b-a)//2*2-1)),mode='nearest')
        return y/tr-1 if rel else y-tr
    m=clean(f,True)*1e3; b=clean(bk,False)
    k=abs(m-np.median(m))<5*1.4826*np.median(abs(m-np.median(m)))
    k&=bk<np.median(bk)+5*1.4826*np.median(abs(bk-np.median(bk)))
    return t[k],m[k],b[k]
def spec(t,y,f0=1.,f1=85.,os=8):
    T=t.max()-t.min();n=int((f1-f0)*T*os);p=nifty_ls.lombscargle(t,y,np.ones_like(y),fmin=f0,fmax=f1,Nf=n,normalization='psd').power
    return np.linspace(f0,f1,n),np.sqrt(np.maximum(4*p/len(t)*1.0,0))
def top(f,A,lo=4,hi=80):
    i0=(f>=lo)&(f<=hi);i=np.where(i0)[0][np.argmax(A[i0])];w=abs(f-f[i])<3
    return f[i],A[i],A[i]/A[w].mean()
def one(r):
    o=dict(r)
    try:
        for s in(62,89):
            t,m,b=lc(r['tic'],s);f,A=spec(t,m);F,a,sn=top(f,A);fb,B=spec(t,b);w=abs(fb-F)<3;j=abs(fb-F)<.04
            o.update({f'f{s}':round(F,4),f'a{s}':round(a,3),f'sn{s}':round(sn,1),f'bg{s}':round(B[j].max()/B[w].mean(),1),f'rms{s}':round(m.std(),2),f'n{s}':len(t)})
    except Exception as e:o['err']=repr(e)[:80]
    return o
if __name__=='__main__':
    # amplitude calibration on a synthetic 2.0 ppt sine
    t=np.arange(0,25,200/86400);f,A=spec(t,2*np.sin(2*np.pi*20*t)+np.random.default_rng(0).normal(0,1,len(t)));print('calib (2.0):',top(f,A))
    R=[r for r in csv.DictReader(open('stars.csv')) if r['blend']=='0']
    with ProcessPoolExecutor(4) as p:O=list(p.map(one,R))
    json.dump(O,open('res.json','w'));G=[o for o in O if 'f89' in o];print('ok',len(G),'failed',len(O)-len(G),[o.get('err') for o in O if 'err' in o][:3])
    P=lambda o:o['sn62']>=6 and o['sn89']>=6 and abs(o['f62']-o['f89'])<.04
    k=[o for o in G if 'DSCT' in o['vsx']];n=[o for o in G if not o['vsx']]
    print('known DSCT pass',sum(map(P,k)),'/',len(k),' new pass',sum(map(P,n)),'/',len(n))
    c=sum(a['sn62']>=6 and b['sn89']>=6 and abs(a['f62']-b['f89'])<.04 for a in G for b in G if a is not b);N=len(G)*(len(G)-1);print('null control pairs',c,'/',N)
    for o in sorted(filter(P,n),key=lambda o:-o['a89']):print(o['tic'],o['G'],o['bprp'],o['f62'],o['f89'],o['a62'],o['a89'],o['sn62'],o['sn89'],'bg',o['bg62'],o['bg89'])
