import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
# Verify gaia4nss exo cache (read-only), footprint grid, and build own Roman
# tile-master sample from work/bulge2/tiles (read-only). No Gaia matching here.
import glob, hashlib, json, re
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); W=os.path.join(ROOT,'work/muse_gaiadr4exobulge')
os.makedirs(os.path.join(W,'tables'),exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
exo_p=os.path.join(ROOT,'work/muse_gaia4nss/raw/exo_joined_all.csv')
exo=pd.read_csv(exo_p, dtype={'source_id':str})
info={'exo_cache_path':exo_p,'exo_cache_sha256':sha(exo_p),'exo_rows':int(len(exo)),
      'exo_cols':list(exo.columns),'exo_source_id_unique':int(exo.source_id.nunique()),
      'exo_ra_finite':int(np.isfinite(pd.to_numeric(exo.ra,errors='coerce')).sum())}
print(json.dumps(info,indent=1),flush=True)
fg=np.load(os.path.join(ROOT,'work/bulge2/footprint_grid.npz'))
layers=[k for k in fg.files if k not in ('ra','dec')]
union=np.zeros_like(fg[layers[0]],dtype=bool)
for k in layers: union |= (fg[k]>0)
info['footprint_grid']={'ra_min':float(fg['ra'].min()),'ra_max':float(fg['ra'].max()),
 'dec_min':float(fg['dec'].min()),'dec_max':float(fg['dec'].max()),
 'n_cells_total':int(union.size),'n_cells_union_gt0':int(union.sum()),'layers':layers}
np.savez(os.path.join(W,'tables/footprint_union.npz'), ra=fg['ra'], dec=fg['dec'], union=union)
print('footprint',info['footprint_grid'],flush=True)
# Roman tile sample
files=sorted(p for p in glob.glob(os.path.join(ROOT,'work/bulge2/tiles/*.npz'))
             if re.fullmatch(r'[0-9]+_[0-9]+\.npz', os.path.basename(p)))
parts=[]; tot=0; miss={}
print('tiles files=%d'%len(files),flush=True)
for i,p in enumerate(files):
    tile=os.path.basename(p)[:-4]; z=np.load(p); n=int(z['n'])
    d=pd.DataFrame({'ra':z['ra'].astype(np.float64),'dec':z['dec'].astype(np.float64),'tile':tile})
    for k in ['ref_F213','ref_F184','ref_F062']:
        d[k]=z[k].astype(np.float32) if k in z.files else np.full(n,np.nan,np.float32)
        if k not in z.files: miss[k]=miss.get(k,0)+1
    for k in ['nn_d','crowd05']:
        d[k]=z[k].astype(np.float32) if k in z.files else np.full(n,np.nan,np.float32)
    # F146/F087 refs present only in some tiles/keys
    for k in ['ref_F146','ref_F087']:
        d[k]=z[k].astype(np.float32) if k in z.files else np.full(n,np.nan,np.float32)
        if k not in z.files: miss[k]=miss.get(k,0)+1
    parts.append(d); tot+=n
    if (i+1)%200==0: print(' tiles %d rows %d'%(i+1,tot),flush=True)
R=pd.concat(parts,ignore_index=True); del parts
out=os.path.join(W,'tables/roman_tiles_sample.parquet'); R.to_parquet(out,index=False)
info['roman_sample']={'n_rows':int(len(R)),'n_tiles':len(files),'missing_key_tiles':miss,
 'ra_min':float(R.ra.min()),'ra_max':float(R.ra.max()),'dec_min':float(R.dec.min()),'dec_max':float(R.dec.max()),
 'n_refF213_finite':int(np.isfinite(R.ref_F213).sum()),'parquet':out,'parquet_sha256':sha(out)}
print(json.dumps(info['roman_sample'],indent=1),flush=True)
json.dump(info,open(os.path.join(W,'tables/prepare_summary.json'),'w'),indent=1)
print('DONE 01',flush=True)
