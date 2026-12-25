"""Unseen companion of Gaia DR4 4570685268486095744: compute every quoted number from public data -> results.json.

Downloads into ./cache (not committed): Gaia DR4 source rows, binary tables, epoch astrometry of the star and eight
neighbours, epoch photometry (ESA), and E. Mamajek's dwarf table. Positions from SDSS, PTF, Pan-STARRS1 and ZTF come from
ground_yearly.csv, which `--ground` rebuilds from the public archives with ground.py. Needs numpy and scipy.
`--offline` needs no archive: it refits the committed gaia_transits.csv and ground_yearly.csv and compares with results.json.
Units: mas, yr, solar masses. fm is the mass function M2^3/(M1+M2)^2 of a dark companion."""
import csv, io, json, os, re, sys, time, urllib.parse, urllib.request
for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from scipy.optimize import brentq, least_squares, minimize

HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, "cache")
SID = "4570685268486095744"; T0 = 2017.5; YR = 365.25; M1 = 0.85; M1S = (0.6, 0.85, 1.1, 1.35)
ERR = 1.05                                    # Gaia transit errors enlarged by 5 per cent
PER = [2, 2.4, 2.8, 3.2, 3.6, 3.9, 4.1, 4.4, 4.8, 5.2, 5.6, 6, 6.5, 7, 7.7, 8.5, 9.5, 11, 13, 16, 20, 30, 60]
ECC = (0, .08, .15, .3, .45, .6, .75, .9)
# the eight nearest stars with G 14.8-17.3 and RUWE below 1.25, chosen before any fit
NEIGH = ["4570685337205571584", "4570685405925050624", "4570685302845831936", "4570685715162696320",
         "4570684031534924160", "4570684031534923904", "4570680801719514624", "4570684031534924288"]
OFF, DRIFT = 10., 1.5                         # ground errors allowed per survey and axis: offset (mas), drift (mas/yr)
OFF_SDSS = 25.
MAIN = ("sdss", "ptf", "ztf")                 # surveys used in the main result; Pan-STARRS1 is tested separately
BIAS_SHIFT = .015                            # trial shift of the parallax correction (mas)
OFFLINE = "--offline" in sys.argv or os.environ.get("REPRODUCE_OFFLINE") == "1"


# ---------- downloads ----------
def fetch(url, data=None, ok=lambda b: True, tries=8):
    err = None
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=150).read()
            if ok(b): return b
            err = b[:80]
        except Exception as e: err = e
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"download failed: {url[:90]} {err!r}")


def cached(name, get):
    f = os.path.join(CACHE, name)
    if not os.path.exists(f):
        b = get(); open(f + ".tmp", "wb").write(b); os.replace(f + ".tmp", f)
    return open(f, "rb").read().decode()


def tap(name, q):
    """asynchronous query: the synchronous queue of the archive is often full"""
    def get():
        base = "https://gea.esac.esa.int/tap-server/tap/async"; d = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", PHASE="RUN", QUERY=q)).encode(); u = None
        for k in range(8):
            try: u = urllib.request.urlopen(urllib.request.Request(base, data=d), timeout=90).geturl(); break
            except Exception: time.sleep(5 * (k + 1))
        if not u or u == base: raise RuntimeError("archive refused the query")
        for _ in range(400):
            ph = fetch(u + "/phase").decode().strip()
            if ph == "COMPLETED": return fetch(u + "/results/result", ok=lambda b: b.startswith(b"source_id"))
            if ph in ("ERROR", "ABORTED"): raise RuntimeError(re.sub("<[^>]+>", "", fetch(u + "/error").decode())[-300:])
            time.sleep(3)
        raise TimeoutError(name)
    return list(csv.DictReader(io.StringIO(cached(name, get))))


def datalink(kind, i):
    u = f"https://gea.esac.esa.int/data-server/data?RETRIEVAL_TYPE={kind}&ID={i}&RELEASE=Gaia%20DR4&FORMAT=csv"
    return cached(f"{kind}_{i}.csv", lambda: fetch(u, ok=lambda b: b.startswith(b"solution_id")))


def dwarfs():
    t = cached("dwarf_table.txt", lambda: fetch("http://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt", ok=lambda b: b"Msun" in b))
    L = t.splitlines(); c = next(l for l in L if l.startswith("#SpT")).split(); g, m = c.index("M_G"), c.index("Msun"); o = []
    for l in L:
        p = l.split()
        if len(p) == len(c) and re.match(r"^[BAFGKM]\d", p[0]):
            try: o.append((float(p[m].strip(":")), float(p[g].strip(":"))))
            except ValueError: pass
    o = np.array(sorted(o)); _, u = np.unique(o[:, 0], return_index=True); o = o[u]; o[:, 1] = np.minimum.accumulate(o[:, 1]); assert len(o) > 40
    return o


# ---------- reduction ----------
def arr(s): return np.array([np.nan if v.strip() in ("NaN", "null", "") else 1. if v.strip() == "true" else 0. if v.strip() == "false" else float(v) for v in s[1:-1].split(",")])


def reduce(text):
    """one along-scan position per transit: t, scan angle, parallax factor, position, error"""
    out = []; n = 0
    for r in csv.DictReader(io.StringIO(text)):
        n += 1
        if "true" in (r["multipeak"].lower(), r["blended"].lower()): continue
        al, er, th, tn = (arr(r[k]) for k in ("centroid_pos_al", "centroid_pos_error_al", "scan_pos_angle", "obs_time_tcb"))
        g = (arr(r["used_by_agis_al"]) > .5) & np.isfinite(al) & np.isfinite(er) & ((np.nan_to_num(arr(r["ccd_proc_flags"])).astype(int) & 0x50) == 0)
        g[0] = False                          # sky mapper
        if g.sum() < 3: continue
        g &= np.abs(al - np.median(al[g])) < 5 * er
        if g.sum() < 3: continue
        w = 1 / er[g]**2
        out.append((2010 + (tn[g].mean() + float(r["obs_time_bary_corr"])) / (YR * 86400e9), np.radians(th[g].mean()), float(r["parallax_factor_al"]), w @ al[g] / w.sum(), ERR * w.sum()**-.5))
    return np.array(sorted(out)), n


def ground():
    G = {}
    for r in csv.DictReader(open(os.path.join(HERE, "ground_yearly.csv"))):
        G.setdefault(r["survey"], {}).setdefault(r["star"], []).append([float(r[k]) for k in ("year", "x_mas", "y_mas", "err_mas")])
    return {k: {s: np.array(v) for s, v in d.items()} for k, d in G.items()}


def line(v, axis):
    X = np.column_stack([np.ones(len(v)), v[:, 0] - v[:, 0].mean()]) / v[:, 3:4]; return np.linalg.lstsq(X, v[:, axis] / v[:, 3], rcond=None)[0]


def drifts(G):
    """drift of the comparison stars in each survey: common value and star-to-star scatter"""
    o = {}
    for k in ("ptf", "ps1", "ztf"):
        d = np.array([[line(v, 1)[1], line(v, 2)[1]] for s, v in G[k].items() if s != "target" and len(v) >= 4])
        o[k] = dict(stars=len(d), mean=np.median(d, 0).tolist(), scatter=(1.4826 * np.median(np.abs(d - np.median(d, 0)), 0)).tolist(), all=d.tolist())
    return o


# ---------- model ----------
def kepler(M, e):
    M = (M + np.pi) % (2 * np.pi) - np.pi; E = M + .85 * e * np.sign(np.sin(M))
    for _ in range(60):
        d = np.clip((E - e * np.sin(E) - M) / (1 - e * np.cos(E)), -.7, .7); E = E - d
        if np.abs(d).max() < 1e-11: break
    return E


def xy(t, P, e, tp, c):
    E = kepler(2 * np.pi * (t - tp) / P, e); X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E); A, B, F, G = c; return B * X + G * Y, A * X + F * Y


def a0(c):
    A, B, F, G = c; u = (A * A + B * B + F * F + G * G) / 2; v = A * G - B * F; return np.sqrt(u + np.sqrt(max(u * u - v * v, 0)))


def mfun(P, plx, c): return (a0(c) / max(plx, 1e-3))**3 / P**2


def m2(f, m1=M1): return brentq(lambda m: m**3 / (m + m1)**2 - f, 1e-6, 1e7)


class Fit:
    """Star path (position, proper motion, parallax) plus orbit; linear parameters are projected out."""
    def __init__(s, d, use=(), G=None, dr=None, loose=1.):
        """loose multiplies every survey error: yearly errors, offsets and drifts"""
        t, S, C, pf, y, V = [d[:, 0] - T0], [np.sin(d[:, 1])], [np.cos(d[:, 1])], [d[:, 2]], [d[:, 3]], [d[:, 4]**2]; blk = []
        for k in use:
            g = G[k]["target"]
            for ax in (1, 2):
                n = len(g); u = g[:, 0] - g[:, 0].mean(); c = dr[k]["mean"][ax - 1] if k in dr else 0.
                t.append(g[:, 0] - T0); S.append(np.full(n, ax == 1) * 1.); C.append(np.full(n, ax == 2) * 1.); pf.append(np.zeros(n))  # parallax averages out over a season
                y.append(g[:, ax] - c * u); V.append((loose * g[:, 3])**2); blk.append((len(t) - 1, loose * (OFF_SDSS if k == "sdss" else OFF), 0 if k == "sdss" else loose * DRIFT, u))
        ed = np.r_[0, np.cumsum([len(x) for x in t])]; s.t, s.S, s.C, pf, y, V = map(np.concatenate, (t, S, C, pf, y, V)); K = np.diag(V)
        for i, o, q, u in blk:
            m = slice(ed[i], ed[i + 1]); K[m, m] += o**2 + q**2 * np.outer(u, u)
        s.n = len(s.t); s.W = np.linalg.inv(np.linalg.cholesky(K)); s.pf0, s.y0 = pf, y
        Q = np.linalg.qr(s.W @ np.column_stack([s.S, s.C, s.t * s.S, s.t * s.C]))[0]; s.R = s.W - Q @ (Q.T @ s.W); s.y, s.pf = s.R @ y, s.R @ pf
        z = s.y - s.pf * (s.pf @ s.y) / (s.pf @ s.pf); s.line = float(z @ z)
    def B(s, P, e, tp):
        E = kepler(2 * np.pi * (s.t - tp) / P, e); X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E); return s.R @ np.column_stack([X * s.C, X * s.S, Y * s.C, Y * s.S])
    def res(s, P, q): return s.y - q[2] * s.pf - s.B(P, q[0], q[1]) @ q[3:]      # q = e, tp, parallax, A, B, F, G
    def lin(s, P, e, tp):
        M = np.column_stack([s.pf, s.B(P, e, tp)]); k = np.linalg.lstsq(M, s.y, rcond=1e-9)[0]; r = s.y - M @ k; return r @ r, k
    def grid(s, per, ecc=ECC, nt=36):
        o = []
        for P in per:
            for e in ecc:
                for tp in (np.arange(nt) / nt * P - P / 2 if e else [0.]):
                    x, k = s.lin(P, e, tp); o.append([x, P, e, tp, *k])
        return np.array(o)
    def polish(s, r):
        lo, hi = np.r_[0, -200, .02, [-400] * 4], np.r_[.99, 200, 5, [400] * 4]; q0 = np.clip(np.r_[max(r[2], .01), r[3], max(r[4], .03), r[5:]], lo + 1e-6, hi - 1e-6)
        z = least_squares(lambda q: s.res(r[1], q), q0, x_scale="jac", bounds=(lo, hi), max_nfev=200); return 2 * z.cost, z.x
    def floor(s, limits=(9, 16), per=PER, starts=(1, 5), nt=36):
        """lowest mass function allowed at each fixed period, within chi2_min + limit (errors enlarged if the fit is poor)"""
        g = s.grid(per, nt=nt); best = {}
        for P in per:
            h = g[g[:, 1] == P]; h = h[np.argsort(h[:, 0])]; best[P] = min((s.polish(h[i]) for i in (0, 4, 12) if i < len(h)), key=lambda z: z[0])
        x0 = min(b[0] for b in best.values()); red = max(1., x0 / (s.n - 12)); out = dict(chi2=x0, n=s.n, penalty={str(P): b[0] - x0 for P, b in best.items()})
        pb = min(best, key=lambda P: best[P][0]); out["best"] = [pb, *best[pb][1].tolist()]
        for lim in limits:
            L = {}; cut = x0 + lim * red
            for P in per:
                b = best[P]
                if b[0] > cut: continue
                h = g[g[:, 1] == P]; fm = np.array([mfun(P, r[4], r[5:]) if r[4] > 0 else 1e9 for r in h])
                st = [b[1]] + [np.r_[max(r[2], .01), r[3], max(r[4], .03), r[5:]] for w in starts for r in h[np.argsort(h[:, 0] / red + w * np.log(np.clip(fm, .01, 1e6)))[:8:4]]]
                v = [(mfun(P, b[1][2], b[1][3:]), b[1].tolist())]
                for q0 in st:
                    try: z = minimize(lambda q: np.log(mfun(P, q[2], q[3:]) + 1e-9), q0, method="SLSQP", constraints=[dict(type="ineq", fun=lambda q: (cut - (s.res(P, q)**2).sum()) / 10)], bounds=[(0, .99), (-200, 200), (.02, 5)] + [(-400, 400)] * 4, options=dict(maxiter=200, ftol=1e-6))
                    except Exception: continue
                    if (s.res(P, z.x)**2).sum() < cut + .05: v.append((mfun(P, z.x[2], z.x[3:]), z.x.tolist()))
                L[P] = min(v, key=lambda a: a[0])
            P = min(L, key=lambda p: L[p][0]); out[f"fm{lim}"] = float(L[P][0]); out[f"P{lim}"] = P; out[f"m2_{lim}"] = m2(L[P][0]); out[f"shortest{lim}"] = min(L); out[f"orbit{lim}"] = [P, *L[P][1]]
        if len(limits) == 2: 
            assert out["fm16"] <= out["fm9"] * 1.001, "minimiser stuck"
            if per is PER: assert out["shortest16"] > per[0] and out["P16"] > per[0], "limit stopped at the shortest period of the grid"
        return out


# ---------- jobs (run in parallel) ----------
def load():
    if OFFLINE: return np.loadtxt(os.path.join(HERE, "gaia_transits.csv"), delimiter=",", skiprows=1), None
    bias = float(json.loads(open(os.path.join(CACHE, "bias.json")).read())[SID]); d, n = reduce(datalink("EPOCH_ASTROMETRY", SID)); d[:, 3] -= bias * d[:, 2]; return d, n


def visits(d): return np.r_[0, np.cumsum(np.diff(d[:, 0]) > 3 / YR)]


def job(a):
    kind, k = a; d, _ = load()
    if kind == "gaia":
        cut = dict(all=d[:, 0] > 0, first_months=d[:, 0] > 2015.3, last_months=d[:, 0] < 2019.6, both=(d[:, 0] > 2015.3) & (d[:, 0] < 2019.6), odd=np.arange(len(d)) % 2 == 0, even=np.arange(len(d)) % 2 == 1)[k]
        return a, Fit(d[cut]).floor()
    if kind == "jitter": d[:, 4] = np.hypot(d[:, 4], k); return a, Fit(d).floor()
    if kind == "err": d[:, 4] *= k / ERR; return a, Fit(d).floor()
    if kind == "bias": d[:, 3] -= k * d[:, 2]; return a, Fit(d).floor()
    if kind == "visit": return a, Fit(d[visits(d) != k]).floor((16,), [p for p in PER if 3 < p < 14], (3,), 24)
    if kind == "ground":
        G = ground(); name, *opt = k.split("+"); use = dict(sdss=("sdss",), ps1=("ps1",), ztf=("ztf",), ptf=("ptf",), sdss_ztf=("sdss", "ztf"), main=MAIN, all=("sdss", "ptf", "ps1", "ztf"))[name]
        if "cut" in opt: d = d[(d[:, 0] > 2015.3) & (d[:, 0] < 2019.6)]
        return a, Fit(d, use, G, drifts(G), 2. if "loose" in opt else 1.).floor()
    if kind == "year":                        # main survey set without one year of one survey
        G = ground(); n, y = k; G[n] = {i: v[np.round(v[:, 0]) != y] for i, v in G[n].items()}; return a, Fit(d, MAIN, G, drifts(ground())).floor()
    if kind == "cutoff": G = ground(); return a, Fit(d, MAIN, G, drifts(G)).floor(k)
    if kind == "short":                       # all shorter periods, in four parts
        f = Fit(d); fr = np.linspace(1 / 4, YR / 20, 480)[k::4]; g = f.grid(1 / fr, (0, .3, .6, .85), 10); r = g[g[:, 0].argmin()]; return a, [float(r[0]), float(r[1])]
    if kind == "fake":                        # lighter dark companions in this star's real sampling and noise
        r = np.random.default_rng([7, k]); m = r.uniform(.3, 2.8); p1 = r.uniform(.7, 1.); plx = r.uniform(.35, .65); P = np.exp(r.uniform(np.log(3), np.log(30))); e = r.uniform(0, .9)
        c, s = np.cos, np.sin; ci = r.uniform(-1, 1); O, w = r.uniform(0, 2 * np.pi, 2); A0 = plx * m * (P / (m + p1))**(2 / 3)
        ti = A0 * np.array([c(w) * c(O) - s(w) * s(O) * ci, c(w) * s(O) + s(w) * c(O) * ci, -s(w) * c(O) - c(w) * s(O) * ci, -s(w) * s(O) + c(w) * c(O) * ci])
        x, y = xy(d[:, 0] - T0, P, e, r.uniform(0, P), ti); d[:, 3] = plx * d[:, 2] + x * np.sin(d[:, 1]) + y * np.cos(d[:, 1]) + r.normal(0, d[:, 4] / ERR)
        f = Fit(d); z = f.floor((16,), [p for p in PER if p < 17], (3,), 24); return a, dict(m2=m, fm_true=m**3 / (m + p1)**2, P=P, gain=f.line - z["chi2"], fm16=z["fm16"], m2_16=z["m2_16"])
    if kind == "neigh":
        b = float(json.loads(open(os.path.join(CACHE, "bias.json")).read())[k]); d, _ = reduce(datalink("EPOCH_ASTROMETRY", k)); d[:, 3] -= b * d[:, 2]; f = Fit(d); return a, dict(n=f.n, red5=f.line / (f.n - 5))
    if kind == "lens": return a, lens(Fit(d), *k)


def earth(t):
    """East and North displacement of a star of parallax 1 seen by Gaia (checked against the archive's along-scan factors in main)"""
    b = json.load(open(os.path.join(CACHE, "bias.json"))); ra, de = np.radians(b["ra"]), np.radians(b["dec"]); l = 2 * np.pi * (t - 2000.2150) + .0334 * np.sin(2 * np.pi * (t - 2000.0077)); ep = np.radians(23.4393)
    X, Y, Z = -np.cos(l), -np.sin(l) * np.cos(ep), -np.sin(l) * np.sin(ep); return X * np.sin(ra) - Y * np.cos(ra), (X * np.cos(ra) + Y * np.sin(ra)) * np.sin(de) - Z * np.cos(de)


def lens(f, seed, limited):
    """A dark foreground lens passing the star: image shift thetaE*u/(u^2+2), closest approach u > 2.7 (brightening below 3 per cent).
    limited: mass below 100 Suns, relative motion below 400 mas/yr, relative parallax below 10 mas"""
    r = np.random.default_rng(seed); best = None; E, N = earth(f.t + T0)
    def shift(q):
        th, pr = np.exp(q[4]), np.exp(q[5]); x = q[0] + q[2] * f.t - pr * E / th; y = q[1] + q[3] * f.t - pr * N / th; u2 = x * x + y * y; return x * th / (u2 + 2), y * th / (u2 + 2), u2
    def phys(q): th, pr = np.exp(q[4]), np.exp(q[5]); return th * th / 8.144 / pr, np.hypot(q[2], q[3]) * th, pr
    def res(q):
        x, y, u2 = shift(q); z = f.y - f.R @ (x * f.S + y * f.C); z = z - f.pf * (f.pf @ z) / (f.pf @ f.pf); m, v, pr = phys(q)
        return np.r_[z, 30 * max(0, 2.7 - np.sqrt(u2.min())), [30 * max(0, np.log(v_ / w)) * limited for v_, w in ((m, 100), (v, 400), (pr, 10))]]
    for _ in range(20):
        th = np.exp(r.uniform(np.log(5), np.log(100 if limited else 400))); w = r.uniform(2.7, 15); a = r.uniform(0, 2 * np.pi); sp = np.exp(r.uniform(np.log(.1), np.log(8))); t0 = r.uniform(-4, 4); vx, vy = sp * np.cos(a), sp * np.sin(a); g = r.choice([-1, 1])
        try: z = least_squares(res, np.r_[-g * w * np.sin(a) - vx * t0, g * w * np.cos(a) - vy * t0, vx, vy, np.log(th), np.log(r.uniform(.1, 9))], x_scale="jac", max_nfev=300, bounds=([-500] * 4 + [-3, -6], [500] * 4 + [9, 3.5]))
        except Exception: continue
        if best is None or 2 * z.cost < best[0]: best = [2 * z.cost, *phys(z.x)]
    return best


GROUND = ("sdss", "ptf", "ztf", "ps1", "sdss_ztf", "main", "all", "ptf+loose", "ztf+loose", "ps1+loose", "sdss_ztf+loose", "main+loose", "all+loose", "main+cut", "all+cut")


def offline():
    """refit the committed tables and compare with results.json; writes nothing"""
    os.environ["REPRODUCE_OFFLINE"] = "1"; R = json.load(open(os.path.join(HERE, "results.json"))); d, _ = load(); worst = 0
    J = [("gaia", k) for k in ("all", "first_months", "last_months", "both", "odd", "even")] + [("ground", k) for k in GROUND] + [("jitter", .1), ("jitter", .2)]
    with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as ex:
        for a, z in ex.map(job, J):
            c = R[a[0]][str(a[1])]; worst = max(worst, abs(z["m2_16"] / c["m2_16"] - 1), abs(z["m2_9"] / c["m2_9"] - 1)); print(*a, "lightest companion %.2f (9) %.2f (16); committed %.2f %.2f" % (z["m2_9"], z["m2_16"], c["m2_9"], c["m2_16"]), flush=True)
    print("largest difference %.2f per cent" % (100 * worst)); assert worst < .02


def main():
    if OFFLINE: return offline()
    os.makedirs(CACHE, exist_ok=True); t_start = time.time()
    if "--ground" in sys.argv:
        sys.path.insert(0, HERE); import ground as gr; gr.build()
    src = tap("sources.csv", "SELECT source_id,ra,dec,pmra,pmdec,parallax,parallax_error,tentative_parallax_bias,phot_g_mean_mag,bp_rp,ruwe,ipd_frac_multi_peak,ipd_gof_harmonic_amplitude,astrometric_excess_noise,radial_velocity FROM gaiadr4.gaia_source WHERE source_id IN (%s)" % ",".join([SID, *NEIGH]))
    src = {r["source_id"]: r for r in src}; assert len(src) == 9; q = src[SID]; json.dump({"ra": float(q["ra"]), "dec": float(q["dec"]), **{k: float(v["tentative_parallax_bias"]) for k, v in src.items()}}, open(os.path.join(CACHE, "bias.json"), "w"))
    ap = tap("ap2.csv", f"SELECT source_id,teff_gspphot,ag_gspphot,mass_gspphot,logg_gspphot,mh_gspphot,mh_gspphot_lower,mh_gspphot_upper FROM gaiadr4.ap_xp WHERE source_id={SID}")[0]
    cone = tap("cone.csv", f"SELECT source_id,phot_g_mean_mag,DISTANCE(POINT(ra,dec),POINT({q['ra']},{q['dec']}))*3600 AS sep FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({q['ra']},{q['dec']},0.01))")
    names = ("bh_two_body_orbit nss_two_body_orbit nss_two_body_orbit_supp nss_acceleration_astro nss_acceleration_astro_supp nss_non_linear_spectro nss_multiple_orbits "
             "nss_multiple_orbits_supp nss_resolved_pair nss_resolved_pair_supp nss_vim_fl").split()
    with ThreadPoolExecutor(4) as ex: tabs = dict(zip(names, ex.map(lambda t: len(tap(t + ".csv", f"SELECT source_id FROM gaiadr4.{t} WHERE source_id={SID}")), names)))
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda a: datalink(*a), [("EPOCH_ASTROMETRY", i) for i in (SID, *NEIGH)] + [("EPOCH_PHOTOMETRY", SID)]))
    dw = dwarfs(); d, total = load(); nv = visits(d).max() + 1; f = Fit(d)
    print("data ready", len(d), "transits", nv, "visits", round(time.time() - t_start), "s", flush=True)
    nf = 200; J = [("gaia", k) for k in ("all", "first_months", "last_months", "both", "odd", "even")] + [("ground", k) for k in GROUND] + [("year", (n, int(y))) for n in ("ptf", "ztf") for y in np.unique(np.round(ground()[n]["target"][:, 0]))] + [("cutoff", (16, 20, 25))] + [("jitter", .1), ("jitter", .2), ("err", 1.), ("bias", BIAS_SHIFT), ("bias", -BIAS_SHIFT), *[("lens", (i, j)) for i in range(10) for j in (0, 1)]] + [("short", k) for k in range(4)] + [("neigh", k) for k in NEIGH] + [("visit", k) for k in range(nv)] + [("fake", k) for k in range(nf)]
    O = {}
    with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as ex:
        for n, (a, r) in enumerate(ex.map(job, J)):
            O.setdefault(a[0], {})[str(a[1])] = r
            if n % 40 == 0: print(n, "of", len(J), round(time.time() - t_start), "s", flush=True)
    g0 = O["gaia"]["all"]; R = dict(source_id=SID, ra=float(q["ra"]), dec=float(q["dec"]), g_mag=float(q["phot_g_mean_mag"]), bp_rp=float(q["bp_rp"]), ruwe=float(q["ruwe"]), parallax=float(q["parallax"]), parallax_bias=float(q["tentative_parallax_bias"]), multi_peak=q["ipd_frac_multi_peak"], radial_velocity=q["radial_velocity"] or None,
        teff=float(ap["teff_gspphot"]), ag=float(ap["ag_gspphot"]), mass_gaia=float(ap["mass_gspphot"]), logg=float(ap["logg_gspphot"]), metallicity=[float(ap[k]) for k in ("mh_gspphot", "mh_gspphot_lower", "mh_gspphot_upper")], pm=[float(q["pmra"]), float(q["pmdec"])], nearest_gaia_arcsec=min([float(r["sep"]) for r in cone if r["source_id"] != SID], default=None), gaia_tables=tabs, transits=len(d), transits_total=total, visits=int(nv), first=float(d[0, 0]), last=float(d[-1, 0]), chi2_line=f.line, chi2_orbit=g0["chi2"])
    H = np.column_stack([f.S, f.C, f.t * f.S, f.t * f.C, f.pf0, np.ones(f.n), *[fn(k * d[:, 1]) for k in (2, 3, 4, 5, 6) for fn in (np.sin, np.cos)]]) / d[:, 4:5]; r = f.y0 / d[:, 4]; r = r - H @ np.linalg.lstsq(H, r, rcond=None)[0]; R["chi2_scan_angle"] = float(r @ r)
    R["short_period"] = min(O["short"].values()); R["lens"] = {n: dict(zip(("chi2", "mass", "motion_mas_yr", "relative_parallax"), min(O["lens"][str((i, j))] for i in range(10)))) for j, n in ((0, "free"), (1, "limited"))}; E, N = earth(d[:, 0]); R["parallax_factor_check"] = float(np.corrcoef(E * f.S + N * f.C, f.pf0)[0, 1]); assert R["parallax_factor_check"] > .999; R["neighbours_red5"] = {k: v["red5"] for k, v in O["neigh"].items()}; R["target_red5"] = f.line / (f.n - 5)
    R["gaia"] = O["gaia"]; R["ground"] = O["ground"]; R["jitter"] = O["jitter"]; R["year_dropped_m2_16"] = {k: z["m2_16"] for k, z in O["year"].items()}; R["main_by_cutoff"] = {str(l): O["cutoff"]["(16, 20, 25)"][f"m2_{l}"] for l in (16, 20, 25)}; R["errors_not_enlarged"] = O["err"]["1.0"]["m2_16"]; R["bias_shift"] = dict(shift_mas=BIAS_SHIFT, m2_16=sorted(z["m2_16"] for z in O["bias"].values()))
    v = np.array([O["visit"][str(k)]["fm16"] for k in range(nv)]); R["visit_m2_16"] = [m2(v.min()), m2(v.max())]
    R["m2_vs_m1"] = {str(m): [m2(g0["fm9"], m), m2(g0["fm16"], m)] for m in M1S}; R["m2_ground_vs_m1"] = {str(m): m2(O["ground"]["main"]["fm16"], m) for m in M1S}
    F = list(O["fake"].values()); det = [x for x in F if x["gain"] > 100]; R["fakes"] = dict(total=nf, detected=len(det), floor_above_truth=sum(x["fm16"] > x["fm_true"] for x in det), as_heavy=sum(x["fm16"] >= g0["fm16"] for x in det), strong=sum(x["gain"] > (f.line - g0["chi2"]) / 2 for x in det), largest_floor=max(x["m2_16"] for x in det))
    # companion made of 1-6 equal ordinary stars: largest mass function its shared light would show
    plx = g0["best"][3]; MG = R["g_mag"] + 5 * np.log10(plx / 100) - R["ag"]; R["abs_mag"] = MG; R["fit_parallax"] = plx; R["distance_pc"] = 1000 / plx; R["tangential_km_s"] = 4.7405 * float(np.hypot(*R["pm"])) / plx; L = {}
    for n in (1, 2, 3, 4, 6):
        o = []
        for m in np.linspace(.1, 3, 300):
            l = n * 10**(-.4 * (np.interp(m, dw[:, 0], dw[:, 1]) - MG))
            if l < 1: o.append((M1 + n * m) * max(n * m / (M1 + n * m) - l, 0)**3)      # companion light as a fraction of all light
        L[str(n)] = max(o)
    R["ordinary_fm"] = L; R["two_white_dwarfs_fm"] = {str(m): {str(a): (2 * m)**3 / (2 * m + a)**2 for a in M1S} for m in (1.3, 1.4)}
    # comparison-star drift, and the drift the lightest Gaia-only orbit would need
    G = ground(); dr = drifts(G); R["survey_drift"] = {k: {x: y for x, y in v.items() if x != "all"} for k, v in dr.items()}; o9 = g0["orbit9"]; P, e, tp, p = o9[:4]; c = o9[4:]
    x, y = xy(f.t, P, e, tp, c); M = np.column_stack([f.S, f.C, f.t * f.S, f.t * f.C]) / d[:, 4:5]; k5 = np.linalg.lstsq(M, (f.y0 - p * f.pf0 - x * f.S - y * f.C) / d[:, 4], rcond=None)[0]; R["light_orbit_test"] = {}
    for k in ("ptf", "ps1", "ztf"):
        w = G[k]["target"].copy(); t = w[:, 0] - T0; x, y = xy(t, P, e, tp, c); w[:, 1] -= k5[0] + k5[2] * t + x; w[:, 2] -= k5[1] + k5[3] * t + y; md = np.array(dr[k]["mean"]); dev = np.array([line(w, 1)[1], line(w, 2)[1]]) - md; al = np.hypot(*(np.array(dr[k]["all"]) - md).T)
        R["light_orbit_test"][k] = dict(target=float(np.hypot(*dev)), largest_comparison=float(al.max()), stars=len(al))
    # drift left in each survey after subtracting the best orbit of the fit without Pan-STARRS1 (East, North), and its formal error
    P, e, tp, p, *c = O["ground"]["main"]["best"]; x, y = xy(f.t, P, e, tp, c); k5 = np.linalg.lstsq(M, (f.y0 - p * f.pf0 - x * f.S - y * f.C) / d[:, 4], rcond=None)[0]; R["leftover_drift"] = {}
    for k in ("ptf", "ps1", "ztf"):
        w = G[k]["target"].copy(); t = w[:, 0] - T0; x, y = xy(t, P, e, tp, c); w[:, 1] -= k5[0] + k5[2] * t + x; w[:, 2] -= k5[1] + k5[3] * t + y; X = np.column_stack([np.ones(len(w)), w[:, 0] - w[:, 0].mean()]) / w[:, 3:4]
        R["leftover_drift"][k] = dict(east=float(line(w, 1)[1] - dr[k]["mean"][0]), north=float(line(w, 2)[1] - dr[k]["mean"][1]), err=float(np.linalg.inv(X.T @ X)[1, 1]**.5))
    # velocity change expected from the allowed orbits (Gaia and the main surveys, within 9)
    J2 = Fit(d, MAIN, G, dr); g = J2.grid(np.geomspace(8, 80, 30), (0, .1, .2, .3, .45, .6, .75, .9), 60); g = g[(g[:, 0] < g[:, 0].min() + 9) & (g[:, 4] > 0)]; T = np.array([2027., 2028., 2029.]); D = []
    for r in g:
        P, e, tp, p = r[1:5]; A, B, F_, G_ = r[5:]; a = a0(r[5:]); sg = -np.sign(A * F_ + B * G_) or 1.; CH = np.sqrt(max(a * a - A * A - B * B, 0)), sg * np.sqrt(max(a * a - F_ * F_ - G_ * G_, 0))
        z = lambda t: (lambda E: CH[0] * (np.cos(E) - e) + CH[1] * np.sqrt(1 - e * e) * np.sin(E))(kepler(2 * np.pi * (t - T0 - tp) / P, e)) / p
        vr = (z(T + .002) - z(T - .002)) / .004 * 4.7405; D.append(np.abs(vr[1:] - vr[0]))
    R["velocity_change_1yr"], R["velocity_change_2yr"] = np.percentile(D, [5, 50, 95], axis=0).T.tolist(); R["velocity_orbits"] = len(D); i = np.linspace(0, len(g) - 1, 60).astype(int); R["sample_orbits"] = g[np.argsort(g[:, 1])][i, 1:].tolist()
    ph = list(csv.DictReader(io.StringIO(datalink("EPOCH_PHOTOMETRY", SID)))); m = np.array([(2010 + float(r["g_obs_time"]) / YR, float(r["g_flux"])) for r in ph if r["g_flux"] not in ("", "null", "NaN") and r["g_obs_time"] not in ("", "null", "NaN")]); z = m[:, 1] / np.median(m[:, 1]) - 1; s = 1.4826 * np.median(np.abs(z)); k = np.abs(z) < 5 * s; b = m[:, 0] < 2016
    R["photometry"] = dict(n=len(z), scatter_pct=100 * s, first_vs_rest_pct=100 * (z[k & b].mean() - z[k & ~b].mean()), first_vs_rest_err=100 * s * (1 / (k & b).sum() + 1 / (k & ~b).sum())**.5)
    json.dump(R, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=float); np.savetxt(os.path.join(HERE, "gaia_transits.csv"), d, delimiter=",", fmt="%.6f", header="year,scan_angle_rad,parallax_factor,position_mas_bias_removed,error_mas", comments="")
    print("done", round(time.time() - t_start), "s")
    for k in ("gaia", "ground", "jitter"):
        for n, z in R[k].items(): print(k, n, "chi2 %.1f/%d floor M2 %.2f (9) %.2f (16) shortest P %g / %g" % (z["chi2"], z["n"], z["m2_9"], z["m2_16"], z["shortest9"], z["shortest16"]))
    print({k: v for k, v in R.items() if k not in ("gaia", "ground", "jitter", "sample_orbits")})


if __name__ == "__main__":
    main()
