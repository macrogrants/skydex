"""Recounts the numbers quoted on the page from the attached tables. Plain Python: python3 check_counts.py"""
import csv
from math import lgamma, exp, isnan
rd = lambda f: list(csv.DictReader(open(f)))
lf = lambda n: lgamma(n + 1)

def fisher(a, n, b, m):
    """chance of a or more of n against b of m, if both groups had the same rate (one-sided Fisher test)"""
    k = a + b; top = lf(n) + lf(m) + lf(k) + lf(n + m - k) - lf(n + m)
    return sum(exp(top - lf(i) - lf(n - i) - lf(k - i) - lf(m - k + i)) for i in range(a, min(k, n) + 1))

print('GAIA (stars brighter than G 18.5)')
S, V = rd('gaia_stars.csv'), rd('gaia_visits.csv')
stars = lambda lo, hi: sum(int(s['stars']) for s in S if int(s['from_K']) >= lo and int(s['to_K']) <= hi)
n, m = stars(10000, 11600), stars(12500, 30000)
def count(lo, hi, size, sign, colour=True, bad_dates=True, without=''):
    return len({v['gaia_dr4_id'] for v in V if lo <= float(v['temperature_K']) <= hi and sign * float(v['brightening_g']) >= size and v['name'] != without
                and v['passes_neighbour_rule'] == 'yes' and (v['passes_colour_rule'] == 'yes' or not colour) and (bad_dates or v['on_bad_dates'] == 'no')})
for sign, word in ((1, 'brighter'), (-1, 'fainter')):
    for colour in (True, False):
        if sign < 0 and not colour: continue
        for size in (.05, .10, .15):
            a, b = count(10000, 11600, size, sign, colour), count(12500, 30000, size, sign, colour)
            print(f"  {word} by {size:.2f} mag or more, {'with' if colour else 'without'} the colour rule: {a} of {n} at 10,000-11,600 K, {b} of {m} at 12,500-30,000 K, p = {fisher(a, n, b, m):.0e}")
print('  the table on the page, and the ranges written beforehand (below 9,500 K; 13,000 to 20,000 K):')
for lo, hi in ((6000, 10000), (10000, 11600), (11600, 12500), (12500, 30000), (6000, 9500), (13000, 20000)):
    k = [count(lo + (lo == 11600), hi, s, g, bad_dates=b) for s, g, b in ((.05, 1, True), (.15, 1, True), (.05, -1, True), (.05, 1, False), (.15, 1, False), (.05, -1, False))]
    p = '' if lo == 10000 else f"; window against this range p = {fisher(count(10000, 11600, .05, 1), n, k[0], stars(lo, hi)):.0e}"
    print(f"    {lo:,}-{hi:,} K: {stars(lo, hi)} stars; brighter by 0.05 mag {k[0]}, by 0.15 mag {k[1]}; fainter by 0.05 mag {k[2]}; without bad dates {k[3]}, {k[4]}, {k[5]}{p}")
first = 'WD J064304.55-383405.51'; a, b = [count(10000, 11600, s, 1, without=first) for s in (.05, .15)]
print(f"  without {first}, which prompted the test: {a} and {b} of {n - 1}, p = {fisher(a, n - 1, count(12500, 30000, .05, 1), m):.0e} and {fisher(b, n - 1, count(12500, 30000, .15, 1), m):.0e}")
alone = lambda lo, hi: (len({v['gaia_dr4_id'] for v in V if lo <= float(v['temperature_K']) <= hi and float(v['brightening_g']) > 0 and v['alone_within_15_arcsec'] == v['passes_neighbour_rule'] == v['passes_colour_rule'] == 'yes'}),
                       sum(int(s['stars_alone_within_15_arcsec']) for s in S if int(s['from_K']) >= lo and int(s['to_K']) <= hi))
a, b = alone(10000, 11600), alone(12500, 30000); print(f"  stars with no other Gaia source within 15 arcsec: {a[0]} of {a[1]} against {b[0]} of {b[1]}, p = {fisher(*a, *b):.0e}")
top = max(V, key=lambda v: float(v['brightening_g']) * (v['passes_colour_rule'] == v['passes_neighbour_rule'] == 'yes')); print(f"  largest of all: {top['name']}, {top['brightening_g']} mag, {top['temperature_K']} K")
A = rd('scan_angle.csv'); print(f"  scan angle: {sum(x['verdict'] == 'pass' for x in A)} of {len(A)} stars pass, the rest:", [x['name'] for x in A if x['verdict'] != 'pass'], '; largest share of variance explained by the angle', max(float(x['variance_explained_by_scan_angle']) for x in A))
w = [v for v in V if 10000 <= float(v['temperature_K']) <= 11600 and float(v['brightening_g']) > 0 and v['passes_colour_rule'] == v['passes_neighbour_rule'] == 'yes']
h = sorted(float(v['span_hours']) for v in w)
print(f"  the {len(w)} bright visits: {sum(v['transits'] == '2' for v in w)} are two transits only; median time between first and last {h[len(h)//2]:.2f} h; seen by both telescopes: {sum(v['both_telescopes'] == 'yes' for v in w)}")
print('  colour of visits brighter by 0.15 mag or more whose colour error is below 0.025 mag: bluer in BP-RP by, and expected for a heated star')
for v in w:
    e = (float(v['error_bp'])**2 + float(v['error_rp'])**2)**.5
    if float(v['brightening_g']) >= .15 and e < .025: print(f"    {v['name']}: {float(v['brightening_bp']) - float(v['brightening_rp']):.3f} +- {e:.3f}, expected {v['bluer_by_if_heated']}")

print('ZTF')
Z, N = rd('ztf_stars.csv'), rd('ztf_nights.csv')
def size(x):
    y = [float(x[k]) for k in ('brightening_g', 'brightening_r') if x[k] not in ('', 'nan')]; return sum(y) / len(y)
big = {x['gaia_dr4_id'] for x in N if x['kind'] == 'bright' and size(x) >= .15 and x['points_agree'] == 'yes'}
ok = {z['gaia_dr4_id'] for z in Z if z['gaia_dr4_id'] in big and int(z['bright_nights']) >= 4 * int(z['faint_nights'])}
def group(lo, hi, var):
    g = [z['gaia_dr4_id'] for z in Z if lo <= int(z['temperature_K']) <= hi and z['gaia_variable_white_dwarf'] == var]; return len(ok & set(g)), len(g)
c, hv, o, ho = group(10000, 12500, 'yes'), group(12999, 17100, 'yes'), group(10000, 12500, 'no'), group(12999, 17100, 'no')
print(f"  a night brighter by 0.15 mag or more: variable white dwarfs (Gaia class) at 10,000-12,500 K {c[0]} of {c[1]}; the same class at 13,000-17,100 K {hv[0]} of {hv[1]}; p = {fisher(*c, *hv):.3f}")
print(f"  stars outside that class: {o[0]} of {o[1]} and {ho[0]} of {ho[1]}; p = {fisher(*o, *ho):.2f}")
for word, var in (('variable white dwarfs (Gaia class)', ('yes',)), ('all stars', ('yes', 'no'))):  # the window written for Gaia
    x, y = [[sum(q) for q in zip(*(group(lo, hi, v) for v in var))] for lo, hi in ((10000, 11600), (12999, 17100))]
    print(f"  in the window of the Gaia count, 10,000-11,600 K, {word}: {x[0]} of {x[1]} against {y[0]} of {y[1]}; p = {fisher(*x, *y):.4f}")
both = {v['gaia_dr4_id'] for v in w} & ok; print('  stars in the Gaia list and in the ZTF list:', [v['name'] for v in w if v['gaia_dr4_id'] in both])
# the written ZTF target: two or more bright nights, or one with a mean of 0.10 mag or more; at 10,000-11,600 K five times the hot rate
many = {x['gaia_dr4_id'] for x in N if x['kind'] == 'bright' and size(x) >= .10}
cand = [z for z in Z if int(z['bright_nights']) > 0 and int(z['bright_nights']) >= 4 * int(z['faint_nights']) and (int(z['bright_nights']) >= 2 or z['gaia_dr4_id'] in many)]
f = lambda R, lo, hi: sum(lo <= int(z['temperature_K']) <= hi for z in R)
a, b, c, d = f(cand, 10000, 11600), f(Z, 10000, 11600), f(cand, 12999, 17100), f(Z, 12999, 17100)
print(f"  written target, five times the hot rate: {a} of {b} ({100*a/b:.1f}%) against {c} of {d} ({100*c/d:.1f}%), a factor of {a/b/(c/d):.1f}: missed")

print('SECOND COUNT (separate analysis, other rules)')
T = rd('second_count.csv')
for sv, lo, hi in (('Gaia', 10000, 11500), ('ZTF', 10500, 12000)):
    g = lambda key, test: sum(float(t[key]) for t in T if t['survey'] == sv and test(int(t['from_K']), int(t['to_K'])))
    i = lambda x, y: x >= lo and y <= hi; out = lambda x, y: y <= 10000 or x >= 12000
    print(f"  {sv} {lo:,}-{hi:,} K: {g('bright', i):.0f} of {g('stars', i):.0f} ({100*g('bright', i)/g('stars', i):.1f}%), {g('bright_by_chance', i):.1f} expected by chance, {g('faint', i):.0f} fade; below 10,000 and above 12,000 K: {g('bright', out):.0f} of {g('stars', out):.0f} ({100*g('bright', out)/g('stars', out):.2f}%), {g('faint', out):.0f} fade")

print('ATLAS (images limited at 18.5 mag or fainter, chi per pixel below 10; percent of the quiet star, from its ZTF red magnitude)')
from statistics import mean, median
A = rd('atlas_windows.csv')
EV = {'WD J210512.34-191233.64': (60553.276, 60553.330, 17.575), 'WD J093807.11+275820.00': (59181.480, 59181.526, 17.191), 'WD J020158.87-105438.25': (59853.361, 59853.474, 17.014),
      'WD J144823.77+572454.62': (58352.156, 58352.259, 17.552), 'WD J094213.14+573342.49': (60249.426, 60250.463, 17.590), 'WD J020149.35+261626.61': (59934.216, 59934.250, 16.753),
      'WD J181959.09+431838.94': (60857.321, 60857.342, 18.391), 'WD J050234.19+540108.52': (60648.243, 60648.349, 15.371), 'WD J064304.55-383405.51': (57755.818, 57756.068, 18.22)}  # first and last bright point (ZTF; the last star: Gaia), quiet red magnitude (last star: G)
for name, (t1, t2, r) in EV.items():
    away = lambda t: 24*max(t1 - t, t - t2, 0)  # hours from the bright points
    X = sorted((float(x['mjd']), float(x['flux_change_microjansky'])/3631e4/10**(-.4*r), x['exposure'][:3]) for x in A if x['name'] == name and float(x['limit_5_sigma_mag']) > 18.5 and float(x['chi_per_pixel']) < 10)
    near, far = [x for x in X if away(x[0]) < 6], [x for x in X if away(x[0]) > 36]
    if not near: print(f"  {name}: no usable image within 6 hours, the nearest is {min(away(x[0]) for x in X):.0f} hours away"); continue
    m = median(x[1] for x in far); sd = 1.4826*median(abs(x[1] - m) for x in far); G = []
    for x in X:  # visits: images of one telescope less than 0.1 day apart
        if G and x[0] - G[-1][-1][0] < .1 and x[2] == G[-1][-1][2]: G[-1].append(x)
        else: G.append([x])
    rest = [mean(y[1] for y in g) - m for g in G if len(g) > 1 and away(g[0][0]) > 6]
    print(f"  {name}: {len(near)} images {min(away(x[0]) for x in near):.1f} to {max(away(x[0]) for x in near):.1f} hours away, mean {mean(x[1] for x in near) - m:.0f} +- {sd/len(near)**.5:.0f} percent, one by one", [round(x[1] - m) for x in near], f"; highest mean of the {len(rest)} other visits {max(rest):.0f} percent")
