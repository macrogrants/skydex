"""Per-clone first co-orbital episode starting near now: episode.py desig P [tmin]"""
import sys, os, numpy as np, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import coclass
d, P = sys.argv[1], int(sys.argv[2]); tmin = float(sys.argv[3]) if len(sys.argv) > 3 else -2000
f = d.replace(' ', '_')
F = np.load(f'runs/{f}_fwd.npz'); B = np.load(f'runs/{f}_bwd.npz')
cat = lambda q: np.concatenate([B[q][::-1], F[q]], 0); t = np.concatenate([B['t'][::-1], F['t']])
a, e, inc, M, Om, w = (cat(q) for q in ('a', 'e', 'inc', 'M', 'Om', 'w'))
CO = set('45HQXhqx'); rows = []
for j in range(5, a.shape[1]):
    phi, r = coclass.angles(a, e, inc, M, Om, w, j, P)
    lab = coclass.classify(t, phi, a[:, j], a[:, P], e[:, j], r, coclass.SM_DEF[P])
    eps = [x for x in coclass.runs(lab, t) if x[1] >= tmin]
    if not eps: rows.append(None); continue
    s, en, ty = eps[0]
    seg = (t >= s) & (t <= en)
    # sequence of types in order
    seq = []
    for c in lab[seg]:
        if not seq or seq[-1] != c: seq.append(c)
    # time-weighted fraction per type
    fr = collections.Counter(lab[seg]); tot = seg.sum()
    rows.append((s, en, ''.join(seq), {k: round(v / tot, 2) for k, v in fr.items()}))
ok = [x for x in rows if x is not None]
S = np.array([x[0] for x in ok]); E = np.array([x[1] for x in ok])
print(f"{d} planet {P}: clones with an episode after {tmin:.0f} yr: {len(ok)}/{len(rows)}")
print("  start 2.5/16/50/84/97.5 %:", np.percentile(S, [2.5, 16, 50, 84, 97.5]).round(0))
print("  end   2.5/16/50/84/97.5 %:", np.percentile(E, [2.5, 16, 50, 84, 97.5]).round(0))
print("  nominal:", rows[0][:3] if rows[0] else None, rows[0][3] if rows[0] else '')
print("  type sequences:", collections.Counter(x[2][:8] for x in ok).most_common(6))
