"""Gaia DR4 6131166214195933696: rebuild every quoted number from public data and write results.json.

Downloads (kept in ./cache, not committed): Gaia DR4 per-visit velocities, brightness, spectra, scan angles,
mass and radius (FLAME); TESS QLP light curves (MAST); eRASS1 and the Green et al. 2023 TESS catalogue (VizieR). Needs numpy, scipy, requests, astropy, duckdb.
Run: python3 -I reproduce.py     About five minutes, mostly downloads. Units: days, km/s, solar masses."""
import io, json, os, re, sys, time, zipfile
from pathlib import Path
import duckdb, numpy as np, requests
from astropy.io import fits
from scipy.optimize import brentq, least_squares

SID = 6131166214195933696
HERE = Path(__file__).resolve().parent; CACHE = HERE / "cache"; CACHE.mkdir(exist_ok=True)
UA = {"User-Agent": "generic-archive-client/1.0"}; C = 299792.458
CDN, LIST = "https://cdn.gea.esac.esa.int/", "https://gaia-dr4.eu-1.cdn77-storage.com/"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
TEMPLATES = {"5300": 3799626935341796096, "5800": 1467164096785657088, "6400": 2365797802024512640}      # Gaia DR4 IDs of ordinary dwarfs, by temperature
W = np.linspace(846.0, 870.0, 961); PX = np.linspace(-1, 1, 961); OUT = {}
rng = np.random.default_rng(1)


# ---------- downloads ----------
def get(url, params=None, data=None, name=None, ok=lambda b: True, tries=5, timeout=120):
    p = CACHE / name if name else None
    if p and p.exists(): return p.read_bytes()
    for k in range(tries):
        try:
            r = requests.post(url, data=data, headers=UA, timeout=timeout) if data else requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200 and ok(r.content):
                if p: p.write_bytes(r.content)
                return r.content
            err = f"HTTP {r.status_code}"
        except requests.RequestException as e: err = type(e).__name__
        time.sleep(4 * (k + 1))
    raise RuntimeError(f"download failed: {name or url}: {err}")


def tap(q, name):
    j = json.loads(get(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="json", QUERY=q), name=name, ok=lambda b: b.lstrip()[:1] == b"{"))
    return [dict(zip([c["name"] for c in j["metadata"]], r)) for r in j["data"]]


def quat(sid):
    hp = sid >> 35; base, rem = hp >> 24, hp & ((1 << 24) - 1)
    return {10: "A", 11: "B"}.get(base, str(base)) + "".join(str((rem >> (2 * i)) & 3) for i in range(11, -1, -1))


def bulk(product, cols, sid, name):
    """rows of one star from Gaia's public parquet files"""
    p = CACHE / f"{name}.json"
    if p.exists(): return json.loads(p.read_text())
    pre = f"Gaia/gdr4/{product}/data/"
    for n in range(8, 0, -1):
        t = get(LIST, params={"prefix": f"{pre}region={quat(sid)[:n]}/", "list-type": "2"}, timeout=30).decode(); ks = re.findall(r"<Key>([^<]+\.parquet)</Key>", t)
        if ks: break
    assert ks and "<IsTruncated>true" not in t
    c = duckdb.connect(); c.execute("INSTALL httpfs; LOAD httpfs; SET http_timeout=60")
    d = c.execute(f"SELECT {cols} FROM read_parquet({[CDN + k for k in ks]}) WHERE source_id={sid}").fetchnumpy()
    d = {k: [None if np.ma.is_masked(x) else x.tolist() if hasattr(x, "tolist") else x for x in v] for k, v in d.items()}; p.write_text(json.dumps(d)); return d


def server(kind, name):
    b = get("https://gea.esac.esa.int/data-server/data", params={"RETRIEVAL_TYPE": kind, "ID": f"Gaia DR4 {SID}", "RELEASE": "Gaia DR4",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD", "FORMAT": "fits"}, name=name, ok=lambda b: b[:2] == b"PK" or b[:6] == b"SIMPLE", timeout=200)
    if b[:6] == b"SIMPLE": return {"one": b}
    z = zipfile.ZipFile(io.BytesIO(b)); return {n: z.read(n) for n in z.namelist()}


# ---------- orbit ----------
def kep(x, t):
    P, tt, h, k, K, g = x; e = np.hypot(h, k); om = np.arctan2(k, h); M = 2 * np.pi * (t - tt) / P - om; E = M + e * np.sin(M)
    for _ in range(30): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2)); return g + K * (np.cos(nu + om) + h)


def circ(t, v, w, P):
    """best circular orbit at each trial period: chi-square"""
    a = 2 * np.pi * t[None, :] / np.atleast_1d(P)[:, None]; B = np.stack([np.ones_like(a), np.cos(a), np.sin(a)], 2); q = np.sqrt(w)[None, :, None]
    A = B * q; y = v * np.sqrt(w); N = np.einsum("pti,ptj->pij", A, A); r = np.einsum("pti,t->pi", A, y); return (y @ y) - np.einsum("pi,pi->p", r, np.linalg.solve(N, r[..., None])[..., 0])


def m2(m1, fm, si=1.0): return brentq(lambda m: (m * si) ** 3 / (m1 + m) ** 2 - fm, 1e-3, 200)


d = bulk("Spectroscopy/RvsEpochParametersSingle", "transit_id,obs_time_rv,radial_velocity,radial_velocity_error,rv_validity_flag", SID, "rv")
o = np.argsort(d["obs_time_rv"]); tid = np.array(d["transit_id"], object)[o]; ok = np.array(d["rv_validity_flag"], bool)[o]
t, v, e = (np.array(d[k], float)[o] for k in ("obs_time_rv", "radial_velocity", "radial_velocity_error")); ok &= np.isfinite(v) & (e > 0); tid, t, v, e = tid[ok], t[ok], v[ok], np.hypot(e[ok], 0.5)
T0 = t.mean(); tc = t - T0; span = np.ptp(t); fr = np.arange(1 / 100, 1 / 0.25, 1 / (10 * span)); c2 = np.concatenate([circ(tc, v, 1 / e**2, 1 / f) for f in np.array_split(fr, 60)])
P0 = 1 / fr[c2.argmin()]; best = None
for ph in np.arange(0, 1, .25):
    s = least_squares(lambda x: (v - kep(x, tc)) / e, [P0, ph * P0, 0, 0, 140, 0], x_scale=[1e-4, .05, .05, .05, 10, 5])
    if s.x[4] > 0 and (best is None or s.cost < best.cost): best = s
x = best.x; chi = 2 * best.cost; jit = brentq(lambda j: np.sum((v - kep(x, tc)) ** 2 / (e**2 + j**2)) - (len(v) - 6), 0, 60); ej = np.hypot(e, jit)
s = least_squares(lambda y: (v - kep(y, tc)) / ej, x, x_scale=[1e-4, .05, .05, .05, 10, 5]); x = s.x; cov = np.linalg.inv(s.jac.T @ s.jac); er = np.sqrt(np.diag(cov))
far = np.abs(fr - 1 / x[0]) > 1.5 / span; cj = np.concatenate([circ(tc, v, 1 / ej**2, 1 / f) for f in np.array_split(fr, 60)])
null = min(np.concatenate([circ(tc, v[q], 1 / ej[q]**2, 1 / f) for f in np.array_split(fr, 60)]).min() for q in (rng.permutation(len(v)) for _ in range(10)))
D = rng.multivariate_normal(x, cov, 4000); fm = 1.0361e-7 * D[:, 4] ** 3 * D[:, 0] * (1 - D[:, 2] ** 2 - D[:, 3] ** 2) ** 1.5; P, K, GAM = x[0], x[4], x[5]
OUT["orbit"] = dict(n_visits=len(v), n_dropped=int((~ok).sum()), span_yr=span / 365.25, P_d=P, P_err=er[0], K_kms=K, K_err=er[4], e=float(np.hypot(x[2], x[3])), e_err=float(max(er[2], er[3])), gamma_kms=GAM, fm_msun=float(np.median(fm)), fm_err=float(np.std(fm)),
    jitter_kms=jit, rms_kms=float(np.std(v - kep(x, tc))), chi2_flat=float(np.sum((v - np.average(v, weights=1 / ej**2)) ** 2 / ej**2)), chi2_orbit=2 * s.cost, chi2_next_period=float(cj[far].min()), next_period_d=float(1 / fr[far][cj[far].argmin()]), chi2_best_shuffled=float(null))
FM = OUT["orbit"]["fm_msun"]; print("orbit", OUT["orbit"], flush=True)

# ---------- the visible star ----------
g = tap(f"SELECT source_id,ra,dec,parallax,parallax_error,phot_g_mean_mag,ruwe,ipd_frac_multi_peak,teff,logg,mh FROM gaiadr4.gaia_source WHERE source_id={SID}", "gaia.json")[0]
fl = tap(f"SELECT source_id,mass_flame,mass_flame_lower,mass_flame_upper,radius_flame,radius_flame_lower,radius_flame_upper,lum_flame FROM gaiadr4.ap_xp WHERE source_id={SID}", "flame_dr4.json")[0]
rot = tap(f"SELECT source_id,rv_period,rv_period_error,rv_period_fap FROM gaiadr4.vari_rotation_modulation WHERE source_id={SID}", "rotation.json")
R1, M1 = fl["radius_flame"], fl["mass_flame"]; OUT["star"] = {k: g[k] for k in g if k != "source_id"} | {k: fl[k] for k in fl if k != "source_id"} | dict(distance_pc=1000 / g["parallax"]); OUT["gaia_rotation_table"] = rot
OUT["minimum_partner"] = {f"{m:.2f}": m2(m, FM) for m in (0.8, 0.9, 1.0, 1.1, 1.2, 1.3)}

# ---------- spectra ----------
def broaden(f, vr):
    dv = 0.025 / 858 * C; q = np.arange(-int(vr / dv) - 1, int(vr / dv) + 2) * dv / vr
    k = np.where(np.abs(q) < 1, .8 * np.sqrt(np.clip(1 - q**2, 0, 1)) + np.pi * .3 * np.clip(1 - q**2, 0, 1), 0); k /= k.sum(); return 1 + np.convolve(np.pad(f - 1, len(k)), k, "same")[len(k):-len(k)]
TP = {}
for n, i in TEMPLATES.items():
    f = np.array(bulk("Spectroscopy/RvsMeanSpectrum", "flux", int(i), f"template_{n}")["flux"][0], float); q = np.isfinite(f); TP[n] = np.interp(W, W[q], f[q])
S = server("EPOCH_SPECTRUM_RVS", "spectra.zip"); F, EE, V, VT = [], [], [], []
vis = {int(a): (b, c) for a, b, c in zip(tid, tc, v)}
for n, b in S.items():
    i = int(n.split("-")[-1][:-5])
    if i not in vis: continue
    h = fits.open(io.BytesIO(b))[1].data; f, q = np.array(h["flux"], float), np.array(h["flux_error"], float); bad = ~np.isfinite(f) | ~np.isfinite(q) | (q <= 0) | (W < 846.6) | (W > 869.4); c = np.median(f[~bad]); f, q = f / c, q / c
    f[bad], q[bad] = 1, 1e6; F.append(f); EE.append(q); V.append(float(kep(x, np.array([vis[i][0]]))[0])); VT.append(vis[i][1])
F, EE, V = np.array(F), np.array(EE), np.array(V); n = len(F); B = np.vstack([np.ones(961), PX, PX**2])
shift = lambda f, q: np.interp(W / (1 + q / C), W, f)


def model(d, ee):
    """visible star = the average of the visits themselves, lined up on the orbit; returns residuals, its spectrum and honest errors"""
    ww = 1 / ee**2; cont = np.ones_like(d); star = np.ones(961)
    for _ in range(4):
        a = np.array([np.interp(W * (1 + q / C), W, f / c) for q, f, c in zip(V, d, cont)]); b = np.array([np.interp(W * (1 + q / C), W, z) for q, z in zip(V, ww)]); star = np.sum(a * b, 0) / np.sum(b, 0); star[(W < 847.2) | (W > 868.8)] = 1
        for j in range(n):
            X = (B * shift(star, V[j])).T; g_ = np.sqrt(ww[j]); cont[j] = np.linalg.lstsq(X * g_[:, None], d[j] * g_, rcond=None)[0] @ B
    m = np.array([shift(star, q) for q in V]) * cont; return d - m, m, star


edge = (W < 848.2) | (W > 867.8); EE[:, edge] = 1e6
r, mod, star = model(F, EE); sc = np.array([1.4826 * np.median(np.abs(a[~edge] / b[~edge])) for a, b in zip(r, EE)]); EE = EE * np.maximum(1, sc)[:, None]
sp = np.abs(r / EE) > 5; EE[sp] = 1e6; r, mod, star = model(F, EE)


def seek(res, T, qr, inner=None):
    """light share of a second star moving the opposite way with velocity ratio qr, and its error"""
    num = den = 0
    for j in range(n):
        u = (shift(T, GAM - qr * (V[j] - GAM)) - 1) if inner is None else .5 * (shift(T, GAM - qr * (V[j] - GAM) + inner[j]) + shift(T, GAM - qr * (V[j] - GAM) - inner[j])) - 1
        g_ = 1 / EE[j]; Q = np.linalg.qr((B * g_).T)[0]; z = u * g_; z = z - Q @ (Q.T @ z); num += z @ (res[j] * g_); den += z @ z
    return num / den, den ** -.5


M2MIN = m2(M1, FM); QR = M1 / M2MIN; tests = []; sig = np.where(EE < 1e5, EE, 0)
def plant(T, share, qr, inner=None, k=6):
    out = []
    for _ in range(k):
        ph = rng.uniform(0, 2 * np.pi, n); inn = None if inner is None else inner * np.sin(ph); y = []
        for j in range(n):
            u = GAM - qr * (V[j] - GAM); y.append((shift(T, u) if inn is None else .5 * (shift(T, u + inn[j]) + shift(T, u - inn[j]))) * (mod[j] / np.interp(W / (1 + V[j] / C), W, star)))
        out.append((1 - share) * F + share * np.array(y))
    return out
def score(d, T, qr):
    a, b = seek(model(d, EE)[0], T, qr); return a, a / b, b
for tn, vr in (("5300", 10), ("5300", 60), ("5300", 120), ("5800", 10), ("5800", 60), ("5800", 120), ("6400", 10), ("6400", 60), ("6400", 120)):
    T = TP[tn] if vr < 15 else broaden(TP[tn], vr); a, z, b = score(F, T, QR); p5 = [score(y, T, QR)[1] for y in plant(T, .05, QR, k=1)][0]; p50 = [score(y, T, QR)[1] for y in plant(T, .45, QR, k=1)][0]
    tests.append(dict(template=tn, spin=vr, share=a, share_err=b, score=z, planted_5pct_score=p5, planted_45pct_score=p50))
OUT["second_star"] = dict(n_spectra=n, tests=tests, best_score=max(q["score"] for q in tests), worst_err=max(q["share_err"] for q in tests), min_planted_5pct=min(q["planted_5pct_score"] for q in tests), min_planted_45pct=min(q["planted_45pct_score"] for q in tests))
mh = M2MIN / 2; pin = P / 5; vin = 212.9 * mh / (2 * mh) ** (2 / 3) * pin ** (-1 / 3); T = broaden(TP["5300"], 120); pr = [score(y, T, QR)[1] for y in plant(T, .08, QR, inner=vin, k=25)]
OUT["pair"] = dict(each_msun=mh, longest_inner_period_d=pin, separation_rsun=4.2083 * (pin**2 * 2 * mh) ** (1 / 3), assumed_share=.08, planted_score=float(np.median(pr)), planted_5_95=[float(z) for z in np.percentile(pr, [5, 95])], real_score=next(q["score"] for q in tests if q["template"] == "5300" and q["spin"] == 120), roche_lobe_rsun=.379 * 4.2083 * (pin**2 * 2 * mh) ** (1 / 3), inner_velocity=vin)
print("second star", {k: q for k, q in OUT["second_star"].items() if k != "tests"}, OUT["pair"], flush=True)
co = star; ww = np.sqrt(np.sum(1 / EE**2, 0)); best = []
for tn in ("5800", "6400"):
    for vr in range(20, 111, 5):
        T = broaden(TP[tn], vr) - 1; X = np.vstack([T, B]).T; k = ~edge; q = np.linalg.lstsq(X[k] * ww[k, None], co[k] * ww[k], rcond=None)[0]; best.append((float(np.sum(((co - X @ q)[k] * ww[k]) ** 2)), tn, vr))
cmin = min(best)[0]; dof = (~edge).sum() - 6; near = [b[2] for b in best if (b[0] - cmin) / (cmin / dof) < 9]
vs = (min(best)[2], min(near), max(near)); lock = 50.6 * R1 / P; OUT["spin"] = dict(vsini=vs[0], low=vs[1], high=vs[2], locked_edge_on=lock)
def draw(k=400000):
    m1 = np.clip(rng.normal(M1, .10, k), .7, 1.5); rr = rng.normal(R1, .06, k); vv = rng.normal(vs[0], max(5, (vs[2] - vs[1]) / 4), k); ci = rng.uniform(0, 1, k); si = np.sqrt(1 - ci**2); f = rng.normal(FM, OUT["orbit"]["fm_err"], k)
    w = np.exp(-.5 * ((50.6 * rr / P * si - vv) / 5) ** 2); q = rng.choice(k, 20000, p=w / w.sum()); return m1[q], si[q], f[q], rr[q]
a, b, c, rr1 = draw(); a1, si1 = a, b; MM = np.array([m2(p, q, r_) for p, q, r_ in zip(a, c, b)]); OUT["partner"] = dict(min_msun=M2MIN, percentiles_msun={str(p): float(np.percentile(MM, p)) for p in (5, 16, 50, 84, 95)}, chance_above_1p38=float(np.mean(MM > 1.38)), inclination_deg=[float(q) for q in np.degrees(np.arcsin(np.percentile(b, [5, 50, 95])))])
print("spin", OUT["spin"], "partner", OUT["partner"], flush=True)

# ---------- brightness: twice per orbit, on the velocity period and phase ----------
tq = brentq(lambda z: kep(x, np.array([z]))[0] - (GAM + K * x[2]), x[1] + .05 * P, x[1] + .45 * P)    # velocity falling through the mean: the unseen partner is in front
def waves(tt, m, sigma_floor=0.0):
    p = 2 * np.pi * (tt - tq) / P; X = np.c_[np.ones(len(p)), np.cos(p), np.sin(p), np.cos(2 * p), np.sin(2 * p), np.cos(3 * p), np.sin(3 * p)]; k = np.ones(len(p), bool)
    for _ in range(5): q = np.linalg.lstsq(X[k], m[k], rcond=None)[0]; z = m - X @ q; k = np.abs(z) < 4 * 1.4826 * np.median(np.abs(z[k]))
    er_ = np.std(z[k]) * np.sqrt(np.diag(np.linalg.inv(X[k].T @ X[k]))); A = 1e3 * np.array([np.hypot(q[1], q[2]), np.hypot(q[3], q[4]), np.hypot(q[5], q[6])]); return dict(one=A[0], two=A[1], three=A[2], two_err=1e3 * er_[3], phase_offset=float((np.arctan2(q[4], q[3]) / (4 * np.pi) + .25) % .5 - .25), n=int(k.sum()))
ph = bulk("Photometry/EpochPhotometry", "g_obs_time,g_mag,bp_obs_time,bp_mag,rp_obs_time,rp_mag", SID, "phot"); OUT["gaia_light"] = {}; keep = {}
for b in ("g", "bp", "rp"):
    a, m = (np.array([np.nan if q is None else (np.nan if isinstance(q, list) and not q else (np.nanmean(np.array(q, float)) if isinstance(q, list) else q)) for q in np.array(ph[k], object).ravel()], float) for k in (f"{b}_obs_time", f"{b}_mag"))
    q = np.isfinite(a) & np.isfinite(m); a, m = a[q], m[q]; a = a / 8.64e13 if np.median(a) > 1e8 else a; OUT["gaia_light"][b] = waves(a - T0, m); keep[b] = (a - T0, m)
a_ = 4.2083 * (P**2 * (M1 + M2MIN)) ** (1 / 3); OUT["predicted_wave_mmag_edge_on"] = 1085.7 * 1.2 * (M2MIN / M1) * (R1 / a_) ** 3; OUT["tess"] = []; TS = {}
def wave(m1, mm, si, rr): return 1085.7 * 1.2 * (mm / m1) * (rr / (4.2083 * (P**2 * (m1 + mm)) ** (1 / 3))) ** 3 * si**2
OUT["partner_with_wave"] = {}      # same draws, also weighted by the height of Gaia's G-band double wave, allowing for spots
pw = np.array([wave(p_, q_, r_, z_) for p_, q_, r_, z_ in zip(a1, MM, si1, rr1)])
for sp_ in (1.5, 2.0, 3.0):
    w_ = np.exp(-.5 * ((pw - OUT["gaia_light"]["g"]["two"]) ** 2 / (sp_**2 + (.08 / 1.2 * pw) ** 2))); j_ = rng.choice(len(MM), 20000, p=w_ / w_.sum()); OUT["partner_with_wave"][str(sp_)] = dict(percentiles_msun={str(z): float(np.percentile(MM[j_], z)) for z in (5, 50, 95)}, chance_above_1p38=float(np.mean(MM[j_] > 1.38)), effective_draws=float(w_.sum() ** 2 / (w_**2).sum()))
print("with wave", OUT["partner_with_wave"], flush=True)
q = json.loads(get("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(dict(service="Mast.Caom.Cone", params=dict(ra=g["ra"], dec=g["dec"], radius=.0015), format="json", pagesize=500, page=1))}, name="mast.json", timeout=200, ok=lambda b: b'"data"' in b))["data"]
q = sorted((z for z in q if z["obs_collection"] == "HLSP" and z["provenance_name"] == "QLP" and (z["dataURL"] or "").endswith("lc.fits")), key=lambda z: z["sequence_number"]); OUT["tic"] = q[0]["target_name"]
for z in q:
    h = fits.open(io.BytesIO(get("https://mast.stsci.edu/api/v0/download/file", params=dict(uri=z["dataURL"]), name=f"tess_{z['sequence_number']}.fits"))); y = h[1].data; f, tt = np.array(y["SAP_FLUX"], float), np.array(y["TIME"], float); k = np.isfinite(f) & np.isfinite(tt) & (np.array(y["QUALITY"]) == 0) & (f > 0); tt, m = tt[k], -2.5 * np.log10(f[k])
    j = int(np.argmax(np.diff(tt))) + 1
    for u in (slice(0, j), slice(j, None)): m[u] -= np.polyval(np.polyfit(tt[u] - tt[u].mean(), m[u], 2), tt[u] - tt[u].mean())
    nb = max(1, round(.0417 / np.median(np.diff(tt)))); L = len(tt) // nb * nb; tt, m = tt[:L].reshape(-1, nb).mean(1) + 2457000 - 2455197.5 - T0, m[:L].reshape(-1, nb).mean(1); OUT["tess"].append(dict(sector=z["sequence_number"]) | waves(tt, m)); TS[z["sequence_number"]] = (tt, m)
print("gaia light", OUT["gaia_light"], "predicted", OUT["predicted_wave_mmag_edge_on"], "\ntess", OUT["tess"], flush=True)

# ---------- could a blurred close pair fake the velocities? ----------
psi = {}
for b in server("EPOCH_ASTROMETRY", "astrometry.bin").values():
    h = fits.open(io.BytesIO(b))[1].data
    for i, a in zip(h["transit_id"], h["scan_pos_angle"]):
        a = np.array(a, float).ravel()
        if np.isfinite(a).any(): psi.setdefault(int(i), []).append(np.nanmean(a))
k = [int(i) in psi for i in tid]; a = np.radians([np.mean(psi[int(i)]) for i in tid if int(i) in psi]); y = v[k]; X = np.c_[np.ones(len(y)), np.cos(a), np.sin(a)]; z = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]; OUT["scan_direction"] = dict(visits=len(y), scatter=float(np.std(y)), after_scan_fit=float(np.std(z)), after_orbit=float(np.std((v - kep(x, tc))[k])))

# ---------- X-rays ----------
b = get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": "J/A+A/682/A34/erass1-m", "-c": f"{g['ra']} {g['dec']}", "-c.rs": "20", "-out": "IAUName,RA_ICRS,DE_ICRS,MLcts1,MLFlux1"}, name="erass1.tsv", ok=lambda b: b"#" in b).decode(); q = [l.split("\t") for l in b.splitlines() if l.strip().startswith("1eRASS")]
if q:
    u = q[0]; sep = 3600 * np.hypot((float(u[1]) - g["ra"]) * np.cos(np.radians(g["dec"])), float(u[2]) - g["dec"]); OUT["xray"] = dict(name=u[0].strip(), sep_arcsec=sep, counts=float(u[3]), flux_cgs=float(u[4]), log_lx=float(np.log10(4 * np.pi * (3.0857e21 / g["parallax"]) ** 2 * float(u[4]))))
b = get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": "J/MNRAS/522/29/table2", "-c": f"{g['ra']} {g['dec']}", "-c.rs": "5", "-out": "TIC,Score,a2c,e_a2c,Porb"}, name="green2023.tsv", ok=lambda b: b"#" in b).decode()
u = [l.split("\t") for l in b.splitlines() if l.strip().startswith("22213761")][0]; OUT["green2023"] = dict(tic=int(u[0]), score=float(u[1]), wave_mmag=1085.7 * abs(float(u[2])), wave_err=1085.7 * float(u[3]), P_d=float(u[4]))
OUT["xray"]["log_lx_lbol"] = OUT["xray"]["log_lx"] - float(np.log10(3.828e33 * fl["lum_flame"]))
OUT["search_log_inputs"] = dict(note="copied from the search log, not computed here", small_stars_searched=5435, too_few_valid_velocities=3325, partner_bar_msun=1.4)
phs = lambda tt: ((tt - tq) / P) % 1
grid = np.linspace(0, 1, 81); OUT["plot"] = dict(rv=sorted([round(float(p), 4), round(float(b), 2), round(float(c), 2)] for p, b, c in zip(phs(tc), v, ej)), model=[[round(float(p), 4), round(float(kep(x, np.array([tq + p * P]))[0]), 2)] for p in grid])
at = np.concatenate([phs(z[0]) for z in TS.values()]); am = np.concatenate([z[1] for z in TS.values()]); OUT["plot"]["tess_binned_mmag"] = [[round((i + .5) / 40, 4), round(1e3 * float(np.median(am[(at * 40).astype(int) == i])), 2)] for i in range(40)]
clean = lambda o: {k: clean(v_) for k, v_ in o.items()} if isinstance(o, dict) else [clean(i) for i in o] if isinstance(o, (list, tuple)) else (float(f"{o:.6g}") if abs(o) < 1e15 else int(o)) if isinstance(o, (float, np.floating)) else int(o) if isinstance(o, np.integer) else o
OUT["orbit"]["P_d"] = P; (HERE / "results.json").write_text(json.dumps(clean(OUT), indent=1)); print("scan", OUT["scan_direction"], "xray", OUT.get("xray"), "tic", OUT["tic"], "\nwrote results.json")
