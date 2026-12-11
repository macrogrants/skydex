"""Period uncertainty for the deep-dip clock: bootstrap over the 2014-Apr 2025 dip episodes (>= 1.0 mag), 500 draws."""
import csv, sys, json, numpy as np
rows = list(csv.DictReader(open(sys.argv[1]))); thr = 1.0
mjd = np.array([float(r['mjd']) for r in rows]); o = np.argsort(mjd); mjd = mjd[o]
dip = np.array([float(r['dmag_max']) for r in rows])[o] >= thr
def episodes(flags, gap=15.0):
    idx = np.where(flags)[0]; eps, cur = [], [idx[0]]
    for i in idx[1:]:
        if mjd[i]-mjd[cur[-1]] <= gap: cur.append(i)
        else: eps.append(cur); cur = [i]
    eps.append(cur); return eps
train = (mjd >= 57000) & (mjd < 60770)
te = np.array([np.median(mjd[e]) for e in episodes(dip & train)])
P = np.linspace(100, 118, 3601)
def best(t): return float(P[np.argmax(np.abs(np.exp(2j*np.pi*np.outer(1/P, t)).sum(1))**2/len(t))])
rng = np.random.default_rng(1); Ps = [best(rng.choice(te, len(te))) for _ in range(500)]
print(json.dumps(dict(threshold_mag=thr, n_train_episodes=int(len(te)), P=best(te), P_boot_sd=float(np.std(Ps)),
                      P_boot_p16_p84=[float(np.percentile(Ps, 16)), float(np.percentile(Ps, 84))]), indent=1))
