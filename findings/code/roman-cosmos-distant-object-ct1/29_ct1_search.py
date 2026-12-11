"""Search for a moving candidate's earlier-epoch detections: rules D, T, M, K of work/transients/followup/CT1_recovery_tolerances.txt.
 stage 1  detections (S/N>=5) of the epoch that have no catalogue row of another epoch within 0.30 arcsec
 stage 2  tracklets: >=3 exposures, both filters, span >=5 min, linear motion within 0.12 arcsec, |rate| <= VMAX
 stage 3  orbit match: one bound orbit of the 12-08 family must reproduce the tracklet's position AND rate (rule M)
 controls: tracklet positions mirrored / rotated about the candidate's 12-08 position, and rate sign flipped (rule K)
usage: 29_ct1_search.py <field> <id> <search_epoch> [--redo] [--synthetic ra dec mjd rateE rateN] [--inject N [pdet]]
   (--synthetic: skip the catalogues and apply the orbit-match test to one given position/rate, e.g. a known object's true
    ephemeris: tests stage 3 alone.)  If the family file has no prediction for the epoch (the detection epoch itself) only
    stages 1-2 are run.
   (--inject: catalogue-level injection. N orbits drawn at random from the covered part of the family; for each, one synthetic
    detection per covering exposure (position scatter 0.02 arcsec per axis, the candidate's 12-08 fluxes, S/N 12, kept with
    probability pdet, default 1) is added to the real detection lists BEFORE stage 1; stages 1-3 are run and the fraction
    recovered is reported.  Tests linking, the stationary-source veto and the orbit match; NOT the image-level detection.)
-> work/transients/followup/tracklets_<field>_<epoch>.csv (stages 1-2, reused if present), search_<id>_<epoch>_tracklets.csv
   (tracklets that pass the prefilter, with best-orbit residuals), search_<id>_<epoch>_summary.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l2lib, tlib
from fields import FIELDS
from astropy.time import Time
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
field, cid, ep = sys.argv[1:4]; redo = "--redo" in sys.argv; syn = [float(v) for v in sys.argv[sys.argv.index("--synthetic") + 1:sys.argv.index("--synthetic") + 6]] if "--synthetic" in sys.argv else None; cfg = FIELDS[field]; out = "work/transients/followup"
NINJ = int(sys.argv[sys.argv.index("--inject") + 1]) if "--inject" in sys.argv else 0; PDET = float(sys.argv[sys.argv.index("--inject") + 2]) if NINJ and len(sys.argv) > sys.argv.index("--inject") + 2 else 1.0
VMAX = 40.0; TOL_LINE = 0.12; R_STAT = 0.30; SN_MIN = 5.0; FLUX = {"f062": (551.0 / 3, 551.0 * 3), "f158": (950.0 / 3, 950.0 * 3)}
ex = pd.read_csv("work/transients/%s/exposures_labeled.csv" % field, dtype={"prog": str}); F = np.load("%s/family_%s.npz" % (out, cid))
COLS = ["ra_psf", "dec_psf", "ra_psf_err", "dec_psf_err", "psf_flux", "psf_flux_err", "det", "image_flags", "sharpness", "x_psf", "y_psf"]
def load(e):
    c = pd.read_parquet("work/transients/cat/%s/%s_%s.parquet" % (e.prog, e.exp, e.filt), columns=COLS); c = c[np.isfinite(c.ra_psf) & np.isfinite(c.dec_psf)].copy()
    c["exp"] = e.exp; c["filt"] = e.filt; c["mjd"] = e.mjd_mid; c["xi"], c["eta"] = tlib.tan_project(c.ra_psf.values, c.dec_psf.values, cfg["ra0"], cfg["dec0"]); return c
TF = "%s/tracklets_%s_%s.csv" % (out, field, ep)
if syn is not None:
    Tk = pd.DataFrame([dict(n=0, mjd=syn[2], ra=syn[0], dec=syn[1], rateE=syn[3], rateN=syn[4], rate_sig=0.0, flux_ok=True, members="synthetic")])
    Tk["xi"], Tk["eta"] = tlib.tan_project(Tk.ra.values, Tk.dec.values, cfg["ra0"], cfg["dec0"])
elif os.path.exists(TF) and not redo and not NINJ:
    Tk = pd.read_csv(TF); print("stage 2: %d tracklets read from %s; %d pass the brightness rule T1" % (len(Tk), TF, int(Tk.flux_ok.sum())))
else:
    # ---- stage 1
    oth = pd.concat([load(e) for e in ex[ex.epoch != ep].itertuples()], ignore_index=True); tree_o = cKDTree(np.c_[oth.xi, oth.eta]); n_other = len(oth); del oth
    dets = []; INJ = None
    if NINJ:
        rng = np.random.default_rng(12345); fpz = tlib.load_footprints(cfg["progs"], cfg["ra0"], cfg["dec0"]); pick = rng.choice(np.where(F["cov_" + ep])[0], NINJ, replace=False)
        ix, iy = tlib.tan_project(F["ra_" + ep][pick], F["dec_" + ep][pick], cfg["ra0"], cfg["dec0"])
        INJ = pd.DataFrame(dict(inj=np.arange(NINJ), sample=pick, delta=F["delta"][pick], xi=ix, eta=iy, rE=F["rE_" + ep][pick], rN=F["rN_" + ep][pick], n_inj_det=0, n_inj_f062=0, n_inj_f158=0)); ftr = float(F["tref_" + ep][0])
    for e in ex[ex.epoch == ep].sort_values("mjd_mid").itertuples():
        c = load(e); c["inj"] = -1
        if NINJ:
            dth = (e.mjd_mid - ftr) * 24; px = INJ.xi.values + INJ.rE.values * dth; py = INJ.eta.values + INJ.rN.values * dth; cov = np.zeros(NINJ, bool); dn = np.zeros(NINJ, int)
            for det_, poly in fpz.get((e.exp, e.filt), []):
                m_ = tlib.inside_margin(px, py, poly, 1.5); cov |= m_; dn[m_] = int("".join(ch for ch in str(det_) if ch.isdigit()) or 0)
            cov &= rng.random(NINJ) < PDET; k = np.where(cov)[0]; fl_ = {"f062": 571.0, "f158": 998.0}[e.filt]
            add = pd.DataFrame(dict(xi=px[k] + rng.normal(0, 0.02, len(k)), eta=py[k] + rng.normal(0, 0.02, len(k)), ra_psf_err=0.02, dec_psf_err=0.02, psf_flux=fl_, psf_flux_err=fl_ / 12, det=dn[k], image_flags=0, sharpness=0.0, x_psf=0.0, y_psf=0.0, exp=e.exp, filt=e.filt, mjd=e.mjd_mid, inj=k))
            add["ra_psf"], add["dec_psf"] = tlib.tan_deproject(add.xi.values, add.eta.values, cfg["ra0"], cfg["dec0"]); INJ.loc[k, "n_inj_det"] += 1; INJ.loc[k, "n_inj_" + e.filt] += 1
            c = pd.concat([c, add], ignore_index=True)
        c = c[(c.psf_flux / c.psf_flux_err >= SN_MIN)]; n0 = len(c)
        dd, _ = tree_o.query(np.c_[c.xi, c.eta]); c = c[dd > R_STAT]; dets.append(c)
        print("  %s %s: %d detections S/N>=5, %d without other-epoch counterpart" % (e.exp, e.filt, n0, len(c)), flush=True)
    D = pd.concat(dets, ignore_index=True); exps = list(D.exp.unique()); tm = {e: D[D.exp == e].mjd.iloc[0] for e in exps}; fl = {e: D[D.exp == e].filt.iloc[0] for e in exps}
    idx = {e: np.where(D.exp.values == e)[0] for e in exps}; XY = np.c_[D.xi.values, D.eta.values]; trees = {e: cKDTree(XY[idx[e]]) for e in exps}
    # ---- stage 2: seeds = one F062 and one F158 detection (vectorised: every seed predicts a position in every other exposure)
    tr = {}; MJD = D.mjd.values; nseed = 0
    def fit_members(mem):
        mem = np.array(sorted(set(mem))); keep = np.zeros(1, bool); cx = cy = res = None
        for _ in range(3):          # linear fit, keep detections within TOL_LINE of the common motion
            if len(mem) < 3: return None
            t = (MJD[mem] - MJD[mem].mean()) * 24; A = np.c_[np.ones_like(t), t]; cx = np.linalg.lstsq(A, XY[mem, 0], rcond=None)[0]; cy = np.linalg.lstsq(A, XY[mem, 1], rcond=None)[0]
            res = np.hypot(XY[mem, 0] - A @ cx, XY[mem, 1] - A @ cy); keep = res <= TOL_LINE
            if keep.all(): break
            mem = mem[keep]
        if len(mem) < 3 or not keep.all(): return None
        fs = set(D.filt.values[mem]); span = (MJD[mem].max() - MJD[mem].min()) * 1440
        if len(set(D.exp.values[mem])) < 3 or fs != {"f062", "f158"} or span < 5 or np.hypot(cx[1], cy[1]) > VMAX: return None
        return tuple(mem), (cx, cy, res.max(), span)
    for a in [e for e in exps if fl[e] == "f062"]:
        for b in [e for e in exps if fl[e] == "f158"]:
            dth = (tm[b] - tm[a]) * 24
            pr = trees[a].query_ball_tree(trees[b], VMAX * abs(dth)); ia = np.repeat(np.arange(len(pr)), [len(x) for x in pr])
            if not len(ia): continue
            ib = np.concatenate([np.asarray(x, int) for x in pr if x]); ga = idx[a][ia]; gb = idx[b][ib]; rate = (XY[gb] - XY[ga]) / dth; nseed += len(ga)
            extra = {}
            for k in exps:
                if k in (a, b): continue
                Pk = XY[ga] + rate * ((tm[k] - tm[a]) * 24); dk, jk = trees[k].query(Pk, distance_upper_bound=2 * TOL_LINE, workers=4); hit = np.where(np.isfinite(dk))[0]
                for h in hit: extra.setdefault(h, []).append(idx[k][jk[h]])
            for h, lst in extra.items():
                r_ = fit_members([ga[h], gb[h]] + lst)
                if r_ is not None: tr[r_[0]] = r_[1]
    print("stage 2: %d seed pairs examined" % nseed, flush=True)
    rows = []
    for mem, (cx, cy, rmax, span) in tr.items():
        mem = np.array(mem); g = D.iloc[mem]; t = (g.mjd.values - g.mjd.mean()) * 24; n = len(mem)
        e1 = np.maximum(np.hypot(g.ra_psf_err.values, g.dec_psf_err.values) / np.sqrt(2), 0.03); srate = np.sqrt(1 / ((t ** 2) / e1 ** 2).sum())
        ra, dec = tlib.tan_deproject(np.array([cx[0]]), np.array([cy[0]]), cfg["ra0"], cfg["dec0"])
        rows.append(dict(n=n, n_f062=int((g.filt == "f062").sum()), n_f158=int((g.filt == "f158").sum()), mjd=g.mjd.mean(), ra=ra[0], dec=dec[0], xi=cx[0], eta=cy[0], rateE=cx[1], rateN=cy[1], rate_sig=srate, resid_max=rmax, span_min=span,
                         flux_f062=g.psf_flux[g.filt == "f062"].median(), flux_f158=g.psf_flux[g.filt == "f158"].median(), sn_med=(g.psf_flux / g.psf_flux_err).median(), dets=",".join(sorted(set(g.det.astype(str)))),
                         njump=int(((g.image_flags.values.astype("int64") & 4) > 0).sum()), inj=int(g.inj.max()) if (g.inj.values >= 0).sum() >= 3 and g.inj[g.inj >= 0].nunique() == 1 else -1, n_from_inj=int((g.inj.values >= 0).sum()), members=";".join("%s:%d" % (x, y) for x, y in zip(g.exp, g.index))))
    Tk = pd.DataFrame(rows)
    if len(Tk):       # drop tracklets that are subsets of longer ones
        Tk = Tk.sort_values("n", ascending=False).reset_index(drop=True); ms = [set(m.split(";")) for m in Tk.members]; keep = [not any(ms[i] < ms[j] for j in range(i)) for i in range(len(Tk))]; Tk = Tk[keep].reset_index(drop=True)
        Tk["flux_ok"] = (Tk.flux_f062.between(*FLUX["f062"])) & (Tk.flux_f158.between(*FLUX["f158"]))
    print("stage 2: %d tracklets (|rate|<=%.0f arcsec/h); %d pass the brightness rule T1" % (len(Tk), VMAX, int(Tk.flux_ok.sum()) if len(Tk) else 0), flush=True)
    if not NINJ: Tk.drop(columns=["inj", "n_from_inj"]).to_csv(TF, index=False)
# ---- stage 3: orbit match
ra0, dec0, t0, mu0, sig, R0, V0 = float(F["ra0"]), float(F["dec0"]), float(F["t0"]), F["mu0"], F["sig"], F["R0"], F["V0"]
x0c, y0c = tlib.tan_project(np.array([ra0]), np.array([dec0]), cfg["ra0"], cfg["dec0"]); x0c, y0c = x0c[0], y0c[0]
if "ra_" + ep not in F:
    d = np.hypot(Tk.xi - x0c, Tk.eta - y0c) if len(Tk) else np.array([]); near = Tk[d < 3] if len(Tk) else Tk
    print("epoch %s is the detection epoch of %s: stages 1-2 only. tracklets within 3 arcsec of the candidate position: %d" % (ep, cid, len(near)))
    if len(near): print(near.drop(columns=["members"]).round(4).to_string())
    sys.exit(0)
ee = ex[ex.epoch == ep].sort_values("mjd_mid"); mrow = ee.iloc[len(ee) // 2]
fam = np.c_[F["ra_" + ep], F["dec_" + ep], F["rE_" + ep], F["rN_" + ep]]; fx, fy = tlib.tan_project(fam[:, 0], fam[:, 1], cfg["ra0"], cfg["dec0"]); ftref = float(F["tref_" + ep][0])
PRE_POS = 150.0; PRE_RATE = 0.5; FR = (fam[:, 2].min(), fam[:, 2].max(), fam[:, 3].min(), fam[:, 3].max())
_RV = {}
def RV(mjd):
    k = round(mjd, 4)
    if k not in _RV: _RV[k] = l2lib.roman_helio(mrow.prog, mrow.exp, mrow.filt, Time(mjd, format="mjd", scale="utc"))
    return _RV[k]
def match(x, y, rE, rN, srate, mjd):
    """rule M for a tracklet at tangent-plane position (x, y) [arcsec] with rate (rE, rN) at time mjd.
    prefilter (cheap, generous): some family grid sample within PRE_POS arcsec whose rate agrees within tol_rate + PRE_RATE;
    then a least-squares solve for (Delta, line-of-sight velocity, 12-08 rate offset in sigma) from the 4 best grid samples."""
    tolr = 3 * np.hypot(srate, 0.10); sr = np.hypot(srate, 0.10); dth = (mjd - ftref) * 24; mr = tolr + PRE_RATE
    if rE < FR[0] - mr or rE > FR[1] + mr or rN < FR[2] - mr or rN > FR[3] + mr: return dict(pre=False, ok=False)      # outside the family's whole rate range
    near = np.where((np.abs(fam[:, 2] - rE) < mr) & (np.abs(fam[:, 3] - rN) < mr))[0]
    if not len(near): return dict(pre=False, ok=False)
    dpos = np.hypot(fx[near] + fam[near, 2] * dth - x, fy[near] + fam[near, 3] * dth - y); g = dpos < PRE_POS
    if not g.any(): return dict(pre=False, ok=False)
    near = near[g]; score = (dpos[g] / 30.0) ** 2 + ((fam[near, 2] - rE) / sr) ** 2 + ((fam[near, 3] - rN) / sr) ** 2
    R1, V1 = RV(mjd); ra_t, dec_t = tlib.tan_deproject(np.array([x]), np.array([y]), cfg["ra0"], cfg["dec0"])
    # free parameters: ln(Delta), f = position of the line-of-sight velocity inside the bound range (0..1), 12-08 rate offsets
    # in sigma. Bounded least squares, so the solution cannot leave the family (bound orbit, Delta 2-100 au, rate within 3 sigma).
    def model(p):
        d = np.exp(p[0]); mE = mu0[0] + p[2] * sig[0]; mN = mu0[1] + p[3] * sig[1]; lo, hi = l2lib.bound_rdot_range(ra0, dec0, [mE], [mN], [d], R0, V0)
        if not np.isfinite(lo[0]): return None
        r, v = l2lib.state_from_obs(ra0, dec0, [mE], [mN], [d], [lo[0] + p[1] * (hi[0] - lo[0])], R0, V0); a, dc, e_, n_, d1, _ = l2lib.predict(r, v, np.array([t0 - d / l2lib.CLIGHT]), mjd, R1, V1)
        return 3600 * (a[0] - ra_t[0]) * np.cos(np.radians(dec_t[0])), 3600 * (dc[0] - dec_t[0]), e_[0] - rE, n_[0] - rN, r, v
    def resid(p):
        m = model(p); return [1e3] * 6 if m is None else [m[0] / 0.3, m[1] / 0.3, m[2] / sr, m[3] / sr, p[2], p[3]]
    best = None; LB = [np.log(2.0), 0.001, -3.0, -3.0]; UB = [np.log(100.0), 0.999, 3.0, 3.0]
    for j in near[np.argsort(score)[:3]]:
        lo, hi = l2lib.bound_rdot_range(ra0, dec0, [F["mE"][j]], [F["mN"][j]], [F["delta"][j]], R0, V0)
        x0 = np.clip([np.log(F["delta"][j]), (F["rdot"][j] - lo[0]) / (hi[0] - lo[0]), F["kE"][j], F["kN"][j]], np.array(LB) + 1e-3, np.array(UB) - 1e-3)
        try: s_ = least_squares(resid, x0, bounds=(LB, UB), x_scale=[0.02, 0.05, 0.5, 0.5], max_nfev=80)
        except Exception: continue
        if best is None or s_.cost < best.cost: best = s_
    if best is None: return dict(pre=True, ok=False)
    p = best.x; m = model(p)
    if m is None: return dict(pre=True, ok=False)
    d = float(np.exp(p[0])); tolp = max(1.0, 30.0 / d ** 2); dp = float(np.hypot(m[0], m[1]))
    ok = bool(dp <= tolp and abs(m[2]) <= tolr and abs(m[3]) <= tolr)
    a_, e_, i_, q_ = l2lib.elements(m[4], m[5])
    return dict(pre=True, ok=ok, cost=float(2 * best.cost), dpos=dp, dE=float(m[2]), dN=float(m[3]), delta=d, f_los=float(p[1]), k12E=float(p[2]), k12N=float(p[3]), bound=True, a=float(a_[0]), e=float(e_[0]), inc=float(i_[0]), q=float(q_[0]), tolp=tolp, tolr=float(tolr))
rot = lambda ang: (lambda x, y: (x0c + (x - x0c) * np.cos(ang) - (y - y0c) * np.sin(ang), y0c + (x - x0c) * np.sin(ang) + (y - y0c) * np.cos(ang)))
ident = lambda x, y: (x, y); CASES = (("real", ident, 1), ("ctrl mirror 180deg", rot(np.pi), 1), ("ctrl rotate +90deg", rot(np.pi / 2), 1), ("ctrl rotate -90deg", rot(-np.pi / 2), 1),
                                      ("ctrl rate sign flipped", ident, -1), ("ctrl mirror 180deg + rate flipped", rot(np.pi), -1))
if NINJ:
    res = []
    for r in Tk[Tk.inj >= 0].itertuples():
        m = match(r.xi, r.eta, r.rateE, r.rateN, r.rate_sig, r.mjd); m.update(inj=r.inj, n=r.n, rate_sig=r.rate_sig); res.append(m)
    res = pd.DataFrame(res); INJ["linked"] = INJ.inj.isin(res.inj) if len(res) else False; INJ["orbit_match"] = INJ.inj.isin(res[res.ok].inj) if len(res) else False
    if len(res): INJ = INJ.merge(res.sort_values(["ok", "n"], ascending=False).drop_duplicates("inj")[["inj", "n", "rate_sig", "dpos", "dE", "dN", "delta"]].rename(columns={"delta": "delta_fit", "n": "n_linked"}), on="inj", how="left")
    INJ["meets_rule_T"] = (INJ.n_inj_det >= 3) & (INJ.n_inj_f062 >= 1) & (INJ.n_inj_f158 >= 1); INJ.to_csv("%s/search_%s_%s_injection.csv" % (out, cid, ep), index=False)
    print("injection (%s, %s): %d orbits injected from the covered family, per-exposure detection probability %.2f; %d have >=3 injected detections in both filters; linked %d; orbit match %d" % (cid, ep, NINJ, PDET, INJ.meets_rule_T.sum(), INJ.linked.sum(), INJ.orbit_match.sum()))
    INJ["dbin"] = pd.cut(INJ.delta, [2, 15, 20, 25, 30, 40, 50, 100]); print(INJ.groupby("dbin", observed=True).agg(n=("inj", "size"), meets_T=("meets_rule_T", "sum"), linked=("linked", "sum"), orbit_match=("orbit_match", "sum")).to_string())
    lost = INJ[~INJ.orbit_match]; print("not recovered:"); print(lost.round(3).to_string(index=False) if len(lost) else "   none"); sys.exit(0)
if "--rot-controls" in sys.argv:
    # additional controls: rotation of the tracklet positions about the candidate's 12-08 position by the given angles (deg),
    # each with the true and with the flipped rate sign. "cost" = (dpos/0.3)^2 + (dE/s)^2 + (dN/s)^2 + kE^2 + kN^2 of the best orbit.
    angs = [float(a_) for a_ in sys.argv[sys.argv.index("--rot-controls") + 1].split(",")]; keep = []
    for ang in angs:
        for sgn in (1, -1):
            for r in Tk.itertuples():
                x, y = rot(np.radians(ang))(r.xi, r.eta); m = match(x, y, sgn * r.rateE, sgn * r.rateN, r.rate_sig, r.mjd)
                if m["pre"]: m.update(track=r.Index, case="rot %g%s" % (ang, " flipped" if sgn < 0 else ""), n=r.n, flux_ok=bool(r.flux_ok), flux_f062=r.flux_f062, flux_f158=r.flux_f158, rate_sig=r.rate_sig, resid_max=r.resid_max); keep.append(m)
            print("  rot %g sign %+d done" % (ang, sgn), flush=True)
    pd.DataFrame(keep).to_csv("%s/search_%s_%s_rotcontrols_%s.csv" % (out, cid, ep, "_".join("%g" % a_ for a_ in angs)), index=False); sys.exit(0)
summ = []; keep = []
for name, fpos, sgn in CASES:
    res = []
    for r in Tk.itertuples():
        x, y = fpos(r.xi, r.eta); m = match(x, y, sgn * r.rateE, sgn * r.rateN, r.rate_sig, r.mjd); m.update(track=r.Index, case=name, flux_ok=bool(r.flux_ok)); res.append(m)
    res = pd.DataFrame(res)
    for lab, sel in (("brightness rule T1", res[res.flux_ok]), ("all tracklets (no brightness cut)", res)):
        summ.append(dict(selection=lab, case=name, n_tracklets=len(sel), n_pass_prefilter=int(sel.pre.sum()), n_orbit_match=int(sel.ok.sum())))
    keep.append(res[res.pre]); print("  case %-34s done: prefilter %d, orbit match %d" % (name, res.pre.sum(), res.ok.sum()), flush=True)
S = pd.DataFrame(summ).sort_values(["selection", "case"], ascending=[False, True])[["selection", "case", "n_tracklets", "n_pass_prefilter", "n_orbit_match"]]; Kp = pd.concat(keep, ignore_index=True)
Kp = Kp.merge(Tk.drop(columns=["flux_ok"]), left_on="track", right_index=True, how="left"); tag = "%s_%s%s" % (cid, ep, "_synthetic" if syn is not None else "")
S.to_csv("%s/search_%s_summary.csv" % (out, tag), index=False); Kp.to_csv("%s/search_%s_tracklets.csv" % (out, tag), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50); print(S.to_string(index=False))
cols = [c for c in ["case", "track", "n", "n_f062", "n_f158", "ra", "dec", "rateE", "rateN", "rate_sig", "flux_f062", "flux_f158", "flux_ok", "sn_med", "njump", "dets", "dpos", "tolp", "dE", "dN", "tolr", "delta", "k12E", "k12N", "a", "e", "inc", "ok"] if c in Kp]
if len(Kp):
    print("tracklets passing the prefilter (all cases), with best-orbit residuals:"); print(Kp[cols].round(4).to_string(index=False))
