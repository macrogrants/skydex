"""Makes the exposure tables from the public SDSS files (rsync://dtn.sdss.org/dr20/spectro/boss/redux/v6_2_1/spectra/daily/full/FIELD-GROUP/FIELD/MJD/FILE).
usage: make_data.py FILE.fits OUT.csv
Columns: vacuum wavelength (A, Sun-centred, as delivered), then flux and error of each exposure in 1e-17 erg/s/cm2/A. Empty: no valid measurement. Nothing is cleaned."""
import sys, numpy as np
from astropy.io import fits
E = [x.data for x in fits.open(sys.argv[1]) if x.name.startswith('MJD_EXP')]; w = 10**E[0]['LOGLAM'].astype(float); q = (w > 3650) & (w < 9300)
assert all(np.array_equal(e['LOGLAM'], E[0]['LOGLAM']) for e in E)
with open(sys.argv[2], 'w') as f:
    f.write('wavelength_vac_A,' + ','.join('flux_%d,err_%d' % (n + 1, n + 1) for n in range(len(E))) + '\n')
    for k in np.flatnonzero(q): f.write('%.2f,' % w[k] + ','.join('%.2f,%.2f' % (e['FLUX'][k], e['IVAR'][k]**-.5) if e['IVAR'][k] > 0 else ',' for e in E) + '\n')
