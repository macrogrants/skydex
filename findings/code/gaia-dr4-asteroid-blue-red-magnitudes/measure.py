"""Measures the numbers of this entry from a table with one line per Gaia DR4 asteroid transit.

usage: python measure.py random_asteroids.csv     (attached: 271 asteroids drawn at random; the entry used the same columns for all transits of numbered asteroids brighter than G 18.2)
Columns used: number, transit_id (or telescope and ccd_row), g_mag, bp_mag, rp_mag (empty where the archive has none), flag (= spectrophotometric_outcome_transit), drift (mas/s, see README.md).
Loss is in thousandths of a magnitude, relative to G; positive = the published magnitude is too faint."""
import sys, json
import numpy as np, pandas as pd

F = sys.argv[1] if len(sys.argv) > 1 else 'random_asteroids.csv'
C = ['number', 'transit_id', 'telescope', 'ccd_row', 'g_mag', 'bp_mag', 'rp_mag', 'flag', 'drift']
d = pd.read_parquet(F) if F.endswith('.parquet') else pd.read_csv(F)
d = d[[c for c in C if c in d]].copy()
if 'transit_id' in d:
    tid = d.pop('transit_id').values.astype('int64')
    d['telescope'], d['ccd_row'] = (tid >> 15) & 3, (tid >> 12) & 7       # telescope 0 = preceding, 1 = following; CCD row 1 to 7
everything = d[d.g_mag.notna() & d.drift.notna()].reset_index(drop=True)      # with the transits that lack BP or RP, only to count them
d = d.dropna().reset_index(drop=True)
d['tel'], d['row'] = d.telescope, d.ccd_row.astype(int)
d['BP'] = (1000 * (d.bp_mag - d.g_mag)).astype('float32')
d['RP'] = (1000 * (d.rp_mag - d.g_mag)).astype('float32')
d = d.drop(columns=['telescope', 'ccd_row', 'bp_mag', 'rp_mag'])
ast, inv = np.unique(d.number.values, return_inverse=True)
nast = len(ast)
d['G'] = d.groupby('number').g_mag.transform('median')
v = d.drift.values
out = {'transits with BP, RP and drift': len(d), 'asteroids': nast, 'of these G < 17: transits, asteroids': [int((d.G < 17).sum()), int(d.number[d.G < 17].nunique())]}


def rows(use, row=None):
    """Seven row numbers per band: slow transits, one free level per asteroid, outliers over 150 mmag left out."""
    i, r = inv[use], (d.row.values if row is None else row)[use] - 1
    R = {}
    for k in ('BP', 'RP'):
        z = d[k].values[use].astype(float)
        m0 = pd.Series(z).groupby(i).transform('median').values
        ok = np.abs(z - m0) < 150
        ii, rr, zz, p = i[ok], r[ok], z[ok], np.zeros(7)
        n = np.bincount(ii, minlength=nast)
        for _ in range(60):
            lev = np.bincount(ii, zz - p[rr], minlength=nast) / np.maximum(n, 1)
            p = np.bincount(rr, zz - lev[ii], minlength=7) / np.bincount(rr, minlength=7)
            p -= p.mean()
        R[k] = p
    return R


slow = np.abs(v) < 3
nslow = np.bincount(inv, slow, minlength=nast)[inv]
base = slow & (nslow >= 6) & (d.G.values < 17)
odd = (inv % 2 == 1)
R = rows(base)
out['CCD rows 1-7, drift below 3 mas/s, G < 17'] = {k: R[k].round(1).tolist() for k in R}
out['row 7 minus row 1'] = {k: round(float(R[k][6] - R[k][0]), 1) for k in R}
out['row 7 minus row 1, telescope 0 / 1'] = {k: [round(float(q[k][6] - q[k][0]), 1) for q in (rows(base & (d.tel.values == t)) for t in (0, 1))] for k in R}
rs = np.random.default_rng(2)
key = np.lexsort((rs.random(len(d)), inv)); o = np.argsort(inv, kind='stable')          # a random order inside each asteroid
def shuffle(a): b = a.copy(); b[o] = a[key]; return b
half = {True: rows(base & ~odd), False: rows(base & odd)}      # each half is corrected with numbers from the other half
for k in ('BP', 'RP'):
    d[k + 'c'] = d[k] - np.where(odd, half[True][k][d.row.values - 1], half[False][k][d.row.values - 1]).astype('float32')
    lev = d[k + 'c'].where(slow).groupby(d.number).transform('median')
    d[k + 'l'] = (d[k + 'c'] - lev).where(nslow >= 4)

sl = np.flatnonzero(base); kk = sl[np.lexsort((rs.random(len(sl)), inv[sl]))]; oo = sl[np.argsort(inv[sl], kind='stable')]
rr = d.row.values.copy(); rr[oo] = d.row.values[kk]
out['control: rows shuffled among the slow transits of each asteroid'] = {k: w.round(1).tolist() for k, w in rows(base, rr).items()}
vs = shuffle(v)
def fast_minus_slow(w):
    """median over asteroids of (median loss at drift +14 to +25) minus (median loss at drift -5 to +5)"""
    q = (d.G.values < 17) & d.BPl.notna().values
    f, m = q & (w >= 14) & (w < 25), q & (np.abs(w) < 5)
    return {k: round(float((d[k + 'l'][f].groupby(inv[f]).median() - d[k + 'l'][m].groupby(inv[m]).median()).median()), 1) for k in ('BP', 'RP')}
out['drift +14 to +25 minus below 5, inside each asteroid'] = fast_minus_slow(v)
out['control: the same with drift shuffled inside each asteroid'] = fast_minus_slow(vs)
rng = np.random.default_rng(1)

# all transits of the same asteroids, also those without BP or RP: how many are missing, and the median loss if every missing one were fainter than the median
j = np.searchsorted(ast, everything.number.values).clip(0, nast - 1); hit = ast[j] == everything.number.values
everything, j = everything[hit], j[hit]; etel, erow, ev = everything.telescope.values, everything.ccd_row.values.astype(int), everything.drift.values
per = d.assign(s=slow).groupby(inv); eG, en = per.G.first().values[j], per.s.sum().values[j]
eloss = {}
for k, col in (('BP', 'bp_mag'), ('RP', 'rp_mag')):
    lev = d[k + 'c'].where(slow).groupby(inv).median().values
    eloss[k] = 1000. * (everything[col].values - everything.g_mag.values) - np.where(j % 2 == 1, half[True][k][erow - 1], half[False][k][erow - 1]) - lev[j]


def missing(a, b, t, lo, hi, only_flag0=False):
    q = (eG >= a) & (eG < b) & (en >= 4) & (etel == t) & (ev >= lo) & (ev < hi)
    if only_flag0: q &= everything.flag.values == 0
    o = [int(q.sum())]
    for k in ('BP', 'RP'):
        z = eloss[k][q]; gone = np.isnan(z); m = np.median(np.where(gone, np.inf, z)) if len(z) else np.nan
        o += [round(float(gone.mean()), 3) if len(z) else None, round(float(m), 1) if np.isfinite(m) else None]
    return o


def med(z, a, n=200):
    """median and its error from redrawing whole asteroids"""
    u, i = np.unique(a, return_inverse=True)
    o = np.argsort(i, kind='stable'); zz = z[o]; e = np.cumsum(np.bincount(i)); s = np.r_[0, e[:-1]]
    b = [np.median(np.concatenate([zz[s[j]:e[j]] for j in rng.integers(0, len(u), len(u))])) for _ in range(n)]
    return round(float(np.median(z)), 1), round(float(np.std(b)), 1), len(z)


def loss(use, lab, lo, hi, a, b, f0=False):
    L = []
    for t in (0, 1):
        q = use & (d.tel.values == t) & (v >= lo) & (v < hi) & d.BPl.notna().values
        L.append([lab, lo, hi, t] + [w for k in ('BPl', 'RPl') for w in (med(d[k].values[q], inv[q]) if q.sum() > 20 else (None, None, int(q.sum())))] + missing(a, b, t, lo, hi, f0))
    return L


E = [-25, -20, -17, -14, -11, -8, -5, -3, 3, 5, 8, 10, 11, 14, 17, 20, 25]
T = []
for a, b in ((8, 17), (8, 15.5), (15.5, 17), (17, 18)):
    for lo, hi in zip(E[:-1], E[1:]):
        T += loss((d.G.values >= a) & (d.G.values < b), f'G {a}-{b}', lo, hi, a, b)
for lo, hi in ((-10, -8), (-8, -5), (5, 8), (8, 10)):
    T += loss((d.G.values < 17) & (d.flag.values == 0), 'flag 0, G < 17', lo, hi, 0, 17, True)
T = pd.DataFrame(T, columns=['sample', 'drift_from', 'drift_to', 'telescope', 'bp_loss', 'bp_err', 'n', 'rp_loss', 'rp_err', 'n2', 'transits_with_G', 'bp_missing', 'bp_loss_if_missing_are_fainter', 'rp_missing', 'rp_loss_if_missing_are_fainter']).drop(columns='n2')
q = (d.G.values < 17) & (d.flag.values == 0) & (v >= 8) & (v < 10) & d.BPl.notna().values
if q.sum() > 20:
    out['flag 0, drift +8 to +10, both telescopes, G < 17 (loss, error, transits)'] = {k: med(d[k + 'l'].values[q], inv[q]) for k in ('BP', 'RP')}

for lab, u in (('flag 0', d.flag.values == 0), ('drift below 5', np.abs(v) < 5), ('flag 0 and drift below 5', (d.flag.values == 0) & (np.abs(v) < 5))):
    q = u & (d.G.values < 15) & d.BPl.notna().values
    out[f'{lab}, G < 15: transits, share off by more than 100 mmag in BP, in RP'] = [int(q.sum())] + [round(float((np.abs(d[k + 'l'].values[q]) > 100).mean()), 4) for k in ('BP', 'RP')]
f = d.flag.values
for w, lab in ((np.abs(v) > 14, 'above 14'), ((np.abs(v) > 10), 'above 10')):
    out[f'drift {lab} mas/s: transits, share with flag 0, 1, 2'] = [int(w.sum())] + [round(float((f[w] == x).mean()), 4) for x in (0, 1, 2)]

# the seven row numbers again for parts of the sample
first = ~pd.Series(inv).duplicated().values; colour = pd.Series(np.where(base, d.BP - d.RP, np.nan)).groupby(inv).transform('median').values
one = first & np.isfinite(colour); lo3, hi3 = np.quantile(colour[one], [1 / 3, 2 / 3]) if one.any() else (np.nan, np.nan)
C = []
for lab, w in ([(f'G {a}-{b}', (d.G.values >= a) & (d.G.values < b)) for a, b in ((8, 13), (13, 15), (15, 16.5), (16.5, 17))]
               + [('bluest third of the asteroids', colour <= lo3), ('reddest third of the asteroids', colour >= hi3), ('preceding telescope', d.tel.values == 0), ('following telescope', d.tel.values == 1)]):
    w = base & w
    if w.sum() < 500: continue
    for k, p in rows(w).items(): C.append([lab, len(np.unique(inv[w])), int(w.sum()), k + '-G'] + p.round(1).tolist())
C = pd.DataFrame(C, columns=['part of the sample', 'asteroids', 'transits', 'band'] + [f'row{i}' for i in range(1, 8)])

S = []
n = np.bincount(inv, minlength=nast)[inv]
f0, v5 = f == 0, np.abs(v) < 5
keep = (n >= 15) & (np.bincount(inv, f0, minlength=nast)[inv] >= 5) & (np.bincount(inv, v5, minlength=nast)[inv] >= 5)
for a, b in ((8, 13), (13, 15), (15, 16.5), (16.5, 18)):
    w = keep & (d.G.values >= a) & (d.G.values < b)
    if not w.any(): continue
    for lab, c, u in (('as published', '', w), ('ESA flag 0', '', w & f0), ('drift below 5', '', w & v5), ('drift below 5, row numbers', 'c', w & v5)):
        h = pd.DataFrame({'i': inv[u], 'BP-G': d['BP' + c].values[u], 'RP-G': d['RP' + c].values[u], 'BP-RP': d['BP' + c].values[u] - d['RP' + c].values[u]}).groupby('i').std().median()
        S.append([f'G {a}-{b}', len(np.unique(inv[w])), lab, round(u.sum() / w.sum(), 2)] + h.round(0).astype(int).tolist())
S = pd.DataFrame(S, columns=['brightness', 'asteroids', 'transits used', 'share kept', 'BP-G', 'RP-G', 'BP-RP'])
for m, nm in ((9, 'Metis'), (21, 'Lutetia')):
    c, w = (d.BP - d.RP).values, d.number.values == m
    if w.any(): out[f'({m}) {nm}: BP-RP scatter and transits, all; flag 0; drift below 5'] = [[int(round(np.std(c[w & u], ddof=1))), int((w & u).sum())] for u in (n > 0, f0, v5)]
print('\n'.join(f'{k}: {w}' for k, w in out.items())); print('\nlight lost by drift, mmag'); print(T.dropna(subset=['bp_loss']).to_string(index=False)); print('\nCCD rows in parts of the sample, mmag'); print(C.to_string(index=False)); print('\nmedian scatter inside one asteroid, mmag'); print(S.to_string(index=False))
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2] + 'numbers.json', 'w'), indent=1); T.to_csv(sys.argv[2] + 'drift_loss.csv', index=False); S.to_csv(sys.argv[2] + 'scatter.csv', index=False); C.to_csv(sys.argv[2] + 'row_checks.csv', index=False)
    pd.DataFrame({'ccd_row': range(1, 8), 'bp_offset': R['BP'].round(1), 'rp_offset': R['RP'].round(1)}).to_csv(sys.argv[2] + 'row_offsets.csv', index=False)
