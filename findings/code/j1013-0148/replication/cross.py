"""Test for a redshift match to SDSS QSO template 29 in two low-quality 2QZ spectra."""
import csv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from astropy.io import fits
from scipy.signal import find_peaks
import matplotlib.pyplot as plt
x,h=fits.getdata("qso.fit",header=True)
rest=10**(h['COEFF0']+h['COEFF1']*np.arange(x.shape[1]))
base=gaussian_filter1d(x[0].astype(float),95)
template=gaussian_filter1d(x[0]/np.maximum(base,.1)-1,4)
Z=np.arange(.3,3.501,.001)
z0=1.51034519
target=np.abs(Z-z0)<=1500*(1+z0)/299792.458
def read(e,mode):
    d,h=fits.getdata('J101339.3-014839'+e+'.fits.gz',header=True)
    w=h['CRVAL1']+(np.arange(len(d))+1-h['CRPIX1'])*h['CD1_1']
    good=(w>3750)&(w<7400)&(d>-190)
    for l,r in [(5550,5600),(5870,5910),(6270,6325),(6345,6385),(6850,6920),(7160,7340)]:
        good&=~((w>l)&(w<r))
    for name,l,r in [('no C IV',3750,4080),('no C III]',4580,5000),('no Mg II',6760,7400)]:
        if mode==name:good&=~((w>l)&(w<r))
    sig={'narrow':55,'broad':175}.get(mode,100)/h['CD1_1']
    def smooth(v):return gaussian_filter1d(v.astype(float)*good,sig,axis=-1)/np.maximum(gaussian_filter1d(good.astype(float),sig),.001)
    y=d-smooth(d)
    y=np.clip(y[good]/(1.4826*np.median(abs(y[good]))),-3.5,3.5)
    t=np.interp(w[None,:]/(1+Z[:,None]),rest,template)
    t=(t-smooth(t))[:,good]
    t/=np.linalg.norm(t,axis=1)[:,None]
    return t,y
def peaks(score):return sorted(find_peaks(score,distance=35)[0],key=lambda i:-score[i])
fig,axes=plt.subplots(3,1,sharex=True,figsize=(9.6,5.8))
out=[]
for mode in ['baseline','narrow','broad','no C IV','no C III]','no Mg II']:
    a,b=[read(e,mode) for e in 'ab']
    sa,sb=[t@y for t,y in (a,b)]
    for k,(label,s) in enumerate(zip(['Jan 2000','May 2000','Joint'],[sa,sb,(sa+sb)/np.sqrt(2)])):
        zbest=Z[s.argmax()]
        q=s[target].max()
        out.append([mode,label,round(zbest,3),round(s.max(),3),round(Z[target][s[target].argmax()],3),round(q,3),sum(s[i]>q+1e-6 for i in peaks(s))])
        if mode=='baseline':
            ax=axes[k]
            ax.plot(Z,s,c='#205376',lw=.87)
            ax.axvspan(Z[target].min(),Z[target].max(),color='#bd5124',alpha=.5)
            ax.axhline(0,color='#919999',lw=.5)
            ax.set_ylabel(label)
            ax.set_title(f"Highest score at z = {zbest:.3f}",fontsize=10,loc='left')
            ax.spines[['top','right']].set_visible(False)
            print(label,'leading peaks',[(round(float(Z[i]),3),round(float(s[i]),2)) for i in peaks(s)[:6]])
    if mode=='baseline':
        rng=np.random.default_rng(7492)
        scores=[]
        for t,y in [a,b]:
            shifts=rng.integers(30,len(y)-30,size=1000)
            controls=np.stack([np.roll(y,j) for j in shifts])
            scores.append(t@controls.T)
        ctrl=sum(scores)/np.sqrt(2)
        print("Joint shifted controls with equal or higher score in target window, full scan and number of controls",
              sum(ctrl[target].max(axis=0)>=q),sum(ctrl.max(axis=0)>=s.max()),ctrl.shape[1])
with open("scores.csv","w",newline="") as f:
    wr=csv.writer(f)
    wr.writerow(['mode','spectrum','z_highest','max_score','z_peak_in_DESI_window','score_in_DESI_window','higher_peaks_at_least_0.035_apart'])
    wr.writerows(out)
axes[-1].set_xlabel("Trial template redshift")
fig.suptitle("2dF spectra of B   •   Orange marks ±1,500 km/s around DESI B",weight="bold")
fig.tight_layout()
fig.savefig("scores.png",dpi=140)
