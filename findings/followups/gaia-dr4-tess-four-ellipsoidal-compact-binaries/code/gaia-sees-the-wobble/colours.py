"""colours.py: would a pair of M dwarfs show in the colours of the star? Compares it with single K dwarfs of the same Gaia colour.
Reads comparison_stars.csv (Gaia DR3 stars within 50 pc with BP-RP 1.05 to 1.22 and G below 11, with their 2MASS magnitudes; the star itself is one of the rows).
Needs numpy only; takes a second.   uv run --with numpy python colours.py"""
import csv, os
import numpy as np
R = list(csv.DictReader(open(os.path.dirname(os.path.abspath(__file__)) + '/comparison_stars.csv'))); ME = '3719202126535830912'
v = lambda r: np.array([float(r[k]) for k in ('bp_rp', 'g', 'parallax', 'ruwe', 'j', 'ks')])
me = v(next(r for r in R if r['source_id'] == ME))
A = np.array([v(r) for r in R if r['source_id'] != ME and r['ph_qual'][2] == 'A']); A = A[(A[:, 3] < 1.2) & (A[:, 5] > 4.5)]      # good Ks, no sign of a second star in RUWE, not saturated
print(len(A), 'comparison stars')
M = lambda k: (lambda a: a[..., k] + 5*np.log10(a[..., 2]/100)); D = lambda i, k: (lambda a: a[..., i] - a[..., k])
for name, g in (('G-J', D(1, 4)), ('G-Ks', D(1, 5)), ('J-Ks', D(4, 5)), ('M_G', M(1)), ('M_Ks', M(5))):
    y, x = g(A), A[:, 0] - me[0]; k = np.ones(len(x), bool)
    for _ in range(6): c = np.polyfit(x[k], y[k], 1); r = y - np.polyval(c, x); s = 1.48*np.median(abs(r[k])); k = abs(r) < 3*s
    d = g(me) - c[1]; print('%-5s star %.3f, single stars of this colour %.3f, difference %+.3f, scatter %.3f (%.1f sigma)' % (name, g(me), c[1], d, s, d/s))
# two M dwarfs of 0.45 solar masses: M_G 9.75, M_J 6.80, M_Ks 5.95 each (M_Ks from Mann et al. 2019); the K dwarf has 6.18, 4.76, 4.11
add = {n: 2.5*np.log10(1 + 2*10**(-.4*(a - b))) for n, a, b in (('G', 9.75, 6.18), ('J', 6.80, 4.76), ('Ks', 5.95, 4.11))}
print('two M dwarfs of 0.45 solar masses would add ' + ', '.join('%.2f mag in %s' % (z, n) for n, z in add.items()) + ': G-J redder by %.2f, G-Ks by %.2f, J-Ks by %.2f' % (add['J'] - add['G'], add['Ks'] - add['G'], add['Ks'] - add['J']))
