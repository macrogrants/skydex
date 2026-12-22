"""Read local IRSA data. Run in this directory with Python 3.10+, NumPy, Astropy."""
import csv
import numpy as np
from astropy.time import Time
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.utils import iers
from retrieve import CENTERS
iers.conf.auto_download = False
P, E = 21.738665, 2459669.2899
rng = np.random.default_rng(137)

def read(name):
    with open(name+'.csv') as h:
        data = list(csv.DictReader(h))
    ids = ('scan_id','moon_masked','cc_flags','ph_qual','allwise_cntr')
    t = {k:np.array([r[k] if k in ids else float(r[k] or 'nan') for r in data]) for k in data[0]}
    t['frame'] = np.array([r['scan_id']+'-'+r['frame_num'] for r in data])
    assert np.all(np.diff(t['mjd'])>0) and len(set(t['frame']))==len(data)
    center = SkyCoord(*map(float,CENTERS[name].split('+')),unit='deg')
    geocenter = EarthLocation.from_geocentric(0,0,0,unit='m')
    m = Time(t['mjd'],format='mjd',scale='utc',location=geocenter)
    t['bjd'] = (m.tdb+m.light_travel_time(center)).jd
    t['group'] = np.cumsum(np.r_[True,np.diff(t['mjd'])>20])
    print(name,'rows, groups, MJD, largest distance, AllWISE IDs',len(data),
          max(t['group']),min(t['mjd']),max(t['mjd']),max(t['dist']),np.unique(t['allwise_cntr']))
    return t

def mask(t,j=2):
    w = 'w'+str(j)
    return ((t['dist']<1.5)&(t['nb']==1)&(t['na']==0)&(t['qual_frame']>0)&
            (t[w+'sigmpro']>0)&np.isfinite(t[w+'mpro'])&
            np.array([a[j-1]=='A' and b[j-1]=='0' for a,b in zip(t['ph_qual'],t['cc_flags'])]))

def cut(t,sel):
    return {k:v[sel] for k,v in t.items()}

def paired(a,b):
    _,i,j = np.intersect1d(a['frame'],b['frame'],return_indices=True)
    order = np.argsort(a['mjd'][i])
    u,v = cut(a,i[order]),cut(b,j[order])
    assert np.max(abs(u['mjd']-v['mjd']))<1e-6
    dx,dy = v['w2x']-u['w2x'],v['w2y']-u['w2y']
    print('same frames, component ranges and radial range in pixels',len(i),
          [(round(float(min(d)),2),round(float(max(d)),2)) for d in (dx,dy,np.hypot(dx,dy))])
    return u,v,dx,dy

def residualize(A,group):
    M = np.zeros((group.max()+1,A.shape[1]))
    np.add.at(M,group,A)
    return A-M[group]/np.bincount(group)[group,None]

def regress(t,y=None,order=2,slope=False,det=False,exc=0.,shift=0.,ep=E,period=P,
            duration=2.2,ingress=.19):
    """Project out per-visit offsets and optionally trends, then fit by least squares."""
    z = (t['bjd']-ep)/period
    d = np.column_stack([abs(z-v-np.rint(z-v)) for v in (shift,.5005+shift)])
    shape = np.clip((duration/2-d*period)/ingress,0,1)
    cols = [f(2*np.pi*i*z) for i in range(1,order+1) for f in (np.cos,np.sin)]
    if det:
        x,yc,s = [(v-np.mean(v))/np.std(v) for v in (t['w2x'],t['w2y'],t['w2sky'])]
        cols.extend([x,yc,x*yc,x*x,yc*yc,s])
        for v in (t['w2x'],t['w2y']):
            cols.extend([np.sin(2*np.pi*v),np.cos(2*np.pi*v)])
    if not exc:
        cols += [shape[:,0],shape[:,1]]
    if y is None:
        y = t['w2mpro']
    sel = np.min(d,axis=1)>=exc
    assert np.all(np.isfinite(np.column_stack(cols+[y])[sel]))
    g = t['group'][sel]
    X = residualize(np.column_stack(cols+[y*1000])[sel],g)
    if slope:
        for i in np.unique(g):
            h = g==i
            time = t['bjd'][sel][h]
            v = time-time.mean()
            if v@v>0:
                X[h] -= np.outer(v,v@X[h])/(v@v)
    beta = np.linalg.lstsq(X[:,:-1],X[:,-1],rcond=None)
    assert beta[2]==X.shape[1]-1
    c = beta[0]
    return X,g,np.array([sel.sum(),len(set(g)),*c[2:4],*([np.nan,np.nan] if exc else c[-2:])])

def check(X,g,name):
    """One vote per resampled visit, with original row counts preserved."""
    groups = np.unique(g)
    C = np.array([X[g==i].T@X[g==i] for i in groups])
    def solve(A):
        return np.linalg.solve(A[...,:-1,:-1],A[...,:-1,-1,None])[...,0]
    omit = C.sum(0)-C
    loo = solve(omit)
    draws = rng.multinomial(len(C),np.ones(len(C))/len(C),size=5000)
    A = np.einsum('ik,kjl->ijl',draws,C)
    full = np.linalg.matrix_rank(A[:,:-1,:-1])==X.shape[1]-1
    sims = solve(A[full])
    print(name,'bootstrap valid',full.sum(),'C2,S2 then P,S when present (mmag)')
    print('bootstrap percentiles',np.round(np.percentile(sims[:,2:],[2.5,97.5],axis=0),3))
    print('omit one range',np.round(np.percentile(loo[:,2:],[0,100],axis=0),3))
    keep = np.delete(np.arange(X.shape[1]),[2,3])
    null = solve(omit[:,keep][:,:,keep])
    gains = []
    for i,k in enumerate(groups):
        Xi = X[g==k]
        diff = Xi[:,-1]-Xi[:,:-1]@loo[i]
        base = Xi[:,-1]-Xi[:,keep[:-1]]@null[i]
        gains.append(base@base-diff@diff)
    print('held-out gain positive',sum(v>0 for v in gains),'of',len(gains),'SSE saved',round(sum(gains),1))
    return groups,loo,gains

def frequency_test(t):
    # Keep the parent's eclipse masks and fundamental fixed. Vary the tested harmonic.
    phi = (t['bjd']-E)/P
    sel = np.minimum(abs(phi-np.rint(phi)),abs(phi-.5005-np.rint(phi-.5005)))>=.06
    time = t['bjd'][sel]-E
    g = t['group'][sel]
    def waves(f):
        return np.column_stack([np.cos(2*np.pi*f*time),np.sin(2*np.pi*f*time)])
    base = residualize(np.column_stack([waves(1/P),1000*t['w2mpro'][sel]]),g)
    U = np.linalg.qr(base[:,:2],mode='reduced')[0]
    y = base[:,-1]-U@(U.T@base[:,-1])
    def score(f):
        x = residualize(waves(f),g)
        x -= U@(U.T@x)
        coeff = np.linalg.lstsq(x,y,rcond=None)[0]
        return np.array([f,*(coeff),np.sum((x@coeff)**2)/(y@y)])
    f0 = 2/P
    rows = [score(f0)]
    for k in [-2,-1,1,2]:
        rows.append(score(f0+k/365.25))
    step = 1/np.ptp(time)
    for k in range(-150,151):
        if k!=0:
            rows.append(score(f0+k*step))
    save('frequencies.csv','per_day,C2_mmag,S2_mmag,SSE_fraction',np.array(rows),['%.10f','%.4f','%.4f','%.7f'])
    # Local rank diagnostic. A handful of semiannual aliases can be comparable.
    fine = np.array([score(f0+step*k/10) for k in range(-300,301)])
    peak = fine[np.argmax(fine[:,3])]
    offset = fine[abs(fine[:,0]-f0)>1.01*step]
    print('local peak and best alias >1.01 inverse spans',np.round([peak,offset[np.argmax(offset[:,3])]],7))
    print('nominal then annual and semiannual aliases',np.round(rows[:5],5))
    print('best inverse-baseline offset probe',np.round(max(rows[5:],key=lambda r:r[3]),5))

def save(name,header,data,formats):
    np.savetxt(name,data,fmt=formats,delimiter=',',header=header,comments='')

def main():
    a,b = map(read,CENTERS)
    t = cut(a,mask(a))
    comp = cut(b,mask(b))
    u,v,dx,dy = paired(t,comp)
    assert np.all((dx>0)==(dy<0)) and np.all((dx>0)==(u['group']%2==0))
    strict = (t['qual_frame']==10)&(t['qi_fact']==1)&(t['moon_masked']=='00')&(t['saa_sep']>0)&(t['w2sat']==0)
    s = cut(t,strict)
    w1 = cut(a,mask(a,1))
    print('positive saturation flags in selected W1 and W2',sum(w1['w1sat']>0),sum(t['w2sat']>0))
    summary = []
    def run(label,sample,**opts):
        X,g,r = regress(sample,**opts)
        print(label,*np.round(r,3))
        summary.append([label,*[int(n) for n in r[:2]],*[('' if np.isnan(n) else round(n,4)) for n in r[2:]]])
        return X,g
    print('sample N groups C2 S2 primary secondary in mmag')
    X,g = run('base',t)
    groups,beta,delta = check(X,g,'base')
    run('base_linear',t,slope=True)
    run('base_3harm',t,order=3)
    run('base_linear_3harm',t,order=3,slope=True)
    run('base_longer_contacts',t,duration=2.25,ingress=.24)
    run('base_clock1',t,ep=E-.003,period=P+.000108)
    run('base_clock2',t,ep=E+.003,period=P-.000108)
    run('base_early',cut(t,t['group']<=10))
    run('base_late',cut(t,t['group']>10))
    run('strict_outside_before_2019',cut(s,s['mjd']<58484),exc=.06)
    run('strict_outside_since_2019',cut(s,s['mjd']>=58484),exc=.06)
    run('no_saturation',cut(t,t['w2sat']==0))
    run('strict',s)
    run('strict_chi5',cut(s,s['w2rchi2']<5))
    run('strict_chi3',cut(s,s['w2rchi2']<3))
    run('strict_detector',s,det=True)
    run('strict_3harm',s,order=3)
    X,g = run('strict_outside',s,exc=.06)
    cross_groups,outbeta,outdelta = check(X,g,'strict_outside')
    assert np.array_equal(cross_groups,groups)
    eq = 1/np.sqrt(np.bincount(g)[g,None])
    print('equal total weight per visit, C2 S2',np.round(np.linalg.lstsq(X[:,:-1]*eq,X[:,-1:]*eq,rcond=None)[0][2:,0],4))
    run('strict_wider',s,exc=.075)
    run('strict_widest',s,exc=.10)
    run('strict_outside_center',cut(s,(abs(s['w2x']-508)<350)&(abs(s['w2y']-508)<350)),exc=.06)
    run('strict_outside_detector',s,exc=.06,det=True)
    run('strict_outside_linear',s,exc=.06,slope=True)
    run('strict_outside_3harm',s,exc=.06,order=3)
    for sign in (1,-1):
        run('paired_dx_sign_'+str(sign),cut(u,dx*sign>0))
        run('strict_outside_orientation_'+str(sign),cut(s,(s['group']%2==0)==(sign==1)),exc=.06)
    ap = cut(t,(t['w2flg']==0)&(t['w2sigm']>0)&np.isfinite(t['w2mag']))
    run('aperture_clean',ap,y=ap['w2mag'])
    run('aperture_outside',ap,y=ap['w2mag'],exc=.06)
    run('comparison',comp)
    run('paired_target',u)
    run('paired_comparison',v)
    run('paired_difference',u,y=u['w2mpro']-v['w2mpro'])
    j = (u['w2sat']==0)&(v['w2sat']==0)&(u['qual_frame']==10)&(v['qual_frame']==10)
    uu,vv = cut(u,j),cut(v,j)
    run('paired_outside_target',uu,exc=.06)
    run('paired_outside_comparison',vv,exc=.06)
    run('paired_outside_difference',uu,y=uu['w2mpro']-vv['w2mpro'],exc=.06)
    run('W1_diagnostic',w1,y=w1['w1mpro'])
    run('W1_early',cut(w1,w1['group']<=10),y=w1['w1mpro'][w1['group']<=10])
    run('W1_late',cut(w1,w1['group']>10),y=w1['w1mpro'][w1['group']>10])
    with open('fits.csv','w',newline='') as h:
        w = csv.writer(h,lineterminator='\n')
        w.writerow(['sample','rows','visits','C2_mmag','S2_mmag','primary_mmag','secondary_mmag'])
        w.writerows(summary)
    block = []
    for i,k in enumerate(groups):
        j = t['group']==k
        block.append([k,min(t['mjd'][j]),max(t['mjd'][j]),sum(j),sum(g==k),
                      np.median(dx[u['group']==k]),beta[i,2],outbeta[i,2],delta[i],outdelta[i]])
    save('visits.csv','group,MJD_start,MJD_end,N,N_strict_outside,median_dx_px,C2_omit_mmag,C2_strict_outside_omit_mmag,held_out_gain_mmag2,strict_outside_gain_mmag2',
         block,['%d','%.6f','%.6f','%d','%d','%.3f','%.4f','%.4f','%.3f','%.3f'])
    off = np.array([regress(t,shift=z)[2][-2] for z in np.r_[.11:.40:.01,.61:.90:.01]])
    print(len(off),'wrong primary phases, max and count >= nominal',round(max(off),3),sum(off>=regress(t)[2][-2]))
    frequency_test(s)

if __name__=='__main__':
    main()
