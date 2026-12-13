"""Stage A: stream the Euclid DR1 MER Wide-Survey HATS catalogue (IRSA, AWS S3 open data) and keep
loose late-T/Y colour candidates. Reads only the columns below; nothing else is downloaded.

Stage-A cut (fixed in PREREGISTRATION.md before any candidate was looked at):
  J_E S/N >= 8 (templfit), 16 <= J_E <= 25, H_E S/N >= 3,
  J_E - H_E <= 0.0, Y_E - J_E <= 1.2,
  vis_det == 0  or  I_E(PSF) - J_E >= 2.5
Also accumulates, for every source, a 2-D histogram of J_E vs J S/N (depth measurement).

Usage: python scan_hats.py <outdir> [nthreads]
"""
import sys, os, time, json, numpy as np, pandas as pd
import pyarrow.fs as fs, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = ('nasa-irsa-euclid-dr1/contributed/dr1/hats/reformatted_catalogs/mer_catalogue_wide_survey/'
        'euclid_dr1_reformatted_catalogs_mer_catalogue_wide_survey-hats/dataset/')
COLS = ['object_id', 'ra', 'dec', 'tileid', 'vis_det', 'flux_vis_psf', 'fluxerr_vis_psf',
        'flux_y_templfit', 'fluxerr_y_templfit', 'flux_j_templfit', 'fluxerr_j_templfit',
        'flux_h_templfit', 'fluxerr_h_templfit',
        'flux_y_2fwhm_aper', 'fluxerr_y_2fwhm_aper', 'flux_j_2fwhm_aper', 'fluxerr_j_2fwhm_aper',
        'flux_h_2fwhm_aper', 'fluxerr_h_2fwhm_aper',
        'spurious_prob', 'mumax_minus_mag', 'flag_y', 'flag_j', 'flag_h', 'has_spectrum']
MBINS = np.arange(16, 27.01, 0.1); SBINS = np.array([0, 3, 4, 5, 6, 8, 10, 15, 20, 1e9])

def stage_a(d):
    fj, ej = d.flux_j_templfit, d.fluxerr_j_templfit
    fh, eh, fy = d.flux_h_templfit, d.fluxerr_h_templfit, d.flux_y_templfit
    fv = d.flux_vis_psf
    jmag = 23.9 - 2.5*np.log10(fj.clip(lower=1e-9))
    m = (fj > 8*ej) & (jmag >= 16) & (jmag <= 25) & (fh > 3*eh) & (fh <= fj) & (fy >= 10**(-0.4*1.2)*fj)
    m &= (d.vis_det == 0) | (fv.fillna(0) <= 10**(-0.4*2.5)*fj)
    return m.fillna(False)

def one(path, s3, outdir):
    out = os.path.join(outdir, 'parts', path.replace('/', '_') + '.parquet')
    if os.path.exists(out):
        return path, -1, None
    for attempt in range(4):
        try:
            tb = pq.read_table(ROOT + path, columns=COLS, filesystem=s3)
            break
        except Exception as e:
            if attempt == 3: raise
            time.sleep(10*(attempt+1))
    d = tb.to_pandas()
    fj, ej = d.flux_j_templfit.values, d.fluxerr_j_templfit.values
    ok = np.isfinite(fj) & np.isfinite(ej) & (fj > 0) & (ej > 0)
    h, _, _ = np.histogram2d(23.9-2.5*np.log10(fj[ok]), fj[ok]/ej[ok], bins=[MBINS, SBINS])
    sel = d[stage_a(d)]
    sel.to_parquet(out + '.tmp'); os.replace(out + '.tmp', out)
    np.save(out.replace('.parquet', '_hist.npy'), h)
    return path, len(d), len(sel)

def main():
    outdir = sys.argv[1]; nth = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    os.makedirs(os.path.join(outdir, 'parts'), exist_ok=True)
    pi = pd.read_csv(os.path.join(os.path.dirname(__file__), 'hats_partition_info.csv'))
    paths = [f'Norder={r.Norder}/Dir={r.Dir}/Npix={r.Npix}/part0.snappy.parquet' for r in pi.itertuples()]
    s3 = fs.S3FileSystem(anonymous=True, region='us-east-1', connect_timeout=30, request_timeout=120)
    t0 = time.time(); n = ntot = nsel = 0
    with ThreadPoolExecutor(nth) as ex:
        futs = {ex.submit(one, p, s3, outdir): p for p in paths}
        for f in as_completed(futs):
            try:
                p, nr, ns = f.result()
            except Exception as e:
                print('FAIL', futs[f], repr(e)[:200], flush=True); continue
            n += 1
            if nr > 0: ntot += nr; nsel += ns
            if n % 20 == 0 or n == len(paths):
                print(f'{n}/{len(paths)} partitions, {ntot:,} rows read, {nsel:,} kept, {time.time()-t0:.0f}s', flush=True)

if __name__ == '__main__':
    main()
