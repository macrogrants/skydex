"""D7: as D5, and also writes every grid node (rho, chi2, elements) to <tag>_grid.csv for ranges. D5: D3_jointfit.py unchanged except that it writes to work/satellite/D/ranges/ and adds the per-position residuals (<tag>_residuals.csv).
D3 (RULES_D_2026-12-12.txt with D-1): one N-body orbit fitted to two tracks of field r141 seen on different dates.
Fit procedure copied from findings/code/roman-1020-two-visit-object-52au/20_jointfit.py (own published entry): attributable at the
reference epoch of the longer track plus rho and radial velocity; coarse grid rho 1-300 au (2.5% steps) x 31 bound radial
velocities, Gauss-Newton on the four angles at every node, one 3x3 refinement of nodes within delta chi2 60, least-squares polish.
Model code/movers/orbfit.py (N-body, Sun + 8 planets, light-time), imported unchanged. Observer: Roman's heliocentric state from
the exposure metadata (columns Rx..Vz of the obs tables, as C1) plus the model's Sun, i.e. no Horizons query. No frame offset.
Errors: per track and axis, rms of a straight-line fit to its own positions (n-2 dof), floored at 5 mas.
usage: D3_jointfit.py <obsX.csv> <obsY.csv> <tag> [--shift dE,dN] [--mirror]   (shift/mirror act on Y: controls)
-> work/satellite/D/fits/<tag>.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, time, numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, "code/movers")
import orbfit as of
from astropy.time import Time
from scipy.optimize import least_squares
fx, fy, tag = sys.argv[1:4]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
OUT = "work/satellite/D/ranges"; os.makedirs(OUT, exist_ok=True); RA0, DEC0 = 140.84, 26.88; T_ = time.time()
def load(f):
    o = pd.read_csv(f).sort_values("mjd").reset_index(drop=True); t = (o.mjd.values - o.mjd.mean()) * 24
    c = np.cos(np.radians(o.dec.mean())); s = []
    for y in (o.ra.values * c * 3600, o.dec.values * 3600):
        A = np.c_[np.ones_like(t), t]; r = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]; s.append(max(np.sqrt((r ** 2).sum() / max(len(t) - 2, 1)), 0.005))
    o["sig_ra"], o["sig_dec"] = s; return o
X = load(fx); Y = load(fy); ctrl = "none"
if "--shift" in sys.argv:
    sE, sN = [float(v) for v in arg("--shift", "0,0").split(",")]; Y["ra"] += sE / 3600 / np.cos(np.radians(Y.dec)); Y["dec"] += sN / 3600; ctrl = "shift %+.1f %+.1f" % (sE, sN)
if "--mirror" in sys.argv:
    Y["ra"] = 2 * RA0 - Y.ra; Y["dec"] = 2 * DEC0 - Y.dec; ctrl = "mirror"
D = pd.concat([X.assign(trk=0), Y.assign(trk=1)]).sort_values("mjd").reset_index(drop=True); n = len(D)
tobs = Time(D.mjd.values, format="mjd", scale="utc").tdb.mjd; visit = D.trk.values
ora = np.radians(D.ra.values); odec = np.radians(D.dec.values); cosd = np.cos(odec); sg = np.r_[D.sig_ra.values, D.sig_dec.values]
eph = of.Ephem(tobs.min() - 30, tobs.max() + 30); sun = eph.sp(tobs).reshape(-1, len(of.BODIES), 3)[:, 0, :]; sunv = eph.sp(tobs, 1).reshape(-1, len(of.BODIES), 3)[:, 0, :]
RR = D[["Rx", "Ry", "Rz"]].values + sun; VV = D[["Vx", "Vy", "Vz"]].values + sunv; GMT = of.GMTOT
m0 = visit == (0 if (visit == 0).sum() >= (visit == 1).sum() else 1); t0 = float(tobs[m0].mean()); k0 = int(np.argmin(np.abs(tobs - t0))); Rref = RR[k0] + VV[k0] * (t0 - tobs[k0]); Vref = VV[k0]
def res(p):
    r, v = of.state_from_attr(p, Rref, Vref); ra, dec, _ = of.observe(eph, r, v, t0, tobs, RR); dra = (ra - ora[:, None] + np.pi) % (2 * np.pi) - np.pi
    return (np.concatenate([dra * cosd[:, None], dec - odec[:, None]]).T * of.ASEC) / sg[None, :]
th = tobs[m0] - t0; Am = np.c_[np.ones(m0.sum()), th]; ca = np.linalg.lstsq(Am, ora[m0] * np.cos(odec[m0].mean()), rcond=None)[0]; cdl = np.linalg.lstsq(Am, odec[m0], rcond=None)[0]
a0 = np.array([ca[0] / np.cos(odec[m0].mean()), cdl[0], ca[1], cdl[1]]); n_, e_, nn_ = [b[0] for b in of.basis(a0[0:1], a0[1:2])]; HS = np.array([1e-8, 1e-8, 1e-10, 1e-10])
def rd_bounds(rho):
    w = Vref[None, :] + rho[:, None] * (a0[2] * e_ + a0[3] * nn_)[None, :]; rr = np.linalg.norm(Rref[None, :] + rho[:, None] * n_[None, :], axis=1)
    b = w @ n_; c = (w * w).sum(1) - 2 * GMT / rr; disc = b * b - c; ok = disc > 0; sq = np.sqrt(np.where(ok, disc, np.nan)); return -b - sq, -b + sq
def fit_nodes(lr, f, p4=None, nit=7):
    rho = np.exp(lr); lo, hi = rd_bounds(rho); ok = np.isfinite(lo); lr, f, rho, lo, hi = lr[ok], f[ok], rho[ok], lo[ok], hi[ok]; N = len(rho)
    p = np.c_[np.tile(a0, (N, 1)) if p4 is None else p4[ok], rho, lo + f * (hi - lo)]
    for it in range(nit):
        r0 = res(p); J = np.zeros((N, r0.shape[1], 4))
        for k in range(4): dp = np.zeros(6); dp[k] = HS[k]; J[:, :, k] = (res(p + dp[None, :]) - r0) / HS[k]
        AA = np.einsum("nij,nik->njk", J, J); bb = np.einsum("nij,ni->nj", J, r0)
        p[:, :4] += -np.linalg.solve(AA + 1e-12 * np.eye(4)[None] * np.trace(AA, axis1=1, axis2=2)[:, None, None], bb[..., None])[..., 0]
    return lr, f, p, (res(p) ** 2).sum(1)
DLR = 0.025; NF = 31; G = [a.ravel() for a in np.meshgrid(np.arange(0.0, np.log(300.0), DLR), (np.arange(NF) + 0.5) / NF, indexing="ij")]
LR, FF, PP, CH = fit_nodes(G[0], G[1]); dlr, df = DLR / 3, 1.0 / NF / 3
sel = np.where(CH - CH.min() < 60)[0]
if len(sel) > 4000: sel = sel[np.argsort(CH[sel])[:4000]]
off = [(i * dlr, j * df) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0)]
a1, b1, c1, e1 = fit_nodes(np.concatenate([LR[sel] + a for a, b in off]), np.clip(np.concatenate([FF[sel] + b for a, b in off]), 1e-4, 1 - 1e-4), np.concatenate([PP[sel, :4]] * len(off)), nit=4)
LR = np.r_[LR, a1]; PP = np.r_[PP, c1]; CH = np.r_[CH, e1]; ib = int(np.argmin(CH)); p0 = PP[ib].copy(); sc = np.array([1e-7, 1e-7, 1e-9, 1e-9, 0.002 * p0[4], 2e-6])
sol = least_squares(lambda q: res((p0 + q * sc)[None, :])[0], np.zeros(6), diff_step=1e-2, max_nfev=120); pb = p0 + sol.x * sc; chib = 2 * sol.cost
if chib > CH[ib]: pb, chib = p0, CH[ib]
rb = res(pb[None])[0] * sg; rE, rN = rb[:n], rb[n:]; r, v = of.state_from_attr(pb[None], Rref, Vref); el = of.elements_helio(eph, r, v, t0)
# best bound node (in case the polished best is unbound)
r_, v_ = of.state_from_attr(PP, Rref, Vref); elg = of.elements_helio(eph, r_, v_, t0); bnd = (elg["e"] < 1) & (elg["a"] > 0)
jb = int(np.argmin(np.where(bnd, CH, np.inf))) if bnd.any() else -1
out = dict(tag=tag, X=fx, Y=fy, control=ctrl, n=n, nX=int((visit == 0).sum()), nY=int((visit == 1).sum()), chi2=float(chib), dof=2 * n - 6, chi2_dof=float(chib / (2 * n - 6)), rms_mas=float(np.sqrt((rb ** 2).mean()) * 1e3),
           visit_mean_mas=[[float(rE[visit == k].mean() * 1e3), float(rN[visit == k].mean() * 1e3)] for k in (0, 1)], sig_mas=[[float(X.sig_ra[0] * 1e3), float(X.sig_dec[0] * 1e3)], [float(Y.sig_ra[0] * 1e3), float(Y.sig_dec[0] * 1e3)]],
           rho=float(pb[4]), a=float(el["a"][0]), e=float(el["e"][0]), inc=float(el["inc"][0]), q=float(el["q"][0]), r=float(el["r"][0]), bound=bool(0 <= el["e"][0] < 1 and el["a"][0] > 0),
           best_bound_chi2=float(CH[jb]) if jb >= 0 else None, best_bound=dict(rho=float(PP[jb, 4]), a=float(elg["a"][jb]), e=float(elg["e"][jb]), inc=float(elg["inc"][jb])) if jb >= 0 else None,
           nodes=int(len(CH)), seconds=round(time.time() - T_, 1))
c = out["chi2_dof"]; vm = np.abs(np.array(out["visit_mean_mas"])).max()
out["pass_a"] = bool(c <= 2); out["pass_b"] = bool(vm < 10); out["pass_c"] = out["bound"]
out["link"] = out["pass_a"] and out["pass_b"] and out["pass_c"]
json.dump(out, open("%s/%s.json" % (OUT, tag), "w"), indent=1); print(json.dumps({k: out[k] for k in ("tag", "control", "chi2_dof", "rms_mas", "visit_mean_mas", "rho", "a", "e", "inc", "link", "seconds")}))
D.assign(mjd_tdb=tobs, res_E_mas=rE * 1e3, res_N_mas=rN * 1e3).to_csv("%s/%s_residuals.csv" % (OUT, tag), index=False)
pd.DataFrame(dict(rho=PP[:, 4], chi2=CH, dchi2=CH - min(CH.min(), chib), a=elg["a"], e=elg["e"], inc=elg["inc"], q=elg["q"], r=elg["r"], bound=bnd)).to_csv("%s/%s_grid.csv" % (OUT, tag), index=False)
