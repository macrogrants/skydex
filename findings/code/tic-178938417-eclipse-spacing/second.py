"""Check event timings from raw SAP with an independent local profile."""
from scipy.optimize import least_squares
from orbit import *
from ircheck import readir
def measure(e):
    rows=[]
    for s in slist:
        f=Path('input')/f'{tic}-{s}-lc.fits'
        if f.exists():
            with fits.open(f) as h:
                tab=h[1].data
                t,z,q=[tab[k].astype(float) for k in ['TIME','SAP_FLUX','QUALITY']]
        else:
            d=np.load(f'input/{tic}_{s}.npz')
            t,z,q=[d[k].astype(float) for k in ['t','sap','q']]
        w=(q==0)&np.isfinite(t+z)
        t=t[w];z=z[w]/np.median(z[w])
        for i,r in e[(e.sector==s)&(e.kind!='other')].iterrows():
            w=abs(t-r.center)<.18
            x=t[w]-r.center;y=(z[w]/np.median(z[w])-1)*1e3
            if min(sum(x<-.09),sum(x>.09))<20:continue
            width=.017 if r.kind=='A' else .051
            def res(v):
                b,a,c,d,dt,wd,k=v
                return b+a*x+c*x*x-d*np.exp(-np.log(2)*abs((x-dt)/wd)**k)-y
            fit=least_squares(res,[0.,0.,0.,r.ppm/1000,0.,width,2.],loss='soft_l1',f_scale=.45,
                              bounds=([-30,-150,-350,0,-.03,width*.45,1.1],[30,150,350,15,.03,width*1.6,6]))
            b,a,c,d,dt,wd,k=fit.x
            rows.append((s,r.kind,r.cycle,r.center,r.center+dt,dt*1440,wd*2880,d*1000,k,np.std(fit.fun)*1e3))
    return pd.DataFrame(rows,columns='sector kind cycle original center shift_min width_min ppm shape scatter_ppm'.split())
def split(m):
    for k,h in m.groupby('kind'):
        p,b=fitg(h);p1,b1=fitg(h[h.sector<=32])
        print('raw',k,len(h),p,b,p1,b1)
        m.loc[h.index,'oc_min']=1440*(h.center-b-h.cycle*p)
        m.loc[h.index,'early_pred_min']=1440*(h.center-b1-h.cycle*p1)
    return m
def external(e):
    # independent surveys, no tuning of period, phase or epoch
    a=pd.read_csv('input/t178-asas3.txt',comment='#',sep=r'\s+',header=None)
    a=a[(a[11].isin(['A','B']))&(abs(a[1]-9.05)<.25)&(a[6]<.1)]
    g=pd.read_csv('input/t178-gaia-epoch.csv')
    g=g[~g.variability_flag_g_reject & ~g.rejected_by_photometry & np.isfinite(g.g_transit_mag)]
    w=readir('t178-neo')
    w=w[(w.dist<2)&(w.cc_flags.str[:2]=='00')&(w.qual_frame>0)&(w.ph_qual.str[:2]=='AA')]
    res=[]
    for src,t,y in [('ASAS3',a[0]-7000,a[1]),('Gaia',g.g_transit_time-1802.5,g.g_transit_mag),('WISE_W1',w.mjd-56999.5,w.w1mpro),('WISE_W2',w.mjd-56999.5,w.w2mpro)]:
        for typ in ['A','B']:
            p,b=fitg(e[e.kind==typ]);dw=.02 if typ=='A' else .05
            for label,P,E in [('linear',p,b),('original',5.97575,4269.330971313882 if typ=='A' else 4266.797253313883)]:
                dist=abs(circ(t,P,E))
                j=dist<dw
                res.append([src,typ,label,len(t),np.median(abs(y-y.median()))*1.4826,j.sum(),(y[j].median()-y[~j].median()) if j.sum() else np.nan])
    a=pd.DataFrame(res,columns='survey type model n robust_sigma in_core delta_mag'.split())
    a.to_csv(out/'external.csv',index=False,float_format='%.6f')
    print(a[a.model=='linear'].round(5).to_string(index=False))
if __name__=='__main__':
    e=pd.read_csv(out/'events.csv')
    m=split(measure(e));m.to_csv(out/'raw.csv',index=False,float_format='%.9f')
    print(m.groupby(['sector','kind'])[['shift_min','width_min','ppm','oc_min','early_pred_min']].median().round(2))
    external(e)
