"""Download the Hubble visit mosaics and JWST mosaics from MAST.

usage: python3 fetch.py n3621|n7250 DATA_DIR      (about 10 GB each)
"""
import os, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

BASE = 'https://mast.stsci.edu/api/v0.1/Download/file?uri='
FILES = {
    'n3621': ['hst_9492_08_acs_wfc_f814w_j8d708_drc.fits', 'hst_9492_08_acs_wfc_f555w_j8d708_drc.fits',
              'hst_9492_07_acs_wfc_f814w_j8d707_drc.fits', 'hst_9492_07_acs_wfc_f555w_j8d707_drc.fits']
             + ['hst_17189_%s_acs_wfc_f814w_jez2%s_drc.fits' % (v, v) for v in
                ('xl', 'xp', 'xk', 'xo', 'xn', 'lu', 'xr', 'xs', 'xi', 'xj')],
    'n7250': ['hst_12880_95_wfc3_uvis_f814w_ic1395_drc.fits', 'hst_12880_99_wfc3_uvis_f814w_ic1399_drc.fits',
              'hst_12880_0d_wfc3_uvis_f814w_ic130d_drc.fits', 'hst_14149_03_wfc3_uvis_f814w_icuq03_drc.fits',
              'hst_17079_23_acs_wfc_f814w_jeyr23_drc.fits', 'hst_17079_24_acs_wfc_f814w_jeyr24_drc.fits',
              'hst_17079_25_acs_wfc_f814w_jeyr25_drc.fits', 'hst_17079_26_acs_wfc_f814w_jeyr26_drc.fits']
             + ['hst_12880_%s_wfc3_uvis_f350lp_%s_drc.fits' % (v, 'ic13' + v) for v in
                ('94', '95', '96', '97', '98', '99', '0a', '0b', '0c', '0d', '0e')]
             + ['hst_12880_%s_wfc3_uvis_f555w_%s_drc.fits' % (v, 'ic13' + v) for v in ('94', '0c')]
             + ['hst_12880_%s_wfc3_ir_f160w_%s_drz.fits' % (v, 'ic13' + v) for v in ('0a', '0b', '0e')]
             + ['jw01995-o014_t014_nircam_clear-%s_i2d.fits' % b for b in ('f115w', 'f444w')],
}
FILES['n3621'] += (['jw05398-c1127_t000_nircam_clear-%s_i2d.fits' % b for b in ('f115w', 'f200w', 'f444w')]
                   + ['jw03707-o051_t028_miri_%s_i2d.fits' % b for b in ('f770w', 'f2100w')]
                   + ['hst_17189_xm_acs_wfc_f814w_jez2xm_drc.fits', 'hst_17189_xm_acs_wfc_f606w_jez2xm_drc.fits', 'hst_17189_xo_acs_wfc_f606w_jez2xo_drc.fits',
                      'hst_8584_11_wfpc2_pc_f814w_u66w11_drz.fits', 'hst_5397_0q_wfpc2_pc_f814w_u2780q_drz.fits', 'hst_5397_0r_wfpc2_pc_f814w_u2780r_drz.fits'])


def get(folder, name):
    out = os.path.join(folder, name)
    if os.path.exists(out):
        return name, os.path.getsize(out)
    url = BASE + urllib.parse.quote('mast:%s/product/%s' % ('JWST' if name.startswith('jw') else 'HST', name), safe='')
    with urllib.request.urlopen(url, timeout=600) as r, open(out + '.part', 'wb') as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    os.rename(out + '.part', out)
    return name, os.path.getsize(out)


if __name__ == '__main__':
    target, folder = sys.argv[1], sys.argv[2]
    os.makedirs(folder, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for n, s in ex.map(lambda n: get(folder, n), FILES[target]):
            print(n, round(s / 1e6), 'MB', flush=True)
