"""Aggregate QS episodes over clones, per object and planet.
Usage: clone_summary.py out.json fwd0 bwd0 [fwd1 bwd1 ...]"""
import sys, os, json, numpy as np, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qsclass as C
out = sys.argv[1]; files = sys.argv[2:]
agg = collections.defaultdict(lambda: collections.defaultdict(list))
for f, b in zip(files[0::2], files[1::2]):
    t, D, names = C.load(f, b)
    res = C.classify_all(t, D, names)
    tmin, tmax = float(t[0]), float(t[-1])
    for (nm, P), v in res.items():
        obj = nm.split('#')[0]
        eps = v['episodes']
        A = agg[(obj, P)]
        A['now'].append(any(e['t0'] <= 0 <= e['t1'] for e in eps))
        A['now_clean'].append(any(e['t0'] <= 0 <= e['t1'] and abs(e['center']) <= 30 for e in eps))
        nxt = [e['t0'] for e in eps if e['t0'] > 0]
        A['next_start'].append(min(nxt) if nxt else None)
        A['any'].append(len(eps) > 0)
        A['frac'].append(sum(e['t1'] - e['t0'] for e in eps) / (tmax - tmin))
        A['retro'].append(v['retro'])
        if nm.endswith('#0'):
            A['nominal'] = eps
summ = {}
for (obj, P), A in agg.items():
    n = len(A['now']); ns = [x for x in A['next_start'] if x is not None]
    summ[f'{obj}|{P}'] = dict(n=n, now=int(sum(A['now'])), now_clean=int(sum(A['now_clean'])), any=int(sum(A['any'])),
                              next_5k=int(sum(1 for x in ns if x <= 5000)), next_20k=int(sum(1 for x in ns if x <= 20000)),
                              frac_med=float(np.median(A['frac'])), retro=bool(np.mean(A['retro']) > 0.5),
                              nominal=A.get('nominal', []))
json.dump(summ, open(out, 'w'), indent=0)
rows = sorted(summ.items(), key=lambda kv: (-kv[1]['now'] / kv[1]['n'], -kv[1]['next_5k'] / kv[1]['n']))
for k, s in rows:
    if s['now'] or s['next_5k'] >= 0.2 * s['n'] or s['frac_med'] > 0.05:
        print(f"{k:24s} n={s['n']:3d} now={s['now']:3d} clean={s['now_clean']:3d} next5k={s['next_5k']:3d} next20k={s['next_20k']:3d} any={s['any']:3d} fracmed={s['frac_med']:.3f} {'R' if s['retro'] else ''}")
