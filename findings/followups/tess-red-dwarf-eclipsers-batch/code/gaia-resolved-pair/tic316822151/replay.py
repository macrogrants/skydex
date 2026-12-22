"""TIC 316822151. Reproduce the reported measurements offline with the three CSVs."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from astropy.coordinates import SkyCoord,get_body_barycentric
from astropy.constants import c
from astropy.time import Time
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download=False
HERE=Path(__file__).resolve().parent
# Compare with the archived normalized tables. New survey releases may change file contents.
TABLES={'gaia.csv': '501ff9cc2f511014703a0139e50efe95e5ee4460bb506952320f1ee4adc4b6a3', 'ztf.csv': 'e34b8d8aeade2511d5a256224f2f1298fc4015eb0f4e082905a49b0dbcb1a8e7', 'tess.csv': '07a457236cdbbffc3e1bcbbeb4970ac1f12bbafeb19cf99107fcb897557f1323'}
for name,digest in TABLES.items():
    if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
        print('Changed input. Check provenance before comparing:',name)
P,E,secondary=5.02091,2459392.3229,.921
def offset(t,phase=0):
    return ((t-E-P*phase+P/2)%P-P/2)*24
def spread(x):
    return np.nanpercentile(x,[0,50,100]).round(5)
A=SkyCoord(275.2027210249088,37.989799475668505,unit='deg')
B=SkyCoord(275.2024873066196,37.99024983821154,unit='deg')
pa=A.position_angle(B).rad
print('DR3 A to B separation arcsec and position angle deg:',A.separation(B).arcsec,np.rad2deg(pa))
g=pd.read_csv(HERE/'gaia.csv',dtype={'transit_id':str,'source_id':str})
assert g.transit_id.is_unique
g['t']=Time(g.g_obs_time.to_numpy(),2455197.5,format='jd',scale='tcb').tdb.jd
g['pri_h']=offset(g.t)
g['sec_h']=offset(g.t,secondary)
g['outside']=(abs(g.pri_h)>1.5)&(abs(g.sec_h)>1.5)
g['event']=(abs(g.pri_h)<=1.11/2)|(abs(g.sec_h)<=1.11/2)
a,b=[g[g.star==k].sort_values('t').reset_index(drop=True) for k in 'AB']
assert set(a.source_id)=={'2108199098270536832'} and set(b.source_id)=={'2108199098267928320'}
print('All G visits and control counts',[(len(f),int(f.outside.sum())) for f in [a,b]])
pairs=pd.merge_asof(a,b.rename(columns={'t':'tb'}),left_on='t',right_on='tb',direction='nearest',tolerance=1/86400,suffixes=('_A','_B')).dropna(subset=['tb']).copy()
assert pairs.transit_id_B.is_unique
pairs['dt_sec']=(pairs.tb-pairs.t)*86400
control=pairs.outside_A & pairs.outside_B
events=pairs.event_A
assert sum(events)==sum(a.event)==sum(b.event)
print('Matched visits, controls',len(pairs),int(control.sum()))
print(pairs[events][['transit_id_A','transit_id_B','t','pri_h_A','sec_h_A','dt_sec']].to_string(index=False,float_format=lambda f:f'{f:.9f}'))
gi=a.loc[a.g_flux.idxmin()]
gc=round((gi.t-E)/P)
assert gc==-409
idx=pairs.transit_id_A==gi.transit_id
for col in ['g_flux','sm_flux']:
    total=pairs[col+'_A']+pairs[col+'_B']
    baseline=total[control].median()
    v=total[idx].iloc[0]
    a0=a.loc[a.outside,col]
    b0=b.loc[b.outside,col]
    print('\n',col,'control A, B, pair [min,median,max]',spread(a0),spread(b0),spread(total[control]))
    print('Relative pair controls',spread(total[control]/baseline))
    print('Event A fraction, B fraction, pair fraction')
    print(np.column_stack((pairs[col+'_A'][events]/a0.median(),pairs[col+'_B'][events]/b0.median(),total[events]/baseline)).round(6))
    print('Primary pair sum, loss vs control median, gap BELOW faintest single A control',round(v,3),round(baseline-v,3),round(a0.min()-v,3))
    for w in [.555,1.,1.5,3.,6.]:
        far=(abs(pairs.pri_h_A)>w)&(abs(pairs.sec_h_A)>w)&(abs(pairs.pri_h_B)>w)&(abs(pairs.sec_h_B)>w)
        print('Exclusion half-width h, n paired, primary loss %',w,int(sum(far)),round(100*(1-v/total[far].median()),3))
for f in [a,b]:
    for i,r in f[f.event].iterrows():
        print('\n',r.star,r.transit_id,'G faintness rank, strips used, scan angle',int(f.g_flux.rank()[i]),r.g_n_obs,round(r.angle_deg,2))
        print('Photometric and processing flags',r.phot_ccd_proc_flags,r.ccd_proc_flags)
        close=abs((f.angle_deg-r.angle_deg+90)%180-90)
        direct=abs((f.angle_deg-r.angle_deg+180)%360-180)
        for name,m in [('all',f.outside),('axis10',f.outside&(close<=10)),('direction10',f.outside&(direct<=10)),('row',f.outside&(f.ccd_row==r.ccd_row)),('gate',f.outside&(f.gates==r.gates))]:
            if not m.any():continue
            def relative(cols):
                return r[cols].to_numpy(dtype=float)/f.loc[m,cols].median().to_numpy()
            print(name,int(m.sum()),'G SM SMcores',relative(['g_flux','sm_flux','smcore2','smcore4','smcore6']).round(4),
                  'AF2-8 & image cores [min,median,max]',*[spread(relative([p+str(j) for j in range(2,9)])) for p in ('af','core')])

# Independent blended data. Approximate mid-exposure BJD at Earth's center.
x=pd.read_csv(HERE/'ztf.csv')
x=x[(x.catflags==0)&(x.magerr<.05)].copy()
x=x[x.groupby('oid').flux_rel.transform('count')>=50].copy()
x['det_mag']=-2.5*np.log10(x.flux_rel)
x.det_mag-=x.groupby('oid').det_mag.transform('median')
utc=Time(x.t_mid_utc_mjd.to_numpy(),format='mjd',scale='utc')
s=SkyCoord(275.202721,37.9897995,unit='deg')
x['t']=utc.tdb.jd+(get_body_barycentric('earth',utc).dot(s.cartesian)/c).to_value(u.day)
x['pri_h']=offset(x.t)
x['sec_h']=offset(x.t,secondary)
x['outside']=(abs(x.pri_h)>1.5)&(abs(x.sec_h)>1.5)
for channel,f in x.groupby('filtercode'):
    for key,w in [('outside',f.outside),('primary',f.pri_h.abs()<.25),('secondary',f.sec_h.abs()<.25)]:
        data=f[w].groupby('mjd_day').det_mag.median()
        print('ZTF',channel,key,'nights',len(data),'night median delta mag',round(data.median(),4),'n above 0.12 mag',(data>.12).sum())
# Nominal DR3 A proper motion, no parallax correction. Do not treat catalog positions as flux-weighted image centroids.
east=x.east_arcsec-(x.t-2457388.5)*(-.002873948)/365.25
north=x.north_arcsec-(x.t-2457388.5)*.035835834/365.25
x['towards_B']=np.sin(pa)*east+np.cos(pa)*north
x['cross']=np.cos(pa)*east-np.sin(pa)*north
for days in [30,60,365]:
    rows=[]
    for i,r in x[abs(x.pri_h)<.25].iterrows():
        ref=x[(x.oid==r.oid)&(abs(x.t-r.t)<days)&x.outside]
        rows.append([r.mjd_day,r.towards_B-ref.towards_B.median(),r.cross-ref.cross.median()])
    v=pd.DataFrame(rows,columns=['day','towards_B','cross']).groupby('day').median()
    print('ZTF positional check ± days',days,'nights',len(v),'along [min,median,max] arcsec',spread(v.towards_B),'perpendicular',spread(v.cross))
z=x[abs(x.pri_h)<1.25].copy()
z['cycle']=np.rint((z.t-E)/P).astype(int)
def zfit(a,w=.54,shape=1.5):
    xp=a.pri_h.to_numpy()
    cs=a.cycle.to_numpy()/400
    dm=a.det_mag.to_numpy()
    gmask=a.filtercode.to_numpy()=='zg'
    def res(par):
        t0,trend,deg,der=par
        d=(xp-t0-trend*cs)/w
        return np.asarray(dm-np.where(gmask,deg,der)*np.clip(1.-d**2,0,1)**shape)
    r=min((least_squares(res,[0.,seed,.26,.24],loss='soft_l1',f_scale=.033,bounds=([-.2,-.4,.15,.15],[.2,.7,.40,.40])) for seed in [-.3,0.,.3,.6]),key=lambda r:r.cost)
    return np.r_[r.x,r.x[0]-409*r.x[1]/400]
print('ZTF samples and distinct primary cycles',len(z),z.cycle.nunique())
print('ZTF width, exponent, then offset h, drift h/400 cycles, g and r mag depths, projection h at -409')
zpred=[]
for w in [.45,.54,.65]:
 for k in [1.,1.5,2.]:
    params=zfit(z,w,k)
    zpred.append(60*params[-1])
    print(w,k,params)
print('ZTF projected centers, signed minutes against catalog [min,median,max]',spread(zpred))
print("omit one cycle at a time, projection min med max",np.percentile([zfit(z[z.cycle!=n])[-1] for n in z.cycle.unique()],[0,50,100]))
for subset in [z[z.filtercode=='zg'],z[z.filtercode=='zr']]:
 print(subset.filtercode.iloc[0],len(subset),"projected offset",zfit(subset)[-1])


# Hold the QLP timings fixed and vary the aperture, background, loss and extrapolation.
F=pd.read_csv(HERE/'tess.csv')
F['keep']=F.converged & F.depth.between(.08,.44)&(F.medabs<.04)& F.halfwidth_h.between(.30,.85)
qlp=F[F.background=='QLP_SAP']
assert qlp.keep.all() and not F[F.sector==80].keep.any()
F=F[F.background!='QLP_SAP']
print('TESS retained primary fits by sector and background')
print(F.groupby(['sector','background']).keep.agg(['sum','count']))
m,beta=np.polyfit(qlp.cycle,qlp.residual_h,1)
print('QLP-only cycles, offset of Gaia point from projected center min',len(qlp),(gi.pri_h-m*gc-beta)*60)
def project(table,omit=0):
    f=table[table.sector!=omit]
    if 26 not in f.sector.unique() and omit!=26:return
    x=f.cycle.to_numpy()
    y=f.residual_h.to_numpy()
    m,b=np.polyfit(x,y,1)
    for method in ['ols','soft_l1','sector_medians']:
        if method=='soft_l1':
            m,b=least_squares(lambda b:b[0]*x+b[1]-y,[m,b],loss='soft_l1',f_scale=1/60).x
        if method=='sector_medians':
            g=f.groupby('sector')[['cycle','residual_h']].median()
            m,b=np.polyfit(g.cycle,g.residual_h,1)
        proj=m*gc+b
        yield method,len(x),P+m/24,proj*60,(gi.pri_h-proj)*60
out=[]
for (radius,bg,loss),f in F[F.keep].groupby(['radius','background','loss']):
    # Hold the set of sectors fixed across all comparisons. A trial must retain at least four primaries per sector.
    if len(f.sector.unique())<3 or f.groupby('sector').size().min()<4:continue
    table=pd.concat([qlp,f],ignore_index=True)
    for omit in [0,26,40,53,54,74,79,81]:
        for row in project(table,omit):
            out.append([radius,bg,loss,omit,*row])
D=pd.DataFrame(out,columns=['radius','background','event_loss','omit','projection','n','period_d','center_min_vs_catalog','sample_min_vs_center'])

print('Gaia sample offset minutes relative to fitted TESS primary center, signed')
print(D.groupby(['omit','projection']).sample_min_vs_center.agg(['count','min','median','max']).round(2).to_string())
print('All timing variants, signed sample offset from projected center in minutes')
print(D.groupby('omit').sample_min_vs_center.agg(['count','min','median','max']).round(2).to_string())
print('Default')
print(D.query("radius==1.45 and background=='far_median' and event_loss=='soft_l1' and projection=='ols'").round(4).to_string(index=False))
