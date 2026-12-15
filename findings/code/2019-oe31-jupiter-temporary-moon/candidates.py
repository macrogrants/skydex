"""Collect screen hits: objects with r_J < R_H and E_J < 0 at some output.
usage: candidates.py RUN  -> RUN/cands.json"""
import sys, json, collections, numpy as np
RUN = sys.argv[1]
RH = 0.35483
names = json.load(open(f'{RUN}/t0_names.json'))
hits = collections.defaultdict(list)
for fn in ('stage_log.txt', 'fwd_log.txt', 'bwd_log.txt'):
    for line in open(f'{RUN}/{fn}'):
        i, t, r, E = line.split()
        i = int(i); t = float(t); r = float(r); E = float(E)
        if r < RH and E < 0:
            hits[i].append((t, r, E))
out = []
for i, h in hits.items():
    h.sort()
    t = np.array([x[0] for x in h])
    # split into episodes (gap > 60 d)
    eps = np.split(np.arange(len(t)), np.nonzero(np.diff(t) > 60)[0] + 1)
    episodes = []
    for e in eps:
        episodes.append(dict(t0=t[e[0]], t1=t[e[-1]], yr0=2000 + (t[e[0]] - 2451545) / 365.25,
                             dur_yr=(t[e[-1]] - t[e[0]]) / 365.25,
                             rmin=min(h[k][1] for k in e), Emin=min(h[k][2] for k in e)))
    n = names[i]
    out.append(dict(idx=i, name=n['full_name'].strip(), pdes=n['pdes'], kind=n['kind'],
                    cc=n['condition_code'], arc=n['data_arc'], nobs=n['n_obs_used'],
                    episodes=episodes, maxdur=max(e['dur_yr'] for e in episodes)))
out.sort(key=lambda o: -o['maxdur'])
json.dump(out, open(f'{RUN}/cands.json', 'w'), indent=1)
print(len(out), 'objects with E<0 inside R_H')
for o in out[:80]:
    e = max(o['episodes'], key=lambda e: e['dur_yr'])
    print(f"{o['name'][:32]:32s} {o['kind']} cc={o['cc']} arc={o['arc']} n={len(o['episodes'])} longest {e['yr0']:.1f} {e['dur_yr']:.2f}yr rmin={e['rmin']:.3f}")
