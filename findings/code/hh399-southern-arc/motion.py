"""HH 399, from native HST cutouts to displacements. Run: python -B motion.py
XY in the image plane = west and north. Printed sky PM = east and north.
"""
import csv
import hashlib
import json
import numpy as np
from scipy import ndimage as ndi, optimize as opt, signal
from acquire import ROOT, F, H, S, GAIA, GDATA, STAR_R, TARGET, NORTH, RIM, ORIGIN, SCALE, midpoint

C = (5,6)                            # 1997 search box relative to ORIGIN
J = (-375,1215)                       # known bright forward tip, positive control
RHO = (270.61870833333336,-23.065805555555556)  # Rho et al. (2006) Table 2, TC2, no. 24
BULK = np.array([.6,-1.7])           # approximate Trifid Main, Kuhn et al. (2022)


def star_fit(im,xy):
    """Elliptical Gaussian plus local plane; no motion-based clipping."""
    r=STAR_R
    yy,xx=np.mgrid[-r:r+1,-r:r+1]
    rad=np.hypot(xx,yy)
    a=im.astype(float)-np.nanmedian(im)
    if np.isfinite(a).mean()<.93:
        return None
    a[~np.isfinite(a)]=0
    noise=1.48*np.median(abs(a[rad>=4]))
    y,x=np.unravel_index(np.argmax(np.where(rad<4,ndi.gaussian_filter(a,.7),-np.inf)),a.shape)
    peak=a[y,x]
    if peak<3*noise or noise<=0:
        return None
    a/=peak
    def residual(v):
        dx,dy,sx,sy,h,b,gx,gy=v
        model=h*np.exp(-.5*(((xx-dx)/sx)**2+((yy-dy)/sy)**2))+b+gx*xx+gy*yy
        return (a-model).ravel()
    fit=opt.least_squares(residual,[x-r,y-r,1.05,1.05,1,0,0,0],loss='soft_l1',f_scale=.1,
                          max_nfev=65,bounds=([-5,-5,.45,.45,.1,-1,-.3,-.3],[5,5,3,3,5,1,.3,.3]))
    dx,dy,sx,sy,h=fit.x[:5]
    sn=peak*h/noise
    rms=np.sqrt(np.mean(fit.fun**2))/h
    if sn<=9 or rms>=.12 or min(sx,sy)<=.7 or max(sx,sy)>=2.25:
        return None
    return np.r_[np.rint(xy)+[dx,dy]-xy,sx,sy,sn,rms]


def astrometry(k,data):
    key=str(k)+'_'
    rows=[]
    for i,xy,im in zip(data[key+'ids'],data[key+'xy'],data[key+'stamps']):
        star=GAIA[i]['source_id']
        if GDATA[i,6]>=1.4:
            continue
        fit=star_fit(im,xy)
        if fit is None:
            continue
        # Same withheld stars for every frame; also reserve the nearest star.
        hold=hashlib.sha256(star.encode()).digest()[0]%4==0 or star=='4069268349461180672'
        sep=np.linalg.norm(xy-data[key+'center'])*F[k]['scale_arcsec']
        rows.append((k,star,int(hold),sep,*xy,*fit))
    d=np.array([r[6:8] for r in rows])
    train=np.array([not r[2] for r in rows])
    assert train.sum()>=5 and (~train).sum()>=2
    correction=np.median(d[train],axis=0)
    err=(d-correction)*F[k]['scale_arcsec']*1000
    rows=[(*r,*e,np.linalg.norm(e)) for r,e in zip(rows,err)]
    return correction, rows


def register(k,data,corr,key='arc'):
    x1,x2,y1,y2={'arc':TARGET,'jet':NORTH,'rim':RIM}[key]
    y,x=np.mgrid[y1:y2,x1:x2]
    tag=str(k)+'_'
    dx,dy=data[tag+'center']+corr-data[tag+key+'_xy0']
    fac=SCALE/F[k]['scale_arcsec']
    out=ndi.map_coordinates(data[tag+key],[dy+fac*y,dx+fac*x],order=1,cval=np.nan)
    assert np.isfinite(out).all()
    return out


def patch(im,center,r):
    x,y=np.rint(center).astype(int)
    result=im[y-r:y+r+1,x-r:x+r+1]
    if result.shape!=(2*r+1,2*r+1):
        raise ValueError(f'{center} outside usable area')
    return result


def on_grid(pt,window=TARGET):
    return np.asarray(pt)-np.asarray(window)[[0,2]]


def smooth(im,late,blur=0,high=11):
    # Median stellar PSF sigma approximately 1.55 (WFPC2) vs 0.88 (UVIS,
    # in reference pixels). Approximate common final sigma 2.5 pixels.
    a=ndi.gaussian_filter(im,(2.35 if late else 1.95)+blur)
    if high:
        a-=ndi.gaussian_filter(im,high)
    return a


def correlate(a,b,center,r=22,m=23,side=0):
    """Tapered Pearson score at every integer lag, then a subpixel maximum."""
    v,u=np.mgrid[-r:r+1,-r:r+1]
    wt=np.exp(-(u*u+v*v)/r**2)
    if side:
        wt*=u<0 if side<0 else u>=0
    wt/=wt.sum()
    A=patch(a,center,r).astype(float)
    B=patch(b,center,r+m+2).astype(float)
    A-=np.sum(wt*A)
    A/=np.sqrt(np.sum(wt*A*A))
    B-=np.median(B)
    def cc(w,z):
        return signal.correlate(z,w,mode='valid',method='fft')[2:-2,2:-2]
    score=cc(wt*A,B)/np.sqrt(cc(wt,B*B)-cc(wt,B)**2)
    j,i=np.unravel_index(np.argmax(score),score.shape)
    guess=np.array([i-m,j-m])
    pre=ndi.spline_filter(B)
    base=r+m+2
    def loss(d):
        z=ndi.map_coordinates(pre,[v+base+d[1],u+base+d[0]],order=3,prefilter=False)
        z-=np.sum(wt*z)
        return -np.sum(wt*z*A)/np.sqrt(np.sum(wt*z*z))
    best=opt.minimize(loss,guess,method='L-BFGS-B',bounds=[(max(-m,t-1),min(m,t+1)) for t in guess],
                      options={'eps':1e-4,'ftol':1e-12,'gtol':1e-7})
    d=best.x
    # Strength at an imposed shift resembling that of the southern arc,
    # even on the flanking rim; not used in the optimization.
    return dict(dxy=d,peak=-best.fun,zero=score[m,m],at_3_minus15=score[m-15,m+3])


def redistribution(a,b,center,init):
    """B(x+d) = plane + (gain + x and y gain slopes) * A(x).
    No high pass here. Residual fraction relative to B minus its best plane.
    Unconstrained slopes give stationary illumination considerable freedom.
    """
    r=22
    gy,gx=np.mgrid[-r:r+1,-r:r+1]
    u,v=gx/r,gy/r
    w=np.exp(-.5*(u*u+v*v)).ravel()
    A=patch(a,center,r).astype(float)
    A=(A-A.mean())/A.std()
    B=patch(b,center,r+28).astype(float)
    pre=ndi.spline_filter((B-B.mean())/B.std())
    M=w[:,None]*np.stack([np.ones_like(u),u,v,A,u*A,v*A],axis=-1).reshape(-1,6)
    Q=np.linalg.qr(M)[0]
    P=Q[:,:3]
    def residual(d):
        z=ndi.map_coordinates(pre,[gy+r+28+d[1],gx+r+28+d[0]],order=3,prefilter=False).ravel()*w
        return (z-Q@(Q.T@z))/np.linalg.norm(z-P@(P.T@z))
    fit=opt.least_squares(residual,init,bounds=(-23,23),max_nfev=50)
    return dict(dxy=fit.x,moving=np.linalg.norm(fit.fun),static=np.linalg.norm(residual((0,0))),
                rim_like=np.linalg.norm(residual((-.3,-1.5))))


def profiles(im,ctr):
    """Independent north-position estimator: three disjoint strips at fixed x."""
    y=np.arange(-32,30)
    out=[]
    for x in [-10,0,10]:
        line=im[ctr[1]+y,ctr[0]+x:ctr[0]+x+10].mean(axis=1)
        line=(line-line.min())/np.ptp(line)
        def resid(t):
            return t[0]+t[1]*y+t[2]*np.exp(-.5*((y-t[3])/t[4])**2)-line
        fit=opt.least_squares(resid,[.1,0,1,np.clip(y[line.argmax()],-30,25),6],
                              bounds=([-2,-.3,0,-30,2],[2,.3,5,25,16]))
        out.append(dict(x=x,center=fit.x[3],sigma=fit.x[4],rms=np.sqrt(np.mean(fit.fun**2))))
    return out


def measure(data):
    shifts,stars={},[]
    for k in F:
        shifts[k],rows=astrometry(k,data)
        stars.extend(rows)
    images={k:register(k,data,shifts[k]) for k in F}
    corr,raw,products={},{},{}
    for key,first,mid,late in [('S',168,171,S),('H',170,173,H)]:
        raw[key] = [images[first],images[mid],np.median([images[k] for k in late],axis=0)]
        products[key]=[smooth(t,i==2) for i,t in enumerate(raw[key])]
        aa,bb,cc=products[key]
        c=on_grid(C)
        pairs={'97_08':correlate(aa,bb,c),'97_26':correlate(aa,cc,c),
               '08_26':correlate(bb,cc,c+[1,-5]),'26_97':correlate(cc,aa,c+[3,-15])}
        dt=(np.mean([midpoint(k) for k in late])-midpoint(first))/365.25
        frac=(midpoint(mid)-midpoint(first))/(dt*365.25)
        d=pairs['97_26']['dxy']
        pred_err=pairs['97_08']['dxy']-frac*d
        close=pairs['97_08']['dxy']+pairs['08_26']['dxy']-d
        raw_smooth=[smooth(t,i==2,high=0) for i,t in enumerate(raw[key])]
        tilt=redistribution(raw_smooth[0],raw_smooth[2],c,d)
        variant={'tilted_gain':tilt['dxy'],'reverse':-pairs['26_97']['dxy']}
        for name,side in [('east',-1),('west',1)]:
            variant[name]=correlate(aa,cc,c,side=side)['dxy']
        for r in [16,27,31]:
            variant[f'r{r}']=correlate(aa,cc,c,r=r)['dxy']
        for blur,high in [(-.5,8),(.7,15)]:
            alt=[smooth(raw[key][i],i==2,blur,high) for i in (0,2)]
            variant[f'filter_{high}']=correlate(*alt,c)['dxy']
        for tag,ks in [('odd_visits',late[::2]),('even_visits',late[1::2])]:
            half=np.median([images[k] for k in ks],axis=0)
            variant[tag]=correlate(aa,smooth(half,True),c)['dxy']
        for drop in late:
            loo=np.median([images[k] for k in late if k!=drop],axis=0)
            variant['omit_'+str(drop)]=correlate(aa,smooth(loo,True),c)['dxy']
        # Stress the absolute plate correction separately from the fiducial analysis.
        for label in ['header_only','local']:
            sub=[]
            for k in [first,*late]:
                near=[row[6:8] for row in stars if row[0]==k and row[3]<20 and not row[2]]
                offset=(np.median(near,axis=0) if len(near)>=2 else shifts[k]) if label=='local' else np.zeros(2)
                sub.append(register(k,data,offset))
            alt=smooth(sub[0],False),smooth(np.median(sub[1:],axis=0),True)
            variant[label]=correlate(*alt,c)['dxy']
        control={}
        for name,pt in [('upper_edge',(65,25)),('lower_edge',(104,-46)),('trail',(28,-30))]:
            control[name]=correlate(aa,cc,on_grid(pt))
        if key=='S':
            # Include a further, nearly linear filament rather than reporting only slow controls.
            limb=[]
            for k in [first,*late]:
                top=register(k,data,shifts[k],'rim')
                lower=images[k][:RIM[2]-TARGET[2],-TARGET[0]:RIM[1]-TARGET[0]]
                limb.append(np.vstack([lower,top]))
            control['north_filament']=correlate(smooth(limb[0],False),smooth(np.median(limb[1:],axis=0),True),[53,77-TARGET[2]])
        corr[key]=dict(years=dt,midpoint_fraction=frac,mid_prediction_error_px=pred_err,closure_px=close,
                       pairs=pairs,variants=variant,illumination=tilt,controls=control,
                       strips=[profiles(im,on_grid((0,0))) for im in raw_smooth])
    jet={k:register(k,data,shifts[k],'jet') for k in F}
    northern,plates={},{}
    for key,first,mid,late in [('S',168,171,S),('H',170,173,H)]:
        fit=corr[key]
        a,b=smooth(jet[first],False),smooth(jet[mid],False)
        def stack(ids):
            return smooth(np.median([jet[k] for k in ids],axis=0),True)
        c=stack(late)
        plates[key]=[a,b,c]
        pt=on_grid(J,NORTH)
        pairs={'97_26':correlate(a,c,pt),'97_08':correlate(a,b,pt),
               '08_26':correlate(b,c,pt+[-3,6])}
        north,south=pairs['97_26']['dxy'],fit['pairs']['97_26']['dxy']
        frac=fit['midpoint_fraction']
        rates={}
        for label,part in [('97_26',1.),('97_08',frac),('08_26',1-frac)]:
            # Compare each velocity to the same 1997 separation direction.
            rates[label]=clock(pairs[label]['dxy'],fit['pairs'][label]['dxy'],fit['years']*part)
        variants={}
        for name,d in fit['variants'].items():
            if name.startswith('omit_'):
                subset=[k for k in late if k!=int(name[5:])]
                nd=correlate(a,stack(subset),pt)['dxy']
            elif name in ('odd_visits','even_visits'):
                subset=late[::2] if name=='odd_visits' else late[1::2]
                nd=correlate(a,stack(subset),pt)['dxy']
            elif name in ('r16','r27','r31'):
                nd=correlate(a,c,pt,r=int(name[1:]))['dxy']
            else:
                continue
            variants[name]=clock(nd,d,fit['years'])
        residual=(pairs['97_08']['dxy']-fit['pairs']['97_08']['dxy'])-frac*(north-south)
        northern[key]=dict(pairs=pairs,relative=rates,variants=variants,
                           relative_mid_error_mas=np.linalg.norm(residual)*1000*SCALE)
    oxygen=correlate(smooth(data['-168_oxygen'],False),
                     smooth(np.median([data[f'{-k}_oxygen'] for k in S],axis=0),True),on_grid(C))
    return dict(astrometry=shifts,lines=corr,northern_tip=northern,oxygen_header_only=oxygen),stars,raw,plates


def pa(v):
    return float(np.rad2deg(np.arctan2(v[0],v[1]))%360)


def polar(v):
    return dict(east_north=v,norm=np.linalg.norm(v),pa_deg=pa(v))


def clock(north,south,years):
    """Kinematic diagnostic only. Launch sites, coevality and rectilinear
    trajectories are not fit or assumed by the displacement measurements.
    """
    scale=np.array([-SCALE,SCALE])
    sep=(np.asarray(J)-C)*scale
    velocity=(north-south)*scale/years
    radial=velocity@sep/np.linalg.norm(sep)
    t=sep@velocity/(velocity@velocity)
    return dict(relative_masyr=polar(velocity*1000),along_masyr=1000*radial,
                lookback_from_1997_yr=t,closest_arcsec=np.linalg.norm(sep-velocity*t))


def source_test(north,south,years):
    # Compare two literature locations in the approximate Trifid Main frame.
    # A one-arcsecond positional offset matters after a millennium. No orbit fit.
    t=clock(north,south,years)['lookback_from_1997_yr']
    scale=np.array([-SCALE,SCALE])
    center=(np.asarray(J)+C)*scale/2
    mean_pm=(north+south)*scale*1000/(2*years)
    back=center-(mean_pm-BULK)*t/1000
    dist=np.array([np.cos(np.deg2rad(ORIGIN[1])),1])*3600
    result={}
    for name,loc in [('Rho_24',RHO),('Tapia_A',(270.61916666667,-23.06327777778))]:
        sky=(np.array(loc)-ORIGIN)*dist
        result[name]=dict(midpoint_offset_arcsec=np.linalg.norm(back-sky),
                          required_pm_masyr=mean_pm-(center-sky)*1000/t)
    return result


def geometry(result,stars):
    lines=result['lines']
    # Averaging is descriptive: filters share a plate and are not independent errors.
    d=np.mean([fit['pairs']['97_26']['dxy'] for fit in lines.values()],axis=0)
    dt=np.mean([fit['years'] for fit in lines.values()])
    xy_scale=np.array([-1.,1.])*SCALE
    pm=d*xy_scale*1000/dt
    cluster=pm-BULK
    north=np.mean([f['pairs']['97_26']['dxy'] for f in result['northern_tip'].values()],axis=0)
    axis=(np.asarray(J)-C)*xy_scale
    # Axis-independent sensitivities, not a formal confidence interval. Do not include
    # 'header_only' in the budget: this deliberately omits a measured plate correction.
    variants=np.vstack([v for fit in lines.values() for k,v in fit['variants'].items() if k!='header_only'])
    spread=np.max(np.linalg.norm(variants-d,axis=1))*SCALE*1000
    hold={}
    for name,ids in [('97',[168,170]),('08',[171,173]),('26',S+H)]:
        r=np.array([row[-1] for row in stars if row[2] and row[0] in ids])
        hold[name]=dict(n=len(r),median_mas=np.median(r),p90_mas=np.percentile(r,90),max_mas=np.max(r))
    bound=spread+hold['97']['p90_mas']+hold['26']['p90_mas']
    return dict(years=dt,xy_pixels=d,arcsec=polar(d*xy_scale),pm_masyr=polar(pm),
                cluster_masyr=polar(cluster),bulk_masyr=BULK,
                north_arcsec=polar(north*xy_scale),arc_to_tip_arcsec=polar(axis),
                clock=clock(north,d,dt),conditional_sources=source_test(north,d,dt),
                max_variant_mas=spread,empirical_scale_mas=bound,heldout=hold)


def json_ready(v):
    if isinstance(v,np.ndarray):
        return v.tolist()
    return v.item()


def output_results(result,stars):
    (ROOT/'results.json').write_text(json.dumps(result,default=json_ready,indent=2,allow_nan=False)+'\n')
    with (ROOT/'stars.csv').open('w',newline='') as out:
        w=csv.writer(out)
        w.writerow('frame source_id held_out sep_arcsec pred_strip_x pred_strip_y dx_px dy_px sx_px sy_px sn_proxy relative_rms post_dx_mas post_dy_mas radial_mas'.split())
        for row in stars:
            w.writerow([*row[:3],*[round(float(x),5) for x in row[3:]]])


def run(data):
    result,stars,raw,jet=measure(data)
    result['geometry']=geometry(result,stars)
    return result,stars,raw,jet


if __name__=='__main__':
    with np.load(ROOT/'native.npz') as archive:
        analysis,stars,raw,jet=run(dict(archive))
    output_results(analysis,stars)
    print(json.dumps(analysis['geometry'],default=json_ready,indent=2))
    from plates import render
    render(analysis,raw,jet)
