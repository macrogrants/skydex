"""Companion search around slow movers in Roman images (rules: work/satellite/RULES_A_2026-12-11.txt and its dated amendments).
usage: A3_companions.py [--sid a,b] [--nfake 30] [--out work/satellite/A3] [--part i/n] [--targets file]
Per target: per-exposure sky-frame images (0.055"/px, north up, east left), static-sky template subtracted where other dates exist
(program 1049), PSF model from stars of the same detector rows (trail-convolved), per-exposure single-PSF fits with free position,
registered stack with the primary scaled to unit flux, residual and detection map, two independent halves, fake singles
(star + displaced blank through the same code), injected companions.
-> <out>/<sid>.npz, <out>/summary_<part>.csv, fakes_<part>.csv, inject_<part>.csv"""
import sys, os, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy import ndimage
from scipy.signal import fftconvolve
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
W = "work/satellite"; OUT = arg("--out", W + "/A3"); os.makedirs(OUT, exist_ok=True); NF = int(arg("--nfake", 30)); part = arg("--part", "0/1"); pi, pn = [int(v) for v in part.split("/")]
T = pd.read_csv(arg("--targets", W + "/targets.csv")); want = arg("--sid", "")
TT = pd.read_csv(W + "/targets_1049_tmpl.csv") if os.path.exists(W + "/targets_1049_tmpl.csv") else pd.DataFrame(columns=["sid", "name"])
TTg = {k: g for k, g in TT.groupby("sid")}
_ps = pd.read_csv(W + "/poisson_scale.csv"); PSC = {(str(r.prog), int(r.det), r.filt): r.scale for r in _ps.itertuples()}; KAP = 0.57        # variance(nJy^2) = KAP / t_exp * scale * signal(nJy), see A2b_poisson_scale.py
sids = sorted(T.sid.unique()); sids = [s for s in sids if s in want.split(",")] if want else sids[pi::pn]
OS = 2; PIX = 0.11 / OS; NH = 60; N = 2 * NH + 1; H = 30
gy, gx = np.mgrid[-NH:NH + 1, -NH:NH + 1]; RR = np.hypot(gx, gy) * PIX
cy, cx = np.mgrid[-H:H + 1, -H:H + 1]; CR = np.hypot(cx, cy); ANN = (CR >= 20) & (CR <= 30)
SEPS = [3, 4, 6, 9, 18, 36]; CLOSE = [1, 2, 3]; DMS = [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]; PAS = [0, 45, 90, 135, 180, 225, 270, 315]
SEARCH = (RR >= 0.15) & (RR <= 3.0); FITR = RR < 0.35; OUTER = (RR > 1.0) & (RR < 3.0); WB = 10; win = (slice(NH - WB, NH + WB + 1), slice(NH - WB, NH + WB + 1)); CORE = (RR[win] < 0.3)
SH = np.arange(-3, 3.01, 0.25); SHG = [(a, b) for a in SH for b in SH]

def prep(cut, dq):
    im = cut.astype(float).copy(); im[(dq & 1) > 0] = np.nan; v = im[ANN]; v = v[np.isfinite(v)]
    if len(v) < 200: return None, np.nan
    for _ in range(4):
        md = np.median(v); sd = 1.4826 * np.median(np.abs(v - md)); v = v[np.abs(v - md) < 3 * sd]
    return im - md, sd

def resample(im, J, fx, fy):
    """cut-out (centre pixel (H,H); source at fractional offset fx, fy from it) -> north-up grid centred on the source (east = -x). J = [[dE/dx, dE/dy],[dN/dx, dN/dy]] arcsec/px."""
    Ji = np.linalg.inv(J); e = -gx * PIX; n = gy * PIX; dx = Ji[0, 0] * e + Ji[0, 1] * n + fx + H; dy = Ji[1, 0] * e + Ji[1, 1] * n + fy + H
    bad = ~np.isfinite(im); a = np.where(bad, 0.0, im); o = ndimage.map_coordinates(a, [dy, dx], order=1, mode="constant", cval=0.0); wgt = ndimage.map_coordinates((~bad).astype(float), [dy, dx], order=1, mode="constant", cval=0.0)
    return np.where(wgt > 0.6, o / np.maximum(wgt, 1e-3), np.nan) * (PIX * PIX / abs(np.linalg.det(J)))

def trail_kernel(vE, vN, L):
    k = np.zeros((15, 15)); n = max(int(np.ceil(L / PIX * 4)), 1); u = np.array([vE, vN]) / max(np.hypot(vE, vN), 1e-9)
    for s in (np.arange(n) + 0.5) / n - 0.5:
        x = -u[0] * s * L / PIX + 7; y = u[1] * s * L / PIX + 7; x0, y0 = int(np.floor(x)), int(np.floor(y)); ax, ay = x - x0, y - y0
        k[y0, x0] += (1 - ax) * (1 - ay); k[y0, x0 + 1] += ax * (1 - ay); k[y0 + 1, x0] += (1 - ax) * ay; k[y0 + 1, x0 + 1] += ax * ay
    return k / k.sum()

def nanconv(a, k): return fftconvolve(np.nan_to_num(a), k, mode="same")
def fshift(a, dy, dx):
    """shift an image by (dy, dx) output pixels (bilinear), NaN-aware"""
    m = np.isfinite(a); o = ndimage.shift(np.where(m, a, 0.0), (dy, dx), order=1, mode="constant", cval=0.0); w = ndimage.shift(m.astype(float), (dy, dx), order=1, mode="constant", cval=0.0)
    return np.where(w > 0.6, o / np.maximum(w, 1e-3), np.nan)
def shift_int(a, dy, dx):
    o = np.zeros_like(a); ys = slice(max(dy, 0), N + min(dy, 0)); xs = slice(max(dx, 0), N + min(dx, 0)); yo = slice(max(-dy, 0), N + min(-dy, 0)); xo = slice(max(-dx, 0), N + min(-dx, 0)); o[ys, xs] = a[yo, xo]; return o

def radial_noise(D):
    sig = np.full(D.shape, np.nan); edges = np.arange(0, RR.max() + 0.11, 0.11)
    for a, b in zip(edges[:-1], edges[1:]):
        m = (RR >= a) & (RR < b) & np.isfinite(D)
        if m.sum() >= 8:
            v = D[m]; md = np.median(v); sig[m] = 1.4826 * np.median(np.abs(v - md))
    far = np.nanmedian(sig[(RR > 1.5) & (RR < 3.0)]); return np.maximum(sig, far), far

def analyse(S, M):
    ok = np.isfinite(S); a = np.nansum(S[FITR & ok] * M[FITR & ok]) / np.sum(M[FITR & ok] ** 2); R = S - a * M
    D = nanconv(R, M[::-1, ::-1]) / np.sum(M ** 2) / max(a, 1e-9); sig, far = radial_noise(D); SN = D / sig; SNs = np.where(SEARCH & np.isfinite(SN), SN, -np.inf); j = np.unravel_index(np.argmax(SNs), SN.shape)
    return dict(a=a, sn1=float(SN[j]), sep=float(RR[j]), dE=float(-gx[j] * PIX), dN=float(gy[j] * PIX), fr=float(D[j]), far=float(far), jy=int(j[0]), jx=int(j[1])), R, D, SN

def bank(M):
    """single-PSF models shifted on a 0.25-px grid (+-3 px), core pixels only"""
    return np.array([ndimage.shift(M[NH - WB - 4:NH + WB + 5, NH - WB - 4:NH + WB + 5], s, order=1)[4:-4, 4:-4][CORE] for s in SHG])
def fitpos(I, e):
    """best single-PSF fit with free position: amplitude, shift (dy, dx), chi2 over the r < 0.3" core, number of pixels"""
    v = I[win][CORE]; ok = np.isfinite(v)
    if ok.sum() < 0.8 * len(v): return np.nan, 0.0, 0.0, np.nan, 0
    B = e["bank"][:, ok]; vv = v[ok]; mm = (B * B).sum(1); amp = np.maximum(B @ vv / mm, 0); chi = (vv * vv).sum() - 2 * amp * (B @ vv) + amp * amp * mm; j = int(np.argmin(chi))
    return float(amp[j]), SHG[j][0], SHG[j][1], float(chi[j] / e["so"] ** 2), int(ok.sum())

def register(imgs, E):
    """per-exposure free-position fits; exposures with S/N >= 7 are shifted individually, the rest by the median shift. returns shifted images, fits"""
    fits = [fitpos(I, e) for I, e in zip(imgs, E)]; sn = np.array([f[0] / e["Ferr"] if np.isfinite(f[0]) else 0 for f, e in zip(fits, E)]); good = sn >= 7
    md = (float(np.median([f[1] for f, g in zip(fits, good) if g])), float(np.median([f[2] for f, g in zip(fits, good) if g]))) if good.any() else (0.0, 0.0)
    sh = [(f[1], f[2]) if g else md for f, g in zip(fits, good)]
    return [fshift(I, -s[0], -s[1]) if (s[0] != 0 or s[1] != 0) else I for I, s in zip(imgs, sh)], fits, sh, good

NOCLIP = RR < 0.25
def stack(imgs, E):
    """weighted mean of the unit-primary images with per-pixel rejection of samples more than 3 sigma from the per-pixel median (static sources
    crossing the field occupy a given pixel of the moving frame in one or two exposures only); no rejection inside r < 0.25 arcsec"""
    X = np.array([a / e["Ff"] for a, e in zip(imgs, E)]); sg = np.array([e["so"] / e["Ff"] for e in E])[:, None, None]; w = 1.0 / sg ** 2 * np.ones_like(X); ok = np.isfinite(X)
    if len(E) >= 5:
        med = np.nanmedian(X, axis=0); ok &= (np.abs(X - med) < 3.0 * sg + 0.5 * np.abs(med)) | NOCLIP[None]          # the 0.5|median| term keeps a source whose flux ratio to the primary varies with filter
    num = np.where(ok, w * X, 0).sum(0); den = np.where(ok, w, 0).sum(0)
    return np.where(den > 0.5 * den.max(), num / np.maximum(den, 1e-30), np.nan)
def static_veto(imgs, E, M, a):
    """Fixed-source test from the drift between filters. Each filter is one short block in time, so a fixed source sits at a different place in
    the moving frame in each filter, displaced by minus the target's motion. For every filter the primary-subtracted mean image is matched-filtered
    (S/N map, negative values set to 0). A_m = sqrt(sum over filters of S/N^2) at the same moving-frame pixel (co-moving hypothesis, no assumption
    on colour); A_s = the same sum after shifting each filter's map back by the target's displacement from the weighted mean time (fixed-sky
    hypothesis). Returns A_m, the running maximum V of A_s (disk of the drift radius + 0.11", and wider boxes with reduced weight for bright or
    extended sources), the drift radius (arcsec), and A_s."""
    t = np.array([e["r"].t_h for e in E]); ww = np.array([e["w"] * e["Ff"] for e in E]); tm = float(np.sum(ww * t) / ww.sum()); r0 = E[0]["r"]; rv = float(np.hypot(r0.rateE, r0.rateN) * np.abs(t - tm).max())
    if rv < 0.15 or rv > 1.2: return None, None, rv, None          # too little drift to tell, or so much that a fixed source crosses the field and is rejected per pixel
    Lm = np.zeros((N, N)); Ls = np.zeros((N, N))
    for f in sorted(set(e["r"].filt for e in E)):
        ii = [i for i, e in enumerate(E) if e["r"].filt == f]; X = np.array([imgs[i] - a * E[i]["Ff"] * E[i]["M"] for i in ii]); w = np.array([1.0 / E[i]["so"] ** 2 for i in ii])[:, None, None]; fin = np.isfinite(X)
        den = np.where(fin, w, 0).sum(0); I = np.where(den > 0, np.where(fin, w * X, 0).sum(0) / np.maximum(den, 1e-30), np.nan); Mf = np.mean([E[i]["M"] for i in ii], axis=0)
        D = nanconv(I, Mf[::-1, ::-1]); v = D[OUTER & np.isfinite(I)]; sg = 1.4826 * np.median(np.abs(v - np.median(v))) if len(v) > 50 else np.inf; SNf = np.clip(D / sg, 0, None); tf = float(np.mean(t[ii]))
        Lm += SNf ** 2; Ls += ndimage.shift(SNf, (r0.rateN * (tf - tm) / PIX, -r0.rateE * (tf - tm) / PIX), order=1, mode="constant", cval=0.0) ** 2
    Am = np.sqrt(Lm); As = np.sqrt(Ls); k = int(np.ceil((rv + 0.11) / PIX)); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; V = ndimage.maximum_filter(As, footprint=np.hypot(yy, xx) <= k)
    for extra in (0.25, 0.5, 0.8, 1.2):                    # bright or extended fixed sources veto a wider area: the running maximum over a box of half-width (drift radius + extra), scaled by exp(-extra / 0.35 arcsec)
        V = np.maximum(V, np.exp(-extra / 0.35) * ndimage.maximum_filter(As, size=2 * (k + int(round(extra / PIX))) + 1))
    return Am, V, rv, As
VETO = 1.0; CMIN = 0.6; APK = (np.hypot(*np.mgrid[-5:6, -5:6]) * PIX <= 0.25).astype(float)
def detect(imgs, E, M=None):
    """moving-frame stack and detection map; statistic 1 = highest S/N at 0.15-3 arcsec among pixels not vetoed by the static-frame test"""
    M = model(E) if M is None else M; res, R, D, SN = analyse(stack(imgs, E), M); Am, V, rv, SNs = static_veto(imgs, E, M, res["a"]); res["sn1_raw"] = res["sn1"]; res["rv"] = rv
    # point-source test: PSF-matched flux over the flux in a 0.25 arcsec aperture (corrected by the model's own ratio); an extended source has a low value
    ee = float((fftconvolve(M, APK, mode="same"))[NH, NH]); conc = D * res["a"] * ee / np.maximum(nanconv(R, APK), 1e-12); pointlike = (conc >= CMIN) | (SN < 3.0)
    if V is None:
        ok = SEARCH & np.isfinite(SN) & pointlike; res["rmax"] = 3.0; res["frac_vetoed"] = 0.0; res["sns_at"] = np.nan
        if ok.any():
            SNv = np.where(ok, SN, -np.inf); j = np.unravel_index(np.argmax(SNv), SN.shape); res.update(sn1=float(SNv[j]), sep=float(RR[j]), dE=float(-gx[j] * PIX), dN=float(gy[j] * PIX), fr=float(D[j]), jy=int(j[0]), jx=int(j[1]))
        else: res["sn1"] = 0.0
        SN = np.where(ok | ~SEARCH, SN, np.nan)
    else:
        srch = SEARCH & (RR <= 3.3 - rv - 0.15)                                      # a fixed source must have its static-frame position inside the cut-out to be recognised
        ok = srch & np.isfinite(SN) & (Am >= VETO * V) & pointlike; res["frac_vetoed"] = float((VETO * V[srch] > 6.0).mean()); res["sns_at"] = np.nan; res["rmax"] = float(min(3.0, 3.3 - rv - 0.15))
        if ok.any():
            SNv = np.where(ok, SN, -np.inf); j = np.unravel_index(np.argmax(SNv), SN.shape)
            res.update(sn1=float(SNv[j]), sep=float(RR[j]), dE=float(-gx[j] * PIX), dN=float(gy[j] * PIX), fr=float(D[j]), jy=int(j[0]), jx=int(j[1]), sns_at=float(V[j]))
        else: res["sn1"] = 0.0
        SN = np.where(ok | ~srch, SN, np.nan)
    return res, R, D, SN, SNs
def model(E): return sum(e["w"] * e["Ff"] * e["M"] for e in E) / sum(e["w"] * e["Ff"] for e in E)
def qstat(fits):
    """mean chi-square per pixel of the single-PSF fits after dropping the worst 15% of exposures (at least one when there are 5 or more): an exposure in which
    a static source sits under the target, or under a blank of a fake, would otherwise dominate"""
    c = np.array([f[3] for f in fits], float); n = np.array([f[4] for f in fits], float); ok = np.isfinite(c) & (n > 0)
    if not ok.any(): return np.nan
    q = np.sort(c[ok] / n[ok]); k = int(np.ceil(0.15 * len(q))) if len(q) >= 5 else 0; return float(q[:len(q) - k].mean())

_npz = {}
def load(name, d="cut"):
    k = d + "/" + name
    if k not in _npz:
        if len(_npz) > 60: _npz.clear()
        f = "%s/%s/%s.npz" % (W, d, name); _npz[k] = dict(np.load(f, allow_pickle=False)) if os.path.exists(f) else None
    return _npz[k]

def templates(sid, r):
    """static-sky template images (object position and the displaced blanks) from other dates, same filter: dict ident-suffix -> mean image"""
    g = TTg.get("%s@%s" % (sid, r.exp)); out = {}
    if g is None: return out
    acc = {}
    for t in g.itertuples():
        z = load(t.name, "cut_tmpl")
        if z is None: continue
        J = np.array([[t.Jxe, t.Jye], [t.Jxn, t.Jyn]])
        for i in np.where(z["sid"] == t.sid)[0]:
            im, sd = prep(z["cut"][i], z["dq"][i])
            if im is None: continue
            key = "" if z["kind"][i] == 0 else str(z["ident"][i]).split("|")[-1]; acc.setdefault(key, []).append(resample(im, J, z["x"][i] - z["x0"][i], z["y"][i] - z["y0"][i]))
    for k, v in acc.items():
        if len(v) >= 2:
            a = np.array(v); out[k] = np.where(np.isfinite(a).sum(0) >= 2, np.nanmedian(a, axis=0) if len(v) >= 3 else np.nanmean(a, axis=0), np.nan)
    return out

def build(sid):
    g = T[T.sid == sid].sort_values("mjd"); E = []
    for r in g.itertuples():
        z = load(r.name)
        if z is None: continue
        i = np.where((z["kind"] == 0) & (z["sid"] == sid))[0]
        if not len(i): continue
        i = i[0]; J = np.array([[r.Jxe, r.Jye], [r.Jxn, r.Jyn]]); im, sd = prep(z["cut"][i], z["dq"][i])
        if im is None or not np.isfinite(im[H - 2:H + 3, H - 2:H + 3]).all(): continue
        O = resample(im, J, r.x - z["x0"][i], r.y - z["y0"][i]); tm = templates(sid, r) if str(r.prog) == "1049" else {}
        hast = "" in tm
        if hast: O = O - tm[""]
        P = []; PN = []; st = np.where(z["kind"] == 1)[0]
        for s in st[np.argsort(-z["flux"][st])]:
            sim, ssd = prep(z["cut"][s], z["dq"][s])
            if sim is None or not np.isfinite(sim[H - 3:H + 4, H - 3:H + 4]).all(): continue
            p = resample(sim, J, z["x"][s] - z["x0"][s], z["y"][s] - z["y0"][s]); f = np.nansum(p[RR < 0.6])
            if not np.isfinite(f) or f <= 0: continue
            p = p / f
            if np.nanmax(np.where(RR > 0.5, p, 0)) > 0.03 * np.nanmax(p): continue                  # neighbour or defect within 3"
            P.append(np.nan_to_num(p)); PN.append((np.nan_to_num(sim) / f, z["x"][s] - z["x0"][s], z["y"][s] - z["y0"][s]))   # native cut-out for unit total flux (resample conserves flux)
        if len(P) < 2: continue
        Bk = {}
        for b in np.where((z["kind"] == 2) & (z["sid"] == sid))[0]:
            bim, bsd = prep(z["cut"][b], z["dq"][b])
            if bim is None: continue
            bb = resample(bim, J, z["x"][b] - z["x0"][b], z["y"][b] - z["y0"][b]); key = str(z["ident"][b]).split("|")[-1]
            if str(r.prog) == "1049":
                if key not in tm: continue
                bb = bb - tm[key]
            Bk[key] = bb
        K = trail_kernel(r.rateE, r.rateN, np.hypot(r.rateE, r.rateN) * r.exptime / 3600.0); A = P[0::2]; Bs = P[1::2]
        Mk = fftconvolve(np.median(A, axis=0) if len(A) >= 3 else np.mean(A, axis=0), K, mode="same"); Mk /= Mk[RR < 0.6].sum()
        Bt = [fftconvolve(p, K, mode="same") for p in Bs]; Bt = [p / p[RR < 0.6].sum() for p in Bt]
        v = O[(RR > 1.5) & (RR < 3.2)]; v = v[np.isfinite(v)]; so = 1.4826 * np.median(np.abs(v - np.median(v)))
        e = dict(r=r, O=O, M=Mk, P0=(np.median(A, axis=0) if len(A) >= 3 else np.mean(A, axis=0)), B=Bt, BN=PN[1::2], J=J, kap=KAP / r.exptime * PSC.get((str(r.prog), int(r.det), r.filt), 150.0), blank=Bk, so=so, nstar=len(P), tmpl=hast); e["bank"] = bank(Mk); e["Ferr"] = so / np.sqrt(np.sum(Mk[FITR] ** 2)); E.append(e)
    return E

def one(sid, rng):
    E = build(sid)
    if len(E) < 3: return None
    f0 = [fitpos(e["O"], e) for e in E]; filt = {}
    for f in sorted(set(e["r"].filt for e in E)):
        ii = [i for i, e in enumerate(E) if e["r"].filt == f and np.isfinite(f0[i][0])]
        if not ii: continue
        w = np.array([1 / E[i]["Ferr"] ** 2 for i in ii]); filt[f] = (float(np.sum(w * np.array([f0[i][0] for i in ii])) / w.sum()), float(1 / np.sqrt(w.sum())), len(ii))
    E = [e for i, e in enumerate(E) if e["r"].filt in filt and filt[e["r"].filt][0] > 3 * filt[e["r"].filt][1] and np.isfinite(f0[i][0])]
    if len(E) < 3: return None
    for e in E: e["Ff"] = filt[e["r"].filt][0]; e["w"] = e["Ff"] / e["so"] ** 2
    imgs, fits, sh, good = register([e["O"] for e in E], E); S = stack(imgs, E); M = model(E); res, R, D, SN, SNs = detect(imgs, E, M); Q = qstat(fits)
    tm = np.array([e["r"].t_h for e in E]); rate = np.hypot(E[0]["r"].rateE, E[0]["r"].rateN); order = np.argsort(tm); i1 = list(order[:len(E) // 2]); i2 = list(order[len(E) // 2:])
    move = rate * (tm[i2].mean() - tm[i1].mean()); halfmode = "time"
    if move < 1.0:
        fs = sorted(set(e["r"].filt for e in E))
        if len(fs) >= 2: i1 = [i for i, e in enumerate(E) if e["r"].filt in fs[:len(fs) // 2]]; i2 = [i for i, e in enumerate(E) if e["r"].filt in fs[len(fs) // 2:]]; halfmode = "filter"
        else: i1 = list(range(0, len(E), 2)); i2 = list(range(1, len(E), 2)); halfmode = "alternate"
    hres = []
    for ii in (i1, i2):
        r_, R_, D_, SN_ = analyse(stack([imgs[i] for i in ii], [E[i] for i in ii]), model([E[i] for i in ii])); y0, x0 = res["jy"], res["jx"]; sub = np.nan_to_num(SN_[y0 - 2:y0 + 3, x0 - 2:x0 + 3], nan=-9.0); j = np.unravel_index(np.argmax(sub), sub.shape)
        hres.append(dict(sn=float(sub[j]), fr=float(D_[y0 - 2 + j[0], x0 - 2 + j[1]]), Q=qstat([fits[i] for i in ii]), n=len(ii), SN=SN_))
    # fake singles: star (set B) scaled to the target's flux, displaced like the target's own registration offsets, plus a displaced blank
    offs = [s for s, g in zip(sh, good) if g] or [(0.0, 0.0)]; fk = []
    keys = sorted(set(k for e in E for k in e["blank"])); keys = [k for k in keys if sum(k in e["blank"] for e in E) >= max(0.7 * len(E), 3)]
    for i in range(NF if keys else 0):
        key = keys[i % len(keys)]; idx = [j for j, e in enumerate(E) if key in e["blank"]]; Eb = [E[j] for j in idx]; fi = []          # one displaced position per fake, the same in every exposure
        for e in Eb:
            j = rng.integers(len(e["B"])); c = e["B"][j]; o = offs[rng.integers(len(offs))]; nat, fx, fy = e["BN"][j]
            pn = resample(rng.normal(0, 1, nat.shape) * np.sqrt(e["kap"] * np.maximum(e["Ff"] * nat, 0)), e["J"], fx, fy)          # photon noise of the fake source itself
            fi.append(e["Ff"] * ndimage.shift(c, o, order=1) + np.nan_to_num(pn) + e["blank"][key])
        fim, ffits, _, _ = register(fi, Eb); r_, _, _, _, _ = detect(fim, Eb)
        q1 = qstat([ffits[k] for k, j in enumerate(idx) if j in i1]); q2 = qstat([ffits[k] for k, j in enumerate(idx) if j in i2])
        fk.append(dict(sid=sid, i=i, key=key, nexp=len(Eb), sn1=r_["sn1"], sn1_raw=r_["sn1_raw"], sep=r_["sep"], fr=r_["fr"], Q=qstat(ffits), a=r_["a"], Qh1=q1, Qh2=q2, frac_vetoed=r_["frac_vetoed"]))
    inj = []
    if fk:
        for k in SEPS:
            for dm in DMS:
                for pa in PAS[::2]:
                    oy = int(round(k * np.cos(np.radians(pa)))); ox = int(round(-k * np.sin(np.radians(pa)))); f = 10 ** (-0.4 * dm)
                    ii = [I + f * e["Ff"] * shift_int(e["B"][rng.integers(len(e["B"]))], oy, ox) for I, e in zip(imgs, E)]
                    r_, _, _, SNi, _ = detect(ii, E, M); sub = SNi[NH + oy - 2:NH + oy + 3, NH + ox - 2:NH + ox + 3]; v = np.nanmax(sub) if np.isfinite(sub).any() else -9.0           # vetoed pixels are NaN
                    inj.append(dict(sid=sid, kind="wide", sep=round(np.hypot(oy, ox) * PIX, 3), k=k, dm=dm, pa=pa, sn_at=float(v), sn1=r_["sn1"], Q=np.nan))
        for k in CLOSE:
            for dm in DMS:
                for pa in PAS[::2]:
                    oy = int(round(k * np.cos(np.radians(pa)))); ox = int(round(-k * np.sin(np.radians(pa)))); f = 10 ** (-0.4 * dm)
                    ii = [e["O"] + f * e["Ff"] * shift_int(e["B"][rng.integers(len(e["B"]))], oy, ox) for e in E]                    # unregistered images: the fit has free position
                    inj.append(dict(sid=sid, kind="close", sep=round(np.hypot(oy, ox) * PIX, 3), k=k, dm=dm, pa=pa, sn_at=np.nan, sn1=np.nan, Q=qstat([fitpos(I, e) for I, e in zip(ii, E)])))
    r0 = E[0]["r"]
    out = dict(sid=sid, stare=r0.stare, nexp=len(E), ntmpl=sum(e["tmpl"] for e in E), filts="|".join("%s:%d" % (f, filt[f][2]) for f in filt), flux=";".join("%s:%.0f" % (f, filt[f][0]) for f in filt),
               flux_sn=";".join("%s:%.1f" % (f, filt[f][0] / filt[f][1]) for f in filt), mag_med=r0.mag_med, rate=rate, trail_arcsec=rate * np.median([e["r"].exptime for e in E]) / 3600.0, span_h=tm.max() - tm.min(),
               snr_stack=1.0 / res["far"], a=res["a"], sn1_raw=res["sn1_raw"], drift_radius=res["rv"], rmax=res["rmax"], frac_vetoed=res["frac_vetoed"], sns_at=res["sns_at"], sn1=res["sn1"], sep=res["sep"], dE=res["dE"], dN=res["dN"], fr=res["fr"], Q=Q, halfmode=halfmode, move_between_halves=move,
               h1_sn=hres[0]["sn"], h2_sn=hres[1]["sn"], h1_fr=hres[0]["fr"], h2_fr=hres[1]["fr"], h1_Q=hres[0]["Q"], h2_Q=hres[1]["Q"], n_reg=int(good.sum()),
               reg_rms_arcsec=float(np.std([np.hypot(*s) for s in offs]) * PIX), nstar_med=np.median([e["nstar"] for e in E]),
               fake_sn1_med=np.median([f["sn1"] for f in fk]) if fk else np.nan, fake_sn1_max=max([f["sn1"] for f in fk]) if fk else np.nan, fake_Q_med=np.median([f["Q"] for f in fk]) if fk else np.nan,
               fake_Q_max=max([f["Q"] for f in fk]) if fk else np.nan, nfake=len(fk))
    np.savez_compressed("%s/%s.npz" % (OUT, sid), S=S.astype(np.float32), M=M.astype(np.float32), R=R.astype(np.float32), SN=SN.astype(np.float32), D=D.astype(np.float32), SN1=hres[0]["SN"].astype(np.float32), SN2=hres[1]["SN"].astype(np.float32), SNs=(SNs if SNs is not None else np.full_like(SN, np.nan)).astype(np.float32))
    return out, fk, inj

rng = np.random.default_rng(20261211 + pi); SUM = []; FK = []; INJ = []
for n, sid in enumerate(sids):
    try: o = one(sid, rng)
    except Exception as ex:
        import traceback; print(sid, "ERROR", repr(ex)[:200], flush=True); traceback.print_exc(); continue
    if o is None: print(sid, "skipped (too few usable exposures)", flush=True); continue
    SUM.append(o[0]); FK += o[1]; INJ += o[2]; s = o[0]
    print("%s nexp %d (tmpl %d) S/N %.0f sn1 %.1f (raw %.1f, vetoed %.0f%%) at %.2f\" fr %.3f | halves %.1f %.1f | Q %.2f (fake med %.2f max %.2f) fake sn1 med %.1f max %.1f" % (sid, s["nexp"], s["ntmpl"], s["snr_stack"], s["sn1"], s["sn1_raw"], 100 * s["frac_vetoed"], s["sep"], s["fr"], s["h1_sn"], s["h2_sn"], s["Q"], s["fake_Q_med"], s["fake_Q_max"], s["fake_sn1_med"], s["fake_sn1_max"]), flush=True)
    if n % 10 == 9 or n == len(sids) - 1:
        tag = "%d_%d" % (pi, pn); pd.DataFrame(SUM).to_csv("%s/summary_%s.csv" % (OUT, tag), index=False); pd.DataFrame(FK).to_csv("%s/fakes_%s.csv" % (OUT, tag), index=False); pd.DataFrame(INJ).to_csv("%s/inject_%s.csv" % (OUT, tag), index=False)
