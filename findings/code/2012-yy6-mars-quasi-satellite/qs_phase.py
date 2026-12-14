"""Usage: qs_phase.py clones.npz [limit_deg]
QS phase around the present: longest interval containing t=0 with |phi| < LIM, and libration turning points inside it."""
import sys, numpy as np
LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 120
Z = np.load(sys.argv[1], allow_pickle=True); t, P = Z['t'], Z['PHI']; jd = float(Z['jd_epoch'])
yr0 = 2000 + (jd - 2451545.0) / 365.25
i0 = int(np.argmin(abs(t))); out = []
for j in range(P.shape[1]):
    p = P[:, j]; ok = np.abs(p) < LIM
    if not ok[i0]: out.append(None); continue
    a = i0
    while a > 0 and ok[a - 1]: a -= 1
    b = i0
    while b < len(t) - 1 and ok[b + 1]: b += 1
    seg = p[a:b + 1]; k = 20
    s = np.convolve(seg, np.ones(k) / k, 'same') if len(seg) > 3 * k else seg
    d = np.sign(np.diff(s)); idx = np.where(d[1:] * d[:-1] < 0)[0] + 1
    mx = [s[i] for i in idx if s[i] > 0 and d[i - 1] > 0]; mn = [s[i] for i in idx if s[i] < 0 and d[i - 1] < 0]
    out.append((t[a] + yr0, t[b] + yr0, len(mx) > 0 and len(mn) > 0, float(p[i0]), float(seg.min()), float(seg.max())))
n = len(out) - 1; got = [o for o in out[1:] if o]
lib = [o for o in got if o[2]]
print(sys.argv[1].split('/')[-1][:-4], f'epoch {yr0:.1f}; nominal', None if out[0] is None else tuple(round(x, 1) if isinstance(x, float) else x for x in out[0]))
st = np.array([o[0] for o in got]); en = np.array([o[1] for o in got])
print(f'  {len(got)}/{n} clones have |phi|<{LIM:.0f} now; {len(lib)}/{n} also turn on both sides of 0 inside it (true libration)')
if got: print(f'  phase start {np.median(st):.0f} [{np.percentile(st,16):.0f},{np.percentile(st,84):.0f}] end {np.median(en):.0f} [{np.percentile(en,16):.0f},{np.percentile(en,84):.0f}] (calendar yr; integration covers {t.min()+yr0:.0f}-{t.max()+yr0:.0f})')
