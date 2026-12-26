"""Turning direction of the binary orbits in Gaia DR3, by period step and side of the ecliptic, against the prediction.
usage: python dr3_lean.py NssTwoBodyOrbit_1.csv.gz     (file: see README.md; about two minutes)   writes dr3_lean.csv
       python dr3_lean.py                              only the comparison, from the attached dr3_lean.csv"""
import csv, gzip, math, sys

p = list(csv.DictReader(open('prediction_dr3.csv')))
steps = [(float(r['lo']), float(r['hi'])) for r in p] + [(68, 88), (1000, 10000)]       # the last two have no prediction
if len(sys.argv) > 1:
    tilt = math.radians(23.4392911)
    n = {}      # (step or 'all', north?, anticlockwise?) -> count
    with gzip.open(sys.argv[1], 'rt') as f:
        for r in csv.DictReader(line for line in f if not line.startswith('#')):
            if r['nss_solution_type'] not in ('Orbital', 'AstroSpectroSB1') or r['a_thiele_innes'] in ('', 'null'):
                continue
            a, b, ff, g = (float(r[k + '_thiele_innes']) for k in 'abfg')
            ra, dec, period = math.radians(float(r['ra'])), math.radians(float(r['dec'])), float(r['period'])
            north = math.sin(dec) * math.cos(tilt) - math.cos(dec) * math.sin(tilt) * math.sin(ra) > 0
            anticlockwise = a * g - b * ff > 0                      # the same as an inclination below 90 degrees
            for key in ['all'] + [i for i, (lo, hi) in enumerate(steps) if lo <= period < hi]:
                n[key, north, anticlockwise] = n.get((key, north, anticlockwise), 0) + 1
    with open('dr3_lean.csv', 'w') as f:
        f.write('period_from,period_to,north_orbits,north_anticlockwise,south_orbits,south_anticlockwise\n')
        for key, (lo, hi) in [('all', (0, 0))] + list(enumerate(steps)):
            q = [n.get((key, h, s), 0) for h in (True, False) for s in (True, False)]
            f.write(f"{'all' if key == 'all' else int(lo)},{'all' if key == 'all' else int(hi)},{q[0] + q[1]},{q[0]},{q[2] + q[3]},{q[2]}\n")

print('lean = share turning anticlockwise, north minus south of the ecliptic, in percentage points')
zero = model = right = clear = 0
for r in csv.DictReader(open('dr3_lean.csv')):
    nn, na, sn, sa = (int(r[k]) for k in ('north_orbits', 'north_anticlockwise', 'south_orbits', 'south_anticlockwise'))
    lean, err = na / nn - sa / sn, .5 * math.sqrt(1 / nn + 1 / sn)
    if r['period_from'] == 'all':
        print(f'all {nn + sn} orbits: north {100 * na / nn:.1f} %, south {100 * sa / sn:.1f} %, lean {100 * lean:+.1f} +- {100 * err:.2f}'); continue
    m = next((x for x in p if float(x['lo']) == float(r['period_from'])), None)
    if m is None:
        print(f"{r['period_from']:>4}-{r['period_to']:<5} d {nn + sn:6d} orbits  lean {100 * lean:+5.1f} +- {100 * err:.1f}   no prediction"); continue
    t, e = float(m['modelT']), float(m['modelT_err'])
    print(f"{r['period_from']:>4}-{r['period_to']:<4} d  {nn + sn:6d} orbits  lean {100 * lean:+5.1f} +- {100 * err:.1f}   predicted {100 * t:+5.1f}")
    w = 1 / (err ** 2 + e ** 2); zero += w * lean ** 2; model += w * (lean - t) ** 2
    if abs(lean) > 3 * err: clear += 1; right += lean * t > 0
print(f'chi2 against no lean {zero:.0f}, against the prediction {model:.0f}; sign right in {right} of {clear} steps with a lean over 3 sigma')
