"""Check the two published ZTF samples. Python 3.10+, standard library.

Run without options to verify the derived table offline. Use --live to
recalculate from IRSA. --cache DIR reads previously saved API CSV files
named OID_COLLECTION.csv, e.g. 1732210400004009_ztf_dr24.csv. The default
query omits COLLECTION and uses suffix _default.csv.
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

API = 'https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID='
OBJECTS = {
    'Lacerta': {'1732110400002527': 'zg', '1732210400004009': 'zr'},
    'Vulpecula': {'639110400028142': 'zg', '1683101300059363': 'zg',
                  '639210400116220': 'zr', '1683201300057962': 'zr',
                  '639310400026749': 'zi'},
}
RELEASES = ('ztf_dr22', 'ztf_dr23', 'ztf_dr24', 'ztf_dr25', 'default')
TABLE = Path(__file__).with_name('ztf_counts.csv')


def require(test, message):
    if not test:
        raise ValueError(message)


def read(oid, release, folder):
    if folder:
        return (folder / f'{oid}_{release}.csv').read_bytes()
    select = '' if release == 'default' else '&COLLECTION=' + release
    with urlopen(API + oid + select + '&FORMAT=csv', timeout=90) as response:
        return response.read()


def measure(target, release, folder):
    data = []
    for oid, band in OBJECTS[target].items():
        rows = list(csv.DictReader(io.StringIO(read(oid, release, folder).decode('utf-8-sig'))))
        require(rows and all(r['oid'] == oid and r['filtercode'] == band for r in rows), oid)
        data.extend(rows)
    require(len({x['expid'] for x in data}) == len(data), 'duplicate exposure')
    # Stable digest of the fields used. Preserve identifiers exactly.
    fields = ('oid', 'expid', 'filtercode', 'programid', 'catflags', 'mjd', 'hjd')
    payload = ''.join(sorted(','.join(x[k] for k in fields) + '\n' for x in data))
    clean = [x for x in data if int(x['catflags']) == 0]
    gr = [x for x in clean if x['filtercode'] in ('zg', 'zr')]
    times = [float(x['mjd']) for x in gr]
    after = [x for x in gr if float(x['mjd']) > 60491]
    count = lambda rows, b: sum(x['filtercode'] == b for x in rows)
    # Parent HJD clock, nominal half duration 1.245 d, no fitted parameters.
    cycles = []
    if target == 'Vulpecula':
        for x in gr:
            delta = float(x['hjd']) - 2459611.7476
            cycle = round(delta / 59.37737)
            if abs(delta - cycle * 59.37737) <= 1.245:
                cycles.append(cycle)
    numbers = [target, release, count(data, 'zg'), count(data, 'zr'),
               count(clean, 'zg'), count(clean, 'zr'), count(clean, 'zi'),
               sum((int(x['catflags']) & 32768) == 0 for x in data),
               f'{min(times):.7f}', f'{max(times):.7f}', len(after),
               sum(x['programid'] == '1' for x in after),
               sum(x['filtercode'] == 'zr' and int(float(x['mjd'])) == 60772 for x in gr),
               len(cycles) if cycles else '', len(set(cycles)) if cycles else '',
               hashlib.sha256(payload.encode()).hexdigest()]
    return [str(x) for x in numbers]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--live', action='store_true')
    mode.add_argument('--cache', type=Path)
    args = parser.parse_args()
    with TABLE.open(encoding='utf-8', newline='') as f:
        header, *records = csv.reader(f)
    expected = [(t, r) for t in OBJECTS for r in RELEASES]
    require([tuple(row[:2]) for row in records] == expected, 'missing or reordered rows')
    for row in records:
        t, rel = row[:2]
        if args.live or args.cache:
            fresh = measure(t, rel, args.cache)
            if row != fresh:
                print('Changed', t, rel, [k for k, x, y in zip(header, row, fresh) if x != y])
                print('New row', ','.join(fresh))
                require(rel == 'default', 'pinned query changed, inspect before using')
        raw_g, raw_r, g, r, i, mask = map(int, row[2:8])
        t0, t1 = map(float, row[8:10])
        require(g <= raw_g and r <= raw_r and g + r + i <= mask, 'inconsistent counts')
        if rel == 'ztf_dr22':
            require(t1 <= 60491 and t0 >= 58194, 'check DR22 date range')
            if t == 'Lacerta':
                require(raw_r < 117 and t1 < 60772, 'inspect Lacerta')
            else:
                require(raw_g < 798 and (t1-t0)/365.25 < 7.5, 'inspect Vulpecula')
        requested = (58,117) if t == 'Lacerta' else (798,1023)
        n = int(row[10])
        require(n == int(row[11]), 'check post-cutoff program IDs')
        if rel == 'ztf_dr24':
            require((g,r) == requested, 'inspect DR24')
            if t == 'Lacerta':
                require(int(row[12]) == 2 and n == 16, 'inspect Lacerta timing')
            else:
                require(row[13:15] == ['60','24'] and n == 207, 'inspect Vulpecula timing')
        print(t, rel, 'clean g/r', g, r, 'g/r count match', (g,r)==requested,
              'span yr', round((t1-t0)/365.25, 3), 'after cutoff', n,
              'all bands zero / bit mask', g+r+i, mask)


if __name__ == '__main__':
    main()
