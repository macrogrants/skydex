"""The model: apply the published cuts to the transplanted binaries and their mirror twins, and count the survivors by direction and hemisphere.
usage: model_cuts.py dr4        -> compares with the ESA DR4 lean (training data), cut by cut
       model_predict.py real       -> writes data/PREDICTION_dr3.csv (reads no DR3 direction)"""
import sys,os,glob,numpy as np,pandas as pd,duckdb; duckdb.sql("set threads=1"); duckdb.sql("set memory_limit='150MB'")
D=PIL='data/'
def load(rel):
    Z=[np.load(f) for f in sorted(glob.glob(D+f'geom_{rel}_*.npz'))]; z={k:np.concatenate([x[k] for x in Z]) for k in ('star','step','P','ci','g')}; z4=np.load(sorted(glob.glob(D+'geom_dr4_*.npz'))[0]); z.update({k:Z[0][k] for k in ('edges','b','nv','eccentricity','source_id')})
    z['noise']=z4['parallax_error']/z4['gp0']; z['plx']=z4['parallax']; z['a_au']=z4['semi_major_axis']/(z4['period']/365.25)**(2/3); z['noise_a']=z4['semi_major_axis_error']/z4['ga0']; return z      # a_au: a0 in mas scaled to one year
def sig3(z,g,a0,sg,col=5):
    """strength of ESA's 3-psi scan-angle model fitted to a real orbit plus noise, with the error rescaled by the misfit (as in spurious_signal): sqrt(gain / (left-over chi2 per degree of freedom))"""
    n=z['nv'][z['star']][:,None].astype(float); tot=n*(g[:,:,4]*(a0/sg)[:,None])**2; k=2 if col==5 else 4; gain=tot*g[:,:,col]+k; return np.sqrt(gain/np.maximum((tot*(1-g[:,:,col])+n-5-k)/(n-5-k),1e-9))
def cuts(z,rel,noise=None,scan=True):
    """S/N of every transplanted orbit, twin 0 and 1, and the pass flags of each cut"""
    s=z['star']; P=z['P'].astype(float); sg=(z['noise'] if noise is None else noise)[s]; a0=z['a_au'][s]*(P/365.25)**(2/3); g=z['g'].astype(float); Sa=a0[:,None]/(g[:,:,1]*sg[:,None]); Sp=(z['plx'][s]/sg)[:,None]/g[:,:,0]; ee=g[:,:,2]*(sg/a0)[:,None]; ei=g[:,:,3]*(sg/a0)[:,None]; ru=np.sqrt(1+(g[:,:,4]*(a0/sg)[:,None])**2/8)
    if rel=='dr4': c=dict(a0=Sa>5,plx=Sp>np.maximum(7,700/P**(2/3))[:,None],ecc=ee<=.5,inc=ei<=np.pi/2.5)
    if rel=='dr4' and g.shape[2]>5 and scan: c['scan']=sig3(z,g,a0,sg)<np.where(P<365.25,5,10)[:,None]
    if rel!='dr4': c=dict(a0=Sa>np.maximum(5,158//np.sqrt(P))[:,None],plx=Sp>(20000/P)[:,None],ecc=ee<(.079*np.log(P)-.244)[:,None],ruwe=ru>1.4)
    return c,Sa,Sp,ee,ei,ru
def lean(w,z,step,mask=None):
    """w: weight of each row for twin 0 and twin 1. A = half the north-south difference of (ccw-cw)/(all); error by bootstrap over stars. Also the mean weight (completeness)."""
    N=len(z['b']); sel=(z['step']==step) if np.isscalar(step) else np.isin(z['step'],step); 
    if mask is not None: sel&=mask
    s=z['star'][sel]; sgn=np.sign(z['ci'][sel]); W=w[sel]; dif=np.bincount(s,sgn*(W[:,0]-W[:,1]),N); tot=np.bincount(s,W.sum(1),N); n=z['b']>0
    f=lambda c:((dif*c)[n].sum()/(tot*c)[n].sum()-(dif*c)[~n].sum()/(tot*c)[~n].sum())/2
    rng=np.random.default_rng(1); a=f(np.ones(N)); B=[f(np.bincount(rng.integers(N,size=N),minlength=N)) for _ in range(60)]; return a,np.std(B),W.mean()
def observed(edges,where="solution_type='Orbital' and supp=0"):
    e=np.radians(23.4392911); q=duckdb.sql(f"select period,case when inclination<90 then 1 else -1 end s,(-cos(radians(dec))*sin(radians(ra))*{np.sin(e)}+sin(radians(dec))*{np.cos(e)})>0 n from '{PIL}orbits.parquet' where {where} and period>={edges[0]} and period<{edges[-1]}").df(); k=np.digitize(q.period,edges)-1; R=[]
    for i in range(len(edges)-1):
        x=q[k==i]; a,b=x.s[x.n],x.s[~x.n]; R.append(((a.mean()-b.mean())/2,.5*np.sqrt(1/max(len(a),1)+1/max(len(b),1)),len(x)))
    return np.array(R)
if __name__=='__main__':
    rel=sys.argv[1]; z=load(rel); E=z['edges']; nb=len(E)-1; c,Sa,Sp,ee,ei,ru=cuts(z,rel); fin=np.isfinite(Sa).all(1)[:,None]; allc=np.logical_and.reduce(list(c.values()))&fin
    print('visit noise from the parallax error over that from the a0 error: percentiles',np.percentile(z['noise']/z['noise_a'],[5,50,95]).round(2)); print('stars',len(z['b']),'rows',len(z['P']))
    if rel=='dr4':
        O=observed(E); F=[i for i in range(nb) if (E[i]>=250 and E[i+1]<=490) or (E[i]>=660 and E[i+1]<=860)]; T={}
        for nm,w in [('all cuts',allc)]+[('only '+k,v&fin) for k,v in c.items()]+[('size weight',np.nan_to_num(z['g'][:,:,1].astype(float)**-.6))]: T[nm]=np.array([lean(w.astype(float),z,i) for i in range(nb)])
        print('period        n obs    observed A   | '+' | '.join('%-13s'%k for k in T)+' | share passing all cuts')
        for i in range(nb): print('%4d-%4d %8d %+6.2f(%.2f) | '%(E[i],E[i+1],O[i,2],100*O[i,0],100*O[i,1])+' | '.join('%+6.2f(%.2f)'%(100*v[i,0],100*v[i,1]) for v in T.values())+' | %.3f'%T['all cuts'][i,2])
        for nm,v in T.items():
            for lab,ix in (('17 fine steps',F),('all steps',list(range(nb)))):
                o,s=O[ix,0],O[ix,1]; m=v[ix,0]; W=1/s**2; k=(W*o*m).sum()/(W*m*m).sum(); big=np.abs(o)>3*s; print('%-12s %-14s chi2 zero %.0f, model %.0f; best single factor %.2f -> %.0f; r %.2f; sign right %d of %d over 3 sigma'%(nm,lab,(W*o*o).sum(),(W*(o-m)**2).sum(),k,(W*(o-k*m)**2).sum(),np.corrcoef(o,m)[0,1],(np.sign(o)==np.sign(m))[big].sum(),big.sum()))
        np.save(D+'modelT_dr4.npy',np.c_[E[:-1],E[1:],O,T['all cuts']])
