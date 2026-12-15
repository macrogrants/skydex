from measure import *
from scipy.optimize import least_squares
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
data=load(263176654)
def event_data(phase):
    out=[]
    for s,(t,y) in data.items():
        cadence=np.median(np.diff(t))*24
        n=np.rint((t-E)/P-phase)
        x=(t-E-(n+phase)*P)*24
        for i in np.unique(n):
            k=(n==i)&(np.abs(x)<4)
            u,v=x[k],y[k]
            l=u<-1.5;r=u>1.5
            if not (l.any() and r.any() and (abs(u)<.4).any()):continue
            v=1e6*(np.interp(u,[np.median(u[l]),np.median(u[r])],[np.median(v[l]),np.median(v[r])])-v)
            m=abs(u)<1.5
            out.extend(zip(np.repeat(i,m.sum()),u[m],v[m],np.repeat(cadence,m.sum()),np.repeat(s,m.sum())))
    return np.array(out).T
def triangle(x,c,w):
    def integ(t):return (np.maximum(t+w,0)**2-2*np.maximum(t,0)**2+np.maximum(t-w,0)**2)/(2*w)
    return (integ(x+c/2)-integ(x-c/2))/c
def fit(arr):
    n,x,y,c,s=arr
    def res(par):
        dt,dP,w,a=par
        return (y-a*triangle(x-dt-n*dP/3600,c,w))*np.sqrt(c/.1667)/1000
    return least_squares(res,[0,0,.65,2500],bounds=([-.5,-4,.15,0],[.5,4,1.3,8000]),loss='soft_l1').x
if __name__=='__main__':
    a=event_data(0);v=fit(a)
    rng=np.random.default_rng(111)
    groups=[np.where(a[0]==i)[0] for i in np.unique(a[0])]
    bs=np.array([fit(a[:,np.concatenate([groups[i] for i in rng.integers(len(groups),size=len(groups))])]) for k in range(400)])
    def transform(x):
        dt,dp,w,z=x.T
        return np.array([E+dt/24,P+dp/86400,w*2,z]).T
    print('BTJD, P (day), full duration (hr), peak depth ppm',transform(v))
    print('Bootstrap',np.percentile(transform(bs),[2.5,16,50,84,97.5],axis=0))
    for s in data: print('sector',s,'median ppm',np.nanmedian(calcs(*data[s],E+np.arange(510)*P)))
    fig,ax=plt.subplots(1,2,figsize=(10,4),sharey=True)
    for j,phase in enumerate([0,.497]):
        n,x,y,c,s=event_data(phase)
        for mask,color,label in [(s<=55,'#326589','Development'),(s>55,'#b84223','Withheld')]:
            xx=np.arange(-1.375,1.4,.25)
            yy=np.array([np.median(y[mask&(abs(x-t)<.125)]) for t in xx])
            ax[j].plot(xx,yy,'o-',color=color,label=label)
        ax[j].axhline(0,color='grey',lw=.75)
        ax[j].set(title=f'Bashi phase {phase:.3f}',xlabel='Offset (hours)')
    ax[0].set_ylabel('Median light loss (ppm)')
    ax[0].legend(frameon=False)
    fig.suptitle('TIC 263176654   |   TESS QLP   |   P = 5.104095 days')
    fig.tight_layout()
    fig.savefig('fold.png',dpi=150)
