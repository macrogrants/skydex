"""Red AllWISE sources (W2 S/N>=5 and W1-W2>=1.5 or W1 S/N<3) in the healpix-k5 (nest) pixels covered by
the Euclid DR1 Wide stage-A sources. Reads IRSA's AllWISE Parquet on AWS S3.
Usage: python wise_red.py <scanA_dir> <out.csv>"""
import sys, glob, numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.fs as fs, pyarrow.compute as pc
from astropy_healpix import HEALPix
import astropy.units as u
from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1], sys.argv[2]
d = pd.concat([pd.read_parquet(f, columns=['ra', 'dec']) for f in glob.glob(src + '/parts/*.parquet')])
hp = HEALPix(nside=32, order='nested')
pix = np.unique(hp.lonlat_to_healpix(d.ra.values*u.deg, d.dec.values*u.deg))
print('k5 pixels', len(pix), flush=True)
s3 = fs.S3FileSystem(anonymous=True, region='us-west-2', request_timeout=120)
R = 'nasa-irsa-wise/wise/allwise/catalogs/p3as_psd/healpix_k5/wise-allwise.parquet/'
C = ['designation', 'ra', 'dec', 'w1mpro', 'w1sigmpro', 'w1snr', 'w2mpro', 'w2sigmpro', 'w2snr', 'pmra', 'sigpmra', 'pmdec',
     'sigpmdec', 'cc_flags', 'ext_flg', 'ph_qual', 'nb']
def one(p):
    k0 = p // 1024
    t = pq.read_table(f'{R}healpix_k0={k0}/healpix_k5={p}/part0.snappy.parquet', columns=C, filesystem=s3).to_pandas()
    w1r = (t.w1snr < 3) | t.w1mpro.isna() | ((t.w1mpro - t.w2mpro) >= 1.5)
    return t[(t.w2snr >= 5) & w1r]
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, pix))
r = pd.concat(res, ignore_index=True); r.to_csv(out, index=False); print(len(r))
