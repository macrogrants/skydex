"""IAS15 check with Sun and all 8 planet barycentres as separate bodies (DE440s), one object, optional massless planet.
Usage: encounters.py STATES.npz NAME T_yr out.npz [massless NAIF id]. Records, every 1 yr: phi vs Uranus and Neptune
(barycentric mean longitudes), a, and distances to Jupiter, Saturn, Uranus, Neptune."""
import sys, os, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qslib as Q
fn, name, T, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
ml = int(sys.argv[5]) if len(sys.argv) > 5 else None
D = np.load(fn, allow_pickle=True); k = list(map(str, D['names'])).index(name); s = D['states'][k]
YR = 365.25
res = {}
for sign in (1, -1):
    sim = rebound.Simulation(); sim.G = 1.0; sim.integrator = 'ias15'
    for b in (10, 1, 2, 3, 4, 5, 6, 7, 8):
        p, v = Q.body(b, Q.JD0); m = Q.GM[b] * (1e-6 if b == ml else 1.0)
        sim.add(m=m * YR ** 2, x=p[0], y=p[1], z=p[2], vx=v[0] * YR, vy=v[1] * YR, vz=v[2] * YR)
    sim.add(m=0.0, x=s[0], y=s[1], z=s[2], vx=s[3] * YR, vy=s[4] * YR, vz=s[5] * YR)
    sim.N_active = 9; sim.testparticle_type = 0; sim.move_to_com()
    mu = sum(sim.particles[i].m for i in range(9))
    n = int(abs(T)); rows = []
    for i in range(n + 1):
        sim.integrate(sign * i, exact_finish_time=1)
        P = sim.particles
        r = np.array([[P[j].x, P[j].y, P[j].z] for j in (5, 6, 7, 8, 9)]); v = np.array([[P[j].vx, P[j].vy, P[j].vz] for j in (5, 6, 7, 8, 9)])
        a, e, inc, Om, w, M = Q.elements(r, v, np.full(5, mu))
        lam = (Om + w + M)
        d = np.linalg.norm(r[:4] - r[4], axis=1)
        rows.append([sign * i, a[4], e[4], (lam[4] - lam[2] + np.pi) % (2 * np.pi) - np.pi, (lam[4] - lam[3] + np.pi) % (2 * np.pi) - np.pi, *d, np.linalg.norm(r[4])])
    res[sign] = np.array(rows)
A = np.vstack([res[-1][::-1], res[1][1:]])
np.savez(out, t=A[:, 0], a=A[:, 1], e=A[:, 2], phiU=A[:, 3], phiN=A[:, 4], dJ=A[:, 5], dS=A[:, 6], dU=A[:, 7], dN=A[:, 8], r=A[:, 9])
print('min dS %.2f au at %d yr; min dU %.2f au at %d yr; min dJ %.2f au' % (A[:, 6].min(), A[np.argmin(A[:, 6]), 0], A[:, 7].min(), A[np.argmin(A[:, 7]), 0], A[:, 5].min()))
