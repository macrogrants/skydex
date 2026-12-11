"""Mis-link control for the two-visit object of field r141 (rule (d) of work/movers/r141/RULES_r141_vetting_2026-12-11.txt).
How often do unrelated single-visit tracks of the two visits link with a bound orbit?  Link test: the cross-visit test of
07_orbits.py (bound-orbit family of the first-visit track, +-3 sigma in rate, distances 1-300 au, propagated two-body with
light-time to the other visit as seen from Roman; a tracklet there matches if a bound orbit reproduces its position within
1 arcsec and its rate within 3 sigma, bounded least squares from the three best family members).
First-visit tracks: all survivors of the stare. Second-visit tracks: all tracklets passing rules T and M (n >= 3).
Null: NREAL realisations, every second-visit tracklet translated by one random vector per realisation (uniform direction,
60-600 arcsec; seed 20261211), rates unchanged; plus the mirrored set (realisation -1). Realisation 0 = the real, untranslated set.
usage: 23_r141_mislink.py <first_stare> <second_stare> [--nreal 200] [--nmin2 3] [--part i/n] [--sid first-visit survivor]
   --nmin2: only second-visit tracklets with at least that many detections; --part: every n-th first-visit survivor starting at i
-> work/movers/r141/mislink_<first>_to_<second>.csv (every link), mislink_<first>_to_<second>.txt (summary)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib, l2lib
from astropy.time import Time
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
s1, s2 = sys.argv[1:3]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d; NREAL = int(arg("--nreal", 200)); CFG = mlib.stares(); c1, c2 = CFG[s1], CFG[s2]; OUT = mlib.W + "/r141"; L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
def roman(c, mjd):
    t = Time(mjd, format="mjd", scale="utc"); rs, vs = l2lib.sun_bary(t); dt = (mjd - c["mjd_mid"]) * 86400.0
    return (np.array(c["roman_bary_km"]) + np.array(c["roman_vel_kms"]) * dt - rs) / l2lib.AU, (np.array(c["roman_vel_kms"]) - vs) * 86400.0 / l2lib.AU
def family(ra, dec, vE, vN, sig, R, V, dgrid, nf=31, nk=7, ks=3.0):
    kk = np.linspace(-ks, ks, nk); D, KE, KN = [a.ravel() for a in np.meshgrid(dgrid, kk, kk, indexing="ij")]
    mE = vE + KE * sig; mN = vN + KN * sig; lo, hi = l2lib.bound_rdot_range(ra, dec, mE, mN, D, R, V); ok = np.isfinite(lo); D, KE, KN, mE, mN, lo, hi = D[ok], KE[ok], KN[ok], mE[ok], mN[ok], lo[ok], hi[ok]
    f = np.linspace(0.02, 0.98, nf); Dg = np.repeat(D, nf); fg = np.tile(f, len(D)); rd = np.repeat(lo, nf) + fg * np.repeat(hi - lo, nf)
    r, v = l2lib.state_from_obs(ra, dec, np.repeat(mE, nf), np.repeat(mN, nf), Dg, rd, R, V); return Dg, fg, np.repeat(KE, nf), np.repeat(KN, nf), r, v
SV = pd.read_csv("%s/search/%s_S5_survivors.csv" % (mlib.W, s1)); T = pd.read_csv("%s/search/%s_S5_tracklets.csv" % (mlib.W, s2)); T = T[(T.case == "real") & T.pass_M].reset_index(drop=True) if "case" in T else T[T.pass_M].reset_index(drop=True)
NMIN2 = int(arg("--nmin2", 3)); PART = arg("--part", "0/1"); T = T[T.n >= NMIN2].reset_index(drop=True); SV = SV.iloc[int(PART.split("/")[0])::int(PART.split("/")[1])].reset_index(drop=True); SUF = "_n%d_p%s" % (NMIN2, PART.replace("/", "of"))
if "--sid" in sys.argv: SV = SV[SV.sid == arg("--sid", "")].reset_index(drop=True); SUF += "_obj"
SV2 = pd.read_csv("%s/search/%s_S5_survivors.csv" % (mlib.W, s2)); key = lambda d: (d.members.astype(str)); T["sid2"] = T.members.astype(str).map(dict(zip(SV2.members.astype(str), SV2.sid))).fillna("")
rng = np.random.default_rng(20261211); ang = rng.uniform(0, 2 * np.pi, NREAL); ln = rng.uniform(60, 600, NREAL); SH = np.c_[np.r_[0.0, ln * np.sin(ang)], np.r_[0.0, ln * np.cos(ang)]]      # realisation 0 = real
Ro, Vo = roman(c2, c2["mjd_mid"]); tmo = (c2["mjd_mid"] - pd.DataFrame(c2["exps"]).mjd.min()) * 24.0; x0 = T.xi.values + T.rateE.values * (tmo - T.t_h.values); y0 = T.eta.values + T.rateN.values * (tmo - T.t_h.values)
SR = np.hypot(T.sig_rate.values, 0.05); TOLR = 3 * SR + 0.3; tolmax = float(TOLR.max())
# all realisations at once: rows = (realisation, tracklet); realisation -1 = mirrored
real_id = np.r_[np.repeat(np.arange(NREAL + 1), len(T)), np.full(len(T), -1)]; trk = np.r_[np.tile(np.arange(len(T)), NREAL + 1), np.arange(len(T))]
X = np.r_[(x0[None, :] + SH[:, 0:1]).ravel(), -x0]; Y = np.r_[(y0[None, :] + SH[:, 1:2]).ravel(), -y0]; E = np.r_[np.tile(T.rateE.values, NREAL + 1), -T.rateE.values]; N_ = np.r_[np.tile(T.rateN.values, NREAL + 1), -T.rateN.values]
P("mis-link control %s -> %s: %d first-visit survivors, %d second-visit tracklets passing T and M (%d with n >= 8, %d survivors), %d translated realisations + mirror" % (s1, s2, len(SV), len(T), (T.n >= 8).sum(), (T.sid2 != "").sum(), NREAL))
links = []; t_start = time.time(); DG = np.exp(np.linspace(0, np.log(300.0), 300))
for s in SV.itertuples():
    mjd = pd.DataFrame(c1["exps"]).mjd.min() + s.t_h / 24.0; R, V = roman(c1, mjd); D, f, kE, kN, r, v = family(s.ra, s.dec, s.rateE, s.rateN, s.sig_rate, R, V, DG)
    if not len(D): continue
    pra, pdec, pE, pN, pdl, _ = l2lib.predict(r, v, mjd - D / l2lib.CLIGHT, c2["mjd_mid"], Ro, Vo); px, py = mlib.tan_project(pra, pdec, c2["ra0"], c2["dec0"]); tree = cKDTree(np.c_[px, py]); ra_s, dec_s = s.ra, s.dec
    # prefilter in 4-D (position / 150", rate / largest tolerance): necessary condition for the 07 prefilter (pos < 150", rate < tol)
    t4 = cKDTree(np.c_[px / 150.0, py / 150.0, pE / tolmax, pN / tolmax]); d4, _ = t4.query(np.c_[X / 150.0, Y / 150.0, E / tolmax, N_ / tolmax], distance_upper_bound=1.4143); pre = np.where(np.isfinite(d4))[0]
    def model(p, tra, tdec):
        d = np.exp(p[0]); mE = s.rateE + p[2] * s.sig_rate; mN = s.rateN + p[3] * s.sig_rate; lo, hi = l2lib.bound_rdot_range(ra_s, dec_s, [mE], [mN], [d], R, V)
        if not np.isfinite(lo[0]): return None
        r1, v1 = l2lib.state_from_obs(ra_s, dec_s, [mE], [mN], [d], [lo[0] + p[1] * (hi[0] - lo[0])], R, V); a1, d1, e1, n1, dl1, _ = l2lib.predict(r1, v1, np.array([mjd - d / l2lib.CLIGHT]), c2["mjd_mid"], Ro, Vo)
        return 3600 * (a1[0] - tra) * np.cos(np.radians(tdec)), 3600 * (d1[0] - tdec), e1[0], n1[0], dl1[0], r1, v1
    for ii in pre:
        i = trk[ii]; sr = float(SR[i]); cand = tree.query_ball_point([X[ii], Y[ii]], 150.0)
        if not cand: continue
        cand = np.array(cand); dr = np.hypot(pE[cand] - E[ii], pN[cand] - N_[ii]); g = dr < 3 * sr + 0.3
        if not g.any(): continue
        cand = cand[g]; score = (np.hypot(px[cand] - X[ii], py[cand] - Y[ii]) / 30.0) ** 2 + (dr[g] / sr) ** 2; tra, tdec = mlib.tan_deproject(X[ii], Y[ii], c2["ra0"], c2["dec0"]); tra = float(tra); tdec = float(tdec); best = None
        def resid(p):
            m = model(p, tra, tdec); return [1e3] * 6 if m is None else [m[0] / 0.3, m[1] / 0.3, (m[2] - E[ii]) / sr, (m[3] - N_[ii]) / sr, p[2], p[3]]
        LB = [0.0, 0.001, -3.0, -3.0]; UB = [np.log(300.0), 0.999, 3.0, 3.0]
        for j in cand[np.argsort(score)[:3]]:
            x0_ = np.clip([np.log(D[j]), f[j], kE[j], kN[j]], np.array(LB) + 1e-3, np.array(UB) - 1e-3)
            try: q = least_squares(resid, x0_, bounds=(LB, UB), x_scale=[0.02, 0.05, 0.5, 0.5], max_nfev=100)
            except Exception: continue
            if best is None or q.cost < best.cost: best = q
        if best is None: continue
        m = model(best.x, tra, tdec)
        if m is None: continue
        dpos = float(np.hypot(m[0], m[1])); dE = float(m[2] - E[ii]); dN = float(m[3] - N_[ii])
        if dpos <= 1.0 and abs(dE) <= 3 * sr and abs(dN) <= 3 * sr:
            a1, e1, i1, q1 = l2lib.elements(m[5], m[6]); k = int(real_id[ii])
            links.append(dict(realisation=k, shiftE=SH[k, 0] if k >= 0 else np.nan, shiftN=SH[k, 1] if k >= 0 else np.nan, sid1=s.sid, n1=int(s.n), grade1=s.grade, trk2=int(i), sid2=T.sid2.values[i], n2=int(T.n.values[i]), pass_B2=bool(T.pass_B.values[i]),
                              chi2=float(2 * best.cost), dpos=dpos, dE=dE, dN=dN, delta1=float(np.exp(best.x[0])), delta2=float(m[4]), a=float(a1[0]), e=float(e1[0]), inc=float(i1[0]), q=float(q1[0])))
    print("  %s: family %d, rows %d, prefilter %d, links so far %d (%.0f s)" % (s.sid, len(D), len(X), len(pre), len(links), time.time() - t_start), flush=True)
K = pd.DataFrame(links, columns=["realisation", "shiftE", "shiftN", "sid1", "n1", "grade1", "trk2", "sid2", "n2", "pass_B2", "chi2", "dpos", "dE", "dN", "delta1", "delta2", "a", "e", "inc", "q"]); K.to_csv("%s/mislink_%s_to_%s%s.csv" % (OUT, s1, s2, SUF), index=False)
OBJ = {"1020_1024_r141": "1020_1024_r141_S5_000", "1020_1101_r141": "1020_1101_r141_S5_003"}
def cnt(k, sel=None):
    g = K if sel is None else K[sel]; return g.groupby("realisation").size().reindex(k, fill_value=0)
kk = np.arange(1, NREAL + 1)
for nm, sel in (("all links", None), ("second-visit n >= 8", K.n2 >= 8), ("second-visit track is a survivor", K.sid2 != ""), ("involving this object's first-visit track", K.sid1 == OBJ[s1]), ("involving this object's first-visit track, n2 >= 8", (K.sid1 == OBJ[s1]) & (K.n2 >= 8)),
                ("involving this object's second-visit track", K.sid2 == OBJ[s2])):
    c = cnt(kk, sel); r0 = int(cnt([0], sel).iloc[0]); mi = int(cnt([-1], sel).iloc[0])
    P("%-52s real %3d | mirrored %3d | translated: mean %.3f per realisation, max %d, realisations with >= 1: %d of %d" % (nm, r0, mi, c.mean(), c.max(), (c > 0).sum(), NREAL))
g = K[(K.realisation == 0)]; pd.set_option("display.width", 250); P("real links:"); P(g.drop(columns=["shiftE", "shiftN"]).round(3).to_string(index=False))
g = K[(K.realisation != 0) & (K.n2 >= 8)]; P("false links with second-visit n >= 8 (translated or mirrored):"); P(g.round(3).to_string(index=False) if len(g) else "   none")
g = K[(K.realisation != 0)]; P("false links, all: %d; chi2 quantiles (10, 50, 90 per cent) %s; second-visit n: %s" % (len(g), np.round(np.percentile(g.chi2, [10, 50, 90]), 2).tolist() if len(g) else "-", g.n2.value_counts().sort_index().to_dict() if len(g) else "-"))
open("%s/mislink_%s_to_%s%s.txt" % (OUT, s1, s2, SUF), "w").write("\n".join(L) + "\n")
