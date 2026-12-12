"""Displaced/scrambled controls. For each candidate, a "control" at a +-30 arcsec offset
(uniformly distributed az) in the same frames. 2 frames per candidate (first and median).
Usage: 08b_controls.py [i/n]  -> work/spec/ext_controls/<cid>__<exposure>.npz + controls.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "."); import speclib as L
sys.path.insert(0, "."); import field_model as FM
OFF = np.array([0] + [s * o for o in range(14, 57, 6) for s in (1, -1)])
LRANGE = (985.0, 1945.0)
def sums(strip, xc_rel, h):
    n = strip.shape[0]; ci = np.rint(xc_rel).astype(int); out = np.full(n, np.nan)
    for i in range(n):
        lo = ci[i] - h; hi = ci[i] + h + 1
        if lo >= 0 and hi <= strip.shape[1]: out[i] = strip[i, lo:hi].sum()
    return out
def offset_position(ra, dec, radius_arcsec, seed):
    rng = np.random.default_rng(seed)
    ang = rng.uniform(0, 2 * np.pi)
    dra_arcsec = radius_arcsec * np.cos(ang); dd_arcsec = radius_arcsec * np.sin(ang)
    dec2 = np.radians(dec)
    ra2 = np.radians(ra) + np.radians(dra_arcsec / 3600) / np.cos(dec2)
    dec2 = dec2 + np.radians(dd_arcsec / 3600)
    return np.degrees(ra2) % 360.0, np.degrees(dec2)
def par(m, x0, y0): return {q: float(m[q]) for q in ("a", "b", "t_ref", "k", "sig", "logK")}
def local_trace(d, x0, p):
    y_mid = int(np.round(y0))
    xlo = max(int(x0) - 40, 4); xhi = min(int(x0) + 41, d.shape[1] - 4)
    yylo = max(y_mid - 20, 4); yyhi = min(y_mid + 21, 4084)
    if xhi - xlo < 30 or yyhi - yylo < 30: return None
    strip_probe = d[yylo:yyhi, xlo:xhi]
    mid = strip_probe[15:45] if strip_probe.shape[0] > 25 else strip_probe
    prof = np.nanmedian(mid, axis=0)
    noise = 1.4826 * np.nanmedian(np.abs(prof - np.nanmedian(prof)))
    peak_col = int(np.argmax(prof)); peak_val = prof[peak_col]
    pred_col = (x0 + p["a"]) - xlo
    if noise > 0 and peak_val > np.nanmedian(prof) + 3 * noise and abs(peak_col - pred_col) <= 25.0:
        return float((xlo + peak_col) - x0)
    return None
if __name__ == "__main__":
    C = pd.read_csv("./candidates.csv")
    FC = pd.read_csv("./frames_caps.csv")
    FMJ = json.load(open("spec/fieldmodel.json"))
    rng = np.random.default_rng(20261212)
    a = b = None
    if len(sys.argv) > 1:
        a, b = [int(v) for v in sys.argv[1].split("/")]
        candidates = [(i, r) for i, r in enumerate(C.itertuples()) if i % b == a]
    else:
        candidates = list(enumerate(C.itertuples()))
    os.makedirs("spec/ext_controls", exist_ok=True)
    rows = []
    n_done = 0
    for i, r in candidates:
        seed = int(rng.integers(0, 2**32 - 1))
        cra, cdec = offset_position(r.ra, r.dec, 30.0, seed)
        frames = sorted(FC[FC.cid == r.cid].exposure.unique())
        if len(frames) == 0: continue
        pick = [frames[0], frames[len(frames) // 2]]
        npt = 0
        for exp in pick:
            det = int(exp.split("_wfi")[1][:2])
            key = "%s_%02d" % (exp.rsplit("_wfi", 1)[0], det)
            if key not in FMJ: continue
            m = FMJ[key]
            p = par(m, 0.0, 0.0)
            try:
                L.fetch_frame(exp)
                d, meta = L.load_frame(exp)
            except Exception as e:
                continue
            d = d - L.background(d)
            w = L.wcs_of(exp)
            xs, ys = w.invert(np.array([cra]), np.array([cdec]))
            x0, y0 = float(xs[0]), float(ys[0])
            if not (np.isfinite(x0) and np.isfinite(y0)): continue
            # y0-corrected intercept (no local peak targeting)
            p["a"] = p["a"] + p["b"] * (y0 - m.get("med_y0", y0))
            yy = np.arange(max(int(y0) - 700, 4), min(int(y0) + 800, 4084))
            lam = L.lam_of_t("GRISM", yy - y0, p["t_ref"], p["k"])
            ok = np.isfinite(lam) & (lam >= LRANGE[0]) & (lam <= LRANGE[1])
            yy = yy[ok]; lam = lam[ok]
            if len(yy) < 30: continue
            t = yy - y0; xc = x0 + p["a"] + p["b"] * t
            X0 = int(np.floor(xc.min())) - 75; X1 = int(np.ceil(xc.max())) + 76
            if X0 < 4 or X1 > 4084: continue
            strip = d[yy[0]:yy[-1] + 1, X0:X1].astype(np.float64)
            xr = xc - X0
            h = int(np.ceil(2 * p["sig"]))
            cols = np.arange(X1 - X0)[None, :] - xr[:, None]
            side = (np.abs(cols) >= 12) & (np.abs(cols) <= 60)
            bg = np.nanmedian(np.where(side, strip, np.nan), axis=1)
            st = strip - bg[:, None]
            spec = np.array([sums(st, xr + of, h) for of in OFF])
            wv, av = L.aeff(det, "GRISM")
            ae = np.interp(lam, wv, av)
            ae = np.where(ae >= 0.05 * av.max(), ae, np.nan)
            out = dict(lam=lam, t=t, spec=spec.astype(np.float32), off=OFF, h=h,
                       K=float(np.exp(p["logK"])), aeff=ae,
                       exptime=float(meta["exptime"]), start=str(meta["start"]), x0=x0, y0=y0,
                       a=p["a"], b=p["b"], t_ref=p["t_ref"], k=p["k"], sig=p["sig"])
            np.savez("spec/ext_controls/%s__%s.npz" % (r.cid, exp), **out)
            npt += 1
        rows.append(dict(cid=r.cid, control_ra=cra, control_dec=cdec, seed=seed, nframes=npt))
        n_done += 1
        if n_done % 50 == 0: print(n_done, flush=True)
    pd.DataFrame(rows).to_csv("spec/controls.csv", index=False)
