"""Task 8 (T03): prism extraction of the T03 + host blend from the program-1062 Level-1 prism exposures, with controls.
usage: spec_t03_extract.py            (reads the rate images made by spec_uncal_rate.py; run spec_t03_cal.py per visit first)
Visits (3 x 303 s each, same pointing as the imaging exposures of the visit; median-combined):
   E2a 2026-10-11 18:37-18:53  WFI01   E2b 2026-10-11 22:01-22:17  WFI10      (T03 present)
   E1a 2026-09-29 03:56-04:12  WFI01   E1b 2026-09-29 06:54-07:10  WFI01      (pre-event: host only)
Geometry fact that drives the design: the host lies 1.31" from T03 almost exactly ALONG the dispersion direction (cross-dispersion
separation 0.5-3.5 px in the four visits, against a cross-dispersion PSF sigma of 1.4 px), so the two traces overlap and cannot be
separated by profile fitting.  The extraction is therefore a single Gaussian-weighted (sigma 2.0 px) extraction centred on the HOST
trace that contains both objects; T03 can only appear as the difference (2026-10-11 minus 2026-09-29) of that blended spectrum.
Method per visit:
  - trace model from stars of the same stack (spec_t03_cal.py): x offset dx0(x,y), red-edge offset y_red(x,y) (linear in detector
    position), pitch (rows per CRDS wavelength sample), flux scale A (observed DN/s over CRDS prediction, measured on stars).
  - stack = median of the 3 exposures, minus CRDS dark slope, divided by the CRDS F158 flat, static bad pixels masked (spec_lib.load_stack).
  - rectified cut-out (195 wavelength samples x +-20 px), sky per sample = median of the side bands 9..20 px, then per sample the
    profile-weighted amplitude sum(P d)/sum(P^2) over unmasked pixels, P = unit-area Gaussian (sigma 1.4 px = measured stellar
    cross-dispersion width for point sources; 2.0 px for the host/galaxies).
  - flux calibration: F_lambda = DN/s * pitch / (A * S_i), S_i = CRDS prism absflux, then divided by the in-situ correction factor
    `fcorr` = median prism/catalogue flux ratio of isolated compact sources in the same stack (control b); band averages are
    inverse-variance weighted means of f_nu over the samples inside the nominal band edges.
Controls: (a) blank-sky positions -> per-sample and per-band noise; (b) isolated compact sources of known brightness -> flux scale;
          (c) the same four-visit difference for ~200 non-variable field galaxies of the host's brightness -> the real error of an
              epoch difference (noise + calibration systematics + trace confusion).
Outputs in work/transients2/spec/t03/: spectra_<visit>.csv, controls_*.csv, extract_results.pkl; summary by spec_t03_report.py."""
import sys, os, json, pickle, numpy as np, pandas as pd, asdf, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L
O = L.W + "/t03"; os.makedirs(O, exist_ok=True)
T03 = (58.663320, -49.382620); HOST = (58.662846, -49.382812)
def efmap(ep, pas):
    b = "r01062%s%s001" % (ep, pas)
    return dict(f062=b + "001001_0001", f106=b + "002002_0001", f129=b + "003001_0001", f158=b + "005001_0001", f184=b + "006002_0001", f087=b + "007001_0001")
VIS = dict(E2a=dict(det=1, ep="02", pas="001", tag="wfi01_e2"), E2b=dict(det=10, ep="02", pas="002", tag="wfi10_e2"),
           E1a=dict(det=1, ep="01", pas="001", tag="wfi01_e1a"), E1b=dict(det=1, ep="01", pas="002", tag="wfi01_e1b"))
BANDS = dict(f087=(760, 977), f106=(927, 1192), f129=(1131, 1454), f158=(1380, 1774))
HALF = 20; OFF = np.arange(-HALF, HALF + 1); AP = 6

class Visit:
    def __init__(s, vn):
        V = VIS[vn]; s.vn = vn; s.det = V["det"]; s.ef = efmap(V["ep"], V["pas"]); s.tm = json.load(open(L.W + "/trace_model.json"))[V["tag"]]
        names = ["r01062%s%s001004002_%04d_wfi%02d_prism" % (V["ep"], V["pas"], k, s.det) for k in (1, 2, 3)]
        s.names = [n for n in names if os.path.exists("%s/rate/%s_rate.npz" % (L.W, n))]
        s.img, s.sd, s.nexp = L.load_stack(s.names, s.det); s.wl, s.S = L.sensitivity(s.det); s.fcorr = 1.0
        s.wcs = asdf.open("work/transients/wcs/1062/%s_wfi%02d_f158_wcs.asdf" % (s.ef["f158"], s.det))["roman"]["wcs_l2"]
        c = pd.read_parquet("work/transients/cat/1062/%s_f158.parquet" % s.ef["f158"]); c = c[(c.det == s.det) & np.isfinite(c.x_psf) & np.isfinite(c.y_psf)].copy()
        c["ab"] = 31.4 - 2.5 * np.log10(c.kron_flux.clip(lower=1e-3)); s.cat = c
    def pix(s, ra, dec):
        x, y = s.wcs.invert(ra, dec); return float(x), float(y)
    def tp(s, x, y):
        u, v = (x - 2044) / 2044, (y - 2044) / 2044; t = s.tm
        return dict(dx0=t["dx0_field"][0] + t["dx0_field"][1] * u + t["dx0_field"][2] * v, dx1=t["dx1"], pitch=t["pitch"], y_red=t["y_red_field"][0] + t["y_red_field"][1] * u + t["y_red_field"][2] * v)
    def on_det(s, x, y):
        t = s.tp(x, y); xc = x + t["dx0"]; return bool(xc - HALF > 4 and xc + HALF < 4084 and y + t["y_red"] > 6 and y + t["y_red"] + 194 * t["pitch"] < 4082)
    def ext(s, x, y, sigs=(1.4, 2.0)):
        """profile-weighted spectra (DN/s per row at each of the 195 wavelength samples) for each Gaussian sigma in sigs; sky; rectified image"""
        t = s.tp(x, y); r2 = L.rectify(s.img, x, y, dict(y_blue=t["y_red"] + 194 * t["pitch"], pitch=t["pitch"], dx0=t["dx0"], dx1=t["dx1"]), half=HALF)
        side = (np.abs(OFF) >= 9); sky = np.nanmedian(r2[:, side], axis=1); d = r2 - sky[:, None]; res = []
        for sg in sigs:
            P = np.exp(-0.5 * (OFF / sg) ** 2) / (sg * np.sqrt(2 * np.pi)); ok = np.isfinite(d) & (np.abs(OFF) <= max(4.0, 3 * sg))[None]
            num = np.where(ok, d * P, 0).sum(1); den = np.where(ok, P * P, 0).sum(1); cov = np.where(ok, P, 0).sum(1)
            a = num / np.maximum(den, 1e-9); a[cov < 0.7] = np.nan; res.append(a)
        return res, sky, r2
    def ujy(s, a):
        fl = a * s.tm["pitch"] / (s.tm["A"] * s.fcorr * np.where(s.S > 0, s.S, np.nan)); return fl * (s.wl * 1e-9) ** 2 / L.C * 1e9 * 1e26 * 1e6
    def bands(s, a, sig):
        f = s.ujy(a); e = s.ujy(sig); o = {}
        for b, (l0, l1) in BANDS.items():
            m = (s.wl >= l0) & (s.wl <= l1) & np.isfinite(f) & np.isfinite(e) & (e > 0)
            o[b] = float((f[m] / e[m] ** 2).sum() / (1 / e[m] ** 2).sum()) if m.sum() >= 5 else np.nan
        return o
    def trace_neighbours(s, x, y, maglim, win=AP + 4):
        """number of catalogue sources (other than those within 3 px of x,y) brighter than maglim whose trace passes within `win` px of this trace"""
        if not hasattr(s, "_c"):
            c = s.cat; s._c = (c.x_psf.values, c.y_psf.values, c.ab.values, c.x_psf.values + s.tm["dx0_field"][0] + s.tm["dx0_field"][1] * (c.x_psf.values - 2044) / 2044)
        cx, cy, cab, cxt = s._c; t = s.tp(x, y)
        m = (cab < maglim) & (np.abs(cy - y) < 200) & (np.abs(cxt - (x + t["dx0"])) < win) & (np.hypot(cx - x, cy - y) > 3)
        return int(m.sum())

def run(vn):
    s = Visit(vn); out = dict(vn=vn, det=s.det, nexp=s.nexp, names=s.names)
    xt, yt = s.pix(*T03); xh, yh = s.pix(*HOST); tT, tH = s.tp(xt, yt), s.tp(xh, yh)
    out.update(xt=xt, yt=yt, xh=xh, yh=yh, cross_sep=(xt + tT["dx0"]) - (xh + tH["dx0"]), along_sep_rows=(yt + tT["y_red"]) - (yh + tH["y_red"]), on_det=s.on_det(xh, yh),
               trace_x=xh + tH["dx0"], trace_y_red=yh + tH["y_red"], trace_y_blue=yh + tH["y_red"] + 194 * tH["pitch"], n_neigh=s.trace_neighbours(xh, yh, 25.0))
    print("\n==== %s  WFI%02d  %d exposures  T03 direct (%.1f, %.1f) host direct (%.1f, %.1f); T03 trace relative to host trace: %.1f px across, %+.1f rows along the dispersion" % (
        vn, s.det, s.nexp, xt, yt, xh, yh, out["cross_sep"], out["along_sep_rows"]))
    print("   host trace: x = %.1f ; rows %.1f (1796 nm) .. %.1f (751 nm) ; on detector: %s ; pitch %.3f ; star flux scale A %.3f ; catalogue traces (AB<25, incl. T03 if catalogued) within 10 px: %d" % (
        out["trace_x"], out["trace_y_red"], out["trace_y_blue"], out["on_det"], tH["pitch"], s.tm["A"], out["n_neigh"]))
    if not out["on_det"]: print("   trace window not fully on the detector: visit skipped"); return s, out
    # (b) known-brightness compact sources -> in-situ flux correction
    ks = s.cat[(~s.cat.is_extended) & (s.cat.ab > 19.5) & (s.cat.ab < 23.5)]; rows = []
    for q in ks.sample(min(len(ks), 800), random_state=1).itertuples():
        if not s.on_det(q.x_psf, q.y_psf) or s.trace_neighbours(q.x_psf, q.y_psf, q.ab + 2.0) > 0 or s.trace_neighbours(q.x_psf, q.y_psf, min(q.ab, 22.0), win=HALF + 3) > 0: continue
        fb = L.band_fluxes("1062", s.ef, s.det, q.x_psf, q.y_psf); (a, _), sk, r2 = s.ext(q.x_psf, q.y_psf); sy = s.bands(a, np.ones(195) * 0.05)
        for b in BANDS:
            if b in fb and np.isfinite(sy[b]) and fb[b] > 0: rows.append(dict(x=q.x_psf, y=q.y_psf, ab158=q.ab, band=b, cat_ujy=fb[b] / 1e3, prism_ujy=sy[b]))
    K = pd.DataFrame(rows); K["ratio"] = K.prism_ujy / K.cat_ujy
    g = K[K.band.isin(["f106", "f129", "f158"]) & (K.cat_ujy > 2.0)]; s.fcorr = float(g.ratio.median()); out["fcorr"] = s.fcorr
    K["prism_ujy"] /= s.fcorr; K["ratio"] /= s.fcorr; K.to_csv("%s/controls_known_%s.csv" % (O, vn), index=False); g = K[K.cat_ujy > 2.0]
    out["known_ratio"] = {b: (float(d.ratio.median()), float(1.4826 * np.median(np.abs(d.ratio - d.ratio.median()))), len(d)) for b, d in g.groupby("band")}
    print("   (b) isolated compact sources AB(F158) 19.5-23.5, catalogue flux > 2 micro-Jy: raw prism/catalogue (F106,F129,F158 pooled) = %.3f -> applied as flux correction; after correction: %s" % (
        s.fcorr, "  ".join("%s %.2f+-%.2f (n=%d)" % (b, *v) for b, v in out["known_ratio"].items())))
    out["ujy_per_dn"] = s.ujy(np.ones(195)); out["wl"] = s.wl
    # (a) blank positions
    rng = np.random.default_rng(7); A1 = []; A2 = []; tries = 0
    while len(A1) < 300 and tries < 200000:
        tries += 1; x = rng.uniform(60, 4020); y = rng.uniform(120, 3880)
        if not s.on_det(x, y) or s.trace_neighbours(x, y, 24.5) > 0 or s.trace_neighbours(x, y, 22.0, win=HALF + 3) > 0: continue
        (a1, a2), sk, r2 = s.ext(x, y)
        if np.isfinite(a1).mean() > 0.9: A1.append(a1); A2.append(a2)
    for nm, Ab in (("ps", np.array(A1)), ("gal", np.array(A2))):
        med = np.nanmedian(Ab, axis=0); sig = 1.4826 * np.nanmedian(np.abs(Ab - med), axis=0)
        bb = pd.DataFrame([s.bands(a, sig) for a in Ab]); out["blank_" + nm] = Ab.astype(np.float32); out["sig_" + nm] = sig; out["bias_" + nm] = med
        out["band_sigma_" + nm] = {b: float(1.4826 * np.nanmedian(np.abs(bb[b] - bb[b].median()))) for b in BANDS}; out["band_bias_" + nm] = {b: float(bb[b].median()) for b in BANDS}
        fs = s.ujy(sig); out["band_white_" + nm] = {b: float(np.nansum(1 / fs[(s.wl >= l0) & (s.wl <= l1)] ** 2) ** -0.5) for b, (l0, l1) in BANDS.items()}
        print("   (a) blank sky, %s extraction (%d positions; no catalogued AB<24.5 trace within 10 px, none AB<22 within 23 px): per-sample noise median %.4f DN/s; band-average 1-sigma in micro-Jy (white-noise expectation; median bias): %s" % (
            "point-source (sigma 1.4)" if nm == "ps" else "galaxy (sigma 2.0)", len(Ab), np.nanmedian(sig), "  ".join("%s %.3f (%.3f; %+.3f)" % (b, out["band_sigma_" + nm][b], out["band_white_" + nm][b], out["band_bias_" + nm][b]) for b in BANDS)))
    # targets: blended extraction on the host trace
    (a1, a2), sk, r2 = s.ext(xh, yh); sy = s.bands(a2, out["sig_gal"]); out["blend_band"] = sy
    prof = np.nanmedian((r2 - sk[:, None])[95:190], axis=0); out["host_profile"] = prof
    print("   host+T03 blend (sigma 2.0 on the host trace), band averages (micro-Jy): " + "  ".join("%s %.3f +- %.3f" % (b, sy[b], out["band_sigma_gal"][b]) for b in BANDS))
    (t1, t2), skt, r2t = s.ext(xt, yt); syt = s.bands(t1, out["sig_ps"]); out["t03pos_band"] = syt
    print("   at T03's own trace (sigma 1.4; includes host light), band averages (micro-Jy): " + "  ".join("%s %.3f +- %.3f" % (b, syt[b], out["band_sigma_ps"][b]) for b in BANDS))
    D = pd.DataFrame(dict(sample=np.arange(195), wl_nm=s.wl, S=s.S, blend_dn=a2, sig_dn=out["sig_gal"], bias_dn=out["bias_gal"], blend_ujy=s.ujy(a2), err_ujy=s.ujy(out["sig_gal"]), bias_ujy=s.ujy(out["bias_gal"]),
                          t03pos_dn=t1, t03pos_ujy=s.ujy(t1), err_ps_ujy=s.ujy(out["sig_ps"]), sky_dn=sk))
    D.to_csv("%s/spectra_%s.csv" % (O, vn), index=False); np.save("%s/rect_host_%s.npy" % (O, vn), r2); out["D"] = D; out["blend_dn"] = a2; out["t03pos_dn"] = t1
    return s, out

if __name__ == "__main__":
    TM = json.load(open(L.W + "/trace_model.json")); todo = [v for v in VIS if VIS[v]["tag"] in TM] if len(sys.argv) < 2 else sys.argv[1:]
    S = {}; R = {}
    for v in todo: S[v], R[v] = run(v)
    # (c) epoch difference for non-variable field galaxies of the host's brightness, through the identical chain.
    #     For each detection-night visit v2: galaxies of v2's catalogue that are measurable in v2 and in every pre-event visit.
    S = {v: s for v, s in S.items() if R[v].get("on_det")}; e2 = [v for v in ("E2a", "E2b") if v in S]; e1 = [v for v in ("E1a", "E1b") if v in S]
    if e2 and e1:
        rows = []; specs = {v: [] for v in S}
        for v2 in e2:
            s0 = S[v2]; g = s0.cat[(s0.cat.is_extended) & (s0.cat.ab > 21.7) & (s0.cat.ab < 23.7)]
            for q in g.itertuples():
                rec = dict(src_visit=v2, ra=q.ra, dec=q.dec, ab158=q.ab); ok = True; sp = {}
                for v in [v2] + e1:
                    s = S[v]; x, y = s.pix(q.ra, q.dec)
                    if not (np.isfinite(x) and 0 < x < 4088 and 0 < y < 4088 and s.on_det(x, y)) or s.trace_neighbours(x, y, q.ab + 1.0) > 0: ok = False; break
                    (a1, a), sk, r2 = s.ext(x, y); sy = s.bands(a - R[v]["bias_gal"], R[v]["sig_gal"]); sp[v] = a
                    for b in BANDS: rec["%s_%s" % (v, b)] = sy[b]
                if ok:
                    rows.append(rec)
                    if v2 == e2[0]:
                        for v in sp: specs[v].append(sp[v])
        G = pd.DataFrame(rows); G.to_csv(O + "/controls_galaxy_differences.csv", index=False); R["galaxy_spec"] = {v: np.array(x, np.float32) for v, x in specs.items() if len(x)}; R["galaxy_spec_visits"] = [e2[0]] + e1
        gd = {}
        for v2 in e2:
            Gv = G[G.src_visit == v2]; print("\n(c) field galaxies AB(F158) 21.7-23.7 from the %s catalogue, isolated and measured in %s: %d" % (v2, [v2] + e1, len(Gv)))
            for b in BANDS:
                d = Gv[v2 + "_" + b] - Gv[[v + "_" + b for v in e1]].mean(axis=1); d = d[np.isfinite(d)]
                gd[(v2, b)] = (float(d.median()), float(1.4826 * np.median(np.abs(d - d.median()))), len(d))
                td = (R[v2]["blend_band"][b] - R[v2]["band_bias_gal"][b]) - np.mean([R[v]["blend_band"][b] - R[v]["band_bias_gal"][b] for v in e1])
                print("    %s: %s - (2026-09-29 mean): galaxies median %+.3f, robust sigma %.3f micro-Jy (n=%d) ; T03+host blend %+.3f" % (b, v2, *gd[(v2, b)], td))
        R["galaxy_diff"] = gd
    pickle.dump(R, open(O + "/extract_results.pkl", "wb"))
