"""Python 3.11+, astropy, matplotlib. Optional argument = path to DESI DR1 QSO cumulative v0 FITS."""
import csv
import hashlib
import itertools
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
from astropy.cosmology import FlatLambdaCDM
from astropy.io import fits

root = Path(__file__).resolve().parent
def read(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))

rows = read('redshifts.csv')
ps = read('panstarrs_core.csv')
if len(sys.argv) == 2:
    with open(sys.argv[1], 'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest() == 'a65604303cc29af8865db9193a23934b2540591b16c5afd2a4bea2d61464aef4'
    with fits.open(sys.argv[1]) as hdul:
        d = hdul[1].data
        for r in rows:
            subset = d[d['TARGETID'] == int(r['targetid'])]
            def same(t):
                return all(abs(float(t[k])-float(r[j]))<1e-7 for k,j in [
                    ('TARGET_RA','ra'),('TARGET_DEC','dec'),('Z','DESI_z'),
                    ('ZERR','DESI_err'),('Z_QN','DESI_alt')])
            assert any(same(t) for t in subset)
    print('Verified three positions and pipeline estimates against DESI DR1.')

def coords(r):
    return SkyCoord(float(r['ra']),float(r['dec']),unit='deg')
cosmo = FlatLambdaCDM(H0=70, Om0=.3)
center = SkyCoord(sum(float(r['ra']) for r in rows)/3,
                  sum(float(r['dec']) for r in rows)/3, unit='deg')
def v(a,b,key):
    x,y = float(a[key]),float(b[key])
    return 299792.458*abs(x-y)/(1+(x+y)/2)

bg,fg,muted = '#101e31','#f3f8ff','#bbcee0'
colors = ['#6ee3d3','#ffca7c','#e7abff']
fig,ax = plt.subplots(figsize=(5.6,5.6),facecolor=bg)
ax.set_position([0,.235,1,.65])
ax.set_xlim(23,-23)
ax.set_ylim(-20,20)
ax.set_aspect('equal')
ax.axis('off')
fig.text(.06,.914,'J1013−0148   /   Candidate triplet',color=fg,fontsize=16,weight='bold')
fig.text(.06,.858,'DESI DR1   •   projected proper distances   •   N ↑   E ←',color=muted,fontsize=10)
pos = []
for r,p,c in zip(rows,ps,colors):
    assert p['label'].endswith(r['member'])
    offset = coords(r).separation(coords(p)).arcsec
    assert abs(offset-float(p['offset_arcsec']))<.001
    print(r['member'], 'PS1 offset', round(offset,4),'arcsec')
    x,y = [a.arcsec for a in center.spherical_offsets_to(coords(r))]
    pos.append((x,y))
    ax.scatter(x,y,s=350,c=c,zorder=4)
    ax.text(x,y,r['member'],color=bg,ha='center',va='center',weight='bold',fontsize=12,zorder=5)
    ax.text(x,y+(2.9 if y>0 else -2.9),f"z {float(r['DESI_z']):.5f}",ha='center',va='center',color=c,fontsize=10)
keys = ['DESI_z','Wu_z','DESI_alt']
vel = []
for i,j in itertools.combinations(range(3),2):
    a,b = rows[i],rows[j]
    angle = coords(a).separation(coords(b))
    d = angle.radian*cosmo.angular_diameter_distance((float(a['DESI_z'])+float(b['DESI_z']))/2).value*1000
    vel.append([v(a,b,k) for k in keys])
    print(a['member']+b['member'], round(angle.arcsec,3),'arcsec',round(d,3),'kpc',dict(zip(keys,vel[-1])))
    x,y = zip(pos[i],pos[j])
    ax.plot(x,y,color='#7497af',lw=1.4)
    ax.text(sum(x)/2,sum(y)/2,f'{d:.0f} kpc',ha='center',va='center',color=fg,fontsize=11,
            bbox={'facecolor':bg,'edgecolor':'none','pad':2})
fig.text(.06,.218,'Largest rest-frame difference by redshift estimate',fontsize=10,color=muted)
for x,label,values in zip([.06,.38,.707],['DESI','Wu & Shen','QuasarNET'],zip(*vel)):
    fig.text(x,.143,label,color=fg,fontsize=11,weight='bold')
    fig.text(x,.083,f'{max(values):,.0f} km/s',color=('#ffca7c' if max(values)>1500 else '#6ee3d3'),fontsize=11)
fig.savefig('triangle.png',dpi=165)
