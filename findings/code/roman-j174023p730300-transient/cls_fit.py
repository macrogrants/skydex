"""Light-curve classification fits (task 7): every supernova class against the same multi-band forced photometry.
Classes and models (sncosmo):
   Ia     SALT3-NIR (2000-20000 A rest), x1 in [-3,3], c in [-0.3,0.6]
   II     IIP/IIL templates: nugent-sn2p, nugent-sn2l, s11-2005lc, s11-2006jl, v19-1999em/2004et/2013ej(-corr)
   IIn    nugent-sn2n, v19-2009ip-corr, v19-2010al-corr
   SE     stripped envelope: Ib, Ic, IIb, Ic-BL: nugent-sn1bc, nugent-hyper, s11-2005hl, s11-2006fo, v19-iptf13bvn/2007gr/1994i/
          2011dh/1993j/1998bw(-corr)
   SLSN   no template library is shipped with sncosmo: a parametric hot-blackbody model (constant temperature 6000-25000 K,
          Bazin profile, rest-frame e-folding rise 3-40 d, decline 15-200 d) with a superluminous peak (M_B -20.3 .. -23) stands in
All template classes have free host extinction E(B-V) in [0,1] (CCM89 R_V=3.1); Milky Way extinction fixed (F99).
Chi-square = sum (flux - A*model - baseline_f)^2 / (err^2 + (0.05 flux)^2); A is solved linearly, then CLIPPED to the amplitude
range that corresponds to the class's peak-luminosity range (flat prior inside the range):
   Ia: standardised M_B = M_B + 0.14 x1 - 3.1 c within -19.25 +- 0.6 (H0=70);  II: M_B -13.5..-19.3;  IIn: -15.5..-21.0;
   SE: -15.0..-20.0;  SLSN: -20.3..-23.0     (peak, rest-frame Bessell B, AB, dust-free model; flat LCDM H0=70, Om=0.3)
The chi-square with the amplitude left free ("shape only") at the same shape parameters and the peak M_B it needs are also kept.
baseline=True adds one free constant per filter (host light inside the aperture).
A template is used at redshift z only if every filter carrying a >3 sigma detection lies inside its rest-frame range
(v19: < 11000 A, s11: < 14900 A, Nugent and SALT3-NIR: to 2.0-2.5 um), so all classes are compared on the same data.
Redshift: every model is fitted on a grid (free: 0.1-2.5; plus a finer grid across the host prior if one is given); verdicts
are produced twice, 'free z' (minimum over the whole grid) and 'host z' (minimum of chi2 + prior penalty inside +-3 sigma of
the host redshift; spectroscopic: fixed).
Library:  res = fit_object(lc, zprior, mwebv, baseline);  tab = class_table(res)      CLI: see bottom."""
import sys, os, json, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import sncosmo, sncosmo.models
sncosmo.models.MODEL_BANDFLUX_SPACING = 40.0     # band-integration step (A; default 5): fluxes change by 2e-4 (--spacing-test)
from astropy.cosmology import FlatLambdaCDM
from scipy.optimize import minimize
from scipy.stats import chi2 as chi2dist
COSMO = FlatLambdaCDM(H0=70, Om0=0.3)
FLOOR = 0.05
TEMPLATES = {"Ia": ["salt3-nir"],
             "II": ["nugent-sn2p", "nugent-sn2l", "s11-2005lc", "s11-2006jl", "v19-1999em-corr", "v19-2004et-corr", "v19-2013ej-corr"],
             "IIn": ["nugent-sn2n", "v19-2009ip-corr", "v19-2010al-corr"],
             "SE": ["nugent-sn1bc", "nugent-hyper", "s11-2005hl", "s11-2006fo", "v19-iptf13bvn-corr", "v19-2007gr-corr", "v19-1994i-corr", "v19-2011dh-corr", "v19-1993j-corr", "v19-1998bw-corr"],
             "SLSN": ["bb-bazin"]}
MB_RANGE = {"II": (-19.3, -13.5), "IIn": (-21.0, -15.5), "SE": (-20.0, -15.0), "SLSN": (-23.0, -20.3)}      # (bright, faint)
IA_MB0, IA_HALF, ALPHA, BETA = -19.25, 0.6, 0.14, 3.1
CLASSES = ["Ia", "II", "IIn", "SE", "SLSN"]
ZFREE = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8, 0.95, 1.1, 1.25, 1.4, 1.6, 1.9, 2.2, 2.5])
_bands = {}
def band(f):
    if f not in _bands: _bands[f] = sncosmo.get_bandpass(f)
    return _bands[f]

class BBBazin(sncosmo.Source):
    """hot blackbody with a Bazin time profile; amplitude 1 = unit peak of the profile times B_lambda(T) normalised at 4400 A"""
    _param_names = ["amplitude", "T", "trise", "tfall"]; param_names_latex = ["A", "T", "t_r", "t_f"]
    def __init__(self):
        self.name = "bb-bazin"; self.version = "1"; self._parameters = np.array([1.0, 12000.0, 20.0, 60.0])
    def minwave(self): return 1000.0
    def maxwave(self): return 25000.0
    def minphase(self): return -200.0
    def maxphase(self): return 500.0
    @staticmethod
    def _planck(w, T): return 1.0 / (w ** 5 * np.expm1(1.43877688e8 / (w * T)))
    def _flux(self, phase, wave):
        A, T, tr, tf = self._parameters; ph = np.asarray(phase, float)
        tpk = tr * np.log(max(tf / tr - 1.0, 1e-3)); g = lambda p: np.exp(-np.clip(p, -700, 700) / tf) / (1.0 + np.exp(-np.clip(p, -700, 700) / tr))
        prof = g(ph + tpk) / g(tpk)                                    # phase 0 = maximum
        return A * prof[:, None] * (self._planck(np.asarray(wave, float), T) / self._planck(4400.0, T))[None, :] * 1e-9

def get_source(name): return BBBazin() if name == "bb-bazin" else sncosmo.get_source(name)

def _model(src, mwebv, hostdust):
    eff = [sncosmo.F99Dust()]; names = ["mw"]; frames = ["obs"]
    if hostdust: eff = [sncosmo.CCM89Dust()] + eff; names = ["host"] + names; frames = ["rest"] + frames
    m = sncosmo.Model(source=get_source(src), effects=eff, effect_names=names, effect_frames=frames); m.set(mwebv=mwebv); return m

def bandflux_any(m, bands, times):
    """model.bandflux for arbitrary (unsorted, repeated) times: template sources need strictly increasing phases per band"""
    bands = np.asarray(bands); times = np.asarray(times, float); out = np.zeros(len(times))
    pmin = m.source.minphase(); t0 = m.get("t0"); zz = m.get("z")
    for b in np.unique(bands):
        k = bands == b; u, inv = np.unique(times[k], return_inverse=True)
        f = np.atleast_1d(m.bandflux(b, u, zp=31.4, zpsys="ab")).copy()
        f[(u - t0) / (1 + zz) < pmin] = 0.0          # sncosmo holds the first-phase flux constant at earlier times: no light before the template starts
        out[k] = f[inv]
    return out

_pk = {}
def peak_MB_unit(src_name, z, shape=()):
    """peak rest-frame B absolute magnitude (AB) of the bare source for amplitude = 1 at redshift z (cached)"""
    if src_name == "salt3-nir": key = (src_name, round(float(z), 4), round(float(shape[0]), 2), round(float(shape[1]), 3))
    elif src_name == "bb-bazin": key = (src_name, round(float(z), 4), round(float(shape[0]), -2), round(float(shape[1]), 0), round(float(shape[2]), 0))
    else: key = (src_name, round(float(z), 4))
    if key in _pk: return _pk[key]
    m = sncosmo.Model(source=get_source(src_name)); m.set(z=z)
    if src_name == "salt3-nir": m.set(x0=1.0, x1=key[2], c=key[3])
    elif src_name == "bb-bazin": m.set(amplitude=1.0, T=max(key[2], 3000.0), trise=max(key[3], 1.0), tfall=max(key[4], 2.0))
    else: m.set(amplitude=1.0)
    try: v = float(m.source_peakabsmag("bessellb", "ab", cosmo=COSMO))
    except Exception: v = np.nan
    if len(_pk) > 300000: _pk.clear()
    _pk[key] = v; return v

def _solve(d, w, shape, fidx, nf, baseline, Alo=0.0, Ahi=np.inf):
    """linear amplitude clipped to [Alo, Ahi] and optional per-filter baselines; returns chi2, A, baselines, A_free, chi2_free"""
    if not baseline:
        den = (w * shape * shape).sum(); Af = max((w * d * shape).sum() / den, 0.0) if den > 0 else 0.0
        A = min(max(Af, Alo), Ahi); return float((w * (d - A * shape) ** 2).sum()), A, None, Af, float((w * (d - Af * shape) ** 2).sum())
    # profile the baselines: b_f(A) = <d - A s>_f  -> chi2 quadratic in A
    sw = np.zeros(nf); sd = np.zeros(nf); ss = np.zeros(nf)
    np.add.at(sw, fidx, w); np.add.at(sd, fidx, w * d); np.add.at(ss, fidx, w * shape)
    ok = sw > 0; md = np.where(ok, sd / np.where(ok, sw, 1), 0); ms = np.where(ok, ss / np.where(ok, sw, 1), 0)
    dd = d - md[fidx]; s2 = shape - ms[fidx]; den = (w * s2 * s2).sum(); Af = max((w * dd * s2).sum() / den, 0.0) if den > 0 else 0.0
    A = min(max(Af, Alo), Ahi)
    return float((w * (dd - A * s2) ** 2).sum()), A, md - A * ms, Af, float((w * (dd - Af * s2) ** 2).sum())

KIND = {"Ia": dict(names=["x1", "c"], bnds=[(-3, 3), (-0.3, 0.6)], starts=[[x_, c_] for x_ in (-2.0, 0.0, 2.0) for c_ in (-0.2, 0.0, 0.2, 0.45)], amp="x0", hostdust=False),
        "cc": dict(names=["hostebv"], bnds=[(0, 1.0)], starts=[[0.0], [0.12], [0.3], [0.6]], amp="amplitude", hostdust=True),
        "SLSN": dict(names=["T", "trise", "tfall"], bnds=[(6000, 25000), (3, 40), (15, 200)], starts=[[T_, r_, f_] for T_ in (8000.0, 13000.0, 21000.0) for r_ in (5.0, 12.0, 28.0) for f_ in (30.0, 100.0)], amp="amplitude", hostdust=False)}
def kind_of(cls): return KIND["Ia" if cls == "Ia" else ("SLSN" if cls == "SLSN" else "cc")]

class Fitter:
    def __init__(self, lc, mwebv=0.0, baseline=False, floor=FLOOR):
        lc = lc[np.isfinite(lc.flux) & np.isfinite(lc.err) & (lc.err > 0)].copy()
        self.lc = lc.reset_index(drop=True); self.mwebv = mwebv; self.baseline = baseline
        self.t = self.lc.mjd.values.astype(float); self.f = self.lc.filt.values; self.d = self.lc.flux.values.astype(float)
        self.w = 1.0 / (self.lc.err.values ** 2 + (floor * np.maximum(self.d, 0)) ** 2)
        det = self.lc[self.lc.flux > 3 * self.lc.err]
        self.tdet = (det.mjd.min(), det.mjd.max()) if len(det) else (self.t.min(), self.t.max())
        self.detbands = sorted(set(det.filt)) if len(det) else sorted(set(self.f))
        self.filts = sorted(set(self.f)); fmap = {f: i for i, f in enumerate(self.filts)}; self.fidx = np.array([fmap[f] for f in self.f]); self.nf = len(self.filts)

    def usable(self, m, z):
        lo, hi = m.source.minwave() * (1 + z), m.source.maxwave() * (1 + z)
        use = [f for f in self.filts if band(f).minwave() >= lo and band(f).maxwave() <= hi]
        return use if all(f in use for f in self.detbands) else None

    def amp_bounds(self, cls, src, z, q):
        if cls == "Ia":
            m1 = peak_MB_unit(src, z, q)                       # M_B at x0 = 1
            if not np.isfinite(m1): return 0.0, np.inf
            mref = IA_MB0 - ALPHA * q[0] + BETA * q[1]; return 10 ** (-0.4 * (mref + IA_HALF - m1)), 10 ** (-0.4 * (mref - IA_HALF - m1))
        m1 = peak_MB_unit(src, z, q if cls == "SLSN" else ())
        if not np.isfinite(m1): return 0.0, np.inf
        br, fa = MB_RANGE[cls]; return 10 ** (-0.4 * (fa - m1)), 10 ** (-0.4 * (br - m1))

    def fit_z(self, cls, src, z, prune_ref=None):
        K = kind_of(cls); m = _model(src, self.mwebv, K["hostdust"]); amp = K["amp"]; names = K["names"]; bnds = K["bnds"]
        use = self.usable(m, z)
        if use is None: return None
        sel = np.isin(self.f, use)
        if sel.sum() < 3: return None
        fs = self.f[sel]; ts = self.t[sel]; ds = self.d[sel]; ws = self.w[sel]; fi = self.fidx[sel]
        lo = self.tdet[0] - m.source.maxphase() * (1 + z); hi = self.tdet[1] - m.source.minphase() * (1 + z)
        if cls == "Ia": lo = max(lo, self.tdet[0] - 45 * (1 + z)); hi = min(hi, self.tdet[1] + 18 * (1 + z))
        elif cls == "SLSN": lo = max(lo, self.tdet[0] - 150 * (1 + z)); hi = min(hi, self.tdet[1] + 80 * (1 + z))
        else: lo = max(lo, self.tdet[0] - 120 * (1 + z))
        lob = np.array([b[0] for b in bnds], float); hib = np.array([b[1] for b in bnds], float); scl = hib - lob
        def ev(t0, q):
            m.set(z=z, t0=t0, **dict(zip(names, q))); m.set(**{amp: 1.0})
            try: shape = bandflux_any(m, fs, ts)
            except Exception: return (1e30, 0.0, None, 0.0, 1e30)
            sc = np.abs(shape).max()
            if not np.isfinite(sc) or sc <= 0:
                r = _solve(ds, ws, np.zeros(len(ds)), fi, self.nf, self.baseline, 0, 0); return (r[0], 0.0, r[2], 0.0, r[4])
            Alo, Ahi = self.amp_bounds(cls, src, z, q)
            r = _solve(ds, ws, shape / sc, fi, self.nf, self.baseline, Alo * sc, Ahi * sc)
            return (r[0], r[1] / sc, r[2], r[3] / sc, r[4])
        def fun(p):
            if not (lo <= p[0] <= hi): return 1e30
            q0 = p[1:] * scl + lob; q = np.clip(q0, lob, hib)
            return ev(p[0], q)[0] + 1e3 * (((q0 - q) / scl) ** 2).sum()
        tg = np.linspace(lo, hi, max(12, int((hi - lo) / (4.0 * (1 + z))) + 1)); cand = []
        for s0 in K["starts"]:
            m.set(z=z, t0=0.0, **dict(zip(names, s0))); m.set(**{amp: 1.0})
            try: S = bandflux_any(m, np.tile(fs, len(tg)), (ts[None, :] - tg[:, None]).ravel()).reshape(len(tg), -1)
            except Exception: continue
            Alo, Ahi = self.amp_bounds(cls, src, z, s0)
            for k in range(len(tg)):
                sc = np.abs(S[k]).max()
                c0 = _solve(ds, ws, S[k] / sc, fi, self.nf, self.baseline, Alo * sc, Ahi * sc)[0] if sc > 0 else _solve(ds, ws, S[k] * 0, fi, self.nf, self.baseline, 0, 0)[0]
                cand.append((c0, tg[k], s0))
        if not cand: return None
        cand.sort(key=lambda v: v[0]); best = None
        if cls not in ("Ia", "SLSN") and prune_ref is not None and cand[0][0] > 3 * prune_ref + 60.0:      # hopeless at this z: keep the scan solution (never for Ia / SLSN)
            c0, tk, s0 = cand[0]; q = np.array(s0, float); c, A, b, Af, cf = ev(tk, q); m1 = peak_MB_unit(src, z, q if cls in ("Ia", "SLSN") else ())
            return dict(cls=cls, source=src, z=float(z), t0=float(tk), pars=dict(zip(names, map(float, q))), amp=float(A), chi2=float(c), amp_free=float(Af), chi2_free=float(cf), refined=False,
                        MB=float(m1 - 2.5 * np.log10(A)) if A > 0 and np.isfinite(m1) else np.nan, MB_free=float(m1 - 2.5 * np.log10(Af)) if Af > 0 and np.isfinite(m1) else np.nan,
                        base=({f_: float(b[i_]) for i_, f_ in enumerate(self.filts) if f_ in use} if (self.baseline and b is not None) else {}),
                        ndata=int(sel.sum()), bands=use, npar_shape=1 + len(names) + 1 + (len(set(fi)) if self.baseline else 0))
        if cls in ("SLSN", "Ia", "II", "IIn", "SE"):      # keep the best t0 of each of the best shapes (distinct starts)
            seen = []; c2 = []
            for v in cand:
                if tuple(v[2]) not in seen: seen.append(tuple(v[2])); c2.append(v)
                if len(c2) == (3 if cls == "Ia" else 2): break
            cand = c2
        for c0, tk, s0 in cand[:3 if cls == "Ia" else (2 if cls == "SLSN" else 1)]:
            r = minimize(fun, np.r_[tk, (np.array(s0) - lob) / scl], method="Nelder-Mead", options=dict(xatol=0.01, fatol=0.01, maxiter=(300 if cls == "SLSN" else (210 if cls == "Ia" else 110))))
            if best is None or r.fun < best.fun: best = r
        q = np.clip(best.x[1:] * scl + lob, lob, hib); c, A, b, Af, cf = ev(best.x[0], q)
        m1 = peak_MB_unit(src, z, q if cls in ("Ia", "SLSN") else ())
        return dict(cls=cls, source=src, z=float(z), t0=float(best.x[0]), pars=dict(zip(names, map(float, q))), amp=float(A), chi2=float(c), amp_free=float(Af), chi2_free=float(cf),
                    MB=float(m1 - 2.5 * np.log10(A)) if A > 0 and np.isfinite(m1) else np.nan, MB_free=float(m1 - 2.5 * np.log10(Af)) if Af > 0 and np.isfinite(m1) else np.nan,
                    base=({f_: float(b[i_]) for i_, f_ in enumerate(self.filts) if f_ in use} if (self.baseline and b is not None) else {}),
                    ndata=int(sel.sum()), bands=use, npar_shape=1 + len(names) + 1 + (len(set(fi)) if self.baseline else 0))       # t0 + shape + amplitude (+ baselines)

    def errors(self, best, zfree, zpen):
        """Hessian errors (iminuit) for one best fit: z (if free), t0 and shape parameters"""
        from iminuit import Minuit
        cls = best["cls"]; K = kind_of(cls); m = _model(best["source"], self.mwebv, K["hostdust"]); names = K["names"]
        sel = np.isin(self.f, best["bands"]); fs = self.f[sel]; ts = self.t[sel]; ds = self.d[sel]; ws = self.w[sel]; fi = self.fidx[sel]
        def fcn(z, t0, *p):
            m.set(z=z, t0=t0, **dict(zip(names, p))); m.set(**{K["amp"]: 1.0})
            try: shape = bandflux_any(m, fs, ts)
            except Exception: return 1e30
            sc = np.abs(shape).max()
            if not np.isfinite(sc) or sc <= 0: return 1e30
            Alo, Ahi = self.amp_bounds(cls, best["source"], z, p)
            return _solve(ds, ws, shape / sc, fi, self.nf, self.baseline, Alo * sc, Ahi * sc)[0] + zpen(z)
        mi = Minuit(fcn, best["z"], best["t0"], *[best["pars"][n] for n in names], name=["z", "t0"] + names); mi.errordef = 1.0; mi.fixed["z"] = not zfree
        for n, b in zip(names, K["bnds"]): mi.limits[n] = b
        mi.limits["z"] = (max(0.02, best["z"] - 0.4), best["z"] + 0.4)
        try:
            mi.migrad(); mi.hesse(); nn = ["z", "t0"] + names
            return dict(values={n: float(mi.values[n]) for n in nn}, errors={n: float(mi.errors[n]) for n in nn}, fval=float(mi.fval), valid=bool(mi.valid))
        except Exception as ex: return dict(error=repr(ex)[:100])

def model_flux(best, mwebv, filt, times):
    """flux (nJy) of a stored best fit in one filter at the given times, baseline included"""
    K = kind_of(best["cls"]); m = _model(best["source"], mwebv, K["hostdust"]); m.set(z=best["z"], t0=best["t0"], **best["pars"]); m.set(**{K["amp"]: 1.0})
    try: f = bandflux_any(m, np.array([filt] * len(times)), np.asarray(times, float)) * best["amp"]
    except Exception: return np.full(len(times), np.nan)
    return f + best.get("base", {}).get(filt, 0.0)

def zprior_setup(zprior):
    """returns (grid inside the prior, penalty function, z free?) ; None grid if there is no host redshift"""
    kind = (zprior or {}).get("kind", "none")
    if kind == "spec": return np.array([zprior["z"]]), (lambda z: 0.0), False
    if kind == "phot":
        z0 = zprior["z"]; sl = max(z0 - zprior["lo"], 0.05); sh = max(zprior["hi"] - z0, 0.05)        # catalogue intervals narrower than 0.05 are not believed
        g = np.unique(np.round(np.clip(np.r_[z0 - np.array([2.5, 1.5, 0.7]) * sl, z0, z0 + np.array([0.7, 1.5, 2.5]) * sh], 0.03, 3.0), 3))
        return g, (lambda z: ((z - z0) / (sl if z < z0 else sh)) ** 2), True
    return None, (lambda z: 0.0), True

def fit_object(lc, zprior=None, mwebv=0.0, baseline=False, classes=CLASSES, zfree_grid=ZFREE, do_errors=True, verbose=False):
    F = Fitter(lc, mwebv, baseline); zg, zpen, zisfree = zprior_setup(zprior)
    zfree_grid = np.asarray(zfree_grid, float); grid = np.unique(np.r_[zfree_grid, zg if zg is not None else []]); fits = []
    inhost = (lambda z: zg is not None and np.abs(zg - z).min() < 1e-6); infree = (lambda z: np.abs(zfree_grid - z).min() < 1e-6)
    for cls in classes:
        bf = bh = None                      # best refined chi2 so far in the free grid / in the host grid (prior penalty not included)
        for src in TEMPLATES[cls]:
            for z in grid:
                refs = [v for v, use_ in ((bf, infree(z)), (bh, inhost(z))) if use_]
                r = F.fit_z(cls, src, z, prune_ref=None if any(v is None for v in refs) else max(refs))
                if r is None: continue
                fits.append(r)
                if infree(z): bf = r["chi2"] if bf is None else min(bf, r["chi2"])
                if inhost(z): bh = r["chi2"] if bh is None else min(bh, r["chi2"])
        if verbose:
            g = [r for r in fits if r["cls"] == cls]
            if g:
                b = min(g, key=lambda r: r["chi2"]); print("  %-5s best over grid: %-18s z %.2f chi2 %.1f (n %d)  MB %.2f | shape-only chi2 %.1f needs MB %.2f" % (cls, b["source"], b["z"], b["chi2"], b["ndata"], b["MB"], b["chi2_free"], b["MB_free"]), flush=True)
    res = dict(fits=fits, zprior=zprior, mwebv=mwebv, baseline=baseline, n=len(F.lc), filters=F.filts, detbands=F.detbands,
               n_epochs=int(len(np.unique(np.round(F.t)))), n_det=int((F.lc.flux > 3 * F.lc.err).sum()), hostgrid=None if zg is None else [float(x) for x in zg], best={})
    for mode in ("free", "host"):
        if mode == "host" and zg is None: continue
        zs = zfree_grid if mode == "free" else zg
        for cls in classes:
            g = [r for r in fits if r["cls"] == cls and np.abs(zs - r["z"]).min() < 1e-6]
            if not g: continue
            key = (lambda r: r["chi2"] + (zpen(r["z"]) if mode == "host" else 0.0)); b = dict(min(g, key=key)); b["chi2_tot"] = key(b)
            zf = (mode == "free") or zisfree; b["npar"] = b["npar_shape"] + (1 if zf else 0)
            b["dof"] = b["ndata"] - b["npar"]; b["p"] = float(chi2dist.sf(b["chi2"], b["dof"])) if b["dof"] > 0 else np.nan
            if cls == "Ia":
                b["MB_std"] = b["MB"] + ALPHA * b["pars"]["x1"] - BETA * b["pars"]["c"]
                if do_errors: b["minuit"] = F.errors(b, zf, zpen if mode == "host" else (lambda z: 0.0))
            res["best"][(mode, cls)] = b
    return res

# ---- verdict thresholds (documented in work/transients2/cls/RULES_classification.txt)
D_EXCL, D_DISF, P_POOR, P_NOFIT = 11.8, 6.2, 0.01, 0.001
def class_table(res):
    """per mode: chi2, dof, p, delta-chi2 to the best class and verdict (allowed / disfavoured / excluded) for every class"""
    rows = []
    for mode in ("host", "free"):
        g = {c: res["best"][(mode, c)] for c in CLASSES if (mode, c) in res["best"]}
        if not g: continue
        cmin = min(b["chi2_tot"] for b in g.values())
        for c in CLASSES:
            if c not in g: rows.append(dict(mode=mode, cls=c, verdict="not tested")); continue
            b = g[c]; d = b["chi2_tot"] - cmin; p = b["p"]
            v = "excluded" if (d >= D_EXCL and (not np.isfinite(p) or p < P_POOR)) else ("disfavoured" if d >= D_DISF else "allowed")
            if v == "allowed" and np.isfinite(p) and p < P_NOFIT: v = "poor fit"
            rows.append(dict(mode=mode, cls=c, source=b["source"], z=b["z"], chi2=round(b["chi2"], 2), dof=b["dof"], p=p, dchi2=round(d, 2), verdict=v, MB=round(b["MB"], 2) if np.isfinite(b["MB"]) else np.nan,
                             chi2_shape_only=round(b["chi2_free"], 2), MB_shape_only=round(b["MB_free"], 2) if np.isfinite(b["MB_free"]) else np.nan, t0=round(b["t0"], 2),
                             pars=json.dumps({k: round(v_, 3) for k, v_ in b["pars"].items()}), bands=",".join(b["bands"]), ndata=b["ndata"]))
    return pd.DataFrame(rows)

def load_lc(path, use_diff=False):
    t = pd.read_csv(path)
    if use_diff:
        t = t[t.derr_nJy > 0]; return pd.DataFrame(dict(mjd=t.mjd, filt=t.filt.str.lower(), flux=t.dflux_nJy, err=t.derr_nJy))
    return pd.DataFrame(dict(mjd=t.mjd, filt=t.filt.str.lower(), flux=t.flux_nJy, err=t.err_nJy))

if __name__ == "__main__":
    if "--spacing-test" in sys.argv:
        m = sncosmo.Model("salt3-nir"); m2 = sncosmo.Model("nugent-sn2p"); worst = 0
        for z in (0.3, 0.8, 1.3):
            for mm, kw in ((m, dict(x0=1e-5, x1=0.5, c=0.1)), (m2, dict(amplitude=1e-9))):
                mm.set(z=z, t0=0, **kw)
                for f in ("f062", "f087", "f106", "f129", "f158", "f184"):
                    if band(f).minwave() < mm.minwave() or band(f).maxwave() > mm.maxwave(): continue
                    sncosmo.models.MODEL_BANDFLUX_SPACING = 5.0; a_ = mm.bandflux(f, [-5.0, 5.0, 20.0], zp=31.4, zpsys="ab")
                    sncosmo.models.MODEL_BANDFLUX_SPACING = 40.0; b_ = mm.bandflux(f, [-5.0, 5.0, 20.0], zp=31.4, zpsys="ab")
                    k = a_ > 0; worst = max(worst, np.abs(b_[k] / a_[k] - 1).max()) if k.any() else worst
        print("largest fractional flux change from 5 A to 40 A band-integration step: %.4f" % worst); sys.exit()
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("lc"); ap.add_argument("--z", type=float); ap.add_argument("--zlo", type=float); ap.add_argument("--zhi", type=float)
    ap.add_argument("--zkind", default="none"); ap.add_argument("--mwebv", type=float, default=0.0); ap.add_argument("--baseline", action="store_true"); ap.add_argument("--out", default="")
    a = ap.parse_args(); lc = load_lc(a.lc)
    r = fit_object(lc, None if a.zkind == "none" else dict(z=a.z, lo=a.zlo, hi=a.zhi, kind=a.zkind), a.mwebv, a.baseline, verbose=True); t = class_table(r)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60); print(t.drop(columns=["bands"]).to_string(index=False))
    if a.out:
        t.to_csv(a.out + "_classes.csv", index=False); json.dump({"%s|%s" % k: v for k, v in r["best"].items()}, open(a.out + "_best.json", "w"), default=float)

# ---- labels (rule R4 of RULES_classification.txt)
def is_multi(lc, baseline=False):
    """>3 sigma detections on two dates more than 5 d apart; with a free baseline (host light under the aperture) the
    detections are counted on the flux above the faintest date of each filter"""
    if baseline:
        lc = lc.copy(); i0 = lc.groupby("filt").flux.idxmin(); f0 = lc.filt.map(lc.loc[i0].set_index("filt").flux); e0 = lc.filt.map(lc.loc[i0].set_index("filt").err)
        own = lc.index.isin(i0.values); lc["err"] = np.where(own, np.inf, np.hypot(lc.err, e0)); lc["flux"] = lc.flux - f0
    d = lc[(lc.flux > 3 * lc.err)]
    return len(d) > 0 and (d.mjd.max() - d.mjd.min()) > 5.0

def label_object(lc, res, tab):
    """returns dict(label, confidence, allowed_host, allowed_free, note) from the class table of one object"""
    v = {(r["mode"], r["cls"]): r["verdict"] for _, r in tab.iterrows()}; modes = sorted(set(tab["mode"]))
    host = "host" in modes; multi = is_multi(lc, res.get("baseline", False)); npts = len(lc); nf = lc.filt.nunique()
    al = {m: [c for c in CLASSES if v.get((m, c)) == "allowed"] for m in modes}
    dis = {m: [c for c in CLASSES if v.get((m, c)) == "disfavoured"] for m in modes}
    poor = {m: [c for c in CLASSES if v.get((m, c)) == "poor fit"] for m in modes}
    out = dict(allowed_host="/".join(al.get("host", [])) if host else "no host z", allowed_free="/".join(al.get("free", [])), multi=multi, note="")
    main = "host" if host else "free"
    if not multi:
        out.update(label="unclassified (single epoch)", confidence="none"); return out
    if not al[main] and poor[main]:
        out.update(label="unclassified (poor fit: " + "/".join(poor[main]) + ")", confidence="none"); return out
    others = [c for c in CLASSES if c != "Ia"]
    ia_ok = all(v.get((m, "Ia")) == "allowed" for m in modes)
    if ia_ok and host and npts >= 8 and nf >= 2:
        b = res["best"][("host", "Ia")]; bf = res["best"].get(("free", "Ia")); x1, c = b["pars"]["x1"], b["pars"]["c"]
        shape_ok = abs(x1) < 2.98 and -0.298 < c <= 0.3
        zp = res["zprior"]; sig = max(0.15, 2 * max(zp.get("hi", zp["z"]) - zp["z"], zp["z"] - zp.get("lo", zp["z"]))) if zp else np.inf
        z_ok = bf is not None and abs(bf["z"] - zp["z"]) <= sig + 0.16          # + half a grid step of the free grid
        excl = all(v.get(("host", o)) in ("excluded", "not tested") for o in others) and not any(v.get(("free", o)) == "allowed" for o in others)
        if shape_ok and z_ok and excl:
            out.update(label="Type Ia candidate", confidence="high" if all(v.get(("free", o)) in ("excluded", "not tested") for o in others) else "medium"); return out
        out["note"] = "Ia allowed; fails: " + ",".join(n for n, ok in (("x1/c normal", shape_ok), ("z agreement", z_ok), ("other classes excluded", excl)) if not ok)
    if v.get((main, "Ia")) == "allowed":
        comp = [c for c in others if v.get((main, c)) in ("allowed", "disfavoured")]
        out.update(label="Ia-compatible" + (" (not separated from " + "/".join(comp) + ")" if comp else " (no host redshift)" if not host else ""), confidence="low" if any(v.get((main, c)) == "allowed" for c in others) else "medium"); return out
    ia_ex = all(v.get((m, "Ia")) == "excluded" for m in modes); oth = [c for c in others if v.get((main, c)) == "allowed"]
    if oth:
        name = "core-collapse candidate" if "SLSN" not in oth else "non-Ia candidate"
        conf = "low" if (len(oth) > 1 and not ia_ex) else ("medium" if ia_ex else "low")
        out.update(label=("%s (%s)" % (name, "/".join(oth))) if ia_ex else "non-Ia favoured (%s; Ia %s)" % ("/".join(oth), v.get((main, "Ia"))), confidence=conf); return out
    out.update(label="unclassified", confidence="none"); return out
