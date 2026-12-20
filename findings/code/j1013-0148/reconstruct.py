"""Approximate reconstruction of arXiv 2611.34350 section 2, before lens and visual exclusions.
Pass the original DESI QSO_cat_iron_cumulative_v0.fits as first argument.
Requirements: Python 3.11+, numpy, scipy, astropy. Results written to local directory.
"""
import sys, hashlib, csv
from astropy.io import fits
from astropy.cosmology import Planck18
import numpy as np
from scipy.spatial import cKDTree
with open(sys.argv[1],"rb") as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='a65604303cc29af8865db9193a23934b2540591b16c5afd2a4bea2d61464aef4'
d = fits.open(sys.argv[1])[1].data
labels = {39627745021400761:'A',39627745021400804:'B',39627745021400959:'C',39627745021400845:'D'}
main=(d["SURVEY"]=="main") & (d["PROGRAM"]=="dark")
score=d['TSNR2_QSO'].astype(float)
order=np.lexsort((-score,~main,d['TARGETID']))
order=order[(d['Z'][order]>=.8)&(d['Z'][order]<=3.6)]
ids=d['TARGETID'][order]
k=order[np.r_[True,ids[1:]!=ids[:-1]]]
print("Full, 0.8 to 3.6, unique",len(d),len(order),len(k))
k=k[(d['ZWARN'][k]==0)&(d['COADD_FIBERSTATUS'][k]==0)]
print("Quality",len(k))
ra,dec=np.deg2rad(d['TARGET_RA'][k]),np.deg2rad(d['TARGET_DEC'][k])
xyz=np.column_stack([np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)])
i,j=cKDTree(xyz).query_pairs(2*np.sin(np.deg2rad(1/3600)/2),output_type="ndarray").T
use=np.ones(len(k),bool)
use[np.where(score[k[i]]>=score[k[j]],j,i)]=False
print("1 arcsec duplicate candidates, remaining",len(i),sum(use))
z=d['Z'][k].astype(float)
print("Central redshift range",sum(use&(z>=1.2)&(z<=2.8)))
use&=(z>=1.1)&(z<=2.9)
k=k[use];xyz=xyz[use];z=z[use]
print("Buffered redshift range",len(k))
c=299792.458
bins=np.linspace(1.2,2.8,10001)
da=Planck18.angular_diameter_distance(bins).value
def pair(i,j):
    zm=(z[i]+z[j])/2
    dv=c*abs(z[i]-z[j])/(1+zm)
    rad=2*np.arcsin(np.linalg.norm(xyz[i]-xyz[j],axis=1)/2)
    rp=rad*np.interp(zm,bins,da)
    accept=(zm>=1.2)&(zm<=2.8)&(dv<=900)&(rp<=4)
    return rad*180/np.pi*3600,dv,rp,accept
members=np.flatnonzero(np.isin(d['TARGETID'][k],list(labels)))
with open("pair_check.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(['pair','id1','id2','z1','z2','theta_arcsec','dv_kms','proper_mpc_Planck18','pass'])
    for a in members:
        m=labels[d['TARGETID'][k[a]]]
        print(m,d['TILEID'][k[a]],score[k[a]],z[a],main[k[a]])
        for b in members:
            n=labels[d['TARGETID'][k[b]]]
            if n<=m: continue
            values=[u[0] for u in pair(np.array([a]),np.array([b]))]
            w.writerow([m+n,d['TARGETID'][k[a]],d['TARGETID'][k[b]],z[a],z[b],*values])
            print(m+n,*values)
tree=cKDTree(xyz)
counts=np.zeros(3,int)
links=[]
for x in range(0,len(k),40000):
    neighbors=tree.query_ball_point(xyz[x:x+40000],4.001/min(da))
    sizes=[len(u) for u in neighbors]
    i=np.repeat(np.arange(x,x+len(sizes)),sizes)
    j=np.concatenate(neighbors)
    ii=i<j;i=i[ii];j=j[ii]
    zm=(z[i]+z[j])/2
    sel=(zm>=1.2)&(zm<=2.8)&(c*abs(z[i]-z[j])<=900*(1+zm))
    i=i[sel];j=j[sel]
    theta,dv,rp,ok=pair(i,j)
    counts+=[np.sum(ok&(rp<=limit)) for limit in (2,2.5,4)]
    subset=ok & (np.isin(i,members)|np.isin(j,members))
    for a,b,sep,v in zip(i[subset],j[subset],rp[subset],dv[subset]):
        links.append([d['TARGETID'][k[a]],d['TARGETID'][k[b]],sep,v])
print("Unvetted pairs at limits of 2, 2.5 and 4 physical Mpc",counts)
print("Pairs incident to A, B, C or D",links)
with open('incident.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['id1','id2','proper_mpc_Planck18','dv_kms'])
    w.writerows(links)
