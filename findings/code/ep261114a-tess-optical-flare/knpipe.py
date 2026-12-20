# Kilonova / fast-transient search in TESScut 15x15 cutouts around nearby galaxies.
# Whole-galaxy pixel search (every 2x2 box within 4.5 px of the galaxy centre), systematics
# regression against off-galaxy ring + pointing, multi-bin depth, matched filter, controls.
import numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings("ignore")

ZP = 20.44            # TESS mag zero point (15000 e/s at T=10)
PSF_SIG = 0.8         # Gaussian approx of TESS PSF in px (FWHM ~1.9 px ~ 40")
BOX_FRAC = 0.62       # fraction of such a PSF in a 2x2 box centred on it
BINS_H = [0, 1, 2, 6, 12]   # 0 = native cadence
SEARCH_R = 4.5        # px from galaxy centre searched
CTRL_R = 6.0          # boxes farther than this are off-galaxy controls
NPCA = 4              # outer-pixel PCA modes used as scattered-light regressors


def kn_dmag(tt):
    """AT2017gfo-like light curve in the TESS (i/z-ish) band, mag relative to peak.
    Rise ~0.5 d (linear in flux), peak to 1 d, then ~0.7 mag/d to day 3, then ~0.4 mag/d."""
    tt = np.asarray(tt, float)
    d = np.full(tt.shape, np.inf)
    r = (tt > 0) & (tt < 0.5)
    d[r] = -2.5 * np.log10(np.clip(tt[r] / 0.5, 1e-6, None))
    d[(tt >= 0.5) & (tt <= 1.0)] = 0.0
    m = (tt > 1.0) & (tt <= 3.0); d[m] = 0.7 * (tt[m] - 1.0)
    m = tt > 3.0; d[m] = 1.4 + 0.4 * (tt[m] - 3.0)
    return d


def kn_flux(tt, Mpk, dist_mpc):
    mpk = Mpk + 5 * np.log10(dist_mpc * 1e5)
    return 10 ** (-0.4 * (mpk + kn_dmag(tt) - ZP))


def load(path):
    with fits.open(path, memmap=False) as h:
        d = h[1].data; hd = h[1].header; ph = h[0].header
        t = np.array(d["TIME"], float); F = np.array(d["FLUX"], float)
        q = np.array(d["QUALITY"]); B = np.array(d["FLUX_BKG"], float)
        w = WCS(h[2].header)
        meta = dict(sector=int(ph.get("SECTOR", -1)), camera=int(ph.get("CAMERA", -1)), ccd=int(ph.get("CCD", -1)))
    good = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2)) & (np.nansum(np.abs(F), axis=(1, 2)) > 0)
    return t[good], F[good], np.nansum(B[good], axis=(1, 2)), w, meta


def regress(F, t):
    """Remove reference + scattered light + pointing systematics per pixel."""
    N, ny, nx = F.shape
    ref = np.median(F, axis=0)
    D = F - ref
    yy, xx = np.mgrid[0:ny, 0:nx]
    c = (ny - 1) / 2
    rr = np.hypot(yy - c, xx - c)
    ring = rr >= CTRL_R
    rmed = np.median(D[:, ring], axis=1)
    # pointing jitter estimated ONLY from pixels outside the search region (so a transient on the
    # galaxy cannot leak into the regressors): D ~ -(gx*dx + gy*dy) + c on outer pixels
    gy, gx = np.gradient(ref)
    outer = rr >= 5.5
    A = np.vstack([gx[outer], gy[outer], np.ones(outer.sum())]).T
    sol = np.linalg.pinv(A) @ D[:, outer].T
    dx = -sol[0]; dy = -sol[1]
    dx -= np.median(dx); dy -= np.median(dy)
    tn = (t - t.mean()) / (np.ptp(t) + 1e-9)
    # scattered-light modes: top PCA components of the outer (off-galaxy) pixels
    Do = D[:, outer]; Do = Do - Do.mean(0)
    U, S, Vt = np.linalg.svd(Do / (Do.std(0) + 1e-9), full_matrices=False)
    pcs = U[:, :NPCA] * S[:NPCA]
    X = np.vstack([np.ones(N), rmed, dx, dy, dx * dx, dy * dy, dx * dy, *pcs.T]).T  # no time trend: it absorbed real SN rises (SN 2018fhw test)
    Y = D.reshape(N, -1)
    R = np.empty_like(Y)
    for k in range(Y.shape[1]):
        y = Y[:, k]; m = np.ones(N, bool)
        for _ in range(3):
            b, *_ = np.linalg.lstsq(X[m], y[m], rcond=None)
            res = y - X @ b
            s = 1.4826 * np.median(np.abs(res[m] - np.median(res[m]))) + 1e-9
            m = np.abs(res) < 3 * s
        R[:, k] = res
    return R.reshape(N, ny, nx), ref, rr, dict(rmed=rmed, dx=dx, dy=dy)


def bin_lc(t, f, w_h):
    if w_h == 0:
        return t, f, np.ones_like(f)
    w = w_h / 24.0
    k = np.floor((t - t[0]) / w).astype(int)
    n = np.bincount(k); s = np.bincount(k, f)
    ok = n > 0
    exp = w / np.median(np.diff(t))
    keep = ok & (n >= 0.4 * exp)
    idx = np.nonzero(keep)[0]
    return t[0] + (idx + 0.5) * w, s[idx] / n[idx], n[idx]


def rsig(x):
    return 1.4826 * np.median(np.abs(x - np.median(x))) + 1e-12


def templates():
    tts = np.arange(-1.0, 12.0, 2 / 24.0)
    out = {}
    for tau in (1.0, 2.5, 5.0):   # KN family: 0.5 d rise, e-folding decay tau
        s = np.where(tts < 0, 0, np.where(tts < 0.5, tts / 0.5, np.exp(-(tts - 0.5) / tau)))
        out[f"kn_tau{tau}"] = s
    s = 10 ** (-0.4 * np.where(np.isfinite(kn_dmag(tts)), kn_dmag(tts), 99)); out["at2017gfo"] = s
    # slow SN-like rise (side finds, e.g. early SN light): linear rise over 6 d then flat
    out["sn_rise6"] = np.where(tts < 0, 0, np.clip(tts / 6.0, 0, 1))
    return tts, out


TT, TPL = templates()


def matched_filter(tb, fb, sig):
    """tb uniform-ish 2h bins; returns best SNR, t_peak(=t0+0.75), template, amplitude."""
    w = 2 / 24.0
    k = np.round((tb - tb[0]) / w).astype(int)
    n = k.max() + 1
    y = np.zeros(n); wt = np.zeros(n)
    y[k] = fb; wt[k] = 1 / sig ** 2
    best = (0, None, None, 0)
    for name, s in TPL.items():
        L = len(s); off = 12  # template index of t=0 is 12 (t=-1 d)
        num = np.correlate(np.concatenate([np.zeros(L), y * wt, np.zeros(L)]), s, "valid")
        den = np.correlate(np.concatenate([np.zeros(L), wt, np.zeros(L)]), s * s, "valid")
        with np.errstate(divide="ignore", invalid="ignore"):
            snr = np.where(den > 0, num / np.sqrt(den), 0)
        # need some coverage of the rise+peak: den must be >= 40% of full-template value
        full = np.sum(s * s) / sig ** 2
        valid = den >= (0.12 if name.startswith('sn_') else 0.4) * full
        snr[~valid] = 0
        # empirical normalisation: divide by the robust scatter of the filter output itself,
        # which absorbs red (correlated) noise that a white-noise SNR ignores
        if valid.sum() > 20:
            snr = snr / max(rsig(snr[valid]), 1.0)
        i = int(np.argmax(snr))
        if snr[i] > best[0]:
            start = i - L  # index in y of template start
            t0 = tb[0] + (start + off) * w
            best = (float(snr[i]), t0 + 0.75, name, float(num[i] / den[i]))
    return best


def box_sums(R, cy, cx):
    """All 2x2 boxes: returns list of (box_y, box_x, centre_dist, lc)."""
    N, ny, nx = R.shape
    out = []
    for i in range(ny - 1):
        for j in range(nx - 1):
            bc = np.hypot(i + 0.5 - cy, j + 0.5 - cx)
            out.append((i, j, bc))
    return out


def gaps(t, thr=0.5):
    dt = np.diff(t)
    g = np.nonzero(dt > thr)[0]
    edges = [t[0], t[-1]] + list(t[g]) + list(t[g + 1])
    return np.array(edges)


def process(path, ra, dec, dist, inject=None, keep_lc=False, data=None):
    t, F, bkg, w, meta = data if data is not None else load(path)
    if len(t) < 200:
        return dict(path=path, status="too_few_frames", n=len(t), **meta), []
    ny, nx = F.shape[1:]
    med_img = np.median(F[:: max(1, len(F) // 200)], axis=0)
    if np.median(np.abs(med_img)) < 2.0 or (med_img == 0).mean() > 0.2:
        return dict(path=path, status="off_silicon_or_empty", n=len(t), **meta), []
    cx, cy = w.world_to_pixel_values(ra, dec)
    cx, cy = float(cx), float(cy)
    if inject is not None:
        yy, xx = np.mgrid[0:ny, 0:nx]
        x0, y0 = cx + inject["dx"], cy + inject["dy"]
        psf = np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * PSF_SIG ** 2)); psf /= psf.sum()
        lc = kn_flux(t - inject["t0"], inject["M"], dist)
        F = F + lc[:, None, None] * psf[None]
    R, ref, rr, sysd = regress(F, t)
    edges = gaps(t)
    cad_min = float(np.median(np.diff(t)) * 1440)
    boxes = box_sums(R, cy, cx)
    rows = []
    # per-box light curves and statistics
    for (i, j, bc) in boxes:
        f = R[:, i:i + 2, j:j + 2].sum(axis=(1, 2))
        role = "gal" if bc <= SEARCH_R else ("ctrl" if bc >= CTRL_R else None)
        if role is None:
            continue
        stats = {}
        for wh in BINS_H:
            tb, fb, nb = bin_lc(t, f, wh)
            if len(fb) < 10:
                stats[wh] = (np.nan, np.nan, np.nan, None); continue
            s = rsig(fb)
            z = (fb - np.median(fb)) / s
            iz = int(np.argmax(z))
            stats[wh] = (s, float(z[iz]), float(tb[iz]), (tb, fb))
        tb2, fb2 = stats[2][3]
        mf = matched_filter(tb2, fb2 - np.median(fb2), stats[2][0])
        # generic transient: >=2 consecutive 12h bins >= 4 sigma, or one 12h bin >= 6 sigma
        tb12, fb12 = stats[12][3] if stats[12][3] is not None else (np.array([]), np.array([]))
        gen = 0.0; tgen = np.nan
        if len(fb12) > 3:
            z12 = (fb12 - np.median(fb12)) / stats[12][0]
            pair = np.minimum(z12[:-1], z12[1:])
            gp = float(pair.max()); gs = float(z12.max())
            gen = max(gs, gp * 1.5)   # >=6 means one 12h bin >=6 sigma or two consecutive >=4 sigma
            tgen = float(tb12[np.argmax(z12)])
        rows.append(dict(by=i, bx=j, bc=bc, role=role, mf_snr=mf[0], mf_t=mf[1], mf_tpl=mf[2], mf_amp=mf[3],
                         gen=gen, gen_t=tgen,
                         **{f"sig_{wh}h": stats[wh][0] for wh in BINS_H},
                         **{f"zmax_{wh}h": stats[wh][1] for wh in BINS_H},
                         **{f"tzmax_{wh}h": stats[wh][2] for wh in BINS_H}))
    gal = [r for r in rows if r["role"] == "gal"]
    ctrl = [r for r in rows if r["role"] == "ctrl"]
    # depth: median over galaxy boxes, 5 sigma point source
    summ = dict(path=path, status="ok", n=len(t), cad_min=cad_min, t0=float(t[0]), t1=float(t[-1]),
                cx=cx, cy=cy, core_eps=float(ref[int(round(cy)), int(round(cx))]), **meta)
    for wh in BINS_H:
        s = np.nanmedian([r[f"sig_{wh}h"] for r in gal])
        summ[f"sig_{wh}h"] = float(s)
        summ[f"lim5_{wh}h"] = float(-2.5 * np.log10(5 * s / BOX_FRAC) + ZP) if s > 0 else np.nan
    summ["ctrl_mf_p95"] = float(np.percentile([r["mf_snr"] for r in ctrl], 95)) if ctrl else np.nan
    # triggers
    trig = []
    for r in gal:
        kind = None
        if r["mf_snr"] >= 6:
            kind = "kn_mf"; tp = r["mf_t"]
        elif r["gen"] >= 6:
            kind = "generic"; tp = r["gen_t"]
        if kind:
            trig.append(dict(r, kind=kind, t_peak=tp))
    # cluster triggers in time (1 d), keep the strongest box per cluster
    trig.sort(key=lambda r: -max(r["mf_snr"], r["gen"]))
    kept = []
    for r in trig:
        if all(abs(r["t_peak"] - k["t_peak"]) > 1.0 for k in kept):
            kept.append(r)
    out = []
    for r in kept[:5]:
        tp = r["t_peak"]
        v = dict(r)
        v.update(meta)
        # controls at same time in off-galaxy boxes
        cs = [c["mf_snr"] for c in ctrl if abs(c["mf_t"] - tp) < 0.75] + \
             [c["gen"] for c in ctrl if abs(c["gen_t"] - tp) < 0.75]
        v["ctrl_same_time"] = float(max(cs)) if cs else 0.0
        v["n_ctrl_same_time_ge5"] = int(sum(1 for x in cs if x >= 5))
        v["edge_dist_d"] = float(np.min(np.abs(edges - tp)))
        v["edge_dist_02_d"] = float(np.min(np.abs(gaps(t, 0.2) - tp)))   # v2: also short (>0.2 d) gaps
        ib = np.argmin(np.abs(t - tp))
        v["bkg_z"] = float((bkg[ib] - np.median(bkg)) / rsig(bkg))
        # difference stamp: during [tp-0.4, tp+0.6] minus before [tp-3, tp-1.2]
        dur = (t > tp - 0.4) & (t < tp + 0.6); pre = (t > tp - 3) & (t < tp - 1.2)
        if pre.sum() < 5:
            pre = (t > tp + 6) & (t < tp + 9)
        if dur.sum() >= 3 and pre.sum() >= 5:
            st = R[dur].mean(0) - R[pre].mean(0)
            yy, xx = np.mgrid[0:ny, 0:nx]
            near = np.hypot(yy - (r["by"] + 0.5), xx - (r["bx"] + 0.5)) <= 3
            pk = st[near].max(); tr = st[near].min()
            v["monopole_ratio"] = float(pk / max(abs(tr), 1e-9)) if tr < 0 else 99.0
            iy, ix = np.unravel_index(np.argmax(np.where(near, st, -np.inf)), st.shape)
            v["stamp_peak_px"] = [int(iy), int(ix)]
            v["stamp_peak_off_box"] = float(np.hypot(iy - (r["by"] + 0.5), ix - (r["bx"] + 0.5)))
            # motion: centroid of positive stamp in first vs second half of the event
            h1 = (t > tp - 0.4) & (t < tp + 0.1); h2 = (t >= tp + 0.1) & (t < tp + 0.6)
            cents = []
            for hm in (h1, h2):
                if hm.sum() >= 2:
                    s2 = np.clip(R[hm].mean(0) - R[pre].mean(0), 0, None) * near
                    S = s2.sum() + 1e-9
                    cents.append(((s2 * yy).sum() / S, (s2 * xx).sum() / S))
            v["motion_px"] = float(np.hypot(*(np.subtract(*cents)))) if len(cents) == 2 else np.nan
            # pointing correlation: does the box lc track dx/dy?
            f = R[:, r["by"]:r["by"] + 2, r["bx"]:r["bx"] + 2].sum(axis=(1, 2))
            cc = [abs(np.corrcoef(f[dur | pre], sysd[k][dur | pre])[0, 1]) for k in ("dx", "dy", "rmed")]
            v["sys_corr_max"] = float(np.nanmax(cc))
            # v2 check: duration. Count 1-h bins within [tp-1, tp+2] at >= half the peak 1-h flux;
            # a kilonova (0.5 d rise, days fade) gives many, a single-cadence spike gives <3 (FWHM < 3 h)
            tb1, fb1, _ = bin_lc(t, f, 1)
            wv = (tb1 > tp - 1) & (tb1 < tp + 2)
            if wv.sum() >= 3:
                base = np.median(fb1)
                pk1 = (fb1[wv] - base).max()
                v["n_half_1h"] = int(np.sum((fb1[wv] - base) >= 0.5 * pk1)) if pk1 > 0 else 0
            else:
                v["n_half_1h"] = 0
        amp = r["mf_amp"] if r["kind"] == "kn_mf" else r["zmax_12h"] * r["sig_12h"]
        if amp and amp > 0:
            v["peak_T"] = float(-2.5 * np.log10(amp / BOX_FRAC) + ZP)
            v["peak_M"] = float(v["peak_T"] - 5 * np.log10(dist * 1e5))
        out.append(v)
    if inject is not None:
        # per-bin-size recovery: max z of the 2x2 box nearest the injected source, within the event
        x0, y0 = cx + inject["dx"], cy + inject["dy"]
        by = int(np.clip(np.floor(y0 - 0.5), 0, ny - 2)); bx = int(np.clip(np.floor(x0 - 0.5), 0, nx - 2))
        f = R[:, by:by + 2, bx:bx + 2].sum(axis=(1, 2))
        for wh in BINS_H:
            tb, fb, _ = bin_lc(t, f, wh)
            s = rsig(fb); z = (fb - np.median(fb)) / s
            win = (tb > inject["t0"]) & (tb < inject["t0"] + 3)
            summ[f"inj_z_{wh}h"] = float(z[win].max()) if win.any() else np.nan
        tp = inject["t0"] + 0.75
        # a recovery must match in time (<0.75 d), position (<1.5 px) and brightness (measured peak no more
        # than 1 mag fainter than injected), so chance noise triggers near the injection do not count
        hit = [v for v in out if abs(v["t_peak"] - tp) < 0.75 and np.hypot(v["by"] + 0.5 - y0, v["bx"] + 0.5 - x0) < 1.5
               and v.get("peak_M", 0) < inject["M"] + 1.0]
        summ["inj_detected"] = bool(hit)
        summ["inj_det_kind"] = hit[0]["kind"] if hit else ""
        summ["inj_det_snr"] = float(max(hit[0]["mf_snr"], hit[0]["gen"])) if hit else 0.0
        keepk = ["by", "bx", "bc", "kind", "mf_snr", "gen", "mf_tpl", "t_peak", "ctrl_same_time", "edge_dist_d", "edge_dist_02_d",
                 "bkg_z", "monopole_ratio", "stamp_peak_off_box", "motion_px", "sys_corr_max", "n_half_1h", "peak_M", "sector", "camera"]
        summ["inj_hit"] = {k: (hit[0].get(k).item() if hasattr(hit[0].get(k), "item") else hit[0].get(k)) for k in keepk} if hit else None
        summ["inj_in_data"] = bool(np.any(np.abs(t - tp) < 0.25))
    if keep_lc:
        summ["_R"] = R; summ["_t"] = t
    return summ, out
