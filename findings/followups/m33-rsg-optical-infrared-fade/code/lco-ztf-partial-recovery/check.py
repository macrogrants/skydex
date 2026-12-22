"""Additional positional checks and recovery of prior optical fading."""
from replay import *
def fixed(z,x0,y0):
    y,x=np.mgrid[-6:7,-6:7]
    sel=x*x+y*y<32
    a=np.stack([np.ones_like(x),x,y,np.exp(-.5*((x-x0)**2+(y-y0)**2)/1.9**2)],axis=-1)[sel]
    return np.sqrt(np.mean((z[sel]-a@np.linalg.lstsq(a,z[sel],rcond=None)[0])**2))
def checks():
    t=pd.read_csv(out/'frames.csv',dtype={'id':str})
    z=pd.read_csv('pixels.csv',dtype={'id':str}).iloc[:,1:].values.reshape(-1,13,13)
    z*=10**(.4*t.norm.to_numpy()[:,None,None])
    t=t[t.good]
    days=pd.read_csv(out/'nights.csv')
    dat=[]
    for j in [0,1,3]:
        series,first,last=tests[j]
        grp=t[t.series==series]
        imgs=[np.stack([med(z[g.index],axis=0) for d,g in grp[grp.window==w].groupby('day')]) for w in [first,last]]
        for n,(start,end) in enumerate([(None,None),(0,1),(1,0)]):
            x,y=imgs
            if start==0:x,y=x[::2],y[::2]
            if start==1:x,y=x[1::2],y[1::2]
            f=med(y,axis=0)-med(x,axis=0);p=measure(f)
            # Fixed-width comparison at target and the nearest blue LGGS neighbor.
            u=(23.295-a)*3600*np.cos(np.radians(dec));v=(30.4536944444-dec)*3600
            dat.append([j,n,len(x),len(y),*p[:4],fixed(f,0,0),fixed(f,u,v)])
    v=pd.DataFrame(dat,columns='test subset n1 n2 east north offset fwhm at_target at_neighbor'.split());print(v.round(5).to_string(index=False))
    v.to_csv(out/'centroids.csv',index=False,float_format='%.8f')
    s=days[days.series=='ztf_r'];print('Prior fade from ZTF annual measurements',s.groupby(s.day.str[:4]).main.agg(['size','median']).to_string())
    q=pd.read_csv('alerts.csv')
    q=q[q.mjd>=61041];print('post-2025 alerts',q.to_string(index=False))
    print('Peak/low observed ranges',days.groupby(['series','window']).main.agg(['min','max']))
    print('Per window',days.groupby(['series','window']).day.agg(['min','max']))
    h=pd.read_csv('hubble.csv').iloc[0]
    assert abs(h.distance-.01)<.005
    for g in ['ztf_r','lco_r']:
        f=days[days.series==g]
        assert f.loc[f.window=='summer','main'].min()>f.loc[f.window=='winter','main'].max()
if __name__=='__main__':
    a,dec=23.294458,30.454083
    checks()
