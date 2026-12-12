"""Task 8 (optional item 4): prism spectrum of the known transient H-F (268.437769, +64.894942; first detected 2026-11-28) from the
Level-2 prism cal images in the public bucket (fetched by spec_hf_fetch.py), detector WFI05.
Data: program 1042, two pointings (P1: undispersed pixel 3105,2554; P2: 3126,426), each observed with the prism (298 s) at the SAME
      pixel and roll on 2026-11-15, 11-18 (before) and 11-30, 12-06 (after)  ->  dispersed-image DIFFERENCE (after - mean before),
      which removes the host galaxy, every other trace and all fixed pattern.
      program 1028, 2026-11-29, 2 x 6 x 601 s at a different roll (no template): transient + host blend only.
Steps: (1) trace/wavelength registration of each stack from field stars (L4 F146 catalogue of the same field through the prism WCS):
           cross-dispersion offset dx(x,y) and red cut-off offset y_red(x,y), linear in detector position; flux scale A from the
           ratio of the prism f_nu averaged over 0.95-1.75 um to the F146 catalogue flux (approximate: F146 extends to 2.0 um);
       (2) Gaussian-weighted (sigma 1.4 px) extraction on the rectified difference images; errors from the same extraction at 300
           random positions of the same difference image; (3) the 1028 blend with errors from catalogue-blank positions.
No flat field is applied (the L2 prism cals have flat_field SKIPPED); it cancels to first order in the difference.
Outputs: work/transients2/spec/hf/hf_prism_spectra.csv, hf_prism_summary.txt, fig_hf_prism.png, fig_hf_prism_2d.png"""
import os, sys, json, numpy as np, pandas as pd, asdf, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W = L.W + "/hf"; RA, DEC = 268.437769, 64.894942; HALF = 20; OFF = np.arange(-HALF, HALF + 1); PITCH = 0.978; LOG = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)
H = pd.read_csv(W + "/hf_exposures.csv"); H["date"] = H.start.str[:10]
wl, S = L.sensitivity(5)
cat = pd.read_parquet(W + "/cat/f146_cat.parquet"); cat = cat[np.isfinite(cat.ra) & np.isfinite(cat.kron_flux) & (cat.kron_flux > 0)].copy(); cat["ab"] = 31.4 - 2.5 * np.log10(cat.kron_flux)
def load(e):
    a = np.load("%s/img/%s.npy" % (W, e)).astype(np.float64); return a - np.nanmedian(a)
def wcs_of(exp):
    f = "%s/cat/%s_wcs.asdf" % (W, exp)
    if not os.path.exists(f):
        import requests; r = requests.get("https://stpubdata.s3.amazonaws.com/roman/public/%s/L2/%s_wcs.asdf" % (exp[2:6], exp), headers={"User-Agent": "python-requests"}, timeout=120); r.raise_for_status(); open(f, "wb").write(r.content)
    return asdf.open(f)["roman"]["wcs_l2"]

def rect(img, x, y, tm):
    return L.rectify(img, x, y, dict(y_blue=tm["y_red"] + 194 * PITCH, pitch=PITCH, dx0=tm["dx0"], dx1=tm["dx1"]), half=HALF)
def ext(img, x, y, tm, sg=1.4, left=False, hi=4.2):
    """left: False = sky from the median of both side bands (|off| >= 9); True = left band only (off <= -7);
    "lin" = straight line through the medians of the left band (off <= -7) and of the far right band (off >= 16), per sample"""
    r2 = rect(img, x, y, tm)
    if left == "lin":
        ml = np.nanmedian(r2[:, OFF <= -7], axis=1); mr = np.nanmedian(r2[:, OFF >= 16], axis=1); xl = OFF[OFF <= -7].mean(); xr = OFF[OFF >= 16].mean()
        d = r2 - (ml[:, None] + (mr - ml)[:, None] * (OFF[None] - xl) / (xr - xl)); sky = ml
    else:
        side = (OFF <= -7) if left else (np.abs(OFF) >= 9); sky = np.nanmedian(r2[:, side], axis=1); d = r2 - sky[:, None]
    P = np.exp(-0.5 * (OFF / sg) ** 2) / (sg * np.sqrt(2 * np.pi)); ok = np.isfinite(d) & ((OFF >= -4.2) & (OFF <= hi))[None]
    num = np.where(ok, d * P, 0).sum(1); den = np.where(ok, P * P, 0).sum(1); cov = np.where(ok, P, 0).sum(1); a = num / np.maximum(den, 1e-9); a[cov < (0.7 if hi > 4 else 0.45)] = np.nan
    return a, d
def rsig(a, axis=0): return 1.4826 * np.nanmedian(np.abs(a - np.nanmedian(a, axis=axis, keepdims=True)), axis=axis)
def binned(a, nb):
    n = (195 // nb) * nb; return np.nanmean(a[..., :n].reshape(a.shape[:-1] + (n // nb, nb)), axis=-1)

def calibrate(tag, img, w, dxg):
    """field model of the trace from stars: returns dict(dx0_field, y_red_field, dx1, A) and the catalogue pixel table"""
    x, y = w.invert(cat.ra.values, cat.dec.values); c = cat.assign(x=x, y=y); c = c[np.isfinite(c.x) & (c.x > 0) & (c.x < 4088) & (c.y > 0) & (c.y < 4088)]
    st = c[(~c.is_extended) & (c.ab > 16.3) & (c.ab < 19.8) & (c.x > 150) & (c.x < 3940) & (c.y > 130) & (c.y < 3900)]; rows = []
    for r in st.itertuples():
        nb = c[(c.ab < r.ab + 2.5) & (np.abs(c.x - r.x) < 28) & (np.abs(c.y - r.y) < 260)]
        if len(nb) > 1: continue
        gx = dxg + 17.4 * (r.x - 2044) / 2044; xs = np.arange(int(round(r.x + gx)) - 22, int(round(r.x + gx)) + 23); ys = np.arange(int(round(r.y)) - 150, int(round(r.y)) + 190)
        if xs[0] < 5 or xs[-1] > 4082 or ys[0] < 5 or ys[-1] > 4082: continue
        cut = img[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; offx = xs - (r.x + gx); side = np.abs(offx) >= 14; cut = cut - np.nanmedian(cut[:, side], axis=1)[:, None]; j0 = int(round(r.y)) - ys[0]
        def cen(k0, k1):
            p = np.nansum(cut[k0:k1], axis=0); core = np.abs(offx) <= 13
            if p[core].max() <= 8 * np.nanstd(p[side]): return np.nan
            xc = xs[core][p[core].argmax()]
            for _ in range(8):
                wg = np.exp(-0.5 * ((xs - xc) / 1.5) ** 2) * (p > 0); xc = (wg * p * xs).sum() / (wg * p).sum()
            return xc
        xm = cen(j0 - 80, j0 + 60); xlo = cen(j0 - 90, j0 - 20); xhi = cen(j0 + 0, j0 + 80)
        if not np.isfinite(xm): continue
        dx1 = (xhi - xlo) / 95.0 if np.isfinite(xlo) and np.isfinite(xhi) else 0.0; dx0 = xm - r.x - dx1 * (-10.0)
        xc = r.x + dx0 + dx1 * (ys - r.y); sp = np.array([np.nansum(cut[j][np.abs(xs - xc[j]) <= 4]) for j in range(len(ys))]); sm = np.convolve(np.nan_to_num(sp), np.ones(3) / 3, mode="same")
        kpk = int(np.nanargmax(sm[10:j0 + 20])) + 10; pk = np.median(sm[kpk:kpk + 15]); k = kpk
        while k > 2 and sm[k] > 0.5 * pk: k -= 1
        y_red = ys[k] + (0.5 * pk - sm[k]) / max(sm[k + 1] - sm[k], 1e-9) - r.y
        yi = r.y + y_red + PITCH * (194 - np.arange(195)); a = np.interp(yi, ys, sp); fnu = a * PITCH / np.where(S > 0, S, np.nan) * (wl * 1e-9) ** 2 / L.C * 1e9 * 1e26 * 1e6      # micro-Jy for A = 1
        m = (wl > 950) & (wl < 1750); rows.append(dict(x=r.x, y=r.y, ab=r.ab, dx0=dx0, dx1=dx1, y_red=y_red, A=np.nanmean(fnu[m]) / (r.kron_flux / 1e3), peak=pk))
    T = pd.DataFrame(rows); out = dict(n_stars=len(T), dx1=float(T.dx1.median()))
    M = np.c_[np.ones(len(T)), (T.x - 2044) / 2044, (T.y - 2044) / 2044]
    for k in ("dx0", "y_red", "A"):
        ok = np.ones(len(T), bool)
        for _ in range(5):
            co, *_ = np.linalg.lstsq(M[ok], T[k].values[ok], rcond=None); rr = T[k].values - M @ co; sg = 1.4826 * np.median(np.abs(rr[ok])); ok = np.abs(rr) < 3.5 * max(sg, 1e-6)
        out[k + "_field"] = [float(v) for v in co]; out[k + "_rms"] = float(sg); out[k + "_n"] = int(ok.sum())
    out["A"] = float(T.A.median()); out["A_scatter"] = float(rsig(T.A.values))
    say("  %s: %d isolated stars AB(F146) 16.3-19.8 ; dx0 = %.2f %+.2f u %+.2f v (rms %.2f px, n=%d) ; y_red = %.2f %+.2f u %+.2f v (rms %.2f px, n=%d) ; tilt %.4f ; A = %.3f +- %.3f (star-to-star)" % (
        tag, len(T), *out["dx0_field"], out["dx0_rms"], out["dx0_n"], *out["y_red_field"], out["y_red_rms"], out["y_red_n"], out["dx1"], out["A"], out["A_scatter"]))
    T.to_csv("%s/cal_%s.csv" % (W, tag), index=False); return out, c
def tp(m, x, y):
    u, v = (x - 2044) / 2044, (y - 2044) / 2044; return dict(dx0=m["dx0_field"][0] + m["dx0_field"][1] * u + m["dx0_field"][2] * v, y_red=m["y_red_field"][0] + m["y_red_field"][1] * u + m["y_red_field"][2] * v, dx1=m["dx1"])
def ujy(a, A): return a * PITCH / (A * np.where(S > 0, S, np.nan)) * (wl * 1e-9) ** 2 / L.C * 1e9 * 1e26 * 1e6

say("H-F prism extraction (WFI05). Query/fetch date 2026-12-11. Stage 1: trace registration from field stars")
RES = {}; ALT = {}; rng = np.random.default_rng(3); fig2, ax2 = plt.subplots(1, 6, figsize=(21, 7.5)); kax = 0
# ---------------- program 1042: dispersed differences
for pn, (x0, y0) in (("P1", (3104.9, 2554.4)), ("P2", (3125.9, 425.6))):
    g = H[(H.program == 1042) & (np.abs(H.x - x0) < 1)].sort_values("start"); ims = {r.date: load(r.exposure) for r in g.itertuples()}; w = wcs_of(g.exposure.iloc[-2])
    stack = np.nanmedian(list(ims.values()), axis=0); m, cpix = calibrate("1042_" + pn, stack, w, 59.0); xs, ys = map(float, w.invert(RA, DEC))
    if pn == "P1": MREF = m
    elif m["y_red_rms"] > 1.5 or m["y_red_n"] < 15:
        say("     %s: too few stars for an independent red-edge field fit (rms %.2f px, n=%d) -> the P1 trace model (same detector, same programme) is used, with this pointing's flux scale" % (pn, m["y_red_rms"], m["y_red_n"]))
        m = dict(MREF, A=m["A"])
    t = tp(m, xs, ys)
    say("     H-F undispersed pixel (%.1f, %.1f); trace x %.1f, rows %.1f (1796 nm) .. %.1f (751 nm)" % (xs, ys, xs + t["dx0"], ys + t["y_red"], ys + t["y_red"] + 194 * PITCH))
    pre = np.nanmean([ims[d] for d in ims if d < "2026-11-28"], axis=0)
    for d in [d for d in ims if d > "2026-11-28"]:
        D = ims[d] - pre; a, r2 = ext(D, xs, ys, t, left="lin"); B = []       # baseline sky: line through the left band and the far right band (the host-galaxy residual sits at +3..+14 px)
        for nm_, lf_ in (("both", False), ("left", True)):                    # the two alternative sky treatments, kept to show the systematic
            aa, _ = ext(D, xs, ys, t, left=lf_); ALT.setdefault((nm_, d), []).append(ujy(aa, m["A"]))
        while len(B) < 300:
            xb, yb = rng.uniform(150, 3900), rng.uniform(200, 3800); ab, _ = ext(D, xb, yb, tp(m, xb, yb), left="lin")
            if np.isfinite(ab).mean() > 0.9: B.append(ab)
        B = np.array(B); RES[(pn, d)] = dict(a=a - np.nanmedian(B, axis=0), B=B - np.nanmedian(B, axis=0), A=m["A"], r2=r2)
        # robustness variant: only the half of the profile away from the negative residual next to the trace (offsets -4.2 .. +1 px)
        ah, _ = ext(D, xs, ys, t, left="lin", hi=1.0); Bh = []
        while len(Bh) < 300:
            xb, yb = rng.uniform(150, 3900), rng.uniform(200, 3800); ab, _ = ext(D, xb, yb, tp(m, xb, yb), left="lin", hi=1.0)
            if np.isfinite(ab).mean() > 0.9: Bh.append(ab)
        Bh = np.array(Bh); RES[(pn + "h", d)] = dict(a=ah - np.nanmedian(Bh, axis=0), B=Bh - np.nanmedian(Bh, axis=0), A=m["A"])
        f = ujy(RES[(pn, d)]["a"], m["A"]); e = ujy(rsig(B), m["A"]); mm = (wl > 850) & (wl < 1750)
        say("     %s %s minus pre: finite samples %d/195 ; median f_nu 0.85-1.75 um %.2f micro-Jy ; median per-sample S/N %.1f" % (pn, d, np.isfinite(a).sum(), np.nanmedian(f[mm]), np.nanmedian((f / e)[mm])))
        s_ = np.nanmedian(rsig(B)) / 2.5; ax2[kax].imshow(r2, origin="lower", aspect="auto", cmap="gray_r", vmin=-2 * s_, vmax=5 * s_, extent=[-20.5, 20.5, -0.5, 194.5]); ax2[kax].set_title("1042 %s  %s - pre" % (pn, d), fontsize=9); kax += 1
    a, r2 = ext(pre, xs, ys, t); RES[(pn, "pre")] = dict(a=a, A=m["A"])
# ---------------- program 1028: blend (transient + host), catalogue blanks
for pn, x0 in (("Q1", 1797.4), ("Q2", 1800.6)):
    g = H[(H.program == 1028) & (np.abs(H.x - x0) < 1)].sort_values("start"); stack = np.nanmedian([load(e) for e in g.exposure], axis=0); w = wcs_of(g.exposure.iloc[0])
    m, cpix = calibrate("1028_" + pn, stack, w, 59.0); xs, ys = map(float, w.invert(RA, DEC)); t = tp(m, xs, ys); a, r2 = ext(stack, xs, ys, t); B = []; tries = 0
    xt = cpix.x.values + m["dx0_field"][0] + m["dx0_field"][1] * (cpix.x.values - 2044) / 2044
    while len(B) < 300 and tries < 100000:
        tries += 1; xb, yb = rng.uniform(150, 3900), rng.uniform(200, 3800); tb = tp(m, xb, yb)
        if np.hypot(cpix.x - xb, cpix.y - yb).min() > 250: continue                       # outside the catalogue footprint
        if ((cpix.ab.values < 24.5) & (np.abs(xt - (xb + tb["dx0"])) < 10) & (np.abs(cpix.y.values - yb) < 200)).any() or ((cpix.ab.values < 21.5) & (np.abs(xt - (xb + tb["dx0"])) < 24) & (np.abs(cpix.y.values - yb) < 200)).any(): continue
        ab, _ = ext(stack, xb, yb, tb)
        if np.isfinite(ab).mean() > 0.9: B.append(ab)
    B = np.array(B); RES[(pn, "2026-11-29")] = dict(a=a - np.nanmedian(B, axis=0), B=B - np.nanmedian(B, axis=0), A=m["A"], r2=r2)
    f = ujy(RES[(pn, "2026-11-29")]["a"], m["A"]); e = ujy(rsig(B), m["A"]); mm = (wl > 850) & (wl < 1750)
    say("     %s 2026-11-29 (6 x 601 s, transient + host): H-F pixel (%.1f, %.1f) ; %d catalogue-blank positions ; median f_nu %.2f micro-Jy ; median per-sample S/N %.1f" % (pn, xs, ys, len(B), np.nanmedian(f[mm]), np.nanmedian((f / e)[mm])))
    s_ = np.nanmedian(rsig(B)) / 2.5; ax2[kax].imshow(r2, origin="lower", aspect="auto", cmap="gray_r", vmin=-2 * s_, vmax=8 * s_, extent=[-20.5, 20.5, -0.5, 194.5]); ax2[kax].set_title("1028 %s  2026-11-29 (no template)" % pn, fontsize=9); kax += 1
for a_ in ax2:
    tk = [0, 40, 80, 120, 160, 194]; a_.set_yticks(tk); a_.set_yticklabels(["%.2f" % (wl[t_] / 1e3) for t_ in tk]); a_.set_xlabel("offset from predicted trace (px)")
ax2[0].set_ylabel("wavelength (um)"); fig2.suptitle("H-F: rectified prism cut-outs at the predicted trace (WFI05)", fontsize=10); fig2.savefig(W + "/fig_hf_prism_2d.png", dpi=100, bbox_inches="tight"); plt.close(fig2)

# ---------------- combine and report
def comb(keys):
    f = np.array([ujy(RES[k]["a"], RES[k]["A"]) for k in keys]); n = min(len(RES[k]["B"]) for k in keys); Bf = np.array([ujy(RES[k]["B"][:n], RES[k]["A"]) for k in keys])
    e = np.array([rsig(b) for b in Bf]); wgt = 1 / e ** 2; ok = np.isfinite(f) & np.isfinite(wgt)
    c = np.where(ok, f * wgt, 0).sum(0) / np.maximum(np.where(ok, wgt, 0).sum(0), 1e-30); c[ok.sum(0) == 0] = np.nan
    okb = np.isfinite(Bf); cb = np.where(okb, Bf * wgt[:, None, :], 0).sum(0) / np.maximum(np.where(okb, wgt[:, None, :] * np.ones_like(Bf), 0).sum(0), 1e-30)
    return c, cb
SETS = {"2026-11-30 (difference, 2 x 298 s)": [("P1", "2026-11-30"), ("P2", "2026-11-30")], "2026-12-06 (difference, 2 x 298 s)": [("P1", "2026-12-06"), ("P2", "2026-12-06")],
        "2026-11-30 + 12-06 (difference)": [("P1", "2026-11-30"), ("P2", "2026-11-30"), ("P1", "2026-12-06"), ("P2", "2026-12-06")], "2026-11-29 (1028 blend, 12 x 601 s)": [("Q1", "2026-11-29"), ("Q2", "2026-11-29")],
        "2026-11-30 + 12-06, half aperture away from the residual": [("P1h", "2026-11-30"), ("P2h", "2026-11-30"), ("P1h", "2026-12-06"), ("P2h", "2026-12-06")],
        "2026-11-30 + 12-06, pointing P1 only": [("P1", "2026-11-30"), ("P1", "2026-12-06")], "2026-11-30 + 12-06, pointing P2 only": [("P2", "2026-11-30"), ("P2", "2026-12-06")]}
T = pd.DataFrame(dict(sample=np.arange(195), wl_nm=wl)); NB = 6; wb = binned(wl, NB); mb = (wb > 790) & (wb < 1785)
fig, ax = plt.subplots(3, 1, figsize=(10, 11.5), sharex=True); col = ["C0", "C3", "k", "C2"]; say("\nStage 2: spectra (f_nu, micro-Jy), errors from blank extractions")
for i, (lab, keys) in enumerate(SETS.items()):
    c, cb = comb(keys); e = rsig(cb); tag = ["d1130", "d1206", "dboth", "blend1129", "dboth_half", "dboth_P1", "dboth_P2"][i]; T[tag + "_ujy"] = c; T[tag + "_err"] = e
    fb = binned(c, NB); eb = rsig(binned(cb, NB)); r2s = binned(c, 2) / rsig(binned(cb, 2)); w2 = binned(wl, 2)
    bands = {b: (np.nanmean(c[(wl >= l0) & (wl <= l1)]), rsig(np.nanmean(cb[:, (wl >= l0) & (wl <= l1)], axis=1))) for b, (l0, l1) in dict(f087=(760, 977), f106=(927, 1192), f129=(1131, 1454), f158=(1380, 1774)).items()}
    say("  %s: S/N per resolution element (2 px) median %.1f (0.8-1.0 um %.1f ; 1.0-1.4 um %.1f ; 1.4-1.78 um %.1f) ; band means: %s" % (lab, np.nanmedian(r2s[(w2 > 800) & (w2 < 1780)]), np.nanmedian(r2s[(w2 > 800) & (w2 < 1000)]),
        np.nanmedian(r2s[(w2 > 1000) & (w2 < 1400)]), np.nanmedian(r2s[(w2 > 1400) & (w2 < 1780)]), "  ".join("%s %.2f+-%.2f (AB %.2f)" % (b, v[0], v[1], 23.9 - 2.5 * np.log10(max(v[0], 1e-3))) for b, v in bands.items())))
    if i < 2:
        d_ = lab[:10]; bd = dict(f087=(760, 977), f106=(927, 1192), f129=(1131, 1454), f158=(1380, 1774))
        say("      sky-treatment systematic, band means in micro-Jy (baseline line-fit | both side bands | left band only): " + "  ".join("%s %.2f | %.2f | %.2f" % (b, bands[b][0], *[np.nanmean(np.nanmean(ALT[(k_, d_)], axis=0)[(wl >= l0) & (wl <= l1)]) for k_ in ("both", "left")]) for b, (l0, l1) in bd.items()))
    if i != 3:       # power-law description of the difference spectrum and its adequacy (broad-feature test)
        from scipy.optimize import curve_fit
        ok = mb & np.isfinite(fb) & np.isfinite(eb) & (eb > 0); pl = lambda x, a0, be: a0 * (x / 1200.0) ** be; po, pc = curve_fit(pl, wb[ok], fb[ok], p0=[2, -1], sigma=eb[ok], absolute_sigma=True)
        chi = float((((fb[ok] - pl(wb[ok], *po)) / eb[ok]) ** 2).sum()); rr = (fb[ok] - pl(wb[ok], *po)) / eb[ok]; kmax = int(np.argmax(np.abs(rr)))
        say("      power law f_nu = %.2f (lambda/1.2um)^(%.2f +- %.2f) micro-Jy: chi2 = %.1f for %d bins of %d samples (%d dof) ; largest residual %+.1f sigma at %.0f nm" % (po[0], po[1], np.sqrt(pc[1, 1]), chi, ok.sum(), NB, ok.sum() - 2, rr[kmax], wb[ok][kmax]))
        if i == 2: ax[0].plot(wb[mb] / 1e3, pl(wb[mb], *po), "-", color="0.6", lw=1, label="power law fit to the sum")
    if i == 4: ax[0].errorbar(wb[mb] / 1e3 + 0.006, fb[mb], eb[mb], fmt="s:", ms=3, lw=0.8, color="C1", label=lab)
    if i > 3: continue
    a_ = ax[0] if i < 3 else ax[1]; a_.errorbar(wb[mb] / 1e3 + (i - 1) * 0.003, fb[mb], eb[mb], fmt="o-", ms=3, lw=0.8, color=col[i], label=lab)
    if i >= 2:      # line search on the two deepest spectra
        from scipy.ndimage import median_filter
        def mf(a):
            a = np.atleast_2d(a); cc = np.array([median_filter(np.nan_to_num(x, nan=np.nanmedian(x)), 21, mode="nearest") for x in a]); r = np.nan_to_num(a - cc); wgt = np.where(np.isfinite(e) & (e > 0), 1 / e ** 2, 0); k = np.exp(-0.5 * np.arange(-3, 4) ** 2.0)
            return np.array([np.convolve(x * wgt, k, mode="same") for x in r]) / np.maximum(np.sqrt(np.convolve(wgt, k ** 2, mode="same")), 1e-30)
        Mb = mf(cb); sc = rsig(Mb); Mb = Mb / sc; Mh = mf(c)[0] / sc; good = (wl > 790) & (wl < 1785); mx = np.nanmax(Mb[:, good], axis=1); mn = np.nanmin(Mb[:, good], axis=1); ih = int(np.nanargmax(np.where(good, Mh, -9))); il = int(np.nanargmin(np.where(good, Mh, 9)))
        say("      narrow-feature search (matched filter, 21-sample running median removed): highest peak %+.1f at %.0f nm, deepest trough %+.1f at %.0f nm ; blank maxima median %.1f, 95th %.1f, 99th %.1f ; blank minima 5th %.1f, 1st %.1f" % (
            Mh[ih], wl[ih], Mh[il], wl[il], *np.percentile(mx, [50, 95, 99]), *np.percentile(mn, [5, 1])))
        ax[2].plot(wl[good] / 1e3, Mh[good], color=col[i], lw=0.9, label=lab); ax[2].axhline(np.percentile(mx, 99), color=col[i], ls="--", lw=0.6); ax[2].axhline(np.percentile(mn, 1), color=col[i], ls="--", lw=0.6)
pre = np.nanmean([ujy(RES[(p, "pre")]["a"], RES[(p, "pre")]["A"]) for p in ("P1", "P2")], axis=0); T["pre_hostpos_ujy"] = pre; ax[1].plot(wb[mb] / 1e3, binned(pre, NB)[mb], "s--", ms=3, color="0.5", label="before first detection (11-15, 11-18): light at the transient position, no blank subtraction")
ax[0].axhline(0, color="k", lw=0.5); ax[0].legend(fontsize=8); ax[0].set_ylabel("f_nu (micro-Jy)"); ax[0].set_title("H-F: Roman prism, dispersed-image difference (after - before first detection), WFI05, bins of %d samples" % NB, fontsize=10)
ax[1].legend(fontsize=8); ax[1].set_ylabel("f_nu (micro-Jy)"); ax[1].set_title("transient + host, program 1028 (different roll, no template)", fontsize=10); ax[2].legend(fontsize=8); ax[2].set_ylabel("narrow-feature matched-filter S/N"); ax[2].set_xlabel("wavelength (um); dashed: 1st/99th percentile of blank extrema")
fig.savefig(W + "/fig_hf_prism.png", dpi=110, bbox_inches="tight"); T.to_csv(W + "/hf_prism_spectra.csv", index=False); open(W + "/hf_prism_summary.txt", "w").write("\n".join(LOG) + "\n")
