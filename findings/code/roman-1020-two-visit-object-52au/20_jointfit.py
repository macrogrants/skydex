"""Orbit fit of positions from more than one Roman visit, with a choice of observer positions (rule (c) of
work/movers/r141/RULES_r141_vetting_2026-12-11.txt; also used for the CT1 consistency check).
Model (orbfit.py, a copy of the transients library): barycentric N-body, Sun + 8 planets, light-time. --twobody: heliocentric
two-body instead (Sun at rest at the origin, no planets).
Observer positions (--obs):
  horizons      JPL Horizons vectors of the spacecraft (-211) relative to the Sun's centre (500@10) at each mid-exposure time,
                plus the model's own Sun position (so the heliocentric observer vector is exactly Horizons')
  meta          exposure-metadata barycentric vector, propagated with the metadata velocity from its time tag to mid-exposure,
                used as it is in the model's barycentric frame (what code/transients/34_ct1_orbit.py does)
  meta_unprop   the metadata vector at its time tag (start minute of the exposure), NOT propagated
  meta_de441    metadata vector (propagated) minus the Sun's DE441 barycentric position from Horizons, plus the model's Sun
                (what code/movers/l2lib.roman_helio does; carries the 116 km barycentre-convention offset)
Fit: grid in distance rho and radial velocity (fraction f of the range that gives a bound barycentric orbit), the four other
parameters (and, with --frame-sys S, an offset of the later visits in each axis with a Gaussian prior of S arcsec) fitted by
Gauss-Newton at every node; nodes with small delta chi2 are subdivided three times (3x3 each time). Then a full least-squares polish
from the best node. Ranges are over bound heliocentric grid orbits with delta chi2 <= 1, 9, 11.8.
usage: 20_jointfit.py <tag> <r141|ct1|file.csv> [--obs horizons] [--frame-sys 0.005] [--twobody] [--rescale] [--shift2 dE,dN] [--levels 3]
   input columns: mjd_utc (mid-exposure), ra, dec (deg), sig_ra, sig_dec (arcsec), meta_eph_mjd, meta_[xyz]_km, meta_v[xyz]_kms
-> work/movers/r141/fit_<tag>.txt, fit_<tag>.json, fit_<tag>_samples.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, time, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of, l2lib, mlib
from astropy.time import Time
from scipy.optimize import least_squares
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
tag, src = sys.argv[1:3]; OBS = arg("--obs", "horizons"); SIGF = float(arg("--frame-sys", 0.0)); TWO = "--twobody" in sys.argv; OUT = arg("--out", mlib.W + "/r141"); os.makedirs(OUT + "/horizons", exist_ok=True); L = []
UA = {"User-Agent": "python-requests"}; AU = of.AU
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
def hvec(cmd, center, jd_tdb, name):
    f = "%s/horizons/%s.txt" % (OUT, name); tx = open(f).read() if os.path.exists(f) else None
    for k in range(4):
        if tx is not None: break
        try:
            r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", OBJ_DATA="NO", MAKE_EPHEM="YES", CSV_FORMAT="YES", COMMAND="'%s'" % cmd, EPHEM_TYPE="VECTORS", CENTER="'%s'" % center,
                             TLIST="'%s'" % " ".join("%.9f" % j for j in jd_tdb), REF_PLANE="FRAME", REF_SYSTEM="ICRF", VEC_TABLE="2", OUT_UNITS="KM-S"), headers=UA, timeout=120); r.raise_for_status()
            if "$$SOE" in r.text: tx = r.text; open(f, "w").write(tx)
        except Exception as e: print("horizons attempt failed:", repr(e)[:100], flush=True)
        time.sleep(3)
    if tx is None: raise RuntimeError("Horizons not reachable")
    a = np.array([[float(x) for x in l.split(",")[2:8]] for l in tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().splitlines()]); assert len(a) == len(jd_tdb); return a
def build(src):
    if src == "r141":
        import io, asdf; cf = OUT + "/meta_cache.json"; MC = json.load(open(cf)) if os.path.exists(cf) else {}; rows = []
        def meta(exp, filt, det):          # exposure metadata straight from the public L2 wcs file (51 KB)
            k = "%s_wfi%02d_%s" % (exp, det, filt)
            if k not in MC:
                rq = requests.get("https://stpubdata.s3.amazonaws.com/roman/public/1020/L2/%s_wcs.asdf" % k, headers=UA, timeout=120); rq.raise_for_status()
                with asdf.open(io.BytesIO(rq.content)) as af:
                    m = af["roman"]["meta"]; e = m["ephemeris"]; MC[k] = dict(start=str(m["exposure"]["start_time"]), end=str(m["exposure"]["end_time"]), eph=float(e["time"]), r=[float(e["spatial_x"]), float(e["spatial_y"]), float(e["spatial_z"])],
                                                                             v=[float(e["velocity_x"]), float(e["velocity_y"]), float(e["velocity_z"])], type=str(e["type"]))
                json.dump(MC, open(cf, "w"))
            return MC[k]
        for stare, sid in (("1020_1024_r141", "1020_1024_r141_S5_000"), ("1020_1101_r141", "1020_1101_r141_S5_003")):
            d = pd.read_csv("%s/search/%s_S5_survivor_dets.csv" % (mlib.W, stare)); d = d[d.sid == sid]
            for r in d.itertuples():
                m = meta(r.exp, r.filt, int(r.det)); ts = Time(m["start"], scale="utc"); te = Time(m["end"], scale="utc"); mid = (ts + (te - ts) / 2).mjd
                rows.append(dict(exp=r.exp, filt=r.filt, det=int(r.det), mjd_utc=mid, mjd_search=r.mjd, start_utc=m["start"], end_utc=m["end"], ra=r.ra_psf, dec=r.dec_psf, sig_ra=r.sig, sig_dec=r.sig, cat_ra_err=r.ra_psf_err, cat_dec_err=r.dec_psf_err,
                                 psf_flux=r.psf_flux, psf_flux_err=r.psf_flux_err, image_flags=int(r.image_flags), fwhm=r.fwhm, x_psf=r.x_psf, y_psf=r.y_psf, meta_eph_mjd=m["eph"], meta_x_km=m["r"][0], meta_y_km=m["r"][1], meta_z_km=m["r"][2],
                                 meta_vx_kms=m["v"][0], meta_vy_kms=m["v"][1], meta_vz_kms=m["v"][2]))
        return pd.DataFrame(rows)
    if src == "ct1":
        A = pd.read_csv("skydex/ct1/astrometry.csv"); rows = []
        for r in A.itertuples():
            tm, te, rb, vb = l2lib.exp_meta("1049", r.exp, r.filt)
            rows.append(dict(exp=r.exp, filt=r.filt, det=int(r.det), mjd_utc=r.mjd_utc, ra=r.ra_deg, dec=r.dec_deg, sig_ra=float(np.hypot(r.ra_err_arcsec, 0.015)), sig_dec=float(np.hypot(r.dec_err_arcsec, 0.015)), meta_mid_mjd=tm.mjd, meta_eph_mjd=te.mjd,
                             meta_x_km=rb[0], meta_y_km=rb[1], meta_z_km=rb[2], meta_vx_kms=vb[0], meta_vy_kms=vb[1], meta_vz_kms=vb[2], pub_bary_x_au=r.roman_bary_x_au, pub_bary_y_au=r.roman_bary_y_au, pub_bary_z_au=r.roman_bary_z_au, pub_mjd_tdb=r.mjd_tdb))
        return pd.DataFrame(rows)
    return pd.read_csv(src)
D = build(src).sort_values("mjd_utc").reset_index(drop=True); D.to_csv("%s/input_%s.csv" % (OUT, src if src in ("r141", "ct1") else tag), index=False)
tu = Time(D.mjd_utc.values, format="mjd", scale="utc"); tobs = tu.tdb.mjd; n = len(D); visit = np.r_[0, np.cumsum(np.diff(tobs) > 1.0)]; later = (visit > 0).astype(float)
if "--shift2" in sys.argv:      # robustness test: move the later visits by a fixed offset (arcsec E, N)
    sE, sN = [float(x) for x in arg("--shift2", "0,0").split(",")]; D.loc[visit > 0, "ra"] += sE / 3600 / np.cos(np.radians(D.dec[visit > 0])); D.loc[visit > 0, "dec"] += sN / 3600
ora = np.radians(D.ra.values); odec = np.radians(D.dec.values); sra = D.sig_ra.values.astype(float).copy(); sde = D.sig_dec.values.astype(float).copy(); cosd = np.cos(odec)
eph = of.Ephem(tobs.min() - 30, tobs.max() + 30); sunp = lambda t: eph.sp(t).reshape(-1, len(of.BODIES), 3)[:, 0, :]; sunv = lambda t: eph.sp(t, 1).reshape(-1, len(of.BODIES), 3)[:, 0, :]
for c_ in ("meta_x_km", "meta_y_km", "meta_z_km", "meta_vx_kms", "meta_vy_kms", "meta_vz_kms", "meta_eph_mjd"):
    if c_ not in D: D[c_] = np.nan          # tables without the metadata record: only --obs horizons is meaningful
mr = D[["meta_x_km", "meta_y_km", "meta_z_km"]].values; mv = D[["meta_vx_kms", "meta_vy_kms", "meta_vz_kms"]].values; dts = (D.mjd_utc.values - D.meta_eph_mjd.values) * 86400.0
key = "%s_n%d_%.5f" % (src if src in ("r141", "ct1") else tag, n, tobs[0]); H = hvec("-211", "500@10", tu.tdb.jd, "roman_helio_" + key)
RR_h = H[:, :3] / AU + sunp(tobs); VV_h = H[:, 3:] * 86400 / AU + sunv(tobs)
if OBS == "horizons": RR, VV = RR_h, VV_h
elif OBS == "meta": RR = (mr + mv * dts[:, None]) / AU; VV = mv * 86400 / AU
elif OBS == "meta_unprop": RR = mr / AU; VV = mv * 86400 / AU
elif OBS == "meta_de441": S = hvec("10", "500@0", tu.tdb.jd, "sun_bary_" + key); RR = (mr + mv * dts[:, None] - S[:, :3]) / AU + sunp(tobs); VV = (mv - S[:, 3:]) * 86400 / AU + sunv(tobs)
else: raise SystemExit("unknown --obs")
dR = (RR - RR_h) * AU; P("fit %s: %d positions in %d visits (%s); arc %.3f d; observer '%s'%s%s" % (tag, n, visit.max() + 1, ", ".join("%d" % (visit == v).sum() for v in range(visit.max() + 1)), tobs.max() - tobs.min(), OBS, "; heliocentric two-body" if TWO else "; N-body", "; frame offset prior %.1f mas" % (SIGF * 1e3) if SIGF > 0 else ""))
P("observer vector used minus Horizons-consistent vector (heliocentric, km): mean (%+.1f, %+.1f, %+.1f), per-visit norms %s; mid-exposure minus metadata time tag: %.1f to %.1f s" % (*dR.mean(0), " ".join("%.1f" % np.linalg.norm(dR[visit == v].mean(0)) for v in range(visit.max() + 1)), dts.min(), dts.max()))
GMT = of.GMTOT
if TWO:
    RR = RR - sunp(tobs); VV = VV - sunv(tobs)
    class Zero:
        def pos(self, t): return np.zeros((1, 3))
    eph_fit = Zero(); of.GM = of.K2 * np.array([1.0]); GMT = of.K2
else: eph_fit = eph
if "--rescale" in sys.argv:      # per-visit linear fits; errors scaled so that chi2/dof = 1 where it is below 1 (labelled, not the headline)
    for v in range(visit.max() + 1):
        m = visit == v; A_ = np.c_[np.ones(m.sum()), tobs[m] - tobs[m].mean(), (tobs[m] - tobs[m].mean()) ** 2]; c2 = 0
        for y, s in ((ora[m] * cosd[m] * of.ASEC, sra[m]), (odec[m] * of.ASEC, sde[m])): c = np.linalg.lstsq(A_ / s[:, None], y / s, rcond=None)[0]; c2 += (((A_ @ c - y) / s) ** 2).sum()
        k = np.sqrt(c2 / (2 * m.sum() - 6)); P("visit %d: quadratic-fit chi2/dof %.2f -> errors scaled by %.2f" % (v + 1, k * k, min(k, 1.0))); sra[m] *= min(k, 1.0); sde[m] *= min(k, 1.0)
sg = np.r_[sra, sde]; m0 = visit == np.argmax(np.bincount(visit)); t0 = float(tobs[m0].mean()); k0 = int(np.argmin(np.abs(tobs - t0))); Rref = RR[k0] + VV[k0] * (t0 - tobs[k0]); Vref = VV[k0]
JS = np.zeros((2 * n + 2, 2)); JS[:n, 0] = later / sra; JS[n:2 * n, 1] = later / sde
if SIGF > 0: JS[2 * n, 0] = 1 / SIGF; JS[2 * n + 1, 1] = 1 / SIGF
def res_c(p, s):
    """p (N,6) attributable + rho, rhodot; s (N,2) offset of later visits (arcsec). returns (N, 2n+2) normalised residuals"""
    r, v = of.state_from_attr(p, Rref, Vref); ra, dec, _ = of.observe(eph_fit, r, v, t0, tobs, RR); dra = (ra - ora[:, None] + np.pi) % (2 * np.pi) - np.pi
    o = np.concatenate([dra * cosd[:, None], dec - odec[:, None]]).T * of.ASEC; o[:, :n] += s[:, 0:1] * later[None, :]; o[:, n:] += s[:, 1:2] * later[None, :]; o = o / sg[None, :]
    return np.concatenate([o, s / SIGF if SIGF > 0 else np.zeros_like(s)], axis=1)
th = tobs[m0] - t0; Am = np.c_[np.ones(m0.sum()), th]; ca = np.linalg.lstsq(Am, ora[m0] * np.cos(odec[m0].mean()), rcond=None)[0]; cdl = np.linalg.lstsq(Am, odec[m0], rcond=None)[0]
a0 = np.array([ca[0] / np.cos(odec[m0].mean()), cdl[0], ca[1], cdl[1]]); n_, e_, nn_ = [b[0] for b in of.basis(a0[0:1], a0[1:2])]; HS = np.array([1e-8, 1e-8, 1e-10, 1e-10])
def rd_bounds(rho):
    w = Vref[None, :] + rho[:, None] * (a0[2] * e_ + a0[3] * nn_)[None, :]; rr = np.linalg.norm(Rref[None, :] + rho[:, None] * n_[None, :], axis=1)
    b = w @ n_; c = (w * w).sum(1) - 2 * GMT / rr; disc = b * b - c; ok = disc > 0; sq = np.sqrt(np.where(ok, disc, np.nan)); return -b - sq, -b + sq
def fit_nodes(lr, f, p4=None, s=None, nit=7):
    rho = np.exp(lr); lo, hi = rd_bounds(rho); ok = np.isfinite(lo); lr, f, rho, lo, hi = lr[ok], f[ok], rho[ok], lo[ok], hi[ok]; N = len(rho)
    p = np.c_[np.tile(a0, (N, 1)) if p4 is None else p4[ok], rho, lo + f * (hi - lo)]; s = np.zeros((N, 2)) if s is None else s[ok].copy(); npar = 6 if SIGF > 0 else 4
    for it in range(nit):
        r0 = res_c(p, s); J = np.zeros((N, r0.shape[1], npar))
        for k in range(4): dp = np.zeros(6); dp[k] = HS[k]; J[:, :, k] = (res_c(p + dp[None, :], s) - r0) / HS[k]
        if SIGF > 0: J[:, :, 4:] = JS[None, :, :]
        AA = np.einsum("nij,nik->njk", J, J); bb = np.einsum("nij,ni->nj", J, r0); dx = -np.linalg.solve(AA + 1e-12 * np.eye(npar)[None] * np.trace(AA, axis1=1, axis2=2)[:, None, None], bb[..., None])[..., 0]
        p[:, :4] += dx[:, :4]
        if SIGF > 0: s += dx[:, 4:]
    return lr, f, p, s, (res_c(p, s) ** 2).sum(1)
t_start = time.time(); DLR = 0.025; NF = 31; lr0 = np.arange(np.log(1.0), np.log(300.0), DLR); fg = (np.arange(NF) + 0.5) / NF; G = [a.ravel() for a in np.meshgrid(lr0, fg, indexing="ij")]
LR, FF, PP, SS, CH = fit_nodes(G[0], G[1]); dlr, df = DLR, 1.0 / NF; P("coarse grid: %d bound nodes (rho 1-300 au in %.1f per cent steps x %d radial velocities); chi2 min %.2f at rho %.2f au (%.0f s)" % (len(LR), DLR * 100, NF, CH.min(), np.exp(LR[np.argmin(CH)]), time.time() - t_start))
for lev, thr in enumerate((60.0, 40.0, 25.0)[:int(arg("--levels", 3))]):
    sel = np.where(CH - CH.min() < thr)[0]
    if len(sel) > 6000: sel = sel[np.argsort(CH[sel])[:6000]]
    dlr /= 3; df /= 3; off = [(i * dlr, j * df) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0)]
    nl = np.concatenate([LR[sel] + a for a, b in off]); nf_ = np.clip(np.concatenate([FF[sel] + b for a, b in off]), 1e-4, 1 - 1e-4); np4 = np.concatenate([PP[sel, :4]] * len(off)); ns = np.concatenate([SS[sel]] * len(off))
    a1, b1, c1, d1, e1 = fit_nodes(nl, nf_, np4, ns, nit=4); LR = np.r_[LR, a1]; FF = np.r_[FF, b1]; PP = np.r_[PP, c1]; SS = np.r_[SS, d1]; CH = np.r_[CH, e1]
    P("refinement %d: +%d nodes (parents with delta chi2 < %.0f: %d); chi2 min %.3f; nodes with delta chi2 <= 9: %d (%.0f s)" % (lev + 1, len(a1), thr, len(sel), CH.min(), (CH - CH.min() <= 9).sum(), time.time() - t_start))
ib = int(np.argmin(CH)); p0 = PP[ib].copy(); s0 = SS[ib].copy(); sc = np.array([1e-7, 1e-7, 1e-9, 1e-9, 0.002 * p0[4], 2e-6, 1e-3, 1e-3])
fun = lambda q: res_c((p0 + q[:6] * sc[:6])[None, :], (s0 + (q[6:] * sc[6:] if SIGF > 0 else 0))[None, :])[0]
sol = least_squares(fun, np.zeros(8 if SIGF > 0 else 6), diff_step=1e-2, max_nfev=120); pb = p0 + sol.x[:6] * sc[:6]; sb = s0 + (sol.x[6:] * sc[6:] if SIGF > 0 else 0); chib = 2 * sol.cost
if chib > CH[ib]: pb, sb, chib = p0, s0, CH[ib]
rb = res_c(pb[None], sb[None])[0]; rarc = rb[:2 * n] * sg; dof = 2 * n - 6; cmin = min(chib, CH.min())
P("best fit: chi2 %.2f for %d values and 6 orbit parameters (%d degrees of freedom)%s; rms residual %.4f arcsec" % (chib, 2 * n, dof, "; includes the prior term %.2f, fitted offset of the later visit (%+.1f, %+.1f) mas" % ((rb[2 * n:] ** 2).sum(), sb[0] * 1e3, sb[1] * 1e3) if SIGF > 0 else "", np.sqrt((rarc ** 2).mean())))
for v in range(visit.max() + 1):
    m = visit == v; P("   visit %d (%s, n=%d): mean residual dE %+.4f dN %+.4f arcsec, rms %.4f, chi2 %.2f" % (v + 1, Time(tobs[m].mean(), format="mjd", scale="tdb").utc.isot[:16], m.sum(), rarc[:n][m].mean(), rarc[n:][m].mean(), np.sqrt((np.r_[rarc[:n][m], rarc[n:][m]] ** 2).mean()), (np.r_[rb[:n][m], rb[n:2 * n][m]] ** 2).sum()))
DR = D.copy(); DR["visit"] = visit + 1; DR["utc_mid"] = [x[:23] for x in tu.isot]; DR["mjd_tdb"] = tobs; DR["res_E_arcsec"] = rarc[:n] - (sb[0] * later if SIGF > 0 else 0); DR["res_N_arcsec"] = rarc[n:] - (sb[1] * later if SIGF > 0 else 0)
for k_, nm_ in enumerate("xyz"): DR["roman_helio_%s_au" % nm_] = H[:, k_] / AU
for k_, nm_ in enumerate("xyz"): DR["roman_helio_v%s_au_d" % nm_] = H[:, 3 + k_] * 86400 / AU
DR.to_csv("%s/fit_%s_residuals.csv" % (OUT, tag), index=False)
def elem(p_):
    r, v = of.state_from_attr(p_, Rref, Vref)
    if not TWO: return of.elements_helio(eph, r, v, t0)
    a, e, inc, q = l2lib.elements(r, v); return dict(a=a, e=e, inc=inc, q=q, Q=a * (1 + e), r=np.linalg.norm(r, axis=1), node=np.full(len(a), np.nan), argp=np.full(len(a), np.nan))
el = elem(PP); elb = elem(pb[None]); S = pd.DataFrame(dict(rho=PP[:, 4], rhodot=PP[:, 5], f=FF, chi2=CH, dchi2=CH - cmin, sE=SS[:, 0], sN=SS[:, 1], alpha=PP[:, 0], delta=PP[:, 1], adot=PP[:, 2], ddot=PP[:, 3]))
for k in ("a", "e", "inc", "q", "Q", "node", "argp", "r"): S[k] = el[k]
S["bound"] = (S.e < 1) & (S.a > 0); S.to_csv("%s/fit_%s_samples.csv" % (OUT, tag), index=False); nun = int(((S.dchi2 <= 9) & ~S.bound).sum()); Sb = S[S.bound]
res = dict(tag=tag, obs=OBS, twobody=TWO, frame_sys=SIGF, n=n, chi2=float(chib), dof=dof, rms=float(np.sqrt((rarc ** 2).mean())), t0_tdb_mjd=t0, p_best=pb.tolist(), shift=sb.tolist(), Rref=Rref.tolist(), Vref=Vref.tolist(),
           visit_mean_resid=[[float(rarc[:n][visit == v].mean()), float(rarc[n:][visit == v].mean())] for v in range(visit.max() + 1)])
P("heliocentric osculating elements at MJD %.4f TDB (ecliptic J2000): best fit, then the range over BOUND grid orbits (an assumption) with delta chi2 <= 1, <= 9, <= 11.8:" % t0)
for k, lab, fm in (("rho", "distance from Roman (au)", "%.2f"), ("r", "heliocentric distance (au)", "%.2f"), ("a", "semi-major axis (au)", "%.1f"), ("e", "eccentricity", "%.3f"), ("q", "perihelion distance (au)", "%.1f"), ("Q", "aphelion distance (au)", "%.1f"), ("inc", "inclination (deg)", "%.2f"), ("node", "ascending node (deg)", "%.1f")):
    bv = pb[4] if k == "rho" else elb[k][0]; res[k] = dict(best=float(bv)); s_ = ("   %-28s " + fm) % (lab, bv)
    for nm, thr in (("1", 1.0), ("9", 9.0), ("11.8", 11.8)): g = Sb[Sb.dchi2 <= thr][k]; res[k]["lo" + nm] = float(g.min()); res[k]["hi" + nm] = float(g.max()); s_ += ("   [" + fm + ", " + fm + "]") % (g.min(), g.max())
    P(s_)
jb = Sb.dchi2.idxmin(); res["best_bound_node"] = {k: float(Sb.loc[jb, k]) for k in ("rho", "rhodot", "chi2", "a", "e", "inc", "q", "Q", "node", "r", "alpha", "delta", "adot", "ddot")}
P("   best BOUND grid node: chi2 %.2f, rho %.2f au, r %.2f au, a %.1f au, e %.3f, q %.1f au, i %.2f deg, node %.1f deg%s" % (Sb.chi2[jb], Sb.rho[jb], Sb.r[jb], Sb.a[jb], Sb.e[jb], Sb.q[jb], Sb.inc[jb], Sb.node[jb], "  (the unconstrained best fit above is unbound)" if not (0 <= elb["e"][0] < 1) else ""))
al = Sb[Sb.dchi2 <= 11.8]; P("   grid: %d nodes, %d bound with delta chi2 <= 1, %d <= 9, %d <= 11.8 (plus %d unbound nodes with delta chi2 <= 9, not used); allowed set reaches e > 0.97: %s; reaches the grid limits in rho (1 or 300 au): %s" % (
    len(S), (Sb.dchi2 <= 1).sum(), (Sb.dchi2 <= 9).sum(), len(al), nun, bool(al.e.max() > 0.97), bool(al.rho.min() < 1.05 or al.rho.max() > 285)))
cls = dict(main_belt=(al.a > 2.0) & (al.a < 3.5) & (al.e < 0.4) & (al.inc < 40), hilda=(al.a >= 3.7) & (al.a <= 4.2) & (al.e < 0.35), jupiter_trojan=(al.a > 4.9) & (al.a < 5.5) & (al.e < 0.3),
           centaur=(al.a > 5.5) & (al.a < 30) & (al.q > 5.2), trans_neptunian=(al.a >= 30) & (al.q > 25) & (al.e < 0.6) & (al.inc < 60), retrograde=al.inc > 90)
cls["other_bound"] = ~(cls["main_belt"] | cls["hilda"] | cls["jupiter_trojan"] | cls["centaur"] | cls["trans_neptunian"]); res["classes"] = {}
for k, m in cls.items():
    res["classes"][k] = int(m.sum()); P("   class %-16s: %5d of %d allowed nodes%s" % (k, m.sum(), len(al), "; rho %.2f-%.2f au, a %.1f-%.1f, e %.2f-%.2f, i %.1f-%.1f, min delta chi2 %.2f" % (al.rho[m].min(), al.rho[m].max(), al.a[m].min(), al.a[m].max(), al.e[m].min(), al.e[m].max(), al.inc[m].min(), al.inc[m].max(), al.dchi2[m].min()) if m.any() else ""))
for lim in (5, 10, 20, 30):
    g = Sb[Sb.rho <= lim]; P("   smallest delta chi2 of any bound node with rho <= %d au: %s" % (lim, "%.1f" % g.dchi2.min() if len(g) else "no node"))
res["dchi2_rho_le"] = {str(lim): (float(Sb[Sb.rho <= lim].dchi2.min()) if (Sb.rho <= lim).any() else None) for lim in (5, 10, 20, 30)}
json.dump(res, open("%s/fit_%s.json" % (OUT, tag), "w"), indent=1); open("%s/fit_%s.txt" % (OUT, tag), "w").write("\n".join(L) + "\n")
