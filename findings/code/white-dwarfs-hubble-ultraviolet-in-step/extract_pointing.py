"""Hubble's pointing record -> pointing_wdj0412.csv. Usage: python -I extract_pointing.py <folder with ofo50*_jit.fits from MAST> <output folder>
One row per 3-second sample: offset of the star from its commanded place along the two axes of the instrument (SI_V2_AVG, SI_V3_AVG), in milliarcseconds.
Exposures ofo501010, ofo501020 and ofo502010 have no samples: they hold no data."""
import csv, glob, os, sys
import numpy as np
from astropy.io import fits
src, out = sys.argv[1:3]; rows = []
for f in sorted(glob.glob(os.path.join(src, 'ofo50*_jit.fits'))):
    d = fits.getdata(f, 1)
    if d is None or len(d) == 0: print(os.path.basename(f), 'no samples'); continue
    s = np.array(d['Seconds'], float); rows += [(os.path.basename(f)[:9], f'{a-s[0]:.0f}', f'{1e3*b:.2f}', f'{1e3*c:.2f}') for a, b, c in zip(s, d['SI_V2_AVG'], d['SI_V3_AVG'])]
with open(os.path.join(out, 'pointing_wdj0412.csv'), 'w', newline='') as o: csv.writer(o).writerows([('exposure', 'seconds', 'v2_mas', 'v3_mas')]+rows)
