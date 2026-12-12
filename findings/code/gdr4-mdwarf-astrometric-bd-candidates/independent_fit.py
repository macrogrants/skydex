"""Independent second fitter (Skydex submit.txt: 'an independent second tool'). Deliberately shares NO code with
src/gdr4/ or the dossiers' reproduce.py:
  * fetches the raw DR4 epoch astrometry itself (Gaia DataLink) into data/indep/;
  * different preprocessing: AF1-AF9 CCDs with ccd_proc_flags in {0, 8192}, CCDs > 4 robust sigma from the transit
    median rejected, per-transit WEIGHTED MEDIAN abscissa with error = max(1.2533*formal, scatter/sqrt(n));
  * parallax factors recomputed from the astropy (DE430-equivalent builtin) ephemeris for Gaia ~ 1.01 x Earth's
    heliocentric vector (the archive's parallax_factor_al is used only as a cross-check);
  * orbit in Campbell elements (P, e, tp, a0, omega, Omega, i) fitted jointly with the 5 astrometric parameters by
    scipy.optimize.least_squares, jitter by alternating maximum likelihood;
  * period search: linear Thiele-Innes scan (P 10-3000 d, e in {0, .3, .6, .85}, 8 tp phases) to seed, then
    Campbell refinement of the 6 best periods from 12 starts each.
Prints and writes results/independent_fit.json. Usage: python3 independent_fit.py [sid ...] [--mean]   (default sids: the three candidates)"""
import sys, os, io, csv, json, zipfile, tempfile, numpy as np, requests
from scipy.optimize import least_squares, minimize_scalar
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
# Two layouts: inside the search repository (src/), or standalone next to catalog.csv and <source_id>/audit.json
STANDALONE = os.path.exists(os.path.join(HERE, "catalog.csv"))
ROOT = HERE if STANDALONE else os.path.dirname(HERE)
CACHE = os.path.join(tempfile.gettempdir(), "gdr4_indep") if STANDALONE else os.path.join(ROOT, "data", "indep")
os.makedirs(CACHE, exist_ok=True)


def coords(sid):
    if STANDALONE:
        r = {row["source_id"]: row for row in csv.DictReader(open(os.path.join(HERE, "catalog.csv")))}[sid]
        return float(r["ra_deg"]), float(r["dec_deg"])
    import yaml
    Y = yaml.safe_load(open(os.path.join(ROOT, f"findings/gdr4-{sid}-b.md")).read().split("---")[1])
    return Y["coords"]["ra_deg"], Y["coords"]["dec_deg"]


def audit(sid):
    return json.load(open(os.path.join(HERE, sid, "audit.json") if STANDALONE else os.path.join(ROOT, f"findings/code/gdr4-{sid}-b/audit.json")))


def outpath(name):
    return os.path.join(HERE, name.replace(".json", "_rerun.json")) if STANDALONE else os.path.join(ROOT, "results", name)
AGG = "mean" if "--mean" in sys.argv else "median"
NSTART = 6 if "--mean" in sys.argv else 12
SIDS = [a for a in sys.argv[1:] if not a.startswith("--")] or ["1730546884538726656", "6073242571576880128", "1261796967786112"]
T_REF = 2457389.0  # J2016.0 (JD TCB) -- a different reference epoch from the pipeline's J2017.5


def fetch(sid):
    fn = os.path.join(CACHE, f"{sid}.vot")
    if not os.path.exists(fn):
        r = requests.post("https://gea.esac.esa.int/data-server/data", timeout=1800,
                          data=dict(RETRIEVAL_TYPE="EPOCH_ASTROMETRY", ID=str(sid), FORMAT="votable",
                                    DATA_STRUCTURE="DATAMODEL_GAIA", RELEASE="Gaia DR4", USE_ZIP_ALWAYS="true"))
        r.raise_for_status(); z = zipfile.ZipFile(io.BytesIO(r.content))
        open(fn, "wb").write(z.read(z.namelist()[0]))
    from astropy.io.votable import parse
    return parse(fn).get_first_table().to_table()


def wmedian(x, w):
    o = np.argsort(x); x, w = x[o], w[o]; c = np.cumsum(w); return x[np.searchsorted(c, 0.5 * c[-1])]


def transits(tab):
    out = []
    for k in range(len(tab)):
        g = lambda col, f=float, fill=np.nan: np.ma.filled(np.ma.asarray(tab[col][k], f), fill)[1:10]
        x, ex, fl, th, tt = g("centroid_pos_al"), g("centroid_pos_error_al"), g("ccd_proc_flags", int, -1), \
            g("scan_pos_angle"), g("obs_time_tcb")
        m = np.isfinite(x) & np.isfinite(ex) & (ex > 0) & ((fl == 0) | (fl == 8192)) & np.isfinite(tt)
        if m.sum() < 4: continue
        med = np.median(x[m]); rs = 1.4826 * np.median(np.abs(x[m] - med)) + 1e-6
        m &= np.abs(x - med) < 4 * rs
        if m.sum() < 4: continue
        w = 1 / ex[m] ** 2
        if AGG == "median":
            xm = wmedian(x[m], w); err = max(1.2533 * np.sqrt(1 / w.sum()), np.std(x[m], ddof=1) / np.sqrt(m.sum()))
        else:   # variant: inverse-variance weighted mean
            xm = np.sum(w * x[m]) / w.sum(); err = max(np.sqrt(1 / w.sum()), np.std(x[m], ddof=1) / np.sqrt(m.sum()))
        jd = 2455197.5 + (np.mean(tt[m]) + float(tab["obs_time_bary_corr"][k])) / 86400e9   # TCB days from J2010
        a = np.radians(th[m]); out.append((jd, xm, err, np.arctan2(np.sin(a).mean(), np.cos(a).mean()),
                                           float(tab["parallax_factor_al"][k])))
    return np.array(out).T


def parallax_factors(jd, th, ra, dec):
    t = Time(jd, format="jd", scale="tcb")
    e, s = get_body_barycentric("earth", t), get_body_barycentric("sun", t)
    X, Y, Z = [(getattr(e, c) - getattr(s, c)).to(u.au).value * 1.01 + getattr(s, c).to(u.au).value for c in "xyz"]
    a, d = np.radians(ra), np.radians(dec)
    pa = X * np.sin(a) - Y * np.cos(a); pd = X * np.cos(a) * np.sin(d) + Y * np.sin(a) * np.sin(d) - Z * np.cos(d)
    return pa * np.sin(th) + pd * np.cos(th)


def kepler_xy(t, P, e, tp):
    M = 2 * np.pi * (t - tp) / P; E = M + e * np.sin(M)
    for _ in range(60): E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)


def campbell_w(t, th, P, e, tp, a0, om, Om, inc):
    co, so, cO, sO, ci = np.cos(om), np.sin(om), np.cos(Om), np.sin(Om), np.cos(inc)
    A = a0 * (co * cO - so * sO * ci); B = a0 * (co * sO + so * cO * ci)
    F = a0 * (-so * cO - co * sO * ci); G = a0 * (-so * sO + co * cO * ci)
    X, Y = kepler_xy(t, P, e, tp)
    return (B * X + G * Y) * np.sin(th) + (A * X + F * Y) * np.cos(th)


def base(t, th, pf):
    y = t / 365.25; return np.column_stack([np.sin(th), np.cos(th), y * np.sin(th), y * np.cos(th), pf])


def nll_jit(r, sig):
    f = lambda ls: 0.5 * np.sum(r ** 2 / (sig ** 2 + np.exp(2 * ls)) + np.log(2 * np.pi * (sig ** 2 + np.exp(2 * ls))))
    o = minimize_scalar(f, bounds=(-14, 2), method="bounded"); return o.fun, np.exp(o.x)


def null_fit(t, th, pf, w, sig):
    M = base(t, th, pf); s = 0.0
    for _ in range(6):
        v = sig ** 2 + s ** 2; x = np.linalg.lstsq(M / np.sqrt(v)[:, None], w / np.sqrt(v), rcond=None)[0]
        f, s = nll_jit(w - M @ x, sig)
    return -f, s, x


def campbell_fit(t, th, pf, w, sig, start, emax):
    M = base(t, th, pf); s = start.get("s", 0.05)
    p = np.array([start["P"], start["e"], start["tp"], start["a0"], start["om"], start["Om"], start["inc"], *start["x"]])
    lo = [start["P"] * 0.7, 0, start["tp"] - 2 * start["P"], 0, -10, -10, 0.0, *[-np.inf] * 5]
    hi = [start["P"] * 1.3, emax, start["tp"] + 2 * start["P"], 50, 10, 10, np.pi, *[np.inf] * 5]
    p = np.clip(p, np.array(lo) + 1e-9, np.array(hi) - 1e-9)
    for _ in range(4):
        v = np.sqrt(sig ** 2 + s ** 2)
        res = lambda q: (w - M @ q[7:] - campbell_w(t, th, *q[:7])) / v
        p = least_squares(res, p, bounds=(lo, hi), x_scale="jac", max_nfev=4000).x
        f, s = nll_jit(w - M @ p[7:] - campbell_w(t, th, *p[:7]), sig)
    return -f, s, p


def linear_scan(t, th, pf, w, sig, s0, T):
    M0 = base(t, th, pf); v = sig ** 2 + s0 ** 2; sw = 1 / np.sqrt(v)
    r0 = w - M0 @ np.linalg.lstsq(M0 * sw[:, None], w * sw, rcond=None)[0]; chi0 = np.sum(r0 ** 2 / v)
    freqs = np.arange(1 / 3000, 1 / 10, 1 / (6 * T)); best = []
    for f in freqs:
        P = 1 / f; top = (np.inf, None)
        for e in (0.0, 0.3, 0.6, 0.85):
            for ph in range(8):
                tp = ph / 8 * P; X, Y = kepler_xy(t, P, e, tp)
                M = np.column_stack([M0, X * np.cos(th), X * np.sin(th), Y * np.cos(th), Y * np.sin(th)])
                x = np.linalg.lstsq(M * sw[:, None], w * sw, rcond=None)[0]; c = np.sum((w - M @ x) ** 2 / v)
                if c < top[0]: top = (c, (P, e, tp, x))
        best.append((chi0 - top[0], top[1]))
    return best


def ti_to_campbell(A, B, F, G):
    u_ = (A * A + B * B + F * F + G * G) / 2; v_ = A * G - B * F; a0 = np.sqrt(u_ + np.sqrt(max(u_ * u_ - v_ * v_, 0)))
    om_p_Om = np.arctan2(B - F, A + G); om_m_Om = np.arctan2(-B - F, A - G)
    om, Om = (om_p_Om + om_m_Om) / 2, (om_p_Om - om_m_Om) / 2
    ci = np.clip(v_ / a0 ** 2, -1, 1); return a0, om, Om, np.arccos(ci)


def run(sid):
    ra, dec = coords(sid)
    jd, w, sig, th, pf_arch = transits(fetch(sid))
    t = jd - T_REF; pf = parallax_factors(jd, th, ra, dec)
    pf_check = dict(corr=float(np.corrcoef(pf, pf_arch)[0, 1]), rms_diff=float(np.std(pf - pf_arch)))
    l0, s0, x0 = null_fit(t, th, pf, w, sig)
    # 5-sigma transit-level robust clip on the single-star residuals (same subset then used for both models)
    r = w - base(t, th, pf) @ x0; z = r / np.sqrt(sig ** 2 + s0 ** 2); keep = np.abs(z - np.median(z)) < 5 * 1.4826 * np.median(np.abs(z - np.median(z)))
    t, w, sig, th, pf = t[keep], w[keep], sig[keep], th[keep], pf[keep]
    l0, s0, x0 = null_fit(t, th, pf, w, sig); T = t.max() - t.min()
    scan = linear_scan(t, th, pf, w, sig, s0, T)
    # pick 6 best separated periods
    order = np.argsort([-d for d, _ in scan]); seeds = []
    for i in order:
        P = scan[i][1][0]
        if all(abs(1 / P - 1 / q[0]) > 1 / (2 * T) for q in seeds): seeds.append(scan[i][1])
        if len(seeds) == 6: break
    rng = np.random.default_rng(1); sols = []
    for P, e, tp, x in seeds:
        a0, om, Om, inc = ti_to_campbell(*x[5:])
        starts = [dict(P=P, e=e, tp=tp, a0=a0, om=om, Om=Om, inc=inc, x=x[:5], s=s0)]
        for _ in range(NSTART - 1):
            starts.append(dict(P=P * (1 + 0.02 * rng.normal()), e=rng.uniform(0, 0.8), tp=rng.uniform(0, P), a0=a0,
                               om=rng.uniform(-np.pi, np.pi), Om=rng.uniform(0, np.pi), inc=rng.uniform(0.2, 2.9), x=x[:5], s=s0))
        for st in starts:
            for emax in (0.95,):
                try:
                    l1, s1, p = campbell_fit(t, th, pf, w, sig, st, emax)
                    sols.append(dict(D=2 * (l1 - l0), P=p[0], e=p[1], tp=p[2], a0=p[3], om=p[4], Om=p[5], inc=p[6], jit=s1, plx=p[11]))
                except Exception as ex:
                    pass
    sols.sort(key=lambda d: -d["D"]); b = sols[0]
    A = audit(sid)
    pipe = A["best"]; near = [s for s in sols if abs(s["P"] / pipe["P"] - 1) < 0.1]
    bn = near[0] if near else None
    lowe = [s for s in near if s["e"] < 0.9]; bl = lowe[0] if lowe else None
    out = dict(source_id=sid, aggregation=AGG, n_transits=int(len(t)), n_clipped=int((~keep).sum()), pf_vs_archive=pf_check,
               null=dict(jitter=s0, plx=x0[4]), best_global=b, best_near_pipeline_P=bn, best_near_P_e_lt_0p9=bl,
               top_scan_periods=[float(q[0]) for q in seeds],
               pipeline=dict(D=A["D"], P=pipe["P"], e=pipe["e"], a0=pipe["a0"], plx=pipe["plx"]))
    print(f"\n=== {sid}: n={len(t)} (clipped {(~keep).sum()}), pf corr {pf_check['corr']:.5f}, scan peaks {[round(q[0],1) for q in seeds]}")
    for lab, s in (("global", b), ("near pipeline P", bn), ("near P, e<0.9", bl)):
        if s: print(f"  {lab:16s} D={s['D']:7.2f} P={s['P']:8.2f} e={s['e']:.3f} a0={s['a0']:.3f} plx={s['plx']:.3f} jit={s['jit']:.3f}")
    print(f"  pipeline         D={A['D']:7.2f} P={pipe['P']:8.2f} e={pipe['e']:.3f} a0={pipe['a0']:.3f} plx={pipe['plx']:.3f}")
    return out


if __name__ == "__main__":
    res = {s: run(s) for s in SIDS}
    fn = outpath("independent_fit.json" if AGG == "median" else "independent_fit_mean.json")
    old = json.load(open(fn)) if os.path.exists(fn) else {}
    old.update(res); json.dump(old, open(fn, "w"), indent=1, default=float)
