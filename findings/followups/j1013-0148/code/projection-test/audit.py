"""Offline checks on the included DESI DR1 and AbacusSummit extracts."""
from pathlib import Path
from itertools import combinations
import csv
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.cosmology import FlatLambdaCDM, Planck18

base = Path(__file__).resolve().parent
cosmo = FlatLambdaCDM(H0=70, Om0=.3)
c = 299792.458

def read(name):
    with (base / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))

def col(rows, field):
    return np.array([float(r[field]) for r in rows])

def geometry(rows, mock=False):
    coords = SkyCoord(col(rows, 'ra'), col(rows, 'dec'), unit='deg')
    z = col(rows, 'obs_z' if mock else 'DESI_z')
    i, j = np.array(list(combinations(range(3), 2))).T
    sep = coords[i].separation(coords[j])
    rp = sep.arcmin * cosmo.kpc_proper_per_arcmin((z[i]+z[j])/2).value
    gap = c * np.ptp(z) / (1 + (z.min()+z.max())/2)
    assert sep.arcsec.min() >= 5 and rp.max() <= 220 and gap <= 940
    print('Maximum projected kpc, km/s:', round(rp.max(), 2), round(gap, 2))
    if mock:
        assert np.array_equal(z, col(rows, 'input_rsd'))
        true = col(rows, 'true_z')
        chi = Planck18.comoving_distance(true).value
        transverse = 2*np.sqrt(chi[i]*chi[j])*np.sin(sep.rad/2)
        lengths = np.hypot(chi[i]-chi[j], transverse)/(1+true.mean())
        print('3D proper separations, Mpc:', np.round(np.sort(lengths), 4))
        return np.sort(lengths)

observed = read('redshifts')
geometry(observed)
members = {(r['mock'],r['tid']):r for r in read('mock_members')}
for ex in read('mock_geometry'):
    if ex['target'] == '1':
        rows = [members[ex['mock'], k] for k in ex['ids'].split()]
        check = [float(ex['true_'+k+'_Mpc']) for k in ('min','mid','max')]
        np.testing.assert_allclose(geometry(rows, True), check, rtol=0, atol=1e-7)

z = col(observed,'DESI_z')
donors = read('comparison')
results = read('anchored')
for idx, mode in enumerate(['field', 'same_bin']):
    rng = np.random.default_rng(883109+idx)
    for j, letter in enumerate('ABC'):
        pool = col([r for r in donors if r['replace']==letter], 'z')
        if idx:
            pool = pool[np.floor(pool*5)==np.floor(z[j]*5)]
        rest = np.delete(z, j)
        ratio = (2*c+940)/(2*c-940)
        lo = (1+max(rest))/ratio-1
        hi = (1+min(rest))*ratio-1
        assert c*np.ptp(rest)/(1+rest.mean()) <= 940
        hit = (pool>=lo)&(pool<=hi)
        trials = int(rng.choice(hit,100000).sum())
        ref = next(r for r in results if r['model']==mode and r['redrawn']==letter)
        assert [len(pool),hit.sum(),trials]==[int(ref[k]) for k in ('donors','compatible','mc_hits')]
        print(mode,'replace',letter,':',hit.sum(),'of',len(pool),'and',trials,'of 100000 draws')
