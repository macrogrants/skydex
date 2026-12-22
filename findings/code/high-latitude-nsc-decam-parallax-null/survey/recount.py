"""Recount the released survey tables with Python 3.9+ and the standard library."""
from pathlib import Path
import csv
import math
from collections import Counter

root = Path(__file__).resolve().parent


def read(name):
    with (root / (name + '.csv')).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def cap(row):
    return 4 * math.pi * math.sin(math.radians(float(row['radius_deg'])) / 2)**2 * (180 / math.pi)**2


def main():
    fields, grids = read('fields'), read('grids')
    assert len(fields) == len({r['field'] for r in fields}) == 5559
    assert len(grids) == len({(r['ra'], r['dec']) for r in grids}) == 531
    areas = {r['metric']: float(r['cumulative']) for r in read('areas')}
    for phase in '12345':
        records = [r for r in fields if r['phase'] == phase]
        print('Phase', phase, len(records), 'new caps, deg²', round(math.fsum(map(cap, records)), 6))
    catalog = math.fsum(map(cap, fields))
    direct = math.fsum(float(r['area_deg2']) for r in grids)
    assert abs(catalog - areas['catalog_nominal']) < 1e-6
    assert abs(direct - areas['direct_nominal']) < 1e-6
    print('Catalog deg²', round(catalog, 6), 'sky %', round(catalog * math.pi / 1296, 5))
    print('Direct deg² (separate)', round(direct, 6))
    p5 = [r for r in fields if r['phase'] == '5']
    both = [r for r in p5 if r['bound5'] == r['wide5'] == '1']
    assert len(both) == 3343 and abs(sum(map(cap, both)) - 1079.993649) < 1e-6
    assert len(p5) == 3991 and sum(r['origin'] == 'phase5' for r in grids) == 398
    links, families, images = read('links'), read('families'), read('images')
    assert Counter(r['family'] for r in links) == {r['family']: int(r['cases']) for r in families}
    for sign, kind, raw, unique, number in [('pos','signal',667,595,10), ('rev','reverse',773,622,1)]:
        assert sum(r['sign'] == sign for r in links) == raw
        fs = [r for r in families if r['sign'] == sign]
        assert len(fs) == unique and all(r['held_two'] == 'False' for r in fs)
        assert sum(r['kind'] == kind for r in images) == number
        print(sign, raw, 'links,', unique, 'families, 0 with two reserved nights,', number, 'image tracks')
    trials = read('injections')
    assert len(trials) == len({(r['grid'],r['trial']) for r in trials}) == 4000
    for sample, expected in [('A',[452,256,19]), ('B',[450,250,17])]:
        subset = [r for r in trials if r['sample'] == sample]
        assert len(subset) == 2000 and len({r['grid'] for r in subset}) == 20
        for group, target in zip(['all','bound','fast'], expected):
            sel = [r for r in subset if group == 'all' or r[group] == '1']
            counts = [sum(int(r[key]) for r in sel) for key in ['baseline','recovered']]
            assert counts[1] == target
            print(sample, group, 'paired baseline and tested counts', counts, 'of', len(sel))
            if sample == 'B' and group == 'fast':
                assert [sum(int(r[key]) for r in sel) for key in ['covered','usable','true_flux']] == [42,37,26]
                assert min(float(r['au']) for r in sel if int(r['recovered'])) == 10000
    visits = read('exposures')
    assert len(visits) == len({r['expnum'] for r in visits}) == 420
    for target, count, added in [('P100994',99,75), ('P100896',47,31), ('P101644_4477',274,268)]:
        group = [r for r in visits if r['target'] == target]
        assert len(group) == count and sum(r['series'] != 'original' for r in group) == added
    assert sum(int(r['visits']) for r in read('repeats')) == 52
    for r in read('photometry') + read('stacks'):
        if r.get('method') == 'raw':
            continue
        print(r['target'], r.get('group') or r.get('test'), r['frames'], 'flux',
              round(float(r['flux']), 3), '+/-', round(float(r['scatter']), 3))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions by running without -O')
    main()
