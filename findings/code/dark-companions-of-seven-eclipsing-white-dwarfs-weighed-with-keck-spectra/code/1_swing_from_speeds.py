"""1_swing_from_speeds.py: how fast does each white dwarf swing around the common centre?

Reads   data/speeds.csv (one speed per exposure and arm). The adopted values beside the result are those of the note (data/swings_by_measurer.csv holds every measurer's own).
Does    a least-squares fit of   speed = zero + K1 * w(phase)   to the rows with role "swing" and used 1.
        phase 0 is the middle of the eclipse; after it the white dwarf comes towards us for half an orbit:
        w(phase) = -sin(2 pi phase) * sinc(2 h), h = half of the exposure in orbits (the wave is smeared by the exposure).
        Every zero_group (one night and one arm of the spectrograph) has a zero of its own, because the zero points differ.
        The error of K1 is scaled up by sqrt(chi2 / free) when that is above 1.
        Each fit is made twice: with the speeds as measured, and with the false speed from the star's place in the slit taken off (where it was measured).
Prints  K1, its error and chi2 both ways; chi2 of "no swing at all"; the second wave (a quarter turn away, it should be zero); and the value of the note.
Needs   numpy, pandas.     Run:  python code/1_swing_from_speeds.py
"""
import pathlib, numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent.parent
S = pd.read_csv(HERE / 'data' / 'speeds.csv', dtype={'night_ut': str}); S = S[(S.role == 'swing') & (S.used == 1)].copy()
S['slit_out'] = S.speed_slit_out_kms.fillna(S.speed_kms)
ADOPTED = {'ZTFJ1350+2555': '52.7 +- 2.5 (slit out)', 'ZTFJ1434+1133': '33 (slit out) to 39, +- 5', 'ZTFJ0626+3748': '30 +- 4.2', 'ZTFJ1949+1000': '38 +- 8.5 (drift out)', 'ZTFJ1100+5210': '60 +- 9', 'ZTFJ1458+1313': '41 +- 4.5 (slit out)',
           'ZTFJ0804-0215': '31 +- 6', 'ZTFJ0217+0248': 'below 25 (95 %), all lines', 'ZTFJ0508-1225': '18 +- 20, see below', 'ZTFJ0003+0152': '26 +- 18, below 56 (95 %)'}
TESTS = {'ZTFJ2212+5347': 'published 82.5 +- 4.0', 'ZTFJ1411+2009': 'published 35.0 +- 0.7', 'ZTFJ0404+1112': 'published 22.0 +- 4.3', 'ZTFJ1828+2308': 'published 10.5 +- 1.1'}

def wave(phase, half): return -np.sin(2 * np.pi * phase) * np.sinc(2 * half)
def second(phase, half): return np.cos(2 * np.pi * phase) * np.sinc(2 * half)

def fit(d, column, two=False):
    g = pd.factorize(d.zero_group)[0]; n = g.max() + 1; A = np.zeros((len(d), n + 1 + two)); A[np.arange(len(d)), g] = 1; A[:, n] = wave(d.phase.values, d.half_exposure_phase.values)
    if two: A[:, n + 1] = second(d.phase.values, d.half_exposure_phase.values)
    free = len(d) - A.shape[1]
    if free < 1 or np.linalg.matrix_rank(A) < A.shape[1]: return None
    v, w = d[column].values, 1 / d.error_kms.values ** 2; C = np.linalg.inv(A.T @ (A * w[:, None])); c = C @ (A.T @ (v * w)); chi2 = float((w * (v - A @ c) ** 2).sum())
    flat = sum(float((w[g == k] * (v[g == k] - np.average(v[g == k], weights=w[g == k])) ** 2).sum()) for k in range(n))
    return c[-1], np.sqrt(C[-1, -1] * max(chi2 / free, 1)), chi2, free, flat, len(d)

def show(names, title):
    print('\n' + title); print('%-14s %-28s %16s %12s   %16s %12s %9s   %14s %7s   %s' % ('pair', 'nights (UT)', 'K1 as measured', 'chi2/free', 'K1, slit out', 'chi2/free', 'no swing', 'second wave', 'speeds', 'to compare'))
    for p, text in names.items():
        d = S[S.pair == p]; sets = [(' '.join(sorted(d.night_ut.unique())), d)]
        if d.night_ut.nunique() > 1: sets += [('  only ' + n, q) for n, q in d.groupby('night_ut')]
        for label, q in sets:
            a, b, c = fit(q, 'speed_kms'), fit(q, 'slit_out'), fit(q, 'slit_out', True)
            if not a: continue
            measured = q.speed_slit_out_kms.notna().any(); sub = label.startswith('  ')
            print('%-14s %-28s %7.1f +- %5.1f %7.1f / %2d   %16s %12s %9.1f   %14s %7d   %s' % ('' if sub else p, label if len(label) < 28 else 'all nights', *a[:4], '%7.1f +- %5.1f' % b[:2] if measured else 'not measured', '%7.1f / %2d' % b[2:4] if measured else '',
                  b[4], '%6.1f +- %4.1f' % c[:2] if c and c[1] < 50 else 'no answer', a[5], '' if sub else text))

show(ADOPTED, 'PAIRS WITH A VERDICT')
show(TESTS, 'TESTS: pairs whose swing was published by others')
show({p: '' for p in sorted(S.pair.unique()) if p not in ADOPTED and p not in TESTS}, 'OTHER PAIRS (stars, or not decided)')
print("""
How to read this. The plain fit here and the values of the note agree within their errors for nine of the ten pairs.
"Slit out": a star that is not in the middle of the slit seems to move; that false speed was measured from the bands of our own air and is subtracted.
In ZTFJ0626+3748, ZTFJ1949+1000 and ZTFJ0404+1112 it was measured in the red arm only. In ZTFJ0003+0152 the single shifts are mostly noise.
ZTFJ0508-1225 is the exception: the glow of its heated companion fills the middle of the white dwarf's lines and moves the other way,
so speeds of whole lines come out wrong (below zero). The value 18 +- 20 comes from a fit of white dwarf and glow together (checks by reviewer G3).
ZTFJ0626+3748 was seen only near the two quarter points of its orbit, so its second wave cannot be tested.
ZTFJ1828+2308: the LRIS night (two short visits, glow not taken out) fails the test, the ESI nights pass it.""")
