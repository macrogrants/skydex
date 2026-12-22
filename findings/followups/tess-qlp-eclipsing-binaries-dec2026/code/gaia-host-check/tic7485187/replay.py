"""Offline audit for TIC 7485187. Optional argument is the path of a rebuilt visits table."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from astropy.time import Time
from astropy.coordinates import SkyCoord

P,E,S,H=4.967241,2460815.0513,.5814,2.04  # days, BJD TDB, secondary phase, half-duration in hours
d=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('visits.csv'),
              dtype={'source_id':str,'transit':str})
d=d[(d.n>=5)&(d.good>=5)&(d.g>0)&(d.snr>0)&np.isfinite(d.tcb)].copy()
d['t']=Time(d.tcb.to_numpy(),2455197.5,format='jd',scale='tcb').tdb.jd

def offsets(t,p=P,e=E,phase=0):
    c=(t-e)/p-phase
    return np.rint(c).astype(int),(c-np.rint(c))*24*p

def nearest(tab,p=P,e=E):
    cycle,off=offsets(tab.t,p,e)
    z=tab.assign(cycle=cycle,off=off)
    return z[abs(z.off)<=H].sort_values('off',key=abs).drop_duplicates('cycle').sort_values('cycle')

def pct(x):
    return np.round(100*(1-x),3)

def channels(tab,stem):
    return tab[[stem+str(k) for k in range(1,10)]].to_numpy()

def summary(label,z):
    print(label,len(z),'median deficits % A, B, A/B',pct(z[['GA','GB','ratio']].median().to_numpy()))

a,b=[d[d.star==s].sort_values('t') for s in 'AB']
coord=lambda t: SkyCoord(t.ra.iloc[0],t.dec.iloc[0],unit='deg')
for lab in 'BCD':
    field=d[d.star==lab]
    out=(abs(offsets(field.t)[1])>H)&(abs(offsets(field.t,phase=S)[1])>H)
    z=nearest(field)
    print(lab,'arcsec',round(coord(field).separation(coord(a)).arcsec,4),
          'cycle / own deficit %',list(zip(z.cycle,pct(z.g/field.loc[out,'g'].median()))))
pairs=pd.merge_asof(a,b,on='t',suffixes=('A','B'),direction='nearest',tolerance=5/86400)
pairs=pairs[pairs.transitB.notna()].copy()
x,y=[pairs['transit'+j].astype('int64').to_numpy() for j in 'AB']
assert pairs.transitB.is_unique and np.all(((x>>12)&31)==((y>>12)&31))
pairs['row']=(x>>12)&7
pairs['fov']=1+((x>>15)&3)
pairs['cycle'],pairs['off']=offsets(pairs.t)
pairs['outside']=(abs(pairs.off)>H)&(abs(offsets(pairs.t,phase=S)[1])>H)
out=pairs.outside
print('Pairs',len(pairs),'worst separation s',round(abs(pairs.tcbA-pairs.tcbB).max()*86400,4))
def norm(v):
    return v/v[out].median()
pairs['GA']=norm(pairs.gA)
pairs['GB']=norm(pairs.gB)
pairs['ratio']=norm(pairs.gA/pairs.gB)
pairs['smArel']=norm(pairs.smA)
pairs['smBrel']=norm(pairs.smB)
pairs['smratio']=norm(pairs.smA/pairs.smB)
pairs['geometric']=(pairs.usedA>=5)&(pairs.usedB>=5)&(pairs.multiA==False)&(pairs.multiB==False)&(pairs.blendedA==False)&(pairs.blendedB==False)
pairs['clear']=pairs[['zeroA','zeroB']].min(axis=1)
pairs['precise']=pairs[['snrA','snrB']].min(axis=1)>=500
# Normalize each detector's A/B ratio by its own out-of-window median.
for name,stem,strict in [('ccd','af',False),('strictccd','af',True),('raw','image',False)]:
    X,Y=[channels(pairs.filter(regex='[0-9]'+s+'$').rename(columns=lambda c:c[:-1]),stem) for s in 'AB']
    if stem=='af':
        F,G=[channels(pairs.filter(regex='[0-9]'+s+'$').rename(columns=lambda c:c[:-1]),'flag') for s in 'AB']
        mask=(F.astype(int)|G.astype(int)) & (65535 if strict else 319)
        X=np.where(mask==0,X,np.nan)
    R=pd.DataFrame(X/Y,index=pairs.index)
    # The image ratio compares identical detector indices and nominal window sizes.
    # Keep the sum in electrons, without an uncertain background scaling.

    R=R/R[out].median()
    pairs[name+'_n']=R.count(axis=1)
    pairs[name+'_neg']=(R<1).sum(axis=1)
    pairs[name]=R.median(axis=1).where(R.count(axis=1)>=5)
    R.columns=['AF'+str(i) for i in range(1,10)]
    print(name,'detector ratios at centers, normalized to off-window baseline')
    print(R.loc[nearest(pairs).index].round(4).to_string(index=False))
    z=nearest(pairs[pairs[name].notna()])
    print(name,'cycles',z.cycle.to_list(),'median deficit %',pct(z[name].median()))
allp=pairs[abs(pairs.off)<=H]
Z=nearest(pairs)
print('All primary visits. Ratio columns are normalized fluxes.')
print(allp[['cycle','t','transitA','transitB','off','GA','GB','ratio','angleA','row','fov','clear','rejectA','rejectB','geometric','ccd_n','ccd_neg','ccd','strictccd','raw_n','raw_neg','raw','smratio']].to_string(index=False,float_format=lambda v:f'{v:.6f}'))
summary('All primary pairs',allp)
summary('Cycle means',allp.groupby('cycle')[['GA','GB','ratio']].mean())
for label,test in [('nearest',pairs.nA>0),('SNR500',pairs.precise),('zero5',pairs.clear>=5),
                   ('allAFzero',pairs.clear==9),('astrometric',pairs.geometric),
                   ('combined',pairs.geometric & (pairs.clear>=5) & pairs.precise),
                   ('strictest',pairs.geometric & (pairs.clear==9) & pairs.precise)]:
    z=nearest(pairs[test])
    summary(label,z)
    other=pairs[test&out]
    print('  cycles',z.cycle.to_list(),'controls <= weakest center',sum(other.ratio<=z.ratio.max()),'of',len(other),
          'cut-specific deficit %',pct(z.ratio.median()/other.ratio.median()))
print('Sky Mapper normalized A / B / ratio, median deficits %',pct(Z[['smArel','smBrel','smratio']].median().to_numpy()))
smclear=(pairs.smflagA==0)&(pairs.smflagB==0)&np.isfinite(pairs.smratio)
zz=nearest(pairs[smclear])
print('Zero SM flags, median SM deficit %, cycles and controls',
      pct(zz.smratio.median()/pairs.loc[out&smclear,'smratio'].median()),len(zz),sum(out&smclear))
print('Astrometry flags in all primary windows')
print(allp[['cycle','angleA','angleB','usedA','usedB','multiA','multiB','blendedA','blendedB']].to_string(index=False))
for key in ['raw','ccd','smratio']:
    v=pairs.loc[out,key].dropna()
    print(key,'control visits as low as weakest center',sum(v<=Z[key].max()),'of',len(v),
          'outside median absolute deviation %',round(100*(v-v.median()).abs().median(),3))
smgood=out & np.isfinite(pairs.smratio)
print('Both G and SM ratios at least as depressed as the weakest central pair in each channel',
      sum(smgood & (pairs.ratio<=Z.ratio.max()) & (pairs.smratio<=Z.smratio.max())), 'of',sum(smgood))
print('Separate per-star counts below baseline by calibrated CCD and image sum')
for stem in ['af','image']:
    for lab in 'AB':
        V=pairs[[stem+str(k)+lab for k in range(1,10)]]
        if stem=='af':
            flags=pairs[['flag'+str(k)+lab for k in range(1,10)]].to_numpy().astype(int)
            V=V.where((flags&319)==0)
        rel=V/V[out].median()
        center=rel.loc[Z.index]
        print(stem,lab,'below baseline',int((center<1).sum().sum()),'of',int(center.count().sum()),
              'per-event median deficits %',pct(center.median(axis=1).to_numpy()))
print('Drop one cycle, deficit %' ,pct(np.array([Z.drop(i).ratio.median() for i in Z.index])))
print('Angle and hardware controls, cycle, number, relative ratio deficit %')
for r in Z.itertuples():
    delta=abs((pairs.angleA-r.angleA+90)%180-90)
    for name,mask in [('angle10',delta<=10),('rowFoV',(pairs.row==r.row)&(pairs.fov==r.fov))]:
        c=pairs[out&mask]
        print(name,r.cycle,len(c),pct(r.ratio/c.ratio.median()) if len(c) else 'unavailable',
              'image comparison',pct(r.raw/c.raw.median()) if len(c) else 'unavailable')
for n in [1,2,3]:
    vals=[nearest(pairs,P+u*.000027,E+v*.0024).ratio.median() for u in (-n,0,n) for v in (-n,0,n)]
    print('Clock grid',n,'deficit range %',pct(np.array([max(vals),min(vals)])))
# Whole-cycle phase shifts, including all eligible trials regardless of signal strength.
trials=[]
for shift in np.arange(2000)/2000:
    if min(abs((shift-s+.5)%1-.5)*P*24 for s in [0,S])<=2*H:continue
    cyc,off=offsets(pairs.t.to_numpy(),phase=shift)
    sel=np.flatnonzero(abs(off)<=H)
    if len(sel)<len(Z):continue
    sel=sel[np.argsort(abs(off[sel]))]
    idx=np.unique(cyc[sel],return_index=True)[1]
    if len(idx)>=len(Z):trials.append(np.median(pairs.ratio.to_numpy()[sel[idx]]))
print('Shifted primary clocks at least as deep',sum(np.array(trials)<=Z.ratio.median()),'of',len(trials))
