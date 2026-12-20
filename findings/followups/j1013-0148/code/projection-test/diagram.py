from astropy.cosmology import FlatLambdaCDM
from astropy.coordinates import SkyCoord
import matplotlib.pyplot as plt
import numpy as np,csv
def rows(f):return list(csv.DictReader(open(f+'.csv')))
stars={(r['mock'],r['tid']):r for r in rows('mock_members')}
target=[r for r in rows('mock_geometry') if r['target']=='1']
bg='#0b1626';white='#f4f8ff';sub='#b4c7de';green='#62e1c8';gold='#ffca78';violet='#c4b0ff'
fig=plt.figure(figsize=(10.8,6.2),facecolor=bg)
def txt(x,y,t,size=12,c=white,w='normal',align='left'):
 fig.text(x,y,t,ha=align,va='center',fontsize=size,color=c,weight=w)
txt(.045,.917,'A tight triangle can hide a distant third quasar',21,w='bold')
txt(.045,.84,'All three examples pass the same cuts on projected distance and redshift difference.',12,sub)
cosmo=FlatLambdaCDM(H0=70,Om0=.3)
for i,(head,col) in enumerate(zip(['J1013−0148','Simulated group 1','Simulated group 2'],[green,violet,gold])):
 center=.192+i*.309
 txt(center,.73,head,13,col,'bold','center')
 if i:
  m=target[i-1];a=[stars[m['mock'],k] for k in m['ids'].split()]
  z=float(m['mean_z']);proj=float(m['projected_max_kpc']);vel=float(m['dv_max']);depth=f"{float(m['true_max_Mpc']):.2f} Mpc"
  pair=f"Closest pair   {float(m['true_min_Mpc']):.2f} Mpc"
 else:
  a=rows('redshifts');z=np.mean([float(b['DESI_z']) for b in a]);proj=219.58;vel=938.41;depth='Unknown';pair='Host distances needed'
 pos=SkyCoord([float(r['ra']) for r in a],[float(r['dec']) for r in a],unit='deg')
 ctr=SkyCoord(pos.ra.deg.mean(),pos.dec.deg.mean(),unit='deg')
 x,y=[q.arcmin*cosmo.kpc_proper_per_arcmin(z).value for q in ctr.spherical_offsets_to(pos)]
 x-=(max(x)+min(x))/2;y-=(max(y)+min(y))/2
 ax=fig.add_axes([center-.112,.371,.224,.328],facecolor='#101f32')
 ax.axis('off');ax.set(xlim=(-157,157),ylim=(-142,142),aspect='equal')
 ax.fill(-x,y,color=col,alpha=.09)
 ax.plot(-x[[0,1,2,0]],y[[0,1,2,0]],color=col,lw=1.3,alpha=.7)
 ax.scatter(-x,y,c=col,s=104,edgecolor=bg,zorder=3)
 txt(center,.35,f'{proj:.0f} kpc projected   ·   {vel:,.0f} km/s',11,white,'normal','center')
 txt(center,.257,'Largest 3D separation',10,sub,'normal','center')
 txt(center,.188,depth,17,col,'bold','center')
 txt(center,.125,pair,10,sub,'normal','center')
txt(.5,.039,'DESI DR1   /   AbacusSummit dark v4.2, complete QSO mocks 0 and 1   /   Same projected scale in all panels',9,sub,'normal','center')
plt.savefig('projection.png',dpi=140)
