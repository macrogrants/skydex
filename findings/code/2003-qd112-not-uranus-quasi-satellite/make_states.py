"""Nominal barycentric ecliptic J2000 states at JD0 for all candidates (from SBDB or MPC elements)."""
import json, sys, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qslib as Q
from astropy.time import Time

def mpc_epoch(p):
    cen = {'I': 1800, 'J': 1900, 'K': 2000}[p[0]]
    y = cen + int(p[1:3]); dig = '0123456789ABCDEFGHIJKLMNOPQRSTUV'
    return Time(f'{y}-{dig.index(p[3]):02d}-{dig.index(p[4]):02d}', scale='tt').tdb.jd

C = json.load(open('data/candidates.json'))
names, zones, X, ep = [], [], [], []
for k, r in C.items():
    if r['src'] == 'sbdb':
        e = float(r['e']); epoch = float(r['epoch'])
        if r['ma'] is not None:
            rr, vv = Q.kep2state(float(r['a']), e, float(r['i']), float(r['om']), float(r['w']), float(r['ma']), Q.GMSUN)
        else:
            rr, vv = Q.cometary2state(float(r['q']), e, float(r['i']), float(r['om']), float(r['w']), float(r['tp']), epoch, Q.GMSUN)
    else:
        epoch = mpc_epoch(r['epoch_packed'])
        rr, vv = Q.kep2state(r['a'], r['e'], r['i'], r['om'], r['w'], r['ma'], Q.GMSUN)
    ps, vs = Q.body(10, epoch)
    X.append(np.r_[rr + ps, vv + vs]); ep.append(epoch); names.append(k); zones.append(r['zone'])
X = np.array(X); ep = np.array(ep)
print('epochs range', ep.min(), ep.max(), 'n not at JD0:', np.sum(np.abs(ep - Q.JD0) > 1e-6))
S = Q.propagate(X, ep, Q.JD0)
np.savez('data/states_nominal.npz', names=np.array(names), zones=np.array(zones), states=S, jd0=Q.JD0)
mu = sum(Q.GM.values())
a, e, inc, *_ = Q.elements(S[:, :3], S[:, 3:], mu)
print('bary a range U:', a[np.array(zones) == 'U'].min(), a[np.array(zones) == 'U'].max())
print('bary a range N:', a[np.array(zones) == 'N'].min(), a[np.array(zones) == 'N'].max())
