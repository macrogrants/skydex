"""Rebuild with 'python lines.py path_to_directory_with_three_FITS'. Use 'python lines.py' to run on the retained arrays."""
import csv, hashlib, sys
from pathlib import Path
import numpy as np
from astropy.io import fits
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

C=299792.458
OII=np.array([3727.092,3729.875])
sigma=np.array([45,65,90,140,220,300])
def rows(file):
    with open(file) as f:return list(csv.DictReader(f))
def save(file,table):
    with open(file,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
def load(row,raw):
    key=row['member']
    file=Path(key+'.npz')
    if len(sys.argv)>1:
        src=Path(sys.argv[1])/raw['file']
        with open(src,'rb') as handle:assert hashlib.file_digest(handle,'sha256').hexdigest()==raw['sha256']
        with fits.open(src) as h:
            m=h['FIBERMAP'].data
            w=h['Z_WAVELENGTH'].data
            keep=(m['COADD_FIBERSTATUS']==0)&(m['OBJTYPE']=='TGT')
            reg=(w>9060)&(w<9600)
            f=h['Z_FLUX'].data[keep][:,reg]
            iv=h['Z_IVAR'].data[keep][:,reg]
            valid=(h['Z_MASK'].data[keep][:,reg]==0)&(iv>0)&np.isfinite(f)&np.isfinite(iv)
            f[~valid]=iv[~valid]=0
            np.savez_compressed(file,w=w[reg],f=f,v=iv,ids=m['TARGETID'][keep])
    n=np.load(file)
    j=np.where(n['ids']==int(row['targetid']))[0].item()
    return n['w'].astype(float),n['f'].astype(float),n['v'].astype(float),j

def templates(w,z,ratio):
    c=OII*(1+z)
    s=sigma[:,None]*c.mean()/C
    return np.exp(-0.5*((w-c[0])/s)**2)+ratio*np.exp(-0.5*((w-c[1])/s)**2)

def scan(w,f,v,z0,window=55,order=1,ratio=1.,limit=5000):
    dv=np.arange(-limit,limit+1,20)
    zs=(1+z0)*np.exp(dv/C)-1
    scores=np.full((len(zs),len(f),len(sigma)),np.nan)
    for n,z in enumerate(zs):
        cen=OII.mean()*(1+z)
        ix=np.searchsorted(w,[cen-window,cen+window])
        l=slice(*ix)
        x=w[l]
        good=(v[:,l]>0).sum(axis=1)>.75*len(x)
        if len(x)<2*window/.8-2:continue
        u=v[good,l]
        y=f[good,l]
        a=np.vstack([((x-cen)/window)**k for k in range(order+1)])
        t=templates(x,z,ratio)
        # Inverse variance weighted projection of data and templates off the local continuum
        normal=np.linalg.inv((a*u[:,None,:])@a.T)
        b=u@((t[:,None,:]*a).reshape(-1,len(x))).T
        b=b.reshape(len(u),len(sigma),order+1)
        resid=y-(((u*y)@a.T)[:,None,:]@normal@a)[:,0,:]
        numer=(u*resid)@t.T
        denom=u@(t*t).T-((b@normal)*b).sum(axis=2)
        scores[n,good,:]=numer/np.sqrt(denom)
    return dv,zs,scores

def peak(scores,zs,dv,j,limit):
    mask=abs(dv)<=limit
    ss=scores[mask]
    a,b=np.unravel_index(np.nanargmax(ss[:,j,:]),(len(ss),len(sigma)))
    return zs[mask][a],dv[mask][a],sigma[b],ss[a,j,b]

def fitted(w,f,v,z,speed):
    cen=OII.mean()*(1+z)
    use=abs(w-cen)<55
    x=w[use]
    wt=v[use]
    y=f[use]
    comp=np.exp(-.5*((x[None,:]-OII[:,None]*(1+z))/(cen*speed/C))**2)
    def design(t):
        a=np.vstack([np.ones_like(x),x-cen,t])
        inv=np.linalg.inv((a*wt)@a.T)
        beta=inv@a@(wt*y)
        return beta/np.sqrt(inv.diagonal()),beta@a
    _,model=design(comp.sum(axis=0))
    sn,_=design(comp)
    return x,y,wt,model,sn[2],sn[3]

summary=[];sensitivity=[]
fig,axes=plt.subplots(3,1,figsize=(9,7.7))
for ax,row,raw,color in zip(axes,rows('../redshifts.csv'),rows('inputs.csv'),['#1a6c72','#834a9a','#985116']):
    w,f,v,j=load(row,raw)
    z0=float(row['DESI_z'])
    key=row['member']
    dv,zs,scores=scan(w,f,v,z0)
    for lim in (1500,5000):
        z,d,s,score=peak(scores,zs,dv,j,lim)
        x,y,wt,model,blue,red=fitted(w,f[j],v[j],z,s)
        ss=scores[abs(dv)<=lim]
        ok=np.all(np.isfinite(ss),axis=(0,2));ok[j]=False
        high=ss[:,ok,:].max(axis=(0,2))
        low=-ss[:,ok,:].min(axis=(0,2))
        record=dict(member=key,scan_halfwidth_kms=lim,peak_z=round(z,6),shift_kms=d,sigma_kms=s,local_score=round(score,3),blue_component=round(blue,3),red_component=round(red,3),control_fibers=len(high),positive_ge=int(sum(high>=score)),negative_ge=int(sum(low>=score)),target_most_negative=round(ss[:,j,:].min(),3))
        print(record,flush=True)
        summary.append(record)
        if lim==1500:
            e=1/np.sqrt(np.maximum(wt,1e-12));keep=wt>0
            ax.errorbar(x[keep],y[keep],yerr=e[keep],fmt='.',color='#617689',alpha=.56,lw=.65,ms=4)
            ax.plot(x,model,color=color,lw=2)
            for l in OII*(1+z):ax.axvline(l,color=color,lw=1,ls='--')
            ext=np.median(e[keep])
            ax.set_ylim(model.min()-3*ext,model.max()+3*ext)
            ax.set_xlim(x.mean()-35,x.mean()+35)
            ax.set_title(f'{key}     z = {z:.5f} if [O II]     •     local score {score:.2f}     •     {sum(high>=score)} of {len(high)} control peaks as high',loc='left',fontsize=11,color=color)
            ax.spines[['top','right']].set_visible(False)
    for window,order,ratio in [(55,1,1),(35,1,1),(85,1,1),(55,2,1),(55,1,.7),(55,1,1.3)]:
        dv,zs,r=scan(w,f[[j]],v[[j]],z0,window,order,ratio,1500)
        z,d,s,score=peak(r,zs,dv,0,1500)
        sensitivity.append(dict(member=key,continuum_halfwidth_A=window,order=order,red_blue_ratio=ratio,peak_z=round(z,6),shift_kms=d,sigma_kms=s,local_score=round(score,3)))
save('scores.csv',summary)
save('sensitivity.csv',sensitivity)
fig.suptitle('Could these be oxygen lines in the quasar hosts?',x=.1,ha='left',fontsize=16,weight='bold')
fig.supylabel('Flux density  (10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹)',fontsize=11)
axes[-1].set_xlabel('Observed wavelength  (Å)')
fig.text(.1,.018,'DESI DR1  •  Best templates within ±1,500 km/s. Dashed lines mark trial centers. Error bars clipped for display.',fontsize=9)
fig.tight_layout(rect=[.02,.04,1,.99],h_pad=1.2)
fig.savefig('lines.png',dpi=140)
