"""Refit Gaia DR4 4467194522497545984 from public data and write every quoted number to results.json.

Downloads (cached in ./cache, not committed): Gaia DR4 epoch astrometry and source rows (ESA), this star's row of
OpenOrbit v2.4 (arXiv:2612.30798, read with HTTP range requests), and E. Mamajek's dwarf table (masses, M_G).
Needs numpy and scipy. Takes a few minutes. Units: mas, yr, solar masses."""
import csv, http.cookiejar, io, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from scipy.optimize import least_squares

for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, "cache")
SID = 4467194522497545984; T0 = 2017.5; YR = 365.25
A_G = 0.22                    # extinction from OpenOrbit's `ag` column; varied below
# stars within 0.4 deg, G within 0.4 mag, BP-RP 0.9-2.1: two draws of 24 as the archive returned them, before any fit
CONTROLS = [4562515897092480640, 4562521527791107328, 4563275281667987712, 4563291258946370304, 4466442632640043136,
            4467159857818075904, 4467189883932654336, 4467192087252756608, 4467192362130666240, 4467205899867515392,
            4467210431056547200, 4467210877733172096, 4467265376576567936, 4562519534926282368, 4563273009627961472,
            4563275105572022784, 4466434828682215040, 4466438608253460352, 4466440772916987904, 4467184008417207424,
            4467186413599016064, 4562517061025064448, 4563277652489955200, 4466430430635635456, 4563273735479769472,
            4563292976933280768, 4563295721415171968, 4466408101102845184, 4466418129849259776, 4466426621003647360,
            4466438092857387264, 4467160957329709440, 4467186344879512704, 4467193904022231808, 4467198959200431744,
            4467201016488329984, 4467205212672829312, 4467218612970800256, 4467218750409756672, 4563289987636042496,
            4563291121507418112, 4563293556751651712, 4467161472725785472, 4467161747605655040, 4467198817464982272,
            4467208751725884800, 4467211225627038592, 4467215383155390208]
MIX = [(.6, .3), (1., .2), (1.2, .2)]   # white dwarf plus ordinary dwarf
CAPS = [0.6, 0.9, 1.1, 1.2, 1.35, 1.6, 2.0, 3.0, 5.0, 10.0]


# ---------- downloads ----------
def fetch(url, data=None, headers=None, tries=8, ok=lambda b: True, opener=None):
    err = None
    for k in range(tries):
        try:
            rq = urllib.request.Request(url, data=data, headers=headers or {})
            b = (opener.open if opener else urllib.request.urlopen)(rq, timeout=120).read()
            if ok(b):
                return b
            err = b[:80]
        except Exception as e:
            err = e
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"download failed: {url[:90]} {err!r}")


def cached(name, get):
    f = os.path.join(CACHE, name)
    if not os.path.exists(f):
        b = get(); open(f + ".tmp", "wb").write(b); os.replace(f + ".tmp", f)
    return open(f, "rb").read().decode()


def tap(name, q):
    u = "https://gea.esac.esa.int/tap-server/tap/sync"
    d = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).encode()
    return list(csv.DictReader(io.StringIO(cached(name, lambda: fetch(u, d, ok=lambda b: b.startswith(b"source_id"))))))


def epochs(i):
    u = f"https://gea.esac.esa.int/data-server/data?RETRIEVAL_TYPE=EPOCH_ASTROMETRY&ID={i}&DATA_STRUCTURE=DATAMODEL_STANDARD&RELEASE=Gaia%20DR4&FORMAT=csv"
    return cached(f"epoch_{i}.csv", lambda: fetch(u, ok=lambda b: b.startswith(b"solution_id")))


def openorbit(i):
    """Binary search of the source_id-sorted FITS table, a few hundred kB instead of 5.2 GB."""
    def get():
        op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        u = "https://caltech.app.box.com/index.php?rm=box_download_shared_file&shared_name=m90be6hpsjypknrwswkfvw2npiqfotc3&file_id=f_2663043674393"
        rd = lambda a, b: fetch(u, headers={"Range": f"bytes={a}-{b-1}"}, ok=lambda x: len(x) == b - a, opener=op)
        raw = rd(0, 2880 * 40).decode("latin1")

        def hdr(o):
            h = {}
            for p in range(o, len(raw), 80):
                c = raw[p:p + 80]
                if c[:8].strip() == "END":
                    return h, ((p + 80 + 2879) // 2880) * 2880
                if c[8:9] == "=":
                    v = c[10:].strip(); h[c[:8].strip()] = v[1:].split("'")[0].strip() if v.startswith("'") else v.split("/")[0].strip()
            raise RuntimeError("FITS header not closed")
        _, o = hdr(0); h, D = hdr(o); W, N = int(h["NAXIS1"]), int(h["NAXIS2"])
        ty = dict(K=">i8", J=">i4", I=">i2", D=">f8", E=">f4", L="S1", B="u1"); dt = []
        for k in range(1, int(h["TFIELDS"]) + 1):
            m = re.match(r"(\d*)([A-Z])", h[f"TFORM{k}"]); n = int(m[1] or 1); nm = h[f"TTYPE{k}"]
            dt.append((nm, f"S{n}") if m[2] == "A" else (nm, ty[m[2]]) if n == 1 else (nm, ty[m[2]], (n,)))
        dt = np.dtype(dt); assert dt.itemsize == W
        row = lambda k, n=1: np.frombuffer(rd(D + k * W, D + min(k + n, N) * W), dt)
        a, b = 0, N
        while b - a > 100:
            m = (a + b) // 2
            if int(row(m)["source_id"][0]) <= i: a = m
            else: b = m
        x = row(a, b - a); x = x[x["source_id"] == i]; assert len(x) == 1
        keep = ("period_days sigma_period_days eccentricity sigma_eccentricity mass_function_msun flag_bits bh_search bh_solid ag "
                "parallax_fitted_mas parallax_bias_mas a0_mas reduced_chi2_orbit").split()
        return json.dumps(dict(rows=N, **{k: (x[k][0].decode() if x[k].dtype.kind == "S" else x[k][0].item()) for k in keep})).encode()
    return json.loads(cached("openorbit_row.json", get))


def dwarfs():
    t = cached("dwarf_table.txt", lambda: fetch("http://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt", ok=lambda b: b"Msun" in b))
    L = t.splitlines(); c = next(l for l in L if l.startswith("#SpT")).split(); g, m = c.index("M_G"), c.index("Msun"); o = []
    for l in L:
        p = l.split()
        if len(p) == len(c) and re.match(r"^[FGKM]\d", p[0]):
            try: o.append((float(p[m].strip(":")), float(p[g].strip(":"))))
            except ValueError: pass
    o = np.array(sorted(set(o))); _, u = np.unique(o[:, 0], return_index=True); o = o[u]
    o = o[(o[:, 0] >= .08) & (o[:, 0] <= 1.5)]; o[:, 1] = np.minimum.accumulate(o[:, 1]); assert len(o) > 25
    return o


# ---------- reduction and model ----------
def reduce(text):
    num = lambda s: np.array([np.nan if v.strip().lower() in ("nan", "", "null") else float(v) for v in s.strip("() ").split(",")])
    out, left = [], 0
    for r in csv.DictReader(io.StringIO(text)):
        w, s, t, a = (num(r[k]) for k in ("centroid_pos_al", "centroid_pos_error_al", "obs_time_tcb", "scan_pos_angle"))
        u = np.array([v.strip().lower() == "true" for v in r["used_by_agis_al"].strip("() ").split(",")])
        if len({len(w), len(s), len(u)}) > 1: left += 1; continue
        g = u & np.isfinite(w) & np.isfinite(s)
        if g.sum() >= 3:
            k = np.abs(w - np.median(w[g])) < 5 * np.maximum(s, 1.4826 * np.median(np.abs(w[g] - np.median(w[g])))); g &= k
        if g.sum() < 3 or "true" in (r["multipeak"].lower(), r["blended"].lower()): left += 1; continue
        w, s, t, a = w[g], s[g], t[g], a[g]; W = 1 / s**2; x = W @ w / W.sum(); c = (w - x)**2 @ W / (len(w) - 1)
        try: b = float(r["obs_time_bary_corr"])
        except ValueError: b = 0.
        out.append((2010 + (t.mean() + (b if np.isfinite(b) else 0)) / 1e9 / 86400 / YR, np.radians(a.mean()), x, np.sqrt(max(c, 1) / W.sum()), float(r["parallax_factor_al"])))
    return np.array(sorted(out)), left


def kepler(M, e):
    M = (M + np.pi) % (2 * np.pi) - np.pi; E = M + np.sign(M) * .85 * e
    for _ in range(40):
        f = E - e * np.sin(E) - M; g = 1 - e * np.cos(E); d = f / (g - .5 * f / g * e * np.sin(E)); E = E - d
        if np.abs(d).max() < 1e-10: return E
    raise RuntimeError("Kepler solver did not converge")


class Data:
    def __init__(s, d, floor=0.):
        s.t, s.a, s.w = d[:, 0] - T0, d[:, 1], d[:, 2]; s.iv = 1 / np.hypot(d[:, 3], floor); s.S, s.C = np.sin(s.a), np.cos(s.a)
        s.B = np.column_stack([s.S, s.C, s.t * s.S, s.t * s.C, d[:, 4]]) * s.iv[:, None]; s.y = s.w * s.iv; s.n = len(d)
        s.Q = np.linalg.qr(s.B[:, :4])[0]; s.yr = s.pr(s.y); s.pl = s.pr(s.B[:, 4])
        z = s.yr - s.pl * (s.pl @ s.yr) / (s.pl @ s.pl); s.line = z @ z
    def pr(s, v): return v - s.Q @ (s.Q.T @ v)
    def cols(s, P, e, tp):
        """derivatives with respect to A, B, F, G (Thiele-Innes)"""
        E = kepler(2 * np.pi * (s.t - tp) / P, e); X = np.cos(E) - e; Y = np.sqrt(1 - e * e) * np.sin(E)
        return np.column_stack([X * s.C, X * s.S, Y * s.C, Y * s.S]) * s.iv[:, None]
    def lin(s, P, e, tp):
        X = np.column_stack([s.pr(s.cols(P, e, tp)), s.pl]); b = np.linalg.lstsq(X, s.yr, rcond=None)[0]; r = s.yr - X @ b; return r @ r, b, X
    def poly(s, k):
        X = np.column_stack([s.B] + [s.t**j * q * s.iv for j in range(2, k + 1) for q in (s.S, s.C)]); r = s.y - X @ np.linalg.lstsq(X, s.y, rcond=None)[0]; return r @ r
    def search(s, lo=3 / YR, hi=12., top=6):
        """all-period search; returns best orbit and the best one at a clearly different period"""
        T = np.ptp(s.t); o = []
        for f in np.arange(1 / hi, 1 / lo, 1 / (4 * T)):
            for e, ph in GRID: o.append((s.lin(1 / f, e, ph / f)[0], 1 / f, e, ph / f))
        o.sort(); b = min(s.polish(z[1:]) for z in o[:top]); alt = [z for z in o if abs(np.log(z[1] / b[1])) > .25]
        return b, min(s.polish(z[1:]) for z in alt[:top])
    def polish(s, q):
        def res(v):
            X = np.column_stack([s.pr(s.cols(np.exp(v[0]), v[1], v[2])), s.pl]); return s.yr - X @ np.linalg.lstsq(X, s.yr, rcond=None)[0]
        P = q[0]; m = least_squares(res, [np.log(P), np.clip(q[1], .01, .94), q[2]], bounds=([np.log(P) - .3, 0, q[2] - P], [np.log(P) + .3, .95, q[2] + P]), x_scale=[.02, .1, .05 * P]); return 2 * m.cost, float(np.exp(m.x[0])), float(m.x[1]), float(m.x[2])


GRID = [(0., 0.)] + [(e, p) for e in (.35, .7) for p in np.arange(0, 1, .125)]


class Star:
    """photometric mass of the visible dwarf and the largest photocentre orbit an ordinary companion can give"""
    def __init__(s, g, ag, bias, scale=1.):
        s.g, s.ag, s.bias, s.scale = g, ag, bias, scale; D = dwarfs(); s.m, s.mg = D[:, 0], D[:, 1]
        s.x = np.linspace(.3, 1.2, 60); s.lim = np.array([s._lim(m) for m in s.x])
    def L(s, m): return 10**(-.4 * np.interp(m, s.m, s.mg))
    def m1(s, p): return s.scale * np.interp(-(s.g - s.ag + 5 * np.log10(p / 100)), -s.mg, s.m)
    def _lim(s, m1):
        """singles, and pairs of any mass ratio (up to twice m1 in total)"""
        q = np.linspace(.08, m1, 40); a, b = np.meshgrid(q, np.r_[0, q]); M = a + b; L = s.L(a) + np.where(b > 0, s.L(np.maximum(b, .08)), 0)
        return float(((m1 + M)**(1 / 3) * (M / (m1 + M) - L / (L + s.L(m1)))).max())
    def mixed(s, m1, wd, dw): M = wd + dw; l = s.L(dw); return (m1 + M)**(1 / 3) * (M / (m1 + M) - l / (l + s.L(m1)))
    def ordinary(s, m1): return np.interp(m1, s.x, s.lim)


def m2dark(f, m1):
    m = np.maximum(f, .3)
    for _ in range(200): m = (f * (m1 + m)**2)**(1 / 3)
    return m


def capped(D, S, P, e, tp, cap, starts, rng):
    """least chi2 when the companion mass is at most `cap` (0 = must be ordinary stars; a pair (w, d) = white dwarf w plus ordinary dwarf d)"""
    mix = isinstance(cap, tuple); top = sum(cap) if mix else cap
    def res(q):
        PP = np.exp(q[0]); p = np.exp(q[3]); m1 = S.m1(p); a = q[7] * S.mixed(m1, *cap) if mix else q[7] * S.ordinary(m1) if cap == 0 else cap * q[7] / (m1 + cap * q[7])**(2 / 3)
        ci = np.cos(q[4]); c, s, C, Z = np.cos(q[5]), np.sin(q[5]), np.cos(q[6]), np.sin(q[6]); a = a * PP**(2 / 3) * p
        return D.yr - D.pr(D.cols(PP, q[1], q[2])) @ (a * np.array([c * C - s * Z * ci, c * Z + s * C * ci, -s * C - c * Z * ci, -s * Z + c * C * ci])) - (p + S.bias) * D.pl
    b = (np.inf, 0)
    for _ in range(starts):
        x = [np.log(P * np.exp(.02 * rng.normal())), np.clip(e + .15 * rng.normal(), .02, .93), tp + .04 * P * rng.normal(), np.log(rng.uniform(.75, 1.4)), np.arccos(rng.uniform(-1, 1)), rng.uniform(0, 6.3), rng.uniform(0, 6.3), .95]
        m = least_squares(res, x, bounds=([np.log(P) - .3, 0, tp - P, -2, -9, -20, -20, .02], [np.log(P) + .3, .95, tp + P, 2, 9, 20, 20, 1]), max_nfev=80); b = min(b, (2 * m.cost, top * m.x[7]))
    return b


def posterior(D, S, best, rng, nP=31, ne=39, nt=81):
    """flat in log(companion mass), P, e, time of closest approach and orientation; parallax free"""
    c0, P, e, tp = best; W = []; h = .012 * P
    for PP in np.linspace(P - 3 * h, P + 3 * h, nP):
        for ee in np.linspace(0., .95, ne):
            for t in tp + np.linspace(-.14, .14, nt) * P:
                c, b, X = D.lin(PP, ee, t)
                if c - c0 > 22: continue
                U = np.linalg.inv(X.T @ X); g = rng.multivariate_normal(b, U, 6); A, B, F, G = g[:, :4].T; u = (g[:, :4]**2).sum(1) / 2; v = A * G - B * F
                a = np.sqrt(u + np.sqrt(np.maximum(u * u - v * v, 0))); ci = np.clip(v / a**2, -1, 1); si2 = np.maximum(1 - ci**2, 1e-3); p = g[:, 4] - S.bias; k = p > .2
                if not k.any(): continue
                m1 = S.m1(p[k]); m2 = m2dark((a[k] / p[k])**3 / PP**2, m1); lw = -(c - c0) / 2 + .5 * np.linalg.slogdet(U)[1] - 4 * np.log(a[k]) - np.log(si2[k]) - np.log(1 - 2 / 3 * m2 / (m1 + m2))
                om_plus = np.arctan2(B[k] - F[k], A[k] + G[k]); om_minus = np.arctan2(-B[k] - F[k], A[k] - G[k]); om = (om_plus + om_minus) / 2
                for z in zip(lw, m2, m1, p[k], a[k], np.sqrt(si2[k]), om): W.append((*z, PP, ee, t))
    W = np.array(W); w = np.exp(W[:, 0] - W[:, 0].max()); return W, w / w.sum()


def pct(x, w, q): o = np.argsort(x); return [float(v) for v in np.interp(np.array(q) / 100, np.cumsum(w[o]), x[o])]


# ---------- parallel jobs ----------
def variant(a):
    name, floor, ag, scale, cut, d, g, bias, ref = a; rng = np.random.default_rng(11); S = Star(g, ag, bias, scale)
    ph = (d[:, 0] - T0 - ref[2]) / ref[0]; ph = np.abs((ph + .5) % 1 - .5); dd = d[ph >= cut] if cut >= 0 else d
    D = Data(dd, floor); b = D.polish(ref); W, w = posterior(D, S, b, rng, 13, 39, 57); q = pct(W[:, 1], w, [2.5, 50, 97.5])
    hi = capped(D, S, *b[1:], 60., 24, rng); c = {m: capped(D, S, *b[1:], m, 24, rng)[0] - hi[0] for m in (0, 1.1, 1.35)}
    return dict(name=name, transits=D.n, chi2=b[0], best_mass=hi[1], m2_lo95=q[0], m2_med=q[1], m2_hi95=q[2], p_below_1p35=float(w[W[:, 1] < 1.35].sum()), d_ordinary=c[0], d_1p1=c[1.1], d_1p35=c[1.35])


def cap_job(a):
    d, g, bias, ref, m = a; D = Data(d); return m, capped(D, Star(g, A_G, bias), *ref, m, 60, np.random.default_rng(5))


def inject(a):
    """companion of known mass at the real epochs with Gaia's errors; is a 1.35 cap disfavoured as strongly as in the real star?"""
    d, g, bias, ref, m2, seed = a; rng = np.random.default_rng(seed); D = Data(d); S = Star(g, A_G, bias); p = rng.normal(.95, .06); m1 = S.m1(p); P = ref[0]; e = rng.uniform(.3, .85); tp = ref[2]
    al = S.ordinary(m1) if m2 == 0 else m2 / (m1 + m2)**(2 / 3); ci = rng.uniform(-1, 1); o, O = rng.uniform(0, 2 * np.pi, 2); c, s, C, Z = np.cos(o), np.sin(o), np.cos(O), np.sin(O)
    ti = al * P**(2 / 3) * p * np.array([c * C - s * Z * ci, c * Z + s * C * ci, -s * C - c * Z * ci, -s * Z + c * C * ci]); D.y = D.cols(P, e, tp) @ ti + (p + bias) * D.B[:, 4] + rng.normal(size=D.n); D.yr = D.pr(D.y)
    b = D.polish((P, e, tp)); hi = capped(D, S, *b[1:], 60., 6, rng); return m2, hi[1], capped(D, S, *b[1:], 1.35, 6, rng)[0] - hi[0], capped(D, S, *b[1:], 0, 6, rng)[0] - hi[0]


def control(i):
    d, left = reduce(epochs(i))
    if len(d) < 40: return dict(source_id=str(i), transits=len(d), skipped=True)
    D = Data(d); b, _ = D.search(top=3); return dict(source_id=str(i), transits=D.n, chi2_single=D.line, chi2_orbit=b[0], period_yr=b[1], transits_flagged_or_unusable=left)


def bootstrap(d, P0, n=1000, seed=3):
    """resample whole visits (gaps < 1.5 d) and take the best period of the whole grid each time"""
    D = Data(d); T = np.ptp(D.t); vis = np.r_[0, np.cumsum(np.diff(D.t) * YR > 1.5)]; nv = vis[-1] + 1; f = np.arange(1 / 12, YR / 3, 1 / (5 * T)); rng = np.random.default_rng(seed); cnt = rng.multinomial(nv, np.ones(nv) / nv, n); best = np.full(n, np.inf); per = np.zeros(n)
    for ff in np.unique(np.r_[f[f < 9], 1 / P0]):
        Z = []
        for e, ph in GRID + [(.55, x) for x in np.arange(0, 1, .0625)] + [(.7, x) for x in np.arange(.0625, 1, .125)]:
            X = np.column_stack([D.B, D.cols(1 / ff, e, ph / ff), D.y]); N = np.einsum("ni,nj->nij", X, X); V = np.zeros((nv, 10, 10)); np.add.at(V, vis, N); Z.append(V)
        A = np.einsum("bv,gvij->gbij", cnt, np.array(Z)); A[..., range(9), range(9)] *= 1 + 1e-9; c = A[..., 9, 9] - np.einsum("gbi,gbi->gb", A[..., :9, 9], np.linalg.solve(A[..., :9, :9], A[..., :9, 9:])[..., 0]); m = c.min(0); k = m < best; best[k] = m[k]; per[k] = 1 / ff
    return int(nv), float((np.abs(per / P0 - 1) < .1).mean())


def main():
    os.makedirs(CACHE, exist_ok=True); t_start = time.time(); R = {}
    src = tap("source.csv", f"SELECT source_id,ra,dec,parallax,parallax_error,tentative_parallax_bias,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr4.gaia_source WHERE source_id={SID}")[0]
    ra, de, g, bias = (float(src[k]) for k in ("ra", "dec", "phot_g_mean_mag", "tentative_parallax_bias"))
    nb = tap("neighbours.csv", f"SELECT source_id,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{de},{10/3600}))"); assert str(SID) in {r["source_id"] for r in nb}
    oo = openorbit(SID); ids = CONTROLS
    with ThreadPoolExecutor(6) as ex: list(ex.map(epochs, [SID] + ids))
    d, left = reduce(epochs(SID)); D = Data(d); S = Star(g, A_G, bias); b, alt = D.search(); ref = b[1:]
    if "--quick" in sys.argv: print(b, alt, D.line, D.n); return
    R.update(source_id=str(SID), ra=ra, dec=de, g_mag=g, bp_rp=float(src["bp_rp"]), ruwe=float(src["ruwe"]), parallax_bias=bias, gaia_parallax=float(src["parallax"]), neighbours_10arcsec=len(nb) - 1, openorbit=oo,
             transits=D.n, transits_left_out=left, first=float(d[0, 0]), last=float(d[-1, 0]), chi2_single=D.line, chi2_orbit=b[0], dof_orbit=D.n - 12, chi2_quintic=D.poly(5), P_yr=b[1], e=b[2], alt_period_d=alt[1] * YR, alt_dchi2=alt[0] - b[0])
    W, w = posterior(D, S, b, np.random.default_rng(1)); q = [2.5, 16, 50, 84, 97.5]; P, e, tp = W[:, 7], W[:, 8], W[:, 9]
    for k, x in dict(m2=W[:, 1], m1=W[:, 2], plx=W[:, 3], a0=W[:, 4], P=P, e=e).items(): R[k + "_pct"] = pct(x, w, q)
    n = np.ceil((2026.98 - T0 - tp) / P); R["next_peri_pct"] = pct(T0 + tp + n * P, w, q)
    K = 29.785 * W[:, 4] / W[:, 3] / P * W[:, 5] / np.sqrt(1 - e**2); R["K_kms_pct"] = pct(K, w, q)
    def vel(t):
        E = kepler(2 * np.pi * (t - T0 - tp) / P, e) if np.ndim(e) == 0 else np.array([kepler(np.array([2 * np.pi * (t - T0 - x) / y]), z)[0] for x, y, z in zip(tp, P, e)])
        nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2)); return K * np.cos(nu + W[:, 6])
    ts = np.arange(2027.0, 2027.75, .05); V = np.array([vel(t) for t in ts]); R["swing_2027_jan_sep_kms_pct"] = pct(np.ptp(V, 0), w, q); sw = np.ptp(V, 0); lo, hi = W[:, 1] < 1.4, W[:, 1] > 1.8
    R["swing_below_1p4_pct"], R["swing_above_1p8_pct"] = (pct(sw[k], w[k] / w[k].sum(), q) for k in (lo, hi)); R["p_above_3"], R["p_below_1p4"] = float(w[W[:, 1] > 3].sum()), float(w[lo].sum()); R["openorbit_implied_m2"] = float(m2dark(oo["mass_function_msun"], S.m1(oo["parallax_fitted_mas"] - oo["parallax_bias_mas"]))); R["distance_ly_pct"] = [3261.56 / x for x in R["plx_pct"][::-1]]
    R["posterior_draws"] = len(w); R["effective_draws"] = float(1 / (w @ w)); print("posterior", R["m2_pct"], round(time.time() - t_start), "s", flush=True)
    J = [("adopted", 0, A_G, 1, -1), ("extra error 0.15 mas", .15, A_G, 1, -1), ("no dust", 0, 0, 1, -1), ("dust 0.6 mag", 0, .6, 1, -1), ("star 15% lighter", 0, A_G, .85, -1), ("star 15% heavier", 0, A_G, 1.15, -1), ("no parallax correction", 0, A_G, 1, -1), ("without closest approach (phase 0.05)", 0, A_G, 1, .05)]
    inj = [0, .6, .9, 1.1, 1.35, 2.2]; NI = 120
    with ProcessPoolExecutor(6) as ex:
        R["variants"] = list(ex.map(variant, [(*j, d, g, 0. if j[0] == "no parallax correction" else bias, ref) for j in J]))
        C = dict(ex.map(cap_job, [(d, g, bias, ref, m) for m in [0, 60.] + CAPS + MIX])); R["d_wd_plus_dwarf"] = [dict(white_dwarf=m[0], dwarf=m[1], dchi2=C[m][0] - C[60.][0]) for m in MIX]; c0 = C[60.]; R["best_mass"] = c0[1]; R["d_ordinary"] = C[0][0] - c0[0]; R["d_cap"] = {str(m): C[m][0] - c0[0] for m in CAPS}
        print("caps", R["d_ordinary"], R["d_cap"], round(time.time() - t_start), "s", flush=True)
        I = np.array(list(ex.map(inject, [(d, g, bias, ref, m, 1000 * j + k) for j, m in enumerate(inj) for k in range(NI)], chunksize=10))); th = R["d_cap"]["1.35"]
        R["injections"] = [dict(mass=m, n=NI, best_above_2=int((x[:, 1] >= 2).sum()), cap_as_strong=int((x[:, 2] >= th).sum()), ordinary_as_strong=int((x[:, 3] >= R["d_ordinary"]).sum())) for m in inj for x in [I[I[:, 0] == m]]]
        R["controls"] = list(ex.map(control, ids))
    R["controls_skipped"] = sum("skipped" in c for c in R["controls"]); used = [c for c in R["controls"] if "skipped" not in c]
    gain = np.array([c["chi2_single"] - c["chi2_orbit"] for c in used]); R["control_gain_median"], R["control_gain_max"], R["n_controls"] = float(np.median(gain)), float(gain.max()), len(gain); R["control_gains_top"] = sorted(map(float, gain))[::-1][:3]; R["controls_beating_target"] = int((gain >= D.line - b[0]).sum())
    worst = max(used, key=lambda c: c["chi2_single"] - c["chi2_orbit"])["source_id"]; x = tap(f"outlier_{worst}.csv", f"SELECT source_id,ruwe,ipd_gof_harmonic_amplitude FROM gaiadr4.gaia_source WHERE source_id IN ({worst},{SID})"); R["image_shape"] = {("target" if z["source_id"] == str(SID) else "outlier"): dict(source_id=z["source_id"], ruwe=float(z["ruwe"]), harmonic_amplitude=float(z["ipd_gof_harmonic_amplitude"])) for z in x}; assert len(x) == 2
    R["visits"], R["bootstrap_same_period"] = bootstrap(d, b[1]); R["bootstrap_n"] = 1000
    lo = [v["m2_lo95"] for v in R["variants"]]; hi = [v["m2_hi95"] for v in R["variants"]]; full = [v for v in R["variants"] if not v["name"].startswith("without")]; R["m2_lo95_range"] = [min(lo), max(lo)]; R["m2_hi95_range"] = [min(hi), max(hi)]; R["d_1p35_range_full"] = [min(v["d_1p35"] for v in full), max(v["d_1p35"] for v in full)]; R["d_ordinary_min"] = min(v["d_ordinary"] for v in R["variants"])
    with open(os.path.join(HERE, "gaia_transits.csv"), "w") as f:
        f.write("year_tcb,scan_angle_rad,along_scan_mas,error_mas,parallax_factor\n"); [f.write("%.6f,%.6f,%.4f,%.4f,%.6f\n" % tuple(r)) for r in d]
    c, bb, _ = D.lin(*ref); R["thiele_innes_plx"] = [float(x) for x in bb]; o = np.random.default_rng(2).choice(len(w), 60, p=w); R["sample_orbits"] = []
    for k in o: R["sample_orbits"].append([float(x) for x in (P[k], e[k], tp[k], *D.lin(P[k], e[k], tp[k])[1][:4])])
    R["best_orbit"] = [float(x) for x in ref]; json.dump(R, open(os.path.join(HERE, "results.json"), "w"), indent=1); print("done", round(time.time() - t_start), "s")


if __name__ == "__main__":
    main()
