"""Write the ADES PSV file of the 2021 DECam positions of 2025 NM236, one observation block per observer group
(observer names from the image headers, as initials + surname). Usage: make_ades.py ls/decam_2021.csv out.psv"""
import sys, csv, collections, numpy as np
rows = list(csv.DictReader(open(sys.argv[1])))
NAMES = {'J. Carballo-Bello': ['J. Carballo-Bello'], 'Antonella Palmese': ['A. Palmese'], 'Alfredo Zenteno': ['A. Zenteno'],
         'Melissa Graham': ['M. Graham'], 'M. Graham': ['M. Graham'], 'Kathy Vivas, Autumn Awbrey, Segev Benzvi': ['A. K. Vivas', 'A. Awbrey', 'S. BenZvi'],
         'D. Brout': ['D. Brout'], 'Alice Eltvedt, Tom Shanks': ['A. Eltvedt', 'T. Shanks'], 'A. Eltvedt, T. Shanks': ['A. Eltvedt', 'T. Shanks']}
groups = collections.OrderedDict()
for r in rows: groups.setdefault(tuple(NAMES[r['observer']]), []).append(r)
L = ['# version=2022']
hdr = '{:6s}|{:10s}|{:6s}|{:4s}|{:4s}|{:24s}|{:12s}|{:12s}|{:5s}|{:6s}|{:6s}|{:5s}|{:6s}|{:4s}|{:7s}|{:6s}|{:5s}'.format(
    'permID', 'provID', 'trkSub', 'mode', 'stn', 'obsTime', 'ra', 'dec', 'rmsRA', 'rmsDec', 'astCat', 'mag', 'rmsMag', 'band', 'photCat', 'logSNR', 'exp')
for obs, rs in groups.items():
    L += ['# observatory', '! mpcCode W84', '! name Cerro Tololo-DECam', '# submitter', '! name N. Chaturvedi']
    L += ['# observers'] + [f'! name {n}' for n in obs]
    L += ['# measurers', '! name N. Chaturvedi', '# telescope', '! name Blanco 4-m', '! aperture 4.0', '! design Reflector', '! detector CCD']
    props = sorted(set(r['propid'] for r in rs))
    L += ['# comment', '! line Precovery of 2025 NM236 in archival DECam images (2021), found at its predicted positions',
          '! line Images: NOIRLab Community Pipeline calibrated CCDs served by the Legacy Surveys DR10 viewer',
          '! line Exposures ' + ' '.join(r['exposure'].replace('decam-', '') for r in rs) + ' (expnum-CCD)',
          '! line Programs ' + ', '.join(props) + '; observers as in the image headers',
          '! line Positions measured on the images against Gaia DR3 (local fit at the epoch)',
          '! line obsTime is mid-exposure (DATE-OBS + EXPTIME/2)',
          '! line Magnitudes: pipeline zero point (PS1-calibrated) plus an aperture correction from field stars']
    L.append(hdr)
    for r in rs:
        snr = float(r['snr']); s = float(r['sigma_arcsec'])
        L.append('{:6s}|{:10s}|{:6s}|{:4s}|{:4s}|{:24s}|{:12s}|{:12s}|{:5s}|{:6s}|{:6s}|{:5s}|{:6s}|{:4s}|{:7s}|{:6s}|{:5s}'.format(
            '', '2025 NM236', '', ' CCD', 'W84', r['time_utc'][:23] + 'Z', f"{float(r['ra']):.7f}", f"{float(r['dec']):.7f}",
            f'{s:.3f}', f'{s:.3f}', 'Gaia3', f"{float(r['mag']):.2f}", f'{1.0857 / snr:.2f}', r['band'], 'PS1_DR1', f'{np.log10(snr):.2f}', f"{float(r['exptime']):.0f}"))
open(sys.argv[2], 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
