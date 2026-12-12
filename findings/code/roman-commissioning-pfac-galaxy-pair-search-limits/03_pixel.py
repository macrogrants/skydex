import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_galaxypairs"); import photlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_galaxypairs/stamps",exist_ok=True)
P=pd.read_parquet('work/muse_photoz/sample_photoz.parquet')
mask=(P.z_phot>=0.06)&(P.z_phot<=0.49)&(P.m_f158<=21)&(P.ncol>=3)&(~P.is_outlier.fillna(False))
T=P[mask].reset_index(drop=True)
df=pd.read_parquet('work/muse_galaxypairs/pairs_P21.parquet')
# dedupe duplicates theta<0.5
tp=T.set_index('sid')
parent={}
def find(x):
    parent.setdefault(x,x)
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[max(ra,rb)]=min(ra,rb)
dups=df[df.theta<0.5]
for a,b in zip(dups.sid_i,dups.sid_j): union(int(a),int(b))
rep={}
for s in T.sid.values:
    r=find(int(s)); rep[int(s)]=r
# reps are group roots = min sid by construction above (union attaches max->min, but root may not be min if chain... acceptable representative)
prim=df[(df.theta>=1.5)&(df.theta<=20)&(df.dzU<=2)&(df.rproj_kpc<=100)].copy()
prim['ri']=[rep[int(s)] for s in prim.sid_i]; prim['rj']=[rep[int(s)] for s in prim.sid_j]
prim=prim[prim.ri!=prim.rj].drop_duplicates(subset=['ri','rj'],keep='first')
# systems
parent2={}
def find2(x):
    parent2.setdefault(x,x)
    while parent2[x]!=x: parent2[x]=parent2[parent2[x]]; x=parent2[x]
    return x
def union2(a,b):
    ra,rb=find2(a),find2(b)
    if ra!=rb: parent2[ra]=rb
for a,b in zip(prim.ri,prim.rj): union2(int(a),int(b))
systems={}
for s in set(prim.ri)|set(prim.rj): systems.setdefault(find2(int(s)),[]).append(int(s))
syslist=[]
for root,mem in systems.items():
    sub=prim[((prim.ri.isin(mem))&(prim.rj.isin(mem)))]
    syslist.append(dict(root=root,members=sorted(mem),min_theta=float(sub.theta.min()),n_edges=len(sub)))
syslist=sorted(syslist,key=lambda d:d['min_theta'])
print('deduped systems',len(syslist),'top40 min_theta max',syslist[39]['min_theta'] if len(syslist)>=40 else None)
pd.DataFrame([dict(root=s['root'],members=';'.join(map(str,s['members'])),min_theta=s['min_theta'],n_edges=s['n_edges']) for s in syslist]).to_csv('work/muse_galaxypairs/systems_deduped.csv',index=False)
SEL=syslist[:40]
# meta for L3 keys (1084 only: meta_*.csv in work/highz/cat/1084, exclude meta_1088)
metafiles=[f for f in glob.glob('work/highz/cat/1084/meta_*.csv') if '1088' not in f]
meta=pd.concat([pd.read_csv(f,dtype={'visit':str}) for f in metafiles],ignore_index=True)
meta['mjd']=pd.to_datetime(meta.t_mean).map(lambda t:t.to_julian_date()-2400000.5)
def l3key(cell,filt,t0):
    m=meta[(meta.cell==cell)&(meta.filt==filt)]
    if not len(m): return None,None
    i=int(np.argmin(np.abs(m.mjd.values-t0))) if np.isfinite(t0) else int(np.argmax(m.exptime.values))
    row=m.iloc[i]; key=row.key.replace('/L4/','/L3/').replace('_cat.parquet','_coadd.asdf')
    return key,row.visit
def ap_snr(stamp,cy,cx):
    # stamp coords cy,cx centre pixel; r5 ap, annulus 10-25 median bg, robust noise from annulus pixels
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]; rr=np.hypot(yy-cy,xx-cx)
    ann=(rr>10)&(rr<=25)
    if ann.sum()<20 or not np.isfinite(stamp[ann]).any(): return np.nan,np.nan
    bg=float(np.nanmedian(stamp[ann])); noise=float(1.4826*np.nanmedian(np.abs(stamp[ann]-bg)))
    apmask=rr<=5; ap=float(np.nansum(stamp[apmask]))
    snr=(ap-bg*apmask.sum())/(noise*np.sqrt(apmask.sum())) if noise>0 else np.nan
    # peak offset in 7x7
    sub=stamp[max(cy-3,0):cy+4,max(cx-3,0):cx+4]
    if np.isfinite(sub).any():
        iy,ix=np.unravel_index(np.nanargmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-3,0)-cy,ix+max(cx-3,0)-cx))
    else: off=np.nan
    return off,snr
rows=[]; panels=[]
for si,sy in enumerate(SEL):
    mem=sy['members']; mrows=[tp.loc[s] for s in mem]
    cells=[r.cell for r in mrows]; t0=float(mrows[0].t0_f158)
    sidstr='_'.join(map(str,mem))
    print(si,mem,'cells',cells,'minth',sy['min_theta'],flush=True)
    # quantitative per member: own-cell 61px stamp
    for r in mrows:
        key,visit=l3key(r.cell,'f158',float(r.t0_f158))
        rec=dict(sysidx=si,sid=int(r.name),ra=float(r.ra),dec=float(r.dec),cell=r.cell,x=float(r.x),y=float(r.y),m_f158=float(r.m_f158),z_phot=float(r.z_phot),l3key=key,visit=visit)
        if key:
            try:
                cut,x0,y0=photlib.cutout(key,float(r.x),float(r.y),30)
                cy,cx=cut.shape[0]//2,cut.shape[1]//2
                off,snr=ap_snr(cut,cy,cx); rec.update(peak_offset_px=off,aperture_snr_r5=snr,stamp_finite_frac=float(np.isfinite(cut).mean()))
                if si<6 or True: pass
            except Exception as e:
                rec.update(note=f'fetch fail {e}')
        rows.append(rec)
    # panel figure: per distinct cell, F158 combined (if same cell) or member stamps
    fig,axes=plt.subplots(1,2,figsize=(8,4))
    for ax,filt in zip(axes,['f158','f106']):
        # use first member cell for panel (members in other cells marked note)
        r0=mrows[0]; key,visit=l3key(r0.cell,filt,float(r0.t0_f158))
        if key is None: ax.set_title(f'{filt} no key'); ax.axis('off'); continue
        try:
            # half based on same-cell member pixel span
            same=[r for r in mrows if r.cell==r0.cell]
            xs=np.array([r.x for r in same]); ys=np.array([r.y for r in same])
            half=int(np.clip(max(xs.max()-xs.min(),ys.max()-ys.min())/2+25,45,150))
            cxm=float(xs.mean()); cym=float(ys.mean())
            cut,x0,y0=photlib.cutout(key,cxm,cym,half)
            v=np.nanpercentile(cut,[1,99.5]); ax.imshow(cut,vmin=v[0],vmax=v[1],cmap='viridis',origin='lower')
            for r in same:
                ax.plot([float(r.x)-x0],[float(r.y)-y0],'r+',ms=11)
                ax.annotate(str(int(r.name)),(float(r.x)-x0,float(r.y)-y0),color='yellow',fontsize=6)
            ax.set_title(f'{filt} cell {r0.cell} half{half}px',fontsize=8); ax.set_xticks([]); ax.set_yticks([])
        except Exception as e:
            ax.set_title(f'{filt} FAIL {e}'); ax.axis('off')
    fig.suptitle(f"sys{si} sids {mem} minth {sy['min_theta']:.2f}as cells {cells}",fontsize=8)
    fig.tight_layout(); fn=f'work/muse_galaxypairs/stamps/sys{si:02d}.png'; fig.savefig(fn,dpi=110); plt.close(fig)
    panels.append(fn)
Q=pd.DataFrame(rows); Q.to_csv('work/muse_galaxypairs/pixel_quant.csv',index=False)
print(Q.to_string(index=False))
print('panels',panels)
# montage 40 in 5x8 small
fig,axes=plt.subplots(5,8,figsize=(20,14)); axes=axes.ravel()
for ax,fn in zip(axes,panels):
    import matplotlib.image as mpimg
    ax.imshow(mpimg.imread(fn)); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(panels):]: ax.axis('off')
fig.tight_layout(); fig.savefig('work/muse_galaxypairs/pixel_montage40.png',dpi=100); plt.close(fig)
print('montage saved')
