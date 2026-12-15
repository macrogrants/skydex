"""Per-object clone statistics from a clone screen run (prefix_lib.json from classify2.py).
Reports, for each object: fraction of clones in a librating tadpole episode today (and which side),
median and 10-90% range of episode start and end, and the nominal (clone 0) result."""
import sys, json, numpy as np, collections
L = json.load(open(sys.argv[1] + '_lib.json'))
groups = collections.defaultdict(list)
for k, v in L.items():
    name, c = k.rsplit('#', 1); groups[name].append((int(c), v))
rows = []
for name, cl in groups.items():
    cl.sort()
    n = len(cl)
    now = [v['now'] for _, v in cl]
    sides = collections.Counter(x[0] for x in now if x)
    st = np.array([x[1] for x in now if x]); en = np.array([x[2] for x in now if x])
    per = np.array([x[6] for x in now if x])
    nom = cl[0][1]['now']
    r = dict(name=name, n=n, frac_now=sum(1 for x in now if x) / n, sides=dict(sides),
             nominal=nom, start_med=float(np.median(st)) if len(st) else None, end_med=float(np.median(en)) if len(en) else None,
             start_p10_90=[float(np.percentile(st, 10)), float(np.percentile(st, 90))] if len(st) else None,
             end_p10_90=[float(np.percentile(en, 10)), float(np.percentile(en, 90))] if len(en) else None,
             full_window=float(np.mean([(x[1] <= -19990 and x[2] >= 19990) for x in now if x])) if len(st) else 0.0,
             period_med=float(np.median(per)) if len(per) else None,
             a_spread=float(np.std([v['a_mean'] for _, v in cl])))
    rows.append(r)
rows.sort(key=lambda r: -r['frac_now'])
json.dump(rows, open(sys.argv[1] + '_stats.json', 'w'), indent=1)
for r in rows:
    f = lambda x: None if x is None else [round(y) for y in x]
    print('%-11s now %3.0f%% %-16s nominal=%s start_med=%s end_med=%s start10-90=%s end10-90=%s whole40k=%.2f P=%s' % (
        r['name'], 100 * r['frac_now'], r['sides'], (r['nominal'][0], round(r['nominal'][1]), round(r['nominal'][2])) if r['nominal'] else None,
        None if r['start_med'] is None else round(r['start_med']), None if r['end_med'] is None else round(r['end_med']),
        f(r['start_p10_90']), f(r['end_p10_90']), r['full_window'], None if r['period_med'] is None else round(r['period_med'])))
