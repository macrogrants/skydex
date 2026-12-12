import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_galaxypairs"); import photlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
P=pd.read_parquet('work/muse_photoz/sample_photoz.parquet').set_index('sid')
df=pd.read_parquet('work/muse_galaxypairs/pairs_P21.parquet')
prim=df[(df.theta>=1.5)&(df.theta<=20)&(df.dzU<=2)&(df.rproj_kpc<=100)]
# dedupe map as in 03
mask=(P.z_phot>=0.06)&(P.z_phot<=0.49)&(P.m_f158<=21)&(P.ncol>=3)&(~P.is_outlier.fillna(False))
T=P[mask]
parent={}
def find(x):
    parent.setdefault(x,x)
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[max(ra,rb)]=min(ra,rb)
for a,b in zip(df[df.theta<0.5].sid_i,df[df.theta<0.5].sid_j): union(int(a),int(b))
rep={int(s):find(int(s)) for s in T.index.values}
prim=prim.copy(); prim['ri']=[rep[int(s)] for s in prim.sid_i]; prim['rj']=[rep[int(s)] for s in prim.sid_j]
prim=prim[prim.ri!=prim.rj].drop_duplicates(subset=['ri','rj'],keep='first')
SYS=pd.read_csv('work/muse_galaxypairs/systems_deduped.csv')
metafiles=[f for f in glob.glob('work/highz/cat/1084/meta_*.csv') if '1088' not in f]
meta=pd.concat([pd.read_csv(f,dtype={'visit':str}) for f in metafiles],ignore_index=True)
meta['mjd']=pd.to_datetime(meta.t_mean).map(lambda t:t.to_julian_date()-2400000.5)
def l3key(cell,filt,t0):
    m=meta[(meta.cell==cell)&(meta.filt==filt)]
    if not len(m): return None
    i=int(np.argmin(np.abs(m.mjd.values-t0))); return m.iloc[i].key.replace('/L4/','/L3/').replace('_cat.parquet','_coadd.asdf')
for si in [4,5,6,11,21,22,24,34]:
    mem=[int(x) for x in str(SYS.iloc[si].members).split(';')]
    sub=prim[(prim.ri.isin(mem))&(prim.rj.isin(mem))].sort_values('theta')
    r=sub.iloc[0]; a=P.loc[int(r.ri)]; b=P.loc[int(r.rj)]
    print(si,mem,'minpair',int(r.ri),int(r.rj),r.theta,a.cell,b.cell,flush=True)
    if a.cell!=b.cell: print(' DIFFCELL skip'); continue
    key=l3key(a.cell,'f158',float(a.t0_f158)); cx=float((a.x+b.x)/2); cy=float((a.y+b.y)/2)
    sep_px=float(np.hypot(a.x-b.x,a.y-b.y)); half=int(np.clip(sep_px/2+30,45,140))
    cut,x0,y0=photlib.cutout(key,cx,cy,half)
    fig,axes=plt.subplots(1,2,figsize=(8,4))
    for ax,filt in zip(axes,['f158','f106']):
        k=l3key(a.cell,filt,float(a.t0_f158))
        if k is None: ax.axis('off'); continue
        c2,xx,yy=photlib.cutout(k,cx,cy,half) if filt!='f158' else (cut,x0,y0)
        v=np.nanpercentile(c2,[1,99.5]); ax.imshow(c2,vmin=v[0],vmax=v[1],cmap='viridis',origin='lower')
        for rr,lab in [(a,int(r.ri)),(b,int(r.rj))]:
            ax.plot([float(rr.x)-xx],[float(rr.y)-yy],'r+',ms=11); ax.annotate(str(lab),(float(rr.x)-xx,float(rr.y)-yy),color='yellow',fontsize=7)
        ax.set_title(f'{filt} half{half}px',fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"ZOOM sys{si} minpair {int(r.ri)}-{int(r.rj)} theta {r.theta:.2f}as",fontsize=9)
    fig.tight_layout(); fig.savefig(f'work/muse_galaxypairs/stamps/zoom_sys{si:02d}.png',dpi=110); plt.close(fig)
    print(' saved zoom_sys%02d'%si,flush=True)
