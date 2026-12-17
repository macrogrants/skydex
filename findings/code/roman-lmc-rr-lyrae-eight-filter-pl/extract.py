"""Forced position match of target list against Roman per-exposure PSF catalogs (L4 *_wfi##_f###_cat.parquet)."""
import sys, re, numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.fs as pfs, concurrent.futures as cf, threading
from scipy.spatial import cKDTree
idx=pd.read_parquet(sys.argv[1]); tg=pd.read_parquet(sys.argv[2]); out=sys.argv[3]
sel=sys.argv[4] if len(sys.argv)>4 else None
if sel: idx=idx.query(sel)
ra0,de0=tg.ra.mean(),tg.dec.mean(); cd=np.cos(np.radians(de0))
T=np.c_[(tg.ra.values-ra0)*cd*3600,(tg.dec.values-de0)*3600]; tree=cKDTree(T)
loc=threading.local()
def fs():
    if not hasattr(loc,'fs'): loc.fs=pfs.S3FileSystem(anonymous=True, region='us-east-1')
    return loc.fs
COLS=['ra_psf','dec_psf','psf_flux','psf_flux_err','psf_flags','psf_gof','nn_distance']
def one(key):
    for attempt in range(3):
        try:
            f=pq.ParquetFile('stpubdata/'+key, filesystem=fs()); md={k.decode():v.decode('utf-8','replace') for k,v in (f.schema_arrow.metadata or {}).items() if not k.startswith(b'table_meta')}
            poly=np.array(md['roman.meta.wcsinfo.s_region'].split()[2:],float).reshape(-1,2)
            inb=(tg.ra.values>poly[:,0].min())&(tg.ra.values<poly[:,0].max())&(tg.dec.values>poly[:,1].min())&(tg.dec.values<poly[:,1].max())
            meta=dict(key=key,start=md['roman.meta.exposure.start_time'],exptime=float(md['roman.meta.exposure.exposure_time']),filt=md['roman.meta.instrument.optical_element'],det=md['roman.meta.instrument.detector'],conv=md.get('roman.meta.photometry.conversion_megajanskys'),ntg=int(inb.sum()))
            if inb.sum()==0: return meta,None
            c=f.read(columns=COLS).to_pandas()
            c=c[np.isfinite(c.ra_psf)&np.isfinite(c.psf_flux)]
            C=np.c_[(c.ra_psf.values-ra0)*cd*3600,(c.dec_psf.values-de0)*3600]
            d,i=tree.query(C,distance_upper_bound=0.6)
            ok=np.isfinite(d)
            dx=T[i[ok],0]-C[ok,0]; dy=T[i[ok],1]-C[ok,1]
            sx=sy=0.0
            if ok.sum()>15:
                H,xe,ye=np.histogram2d(dx,dy,bins=30,range=[[-0.6,0.6],[-0.6,0.6]]); k=np.unravel_index(np.argmax(H),H.shape)
                sx=(xe[k[0]]+xe[k[0]+1])/2; sy=(ye[k[1]]+ye[k[1]+1])/2
                w=(abs(dx-sx)<0.06)&(abs(dy-sy)<0.06)
                if w.sum()>5: sx,sy=np.median(dx[w]),np.median(dy[w])
            meta.update(sx=sx,sy=sy)
            d,i=tree.query(C+[sx,sy],distance_upper_bound=0.1); ok=np.isfinite(d)
            r=c[ok].assign(tidx=i[ok],dist=d[ok]).sort_values('dist').drop_duplicates('tidx')
            r=r.assign(source_id=tg.source_id.values[r.tidx.values],key=key)
            meta['nmatch']=len(r)
            return meta,r[['source_id','key','psf_flux','psf_flux_err','psf_flags','psf_gof','nn_distance','dist']]
        except Exception as e: err=e
    return dict(key=key,err=str(err)[:200]),None
metas=[];rows=[]
with cf.ThreadPoolExecutor(24) as ex:
    for n,(m,r) in enumerate(ex.map(one, idx.key)):
        metas.append(m)
        if r is not None: rows.append(r)
        if n%500==0: print(n,len(idx),flush=True)
pd.DataFrame(metas).to_parquet(out+'_meta.parquet'); pd.concat(rows).to_parquet(out+'_phot.parquet')
print('done',len(metas),sum(len(r) for r in rows))
