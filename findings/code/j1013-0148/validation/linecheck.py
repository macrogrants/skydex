"""Run after validate.py with the same folder argument. Local flux comparisons at DESI positions."""
import csv,sys
from pathlib import Path
import numpy as np
base=Path(sys.argv[1])
def read(p):
    with open(p) as f:return list(csv.DictReader(f))
rows=read(base/'spectra.csv')
refit={(r['member'],r['filename']):r for r in read('qa.csv')}
out=[]
for m,z in zip('ABC',[1.50705007593,1.51034518986,1.5149099492]):
    data=[r for r in rows if r['member']==m and int(r['used'])]
    y=np.array([float(refit[(m,r['file'])]['refit_flux_uJy']) for r in data])
    u,b,s=np.array([[float(r[k]) for r in data] for k in ('um','width_um','adopted_scale_uJy')])
    def summarize(ix):
        if not np.any(ix):return np.nan,np.nan
        a=s[ix]**-2
        return np.average(y[ix],weights=a),a.sum()**-.5
    for l,t in [('OIII',.500824),('Ha',.656461)]:
        w=t*(1+z)
        d=(u-w)/b
        core=np.abs(d)<=.5
        blue=(d>-3.5)&(d<-1.5)
        red=(d>1.5)&(d<3.5)
        a,h=summarize(core)
        k,mk=summarize(blue)
        j,mj=summarize(red)
        val=a-(k+j)/2.
        err=np.sqrt(h*h+(mk*mk+mj*mj)/4)
        out.append(dict(member=m,line=l,predicted_um=round(w,6),n_core=core.sum(),n_blue=blue.sum(),n_red=red.sum(),contrast_uJy=round(val,2),formal_noise_uJy=round(err,2),score=round(val/err,3)))
with open('linecheck.csv','w') as f:
    wr=csv.DictWriter(f,fieldnames=out[0]);wr.writeheader();wr.writerows(out)
