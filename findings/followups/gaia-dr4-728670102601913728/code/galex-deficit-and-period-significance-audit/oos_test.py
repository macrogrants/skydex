"""Out-of-sample phase test: period and phase from 2014-Apr 2025 episodes, tested on pre-2014 episodes with a V-test
(alignment with the predicted phase). Null: seasonal circular shifts of the pre-2014 dip flags only."""
import csv, sys, json, numpy as np
rng = np.random.default_rng(7)
rows = list(csv.DictReader(open(sys.argv[1]))); thr = float(sys.argv[2])
mjd = np.array([float(r['mjd']) for r in rows]); o = np.argsort(mjd); mjd = mjd[o]
dip = (np.array([float(r['dmag_max']) for r in rows])[o] >= thr)
season = np.concatenate([[0], np.cumsum(np.diff(mjd) > 60)])
def episodes(flags, gap=15.0):
    idx = np.where(flags)[0]
    if not len(idx): return np.array([])
    eps, cur = [], [idx[0]]
    for i in idx[1:]:
        if mjd[i]-mjd[cur[-1]] <= gap: cur.append(i)
        else: eps.append(cur); cur=[i]
    eps.append(cur); return np.array([np.median(mjd[e]) for e in eps])
train = (mjd >= 57000) & (mjd < 60770); test = mjd < 57000
P = np.linspace(100, 118, 3601)
te = episodes(dip & train)
z = np.abs(np.exp(2j*np.pi*np.outer(1/P, te)).sum(1))**2/len(te); Pb = P[np.argmax(z)]
phi0 = np.angle(np.exp(2j*np.pi*te/Pb).mean())
def V(ep): return float(np.cos(2*np.pi*ep/Pb - phi0).sum()/np.sqrt(len(ep)/2)) if len(ep) else 0.0
ep_test = episodes(dip & test); v = V(ep_test)
null = []
for _ in range(5000):
    f = dip.copy()
    for s in np.unique(season[test]):
        ii = np.where(season == s)[0]; f[ii] = np.roll(dip[ii], rng.integers(len(ii)))
    null.append(V(episodes(f & test)))
null = np.array(null)
print(json.dumps({"thr": thr, "train_P": float(Pb), "n_train": int(len(te)), "n_test": int(len(ep_test)), "V_test": v,
  "p_seasonal_null": float((1+(null >= v).sum())/(1+len(null))), "null_mean": float(null.mean()), "null_sd": float(null.std())}))
