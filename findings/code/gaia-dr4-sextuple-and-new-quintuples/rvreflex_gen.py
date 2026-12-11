"""General outer-reflex test on per-transit RVs (from rvreflex_xc.py).
Model: gamma + inner Keplerian (Gaia P, e, omega, T_peri fixed; amplitude free, since a blended SB2 CCF
under-reads it) + outer Keplerian (Gaia astrometric P, e, T_peri fixed; K free, omega free or fixed).
Expected K for the photocentre orbit with a dark companion (the minimum for the unresolved light centre):
K = 2 pi a0 sin i / (P sqrt(1-e^2)). Gaia T_peri is days from J2016.0; RV times are days from J2010.0 (+2191.5).
Usage: python rvreflex_gen.py rv.txt  Pin ein win Tin  Pout eout wout Tout a0_mas plx_mas inc_deg"""
import sys, numpy as np
a = sys.argv; t, v = np.loadtxt(a[1]).T
Pi, ei, wi, Ti, Po, eo, wo, To, a0, plx, inc = map(float, a[2:13]); Ti += 2191.5; To += 2191.5
def nu(t, P, e, T):
    M = 2*np.pi*(t-T)/P; E = M.copy()
    for _ in range(60): E = E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2))
ni, no = nu(t, Pi, ei, Ti), nu(t, Po, eo, To)
inner = np.cos(ni+np.radians(wi)) + ei*np.cos(np.radians(wi))
def lsq(cols):
    X = np.array(cols).T; b = np.linalg.lstsq(X, v, rcond=None)[0]; r = v-X@b
    s = np.sqrt((r**2).sum()/(len(v)-X.shape[1])); C = np.linalg.inv(X.T@X)*s**2; return b, C, s, (r**2).sum()
base = [np.ones_like(t), inner]
b0, C0, s0, c0 = lsq(base)
print(f"N={len(t)}  inner amplitude {b0[1]:.2f}+-{np.sqrt(C0[1,1]):.2f} km/s  rms (no outer) {s0:.2f}")
b, C, s, c1 = lsq(base+[np.cos(no)+eo, -np.sin(no)])
K = np.hypot(b[2], b[3]); w = np.degrees(np.arctan2(b[3], b[2])) % 360
Ks = [np.hypot(*np.random.default_rng(k).multivariate_normal(b[2:], C[2:, 2:])) for k in range(4000)]
Kexp = 2*np.pi*(a0/plx)*1.495978707e8*abs(np.sin(np.radians(inc)))/(Po*86400*np.sqrt(1-eo**2))
print(f"outer, omega free: K {K:.2f}+-{np.std(Ks):.2f}  omega {w:.0f} (Gaia {wo:.0f})  rms {s:.2f}   expected >= {Kexp:.2f} km/s")
for wf in (wo, wo+180):
    wr = np.radians(wf); col = np.cos(no+wr)+eo*np.cos(wr); bb, CC, ss, _ = lsq(base+[col]); e = np.sqrt(CC[2,2])
    print(f"  omega fixed {wf%360:.0f}: K {bb[2]:.2f}+-{e:.2f}   shortfall vs expected {(Kexp-bb[2])/e:.1f} sigma")
