# How stars.csv was made. Needs the raw data, which are not attached, in a folder data/:
#   members.parquet   the member table of Ferguson & Shipp 2026 (Zenodo 25063149): defines the stream's own coordinates and its motion
#   v_*.parquet       one table per survey: source_id, ra, dec, pmra, pmdec, their errors, parallax, parallax_error, phot_g_mean_mag, bp_rp (all Gaia DR4), rv, erv, feh, src
#                     DESI DR1, SDSS DR17 sppParams, LAMOST DR10 v2.0 (joined on its own Gaia number) and Gaia DR4 itself, |offset| < 14 deg around the stream
import glob, sys, numpy as np, pandas as pd
D = sys.argv[1] if len(sys.argv) > 1 else 'data'
ZERO = {'Gaia': 0., 'DESI': 1.64, 'LAMOST': -6.13, 'SDSS': 3.99}     # km/s, survey minus Gaia, from stars in common; subtracted
FLOOR = {'Gaia': 0., 'DESI': 1., 'LAMOST': 3., 'SDSS': 0.}           # km/s, added in quadrature to the quoted errors
g = pd.read_parquet(D+'/members.parquet'); g = g[g.stream_name == 'Yaqui']
unit = lambda r, d: np.array([np.cos(np.radians(d))*np.cos(np.radians(r)), np.cos(np.radians(d))*np.sin(np.radians(r)), np.sin(np.radians(d))])
U, _, V = np.linalg.svd(unit(g.phi1.values, g.phi2.values) @ unit(g.ra.values, g.dec.values).T)
R = U @ np.diag([1, 1, np.linalg.det(U @ V)]) @ V                     # rotation from the sky to the authors' stream coordinates
cx, cy = np.polyfit(g.phi1, g.pmra, 1), np.polyfit(g.phi1, g.pmdec, 1)   # their stars' motion along the stream
v = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D+'/v_*.parquet'))], ignore_index=True)
Y = R @ unit(v.ra.values, v.dec.values); v['phi1'] = np.degrees(np.arctan2(Y[1], Y[0])); v['phi2'] = np.degrees(np.arcsin(Y[2]))
v = v[(v.phi1.abs() < 12.5) & (v.phi2.abs() < 6) & (v.phot_g_mean_mag > 12.5) & (v.erv < 30) & (v.rv.abs() < 700)].sort_values('erv').drop_duplicates(['source_id', 'src'])
v['rv'] -= v.src.map(ZERO); v['erv'] = np.hypot(v.erv, v.src.map(FLOOR))
z = np.load(D+'/orbit.npz'); at = lambda q, x: np.interp(x, z['a'], q)   # a first orbit through the published track and motion, used for the track's slight curve and for the motion beyond the published ends
e = np.hypot(v.pmra_error, v.pmdec_error); inside = v.phi1.abs() < 8.2
mx = np.where(inside, np.polyval(cx, v.phi1), at(z['T'][3], v.phi1)); my = np.where(inside, np.polyval(cy, v.phi1), at(z['T'][4], v.phi1))
v['offset'] = v.phi2 - at(z['b'], v.phi1)
s = v[(np.hypot(v.pmra-mx, v.pmdec-my) < .4+1.5*e) & (e < .6) & (v.parallax < 3*v.parallax_error+.07) & (v.parallax > -4*v.parallax_error) & (v.offset.abs() < 2.5)].copy()
s['w'] = 1/s.erv**2; s['wv'] = s.rv*s.w; k = s.groupby('source_id')[['wv', 'w']].sum()
t = s.drop_duplicates('source_id').set_index('source_id'); t['velocity'] = k.wv/k.w; t['velocity_error'] = k.w**-.5
print(len(t), 'stars with the motion of Yaqui and a velocity'); t.sort_values('phi1')[['ra', 'dec', 'phi1', 'offset', 'velocity', 'velocity_error']].to_csv('selected.csv')
