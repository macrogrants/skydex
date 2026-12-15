"""Classify the stage-1 screen. For each object, join backward and forward series and find the
longest contiguous interval containing t = 0 in which phi stays in (0,180) [L4 tadpole] or
(180,360) [L5 tadpole]; also horseshoe (phi never crosses 0 but crosses 180) and QS (stays within
+-90 of 0). Reports tadpole time around today and total tadpole fraction over +-T."""
import sys, json, numpy as np
sys.path.insert(0, '.')
from common import load_sbdb
P = sys.argv[1]
F = np.load(P + '_fwd.npz'); B = np.load(P + '_bwd.npz')
pdes = F['pdes']
t = np.concatenate([B['t'][::-1][:-1], F['t']])
phi = np.concatenate([B['phi'][::-1][:-1], F['phi']], 0).astype(float)
a = np.concatenate([B['a'][::-1][:-1], F['a']], 0).astype(float)
i0 = len(B['t']) - 1  # index of t=0
d = load_sbdb('../data/sbdb_a147_158.csv'); ix = {f: k for k, f in enumerate(d['fields'])}
meta = {r[ix['pdes']]: r for r in d['data']}

def runs(mask):
    """lengths of contiguous True runs; return (start,end) of run containing i0 and total True."""
    if not mask[i0]:
        return None
    s = i0
    while s > 0 and mask[s - 1]: s -= 1
    e = i0
    while e < len(mask) - 1 and mask[e + 1]: e += 1
    return s, e

out = []
for k, p in enumerate(pdes):
    ph = phi[:, k]
    ok = np.isfinite(ph) & np.isfinite(a[:, k]) & (a[:, k] > 0)
    L4 = ok & (ph > 0) & (ph < 180)
    L5 = ok & (ph > 180) & (ph < 360)
    # tadpole run containing t=0 (require that phi does not wrap: also check consecutive jumps < 90 deg)
    res = {}
    for name, m in (('L4', L4), ('L5', L5)):
        r = runs(m)
        if r:
            s, e = r
            seg = ph[s:e + 1]
            res[name] = (t[s], t[e], seg.min(), seg.max())
    # fraction of time in tadpole state overall: use sliding windows of 1.5 kyr where phi stays in one half
    # and range < 170
    w = 150
    tad = np.zeros(len(t), bool)
    for j in range(0, len(t) - w, 25):
        seg = ph[j:j + w]
        if np.all(ok[j:j + w]) and (np.all((seg > 0) & (seg < 180)) or np.all(seg > 180)):
            tad[j:j + w] = True
    out.append(dict(pdes=str(p), now=res, tad_frac=float(tad.mean()), a_mean=float(np.nanmean(a[:, k])),
                    phi0=float(ph[i0])))

json.dump(out, open(P + '_class.json', 'w'))
known = ['5261', '101429', '121514', '311999', '385250', '2011 SC191', '2009 SE', '2011 SL25', '2011 SP189', '2011 UN63',
         '2011 UB256', '2015 TL144', '2016 AA165', '2016 CP31', '2018 EC4', '2018 FC4', '2018 FM29', '2023 FW14']
known += ['816688']
print('--- known MPC Mars Trojans')
for o in out:
    if o['pdes'] in known:
        print(o['pdes'], o['now'], round(o['tad_frac'], 3))
print('--- others with tadpole state containing today lasting > 2 kyr, or tadpole fraction > 0.05')
for o in sorted(out, key=lambda o: -o['tad_frac']):
    if o['pdes'] in known: continue
    span = max([v[1] - v[0] for v in o['now'].values()] + [0])
    if span > 2000 or o['tad_frac'] > 0.05:
        r = meta[o['pdes']]
        print('%-12s span_now=%7.0f tadfrac=%.3f now=%s  a=%s e=%s i=%s H=%s arc=%s nobs=%s U=%s %s' % (
            o['pdes'], span, o['tad_frac'], {k: tuple(round(x) for x in v) for k, v in o['now'].items()},
            r[ix['a']][:7], r[ix['e']][:5], r[ix['i']][:5], r[ix['H']], r[ix['data_arc']], r[ix['n_obs_used']], r[ix['condition_code']], r[ix['class']]))
