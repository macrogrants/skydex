"""Orbit-based characterisation of survivors (rule K and the cross-date step of rule V).
usage: 07_orbits.py <stare> <tier> [--sid a,b] [--other stare2,stare3]
For every survivor:
 (1) ranging: for observer distances 0.05-1000 au, is there a bound heliocentric orbit that reproduces the measured rate vector
     (within 3 sigma + 0.05 arcsec/h) from Roman's position?  Reported: distance ranges with (a) any bound orbit, (b) a main-belt
     like orbit (1.8 < a < 4.2 au, e < 0.4, i < 35 deg), (c) a Jupiter-Trojan/Hilda-like orbit (3.7 < a < 5.5, e < 0.35),
     (d) a distant orbit (observer distance >= 4.5 au, q >= 4 au). INFERRED quantities.  Control REV: the same with the rate reversed.
 (2) main-belt confusion: a synthetic main-belt population (a uniform 2.1-3.3 au, e Rayleigh 0.12 < 0.4, sin i Rayleigh 0.14,
     uniform angles), seen from Roman at that time, restricted to bodies within 4 deg of the field: fraction with a rate inside
     the survivor's box (3 sigma + 0.15 arcsec/h per axis) and fraction slower than 2 and 6 arcsec/h.
 (3) cross-date: the family of bound orbits (all distances >= 1 au) is propagated (two-body, light-time corrected, Roman's own
     heliocentric position on the other date) to each other stare of the field; tracklets there (passing T and M, any n >= 3)
     that agree in position (<= max(3", 2 x local family spacing)) AND rate (3 sigma + 0.1 arcsec/h) are listed.
     Control: the same test against the other stare's tracklets mirrored through the stare centre (rates reversed).
-> work/movers/orbits/<stare>_<tier>_ranging.csv, _crossdate.csv, printed summary"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib, l2lib
from astropy.time import Time
stare, tier = sys.argv[1:3]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
CFG = mlib.stares(); cfg = CFG[stare]; out = mlib.W + "/orbits"; os.makedirs(out, exist_ok=True); ra0, dec0 = cfg["ra0"], cfg["dec0"]
SV = pd.read_csv(arg("--table", "%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier))); want = arg("--sid", "")
if want: SV = SV[SV.sid.isin(want.split(","))].reset_index(drop=True)
others = [s for s in arg("--other", "").split(",") if s]
def roman(c, mjd):
    t = Time(mjd, format="mjd", scale="utc"); rs, vs = l2lib.sun_bary(t); dt = (mjd - c["mjd_mid"]) * 86400.0
    return (np.array(c["roman_bary_km"]) + np.array(c["roman_vel_kms"]) * dt - rs) / l2lib.AU, (np.array(c["roman_vel_kms"]) - vs) * 86400.0 / l2lib.AU
def family(ra, dec, vE, vN, sig, R, V, dgrid, nf=41, nk=3, ks=2.0):
    """bound orbits consistent with the attributable: arrays (delta, f, kE, kN, r(3), v(3)) ; rate offsets on a nk x nk grid of +-ks sigma"""
    kk = np.linspace(-ks, ks, nk) if nk > 1 else np.array([0.0]); D, KE, KN = [a.ravel() for a in np.meshgrid(dgrid, kk, kk, indexing="ij")]
    mE = vE + KE * sig; mN = vN + KN * sig; lo, hi = l2lib.bound_rdot_range(ra, dec, mE, mN, D, R, V); ok = np.isfinite(lo); D, KE, KN, mE, mN, lo, hi = D[ok], KE[ok], KN[ok], mE[ok], mN[ok], lo[ok], hi[ok]
    f = np.linspace(0.02, 0.98, nf); Dg = np.repeat(D, nf); fg = np.tile(f, len(D)); rd = np.repeat(lo, nf) + fg * np.repeat(hi - lo, nf)
    r, v = l2lib.state_from_obs(ra, dec, np.repeat(mE, nf), np.repeat(mN, nf), Dg, rd, R, V); return Dg, fg, np.repeat(KE, nf), np.repeat(KN, nf), r, v
def rng_str(d, m):
    """distance intervals where mask m is true"""
    if not m.any(): return "none"
    u = np.unique(d[m]); allu = np.unique(d); idx = np.searchsorted(allu, u); brk = np.where(np.diff(idx) > 1)[0]; s = np.r_[0, brk + 1]; e = np.r_[brk, len(u) - 1]
    return "; ".join("%.3g-%.3g" % (u[a], u[b]) for a, b in zip(s, e))
# synthetic main belt (heliocentric ecliptic elements -> equatorial states), generated once
rng = np.random.default_rng(7); NM = 3000000; a_ = rng.uniform(2.1, 3.3, NM); e_ = np.minimum(rng.rayleigh(0.12, NM), 0.39); i_ = np.arcsin(np.minimum(rng.rayleigh(0.14, NM), 0.6)); O_, w_, M_ = [rng.uniform(0, 2 * np.pi, NM) for _ in range(3)]
E_ = M_.copy()
for _ in range(50): E_ = E_ - (E_ - e_ * np.sin(E_) - M_) / (1 - e_ * np.cos(E_))
xp = a_ * (np.cos(E_) - e_); yp = a_ * np.sqrt(1 - e_ ** 2) * np.sin(E_); rr = a_ * (1 - e_ * np.cos(E_)); n_ = np.sqrt(l2lib.MU / a_ ** 3); vxp = -a_ * n_ * np.sin(E_) * a_ / rr; vyp = a_ * n_ * np.sqrt(1 - e_ ** 2) * np.cos(E_) * a_ / rr
def rot(x, y):
    X = (np.cos(O_) * np.cos(w_) - np.sin(O_) * np.sin(w_) * np.cos(i_)) * x + (-np.cos(O_) * np.sin(w_) - np.sin(O_) * np.cos(w_) * np.cos(i_)) * y
    Y = (np.sin(O_) * np.cos(w_) + np.cos(O_) * np.sin(w_) * np.cos(i_)) * x + (-np.sin(O_) * np.sin(w_) + np.cos(O_) * np.cos(w_) * np.cos(i_)) * y
    Z = np.sin(w_) * np.sin(i_) * x + np.cos(w_) * np.sin(i_) * y; eps = np.radians(23.4392911); return np.c_[X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)]
MR = rot(xp, yp); MV = rot(vxp, vyp)
def mba(ra, dec, R, V):
    """apparent rates (arcsec/h) of the synthetic main-belt bodies within 4 deg of (ra, dec) seen from R, V"""
    d = MR - R[None, :]; dl = np.linalg.norm(d, axis=1); u = d / dl[:, None]; n0 = l2lib.basis(ra, dec)[0]; near = u @ n0 > np.cos(np.radians(4.0)); u = u[near]; dl = dl[near]; rel = MV[near] - V[None, :]
    perp = (rel - (rel * u).sum(1)[:, None] * u) / dl[:, None]; a = np.arctan2(u[:, 1], u[:, 0]); dd = np.arcsin(u[:, 2]); e = np.c_[-np.sin(a), np.cos(a), np.zeros_like(a)]; nn = np.c_[-np.sin(dd) * np.cos(a), -np.sin(dd) * np.sin(a), np.cos(dd)]
    return (perp * e).sum(1) * l2lib.RATE, (perp * nn).sum(1) * l2lib.RATE, dl
DG = np.exp(np.linspace(np.log(0.05), np.log(1000.0), 500)); rows = []; cross = []
OT = {}; OFP = {}
for o in others:
    f = "%s/search/%s_%s_tracklets.csv" % (mlib.W, o, tier); T = pd.read_csv(f); T = T[T.pass_M].reset_index(drop=True); OT[o] = T
    FO = pd.read_csv(CFG[o]["catdir"] + "/footprints.csv"); FO["filt"] = FO.filt.str.lower(); OFP[o] = mlib.polygons(FO, CFG[o]["ra0"], CFG[o]["dec0"])
for s in SV.itertuples():
    mjd = pd.DataFrame(cfg["exps"]).mjd.min() + s.t_h / 24.0; R, V = roman(cfg, mjd); res = dict(sid=s.sid, mjd=mjd, ra=s.ra, dec=s.dec, rateE=s.rateE, rateN=s.rateN, sig_rate=s.sig_rate); sg = s.sig_rate + 0.05 / 3.0
    for lab, sgn in (("", 1.0), ("REV_", -1.0)):
        D, f, kE, kN, r, v = family(s.ra, s.dec, sgn * s.rateE, sgn * s.rateN, sg, R, V, DG, nf=31, nk=3, ks=3.0)
        if len(D):
            a, e, inc, q = l2lib.elements(r, v)
            res[lab + "bound_au"] = rng_str(D, np.ones(len(D), bool)); res[lab + "mainbelt_au"] = rng_str(D, (a > 1.8) & (a < 4.2) & (e < 0.4) & (inc < 35)); res[lab + "trojan_hilda_au"] = rng_str(D, (a > 3.7) & (a < 5.5) & (e < 0.35) & (inc < 40))
            res[lab + "distant_au"] = rng_str(D, (D >= 4.5) & (q >= 4.0)); m = (D >= 4.5) & (q >= 4.0) & (e < 0.3)
            res[lab + "distant_lowe_au"] = rng_str(D, m); res[lab + "distant_prograde_au"] = rng_str(D, (D >= 4.5) & (q >= 4.0) & (e < 0.6) & (inc < 40))      # added after unblinding (descriptive)
        else:
            for k in ("bound_au", "mainbelt_au", "trojan_hilda_au", "distant_au", "distant_lowe_au", "distant_prograde_au"): res[lab + k] = "none"
    # circular-orbit distance (nominal rate): the distance at which a circular heliocentric orbit reproduces the rate best
    D, f, kE, kN, r, v = family(s.ra, s.dec, s.rateE, s.rateN, sg, R, V, DG, nf=201, nk=1)
    if len(D):
        a, e, inc, q = l2lib.elements(r, v); j = np.argmin(np.where(D >= 4.5, e, 9)); res.update(circ_delta=D[j] if D[j] >= 4.5 else np.nan, circ_e=e[j], circ_a=a[j], circ_i=inc[j])
    mE, mN, mdl = mba(s.ra, s.dec, R, V); box = 3 * s.sig_rate + 0.15; mv = np.hypot(mE, mN)
    res.update(mba_n=len(mE), mba_frac_box=float(np.mean((np.abs(mE - s.rateE) < box) & (np.abs(mN - s.rateN) < box))), mba_frac_lt2=float(np.mean(mv < 2)), mba_frac_lt6=float(np.mean(mv < 6)), mba_median_rate=float(np.median(mv)),
               mba_frac_within1=float(np.mean(np.hypot(mE - s.rateE, mN - s.rateN) < 1.0)))
    rows.append(res)
    # cross-date: coarse family as a prefilter, then a bounded least-squares solve for (ln Delta, f, kE, kN) per other-date tracklet
    from scipy.optimize import least_squares
    from scipy.spatial import cKDTree
    for o in others:
        co = CFG[o]; T = OT[o]; Ro, Vo = roman(co, co["mjd_mid"]); D, f, kE, kN, r, v = family(s.ra, s.dec, s.rateE, s.rateN, s.sig_rate, R, V, np.exp(np.linspace(0, np.log(300.0), 300)), nf=31, nk=7, ks=3.0)
        if not len(D): continue
        pra, pdec, pE, pN, pdl, _ = l2lib.predict(r, v, mjd - D / l2lib.CLIGHT, co["mjd_mid"], Ro, Vo); px, py = mlib.tan_project(pra, pdec, co["ra0"], co["dec0"]); tmo = (co["mjd_mid"] - pd.DataFrame(co["exps"]).mjd.min()) * 24.0
        tree = cKDTree(np.c_[px, py]); ra_s, dec_s = s.ra, s.dec
        def model(p, tra, tdec):
            d = np.exp(p[0]); mE = s.rateE + p[2] * s.sig_rate; mN = s.rateN + p[3] * s.sig_rate; lo, hi = l2lib.bound_rdot_range(ra_s, dec_s, [mE], [mN], [d], R, V)
            if not np.isfinite(lo[0]): return None
            r1, v1 = l2lib.state_from_obs(ra_s, dec_s, [mE], [mN], [d], [lo[0] + p[1] * (hi[0] - lo[0])], R, V); a1, d1, e1, n1, dl1, _ = l2lib.predict(r1, v1, np.array([mjd - d / l2lib.CLIGHT]), co["mjd_mid"], Ro, Vo)
            return 3600 * (a1[0] - tra) * np.cos(np.radians(tdec)), 3600 * (d1[0] - tdec), e1[0], n1[0], dl1[0], r1, v1
        for lab, sgn in (("real", 1.0), ("mirror", -1.0)):
            tx = sgn * (T.xi.values + T.rateE.values * (tmo - T.t_h.values)); ty = sgn * (T.eta.values + T.rateN.values * (tmo - T.t_h.values)); tE = sgn * T.rateE.values; tN = sgn * T.rateN.values; npre = 0
            for i in range(len(T)):
                sr = float(np.hypot(T.sig_rate.values[i], 0.05)); cand = tree.query_ball_point([tx[i], ty[i]], 150.0)
                if not cand: continue
                cand = np.array(cand); dr = np.hypot(pE[cand] - tE[i], pN[cand] - tN[i]); g = dr < 3 * sr + 0.3
                if not g.any(): continue
                npre += 1; cand = cand[g]; score = (np.hypot(px[cand] - tx[i], py[cand] - ty[i]) / 30.0) ** 2 + (dr[g] / sr) ** 2; tra, tdec = mlib.tan_deproject(tx[i], ty[i], co["ra0"], co["dec0"]); tra = float(tra); tdec = float(tdec); best = None
                def resid(p):
                    m = model(p, tra, tdec); return [1e3] * 6 if m is None else [m[0] / 0.3, m[1] / 0.3, (m[2] - tE[i]) / sr, (m[3] - tN[i]) / sr, p[2], p[3]]
                LB = [0.0, 0.001, -3.0, -3.0]; UB = [np.log(300.0), 0.999, 3.0, 3.0]
                for j in cand[np.argsort(score)[:3]]:
                    x0 = np.clip([np.log(D[j]), f[j], kE[j], kN[j]], np.array(LB) + 1e-3, np.array(UB) - 1e-3)
                    try: q = least_squares(resid, x0, bounds=(LB, UB), x_scale=[0.02, 0.05, 0.5, 0.5], max_nfev=100)
                    except Exception: continue
                    if best is None or q.cost < best.cost: best = q
                if best is None: continue
                m = model(best.x, tra, tdec)
                if m is None: continue
                dpos = float(np.hypot(m[0], m[1])); dE = float(m[2] - tE[i]); dN = float(m[3] - tN[i]); ok = dpos <= 1.0 and abs(dE) <= 3 * sr and abs(dN) <= 3 * sr
                if ok:
                    a1, e1, i1, q1 = l2lib.elements(m[5], m[6])
                    cross.append(dict(sid=s.sid, other=o, case=lab, trk_n=int(T.n.values[i]), trk_ra=T.ra.values[i], trk_dec=T.dec.values[i], trk_rateE=T.rateE.values[i], trk_rateN=T.rateN.values[i], trk_pass_B=bool(T.pass_B.values[i]), trk_mag=T.mag_med.values[i],
                                      trk_fluxes=T.fluxes.values[i], dpos=dpos, dE=dE, dN=dN, tol_rate=3 * sr, chi2=float(2 * best.cost), delta0=float(np.exp(best.x[0])), f_los=float(best.x[1]), kE=float(best.x[2]), kN=float(best.x[3]), delta_other=float(m[4]),
                                      a=float(a1[0]), e=float(e1[0]), inc=float(i1[0]), q=float(q1[0]), members=T.members.values[i], trk_index=i))
            cross.append(dict(sid=s.sid, other=o, case="prefilter_" + lab, trk_n=npre, trk_fluxes="tracklets passing the prefilter (of %d passing T and M)" % len(T)))
        FPo = OFP[o]; EXo = pd.DataFrame(co["exps"]); nc = np.zeros(len(px), int)
        for e_ in EXo.itertuples(): nc += mlib.covered(px + pE * (e_.mjd - co["mjd_mid"]) * 24, py + pN * (e_.mjd - co["mjd_mid"]) * 24, FPo[(e_.exp, e_.filt)], 0.44)[0]
        cv = nc >= 4; dist = (D >= 4.5)
        cross.append(dict(sid=s.sid, other=o, case="family", trk_n=0, trk_ra=float(np.median(pra)), trk_dec=float(np.median(pdec)), trk_fluxes="family: %d orbits, spread %.0f x %.0f arcsec; covered by >=4 exposures: %.3f of all, %.3f of those with Delta>=4.5 au (covered Delta range %s)" % (
                          len(D), np.ptp(px), np.ptp(py), cv.mean(), cv[dist].mean() if dist.any() else np.nan, rng_str(D, cv))))
Rg = pd.DataFrame(rows); Rg.to_csv("%s/%s_%s_ranging.csv" % (out, stare, tier), index=False); pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 60); pd.set_option("display.max_columns", 60)
print(Rg[["sid", "rateE", "rateN", "sig_rate", "mainbelt_au", "trojan_hilda_au", "distant_au", "distant_prograde_au", "circ_delta", "circ_i", "REV_distant_prograde_au"]].round(3).to_string(index=False))
print(Rg[["sid", "mba_n", "mba_median_rate", "mba_frac_lt6", "mba_frac_lt2", "mba_frac_within1", "mba_frac_box"]].round(5).to_string(index=False))
if cross:
    C = pd.DataFrame(cross); C.to_csv("%s/%s_%s_crossdate.csv" % (out, stare, tier), index=False); M = C[C.case.isin(["real", "mirror"])]
    print(M.drop(columns=["members", "trk_index"]).round(4).to_string(index=False) if len(M) else "no cross-date match"); print(C[~C.case.isin(["real", "mirror"])][["sid", "other", "case", "trk_n", "trk_fluxes"]].to_string(index=False))
