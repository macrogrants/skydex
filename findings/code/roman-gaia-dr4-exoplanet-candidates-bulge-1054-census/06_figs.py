import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); W=os.path.join(ROOT,'work/muse_gaiadr4exobulge')
OUT=os.path.join(ROOT,'skydex/muse_gaiadr4exobulge'); os.makedirs(OUT,exist_ok=True)
fg=np.load(os.path.join(W,'tables/footprint_union.npz')); union=fg['union']; gra,gdec=fg['ra'],fg['dec']
box=pd.read_csv(os.path.join(W,'raw/exo_box_bulge_crosscheck.csv'),dtype={'source_id':str})
hosts=pd.read_csv(os.path.join(W,'tables/hosts_union.csv'),dtype={'source_id':str})
fig,ax=plt.subplots(figsize=(7,5.2))
# downsample union for display
u=union[::6,::6].astype(float)
ax.imshow(u,origin='lower',extent=[gra.min(),gra.max(),gdec.min(),gdec.max()],aspect='auto',cmap='viridis',alpha=0.85)
for _,r in box.iterrows():
    sid=str(r.source_id); isfoot = sid in set(hosts.source_id.astype(str)) if len(hosts) else False
    if isfoot: ax.plot(r.ra,r.dec,'*',ms=16,mfc='red',mec='white',zorder=5); lab='%s\n(in footprint, matched)'%r.gaia_candidate_id
    else: ax.plot(r.ra,r.dec,'x',ms=11,mec='yellow',mew=2,zorder=5); lab='%s\n(in box, no footprint coverage)'%r.gaia_candidate_id
    ax.annotate(lab,(r.ra,r.dec),fontsize=7,color='white',xytext=(4,4),textcoords='offset points',
                bbox=dict(boxstyle='round,pad=0.2',fc='black',alpha=0.55,ec='none'))
ax.set_xlabel('RA (deg)'); ax.set_ylabel('Dec (deg)'); ax.set_title('Gaia DR4 exoplanet candidates vs Roman bulge 1054 footprint\n3 in box (catalogue position), 1 in footprint union')
ax.set_xlim(264.3,269.6); ax.set_ylim(-31.6,-26.8)
fig.tight_layout(); p1=os.path.join(OUT,'fig_footprint.png'); fig.savefig(p1,dpi=150); plt.close(fig)
print(p1,os.path.getsize(p1))
# Fig2 zoom tile 14_30
h=hosts.iloc[0]; ra0,dec0=float(h.ra_prop),float(h.dec_prop)
tile=str(h.roman_tile); z=np.load(os.path.join(ROOT,'work/bulge2/tiles',tile+'.npz'))
ra,dec=z['ra'],z['dec']
dx=(ra-ra0)*np.cos(np.radians(dec0))*3600; dy=(dec-dec0)*3600
m=(np.abs(dx)<60)&(np.abs(dy)<60)
ref=z['ref_F213'] if 'ref_F213' in z.files else np.full(len(ra),np.nan)
fig,ax=plt.subplots(figsize=(6.5,5))
ax.scatter(dx[m&np.isfinite(ref)],dy[m&np.isfinite(ref)],s=5,c='steelblue',alpha=0.7,label='tile sources, finite ref_F213')
ax.scatter(dx[m&~np.isfinite(ref)],dy[m&~np.isfinite(ref)],s=9,c='orange',marker='s',alpha=0.8,label='tile sources, ref_F213 NaN')
ax.plot(0,0,'r+',ms=18,mew=2.5,label='Gaia-ASOI-00486 propagated position')
ax.add_patch(plt.Circle((0,0),1.0,color='red',fill=False,lw=1.5))
ax.annotate('matched Roman tile row\nsep 0.0096 arcsec, refs all NaN\n(G=11.22, saturated)',(0,0),xytext=(8,10),textcoords='offset points',fontsize=8,
            bbox=dict(boxstyle='round,pad=0.3',fc='white',alpha=0.85))
ax.annotate('no F146 LC entry within 10 arcsec\n(diagnostic) -> INSUFFICIENT-LC',(0,0),xytext=(-170,-52),textcoords='offset points',fontsize=8,
            bbox=dict(boxstyle='round,pad=0.3',fc='white',alpha=0.85))
ax.set_xlim(-60,60); ax.set_ylim(-60,60); ax.set_xlabel('offset RA*cos(dec) (arcsec)'); ax.set_ylabel('offset Dec (arcsec)')
ax.set_title('Zoom at the single in-footprint host (tile %s): saturated bright star'%tile)
ax.legend(fontsize=7,loc='upper right'); ax.set_aspect('equal')
fig.tight_layout(); p2=os.path.join(OUT,'fig_host_zoom.png'); fig.savefig(p2,dpi=150); plt.close(fig)
print(p2,os.path.getsize(p2))
