"""Joshua Wicoff, Independent Researcher. AI-assisted archival test.
Python 3.11+, numpy, scipy, matplotlib, pandas, requests and astropy.
Run python verify.py [cache_directory]. Creates a figure and JSON in the
current directory. All original mission inputs come from MAST.
"""
import csv,hashlib,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.signal import medfilt
import requests
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

folder=Path(__file__).resolve().parent
cache=Path(sys.argv[1] if len(sys.argv)>1 else 'mast-cache')
cache.mkdir(exist_ok=True,parents=True)
files={}
for r in csv.DictReader((folder/'files.tsv').open(),delimiter='\t'):
    path=cache/r['file']
    if not path.exists():
        for n in range(4):
            try:
                response=requests.get(r['url'],timeout=120)
                response.raise_for_status()
                assert hashlib.sha256(response.content).hexdigest()==r['sha256']
                path.write_bytes(response.content)
                break
            except (requests.RequestException,AssertionError):
                if n==3: raise
                time.sleep(2**n)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=r['sha256']:
        raise RuntimeError('Verify input '+str(path))
    files[path.name]=path

# SOC 9.3 PA rule, KSCI-19081-003 section 6.2. Keep archive order.
# The public engineering LC labels supply the endpoints, including both.
wheel=pd.read_csv(files['ReactionWheelSpeeds.csv.gz'],comment='#',header=None,
                  usecols=[2,4,5,6,7]).to_numpy()
lc=wheel[:,0].astype(int)
filtered=medfilt(wheel[:,1:],(5,1))==0
m=np.zeros((2,lc.max()+1),bool)
for j,indices in enumerate(([0,1,2,3],[0,2,3])):
    mark=filtered[:,indices].any(axis=1)
    edges=np.where(np.diff(np.r_[False,mark,False]))[0].reshape(-1,2)
    for l,r in edges:
        if r-l>5: m[j,lc[l]:lc[r-1]+1]=True
report={'quarters':{}}
for name,f in files.items():
    if not(name.startswith('kplr008462852') and name.endswith('llc.fits')):continue
    h=fits.getheader(f)
    d=fits.getdata(f,1)
    q=h['QUARTER']
    assert h['KEPLERID']==8462852 and h['DATA_REL']==25
    flag=(d['SAP_QUALITY']&16)!=0
    prediction=m[int(q>13),d['CADENCENO']]
    report['quarters'][q]=[len(d),int(flag.sum()),int((flag!=prediction).sum())]
    if q==13: star=d
report['rows_flagged_mismatched']=np.sum(list(report['quarters'].values()),axis=0).tolist()
assert report['rows_flagged_mismatched']==[69778,1812,0]

pic=next(f for k,f in files.items() if k.endswith('targ.fits.gz'))
px=fits.getdata(pic,1)
ap=(fits.getdata(pic,2)&2)>0
tess=fits.getdata(next(f for k,f in files.items() if k.startswith('tess')),1)
for k,u in [('CADENCENO','CADENCENO'),('QUALITY','SAP_QUALITY')]:
    np.testing.assert_array_equal(px[k],star[u])
np.testing.assert_allclose(px['TIME'],star['TIME'],atol=1e-6,rtol=0,equal_nan=True)
bk=star['TIME']
center=3897.164-2*1355
x=bk-center
xt=tess['TIME']-1730.164
pdc=star['PDCSAP_FLUX'].astype(float)
tflux=tess['PDCSAP_FLUX'].astype(float)
sap=px['FLUX'][:,ap].sum(axis=1,dtype=float)
valid=np.isfinite(pdc+sap)&(px['RAW_CNTS'][:,ap]>=0).all(axis=1)
q=px['QUALITY']
nom=abs(x)<.431
lo,hi=star['CADENCENO'][nom][[0,-1]]
nomw=wheel[(lc>=lo)&(lc<=hi),4]
report['wheel4_samples_and_zeros']=[len(nomw),int((nomw==0).sum())]
report['quality']={int(v):int(n) for v,n in zip(*np.unique(q[nom],return_counts=True))}
# Lightkurve v2.6.0, src/lightkurve/utils.py. Apply masks to native quality.
default=1|2|4|8|32|256|16384|65536|1048576
hard=default|1024|128|8192|524288
keep=np.isin(q,[0,16])&valid
kt=(tess['QUALITY']==0)&np.isfinite(tflux)
masks={'strict':q==0,'default':(q&default)==0,'hard':(q&hard)==0,'restricted':keep}
def limits(t,width):
    # Include exact breakpoints and a point in every open cell. Counts on
    # slightly smaller/larger windows bound the minimum and maximum safely.
    a,b=1184.934,1188.394
    t=np.sort(t[np.isfinite(t)&(t>a-1)&(t<b+1)])
    def counts(h):
        events=np.r_[t-h,t+h]
        points=np.unique(np.r_[a,b,events[(events>a)&(events<b)]])
        nodes=np.r_[points,(points[1:]+points[:-1])/2]
        return np.sum(abs(nodes[:,None]-t)<h,axis=1)
    return [int(counts(width-1e-8).min()),int(counts(width+1e-8).max())]
report['mask_counts_nominal_and_core_range_and_full_range']={}
for label,good in masks.items():
    good=good&np.isfinite(pdc)
    report['mask_counts_nominal_and_core_range_and_full_range'][label]=[
        int((nom&good).sum()),limits(bk[good],.2),limits(bk[good],.431)]
def norm(t,f,k,l=.65,h=1.55):
    ok=k&np.isfinite(f)&(abs(t)>=l)&(abs(t)<=h)
    assert min(np.sum(ok&(t<0)),np.sum(ok&(t>0)))>=8
    coeff=np.linalg.lstsq(np.column_stack((t[ok],np.ones(ok.sum()))),f[ok],rcond=None)[0]
    return 100*(f/(coeff[0]*t+coeff[1])-1)
report['median_core_n_and_losses_percent']={}
for label,t,f,k in [('TESS',xt,tflux,kt),('aperture',x,sap,keep)]+[
        (label,x,pdc,good) for label,good in masks.items() if label!='strict']:
    core=k&(abs(t)<.2)&np.isfinite(f)
    report['median_core_n_and_losses_percent'][label]=[int(core.sum())]+[
        round(float(-np.median(norm(t,f,k,l,h)[core])),7) for l,h in [(.65,1.55),(.95,2.)]]

# Two illustrative controls. KIC 9774400 uses the NASA Exoplanet Archive
# cumulative KOI ephemeris (a false positive). KIC 8780968 uses the Villanova
# EB primary. Coefficients are from catalogues, not fits to the selected dip.
for k,P,t0,N,hours in [(9774400,10.818248422,137.17026,97,18.2848),
                       (8780968,5.2344872,171.660489,194,8.02760957)]:
    f=files[f'kplr{k:09d}-2012179063303_llc.fits']
    z=fits.getdata(f,1)
    np.testing.assert_array_equal(z['CADENCENO'],star['CADENCENO'])
    out=[]
    for j in range(6):
        u=(z['TIME']-t0-(N+j)*P)*24/hours
        v=z['SAP_FLUX'].astype(float)
        good=np.isfinite(v)&np.isfinite(z['PDCSAP_FLUX'])
        quality=z['SAP_QUALITY']
        base=good&((quality==0)|((quality==16)&(j==0)))&(abs(u)>=.75)&(abs(u)<=1.4)
        ref=np.mean([np.median(v[base&(u*s>0)]) for s in [-1,1]])
        cores=(quality==0) if j else ((quality==16)&(q==16)&(star['CADENCENO']>=52669)&(star['CADENCENO']<=52805))
        use=cores&good&(abs(u)<=.3)
        assert np.isfinite(ref) and use.sum()>=2
        out.append([int(use.sum()),int((use&nom).sum()),round(float(100*np.median(1-v[use]/ref)),6)])
    report[str(k)]={'channel':int(fits.getheader(f)['CHANNEL']),
            'n_shared42_SAP_loss_percent_by_cycle':out,
            'later_median_percent':float(np.median(np.array(out)[1:,2]))}
# Conservative span using fixed flanks outside every possible core.
left,right=1184.934,1188.394
witness=keep&(((bk>=left-.20)&(bk<=right+.20))|
            ((bk>=left-1.75)&(bk<=left-.55))|((bk>=right+.55)&(bk<=right+1.75)))
report['span_percent']={label:round(float(100*(1-flux[witness].min()/flux[witness].max())),7)
            for label,flux in [('PDCSAP',pdc),('aperture',sap)]}
report['union_with_flanks']=int(witness.sum())
res=json.dumps(report,indent=2,sort_keys=True,allow_nan=False)
Path('check.json').write_text(res+'\n')
print(res)
# Show all retained exposures near each event. The lower panel is in LC numbers.
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#adb8c5','text.color':'#152a46','axes.labelcolor':'#152a46'})
fig,(a,b)=plt.subplots(2,1,figsize=(9.1,6.6),gridspec_kw={'height_ratios':[2.15,1]})
fig.subplots_adjust(left=.122,bottom=.11,right=.97,top=.88,hspace=.66)
fig.text(.04,.94,'Tabby’s Star  /  Testing a 1,355-day repeat in Kepler Q13',fontsize=15,weight='bold')
a.axvspan(-.431*24,.431*24,color='#f1f3f7')
a.axhline(0,color='#b6c3cf',lw=.8)
for t,f,k,label,color,size in [(xt,tflux,kt,'TESS 2019','#b94618',5),(x,pdc,keep,'Kepler 2012','#006b89',20)]:
    good=k&(abs(t)<1.)
    a.scatter(t[good]*24,norm(t,f,k)[good],s=size,c=color,alpha=.8,lw=0,label=label)
a.set(xlabel='Hours from observed or predicted center',ylabel='Flux change (%)',xlim=(-24,24),xticks=np.arange(-24,25,6))
a.legend(loc='lower left',frameon=False,markerscale=1.4)
b.axvspan(lo-.5,hi+.5,color='#e8edf4')
v=(lc>=52650)&(lc<52830)
b.scatter(lc[v],wheel[v,4],c='#006b89',s=6,linewidth=0)
b.set(ylabel='Wheel 4 (rpm)',xlabel='Kepler long cadence',xlim=(52650,52830))
b.text(.66,.12,'42 midpoints in 20.69 h',ha='center',transform=b.transAxes,fontsize=10)
b.ticklabel_format(useOffset=False)
fig.savefig('comparison.png',dpi=150)
