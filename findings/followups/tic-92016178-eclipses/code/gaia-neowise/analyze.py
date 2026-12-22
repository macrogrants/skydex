"""Reproduce the TIC 92016178 tables offline, using only the Python 3 standard library."""
import csv
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
import sys

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
TARGET = '3349597307133551744'
DEEP, SHALLOW, PERIOD = 2459273.47, 2459209.14, 390.07


def read(name):
    with (ROOT/name).open() as fp:
        return list(csv.DictReader(fp))


def group(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    return groups


def offset(jd, center):
    d = jd - center
    return d - PERIOD * round(d/PERIOD)


def nearest(jd):
    return min((offset(jd, c) for c in [DEEP, SHALLOW]), key=abs)


def loss(ratio):
    return round(100 * (1 - ratio), 3)


def gt(r):
    return 2455197.5 + float(r['g_obs_time'])


def flux(r):
    return float(r['g_flux'])


def calibrated():
    stars = group(read('gaia.csv'), lambda r: r['source_id'])
    target = sorted(stars.pop(TARGET), key=gt)
    events = [r for r in target if abs(nearest(gt(r))) <= 3]
    assert len(target) == 55 and len(events) == 3 and len(stars) == 3
    print('G total, in windows, three faintest all in windows:', len(target), len(events),
          all(r in events for r in sorted(target, key=flux)[:3]))
    matches = []
    for r in target:
        refs = [min(s, key=lambda q: abs(gt(r)-gt(q))) for s in stars.values()]
        if max(abs(gt(r)-gt(q)) for q in refs)*86400 > 10:
            continue
        if matches and gt(r)-gt(matches[-1][0]) < 10/86400:
            continue
        matches.append([r] + refs)
    base = [m for m in matches if abs(nearest(gt(m[0]))) > 7]
    bins = group(base, lambda m: int(gt(m[0])))
    levels = [median(median(flux(m[j]) for m in b) for b in bins.values()) for j in range(4)]
    print('G matched, baseline, JD bins, target level (e-/s):', len(matches), len(base), len(bins), levels[0])
    print('BJD(TCB) calendar, JD, signed day offset, flux, direct %, adjusted %, AF bit 7 and 6 counts')
    for r in events:
        m = next(m for m in matches if m[0] == r)
        v, *refs = [flux(a)/b for a, b in zip(m, levels)]
        date = datetime(2000, 1, 1, 12) + timedelta(days=gt(r)-2451545)
        print(date.isoformat(timespec='seconds'), round(gt(r), 6), round(nearest(gt(r)), 6),
              flux(r), loss(v), loss(v/median(refs)), r['bit7_count'], r['bit6_count'])
    other = [r for r in target if r not in events]
    print('Other epochs, max abs change %, closest day offset:', len(other),
          max(abs(loss(flux(r)/levels[0])) for r in other), min(abs(nearest(gt(r))) for r in other))
    return target, [int(r['transit_id']) for r in events]


def gap(i, j):
    return abs((i >> 17) - (j >> 17)) * .0002048


def images(target, events):
    stars = group(read('images.csv'), lambda r: r['source_id'])
    keep = set()
    last = 0
    for r in target:
        if (gt(r)-last)*86400 >= 1:
            keep.add(int(r['transit_id']))
            last = gt(r)
    print('In-window AF multiple-gate counts:',
          [int(r['multigate_ccds']) for r in stars[TARGET] if int(r['transit_id']) in events])
    for mode in ['center', 'full', 'raw']:
        ratios = {}
        for star, rows in stars.items():
            vals = {}
            for r in rows:
                i = int(r['transit_id'])
                if star == TARGET and i not in keep:
                    continue
                if int(r['multigate_ccds']) and i not in events:
                    continue
                if float(r[mode]) > 0:
                    vals[i] = float(r[mode])
            base = {j for j in vals if min(gap(j, k) for k in events) > 86400}
            if len(base) >= 10:
                ratios[star] = {i: v/median(vals[j] for j in base if j != i) for i, v in vals.items()}
        off = []
        print(mode, 'transit ID, reference count, loss %, same-row count and loss %')
        for i, v in sorted(ratios.pop(TARGET).items()):
            refs = {}
            for series in ratios.values():
                j = min(series, key=lambda j: gap(i, j))
                if gap(i, j) <= 60 and ((i ^ j) >> 15) & 3 == 0:
                    refs[j] = series[j]
            if len(refs) < 3:
                continue
            result = loss(v/median(refs.values()))
            if i in events:
                same = [a for j, a in refs.items() if ((i ^ j) >> 12) & 7 == 0]
                print(i, len(refs), result, len(same), loss(v/median(same)) if len(same) >= 2 else '-')
            else:
                off.append(result)
        print('Other comparisons and signed loss % range:', len(off), min(off), max(off))


def jd(r):
    return float(r['mjd']) + 2400000.5


def visit(r):
    return round((float(r['mjd'])-59272)/182.625)


def frame(r):
    return r['scan_id'], r['frame_num']


def scan(r):
    return r['scan_id']


def scanmed(rows, band):
    return median(median(float(r[band]) for r in g) for g in group(rows, scan).values())


def baseline(rows):
    return [r for r in rows if abs(nearest(jd(r))) > 7]


def depths(rows, base):
    out = []
    for band in ['w1mpro', 'w2mpro']:
        ref = median(scanmed(g, band) for g in group(base, visit).values())
        out.append(loss(10**(-0.4*(scanmed(rows, band)-ref))))
    return out


def infrared():
    stars = group(read('infrared.csv'), lambda r: r['source'])
    target = stars.pop('wise')
    assert len(target) == len(set(map(frame, target))) == 287
    strict = [r for r in target if int(r['strict'])]
    for sample in [[r for r in target if int(r['qual_frame']) > 0], strict]:
        deep = [r for r in sample if abs(offset(jd(r), DEEP)) <= 3]
        print('IR total, deep, scans, visits, faintest in both bands:', len(sample), len(deep),
              len(group(deep, scan)), len(group(deep, visit)),
              all(min(float(r[b]) for r in deep) > max(float(r[b]) for r in sample if r not in deep)
                  for b in ['w1mpro', 'w2mpro']))
    deep = [r for r in strict if abs(offset(jd(r), DEEP)) <= 3]
    base = baseline(strict)
    print('Strict baseline, visits, W1 and W2 loss %:', len(base), len(group(base, visit)), *depths(deep, base))
    print('Strict event MJD, scan, frame, offset (d), W1, W2')
    for r in deep:
        print(r['mjd'], *frame(r), round(offset(jd(r), DEEP), 5), r['w1mpro'], r['w2mpro'])
    for r in target:
        if abs(offset(jd(r), SHALLOW)) <= 3:
            print('Shallow offset, quality, strict, W1 and W2 loss %:', round(offset(jd(r), SHALLOW), 3),
                  r['qual_frame'], r['strict'], *depths([r], base))
    trials = [depths([r for r in deep if scan(r) != s], [r for r in base if visit(r) != v])
              for s in group(deep, scan) for v in group(base, visit)]
    print('Omit one scan and one baseline visit, ranges %:', [(min(b), max(b)) for b in zip(*trials)])
    for band in ['w1mag', 'w2mag', 'w1mag_1', 'w2mag_1']:
        clean = [r for r in deep if r[band]]
        clean_base = [r for r in base if r[band]]
        level = median(scanmed(g, band) for g in group(clean_base, visit).values())
        print(band, 'unflagged aperture event count, loss %:', len(clean),
              loss(10**(-0.4*(scanmed(clean, band)-level))))
    covered = set()
    bright = set()
    for star, rows in stars.items():
        selected = [r for r in rows if frame(r) in set(map(frame, deep))]
        if star.startswith('control'):
            bright.update(map(frame, selected))
        covered.update(map(frame, selected))
        print(star, 'matched frames, W1 and W2 loss %:', len(selected), *depths(selected, baseline(rows)))
    print('Frames covered by similar controls, then with fainter stars:', len(bright), len(covered))


if __name__ == '__main__':
    images(*calibrated())
    infrared()
