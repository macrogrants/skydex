"""Extract 1-D spectra at the z>7 candidate positions for each covering frame.
Usage: 05_extract.py [i/n]  -> spec/ext/<cid>__<exposure>.npz"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0, "."); import speclib as L
sys.path.insert(0, "."); import field_model as FM
OFF = np.array([0] + [s * o for o in range(14, 57, 6) for s in (1, -1)])
LRANGE = (985.0, 1945.0)
def par(m, x0, y0): return {q: float(m[q]) for q in ("a", "b", "t_ref", "k", "sig", "logK")}
def sums(strip, xc_rel, h):
    n = strip.shape[0]; ci = np.rint(xc_rel).astype(int); out = np.full(n, np.nan)
    for i in range(n):
        lo = ci[i] - h; hi = ci[i] + h + 1
        if lo >= 0 and hi <= strip.shape[1]: out[i] = strip[i, lo:hi].sum()
    return out
if __name__ == "__main__":
    C = pd.read_csv("./candidates.csv")
    FC = pd.read_csv("./frames_caps.csv")
    FMJ = json.load(open("spec/fieldmodel.json"))
    by_exp = {}
    for r in FC.itertuples(): by_exp.setdefault(r.exposure, []).append(r.cid)
    exps = sorted(by_exp)
    if len(sys.argv) > 1:
        i, n = [int(v) for v in sys.argv[1].split("/")]; exps = exps[i::n]
    os.makedirs("spec/ext", exist_ok=True)
    n_done = 0
    for exp in exps:
        det = int(exp.split("_wfi")[1][:2])
        key = "%s_%02d" % (exp.rsplit("_wfi", 1)[0], det)
        if key not in FMJ:
            print("SKIP", exp, "no usable field model", flush=True); continue
        m = FMJ[key]
        try:
            L.fetch_frame(exp)
            d, meta = L.load_frame(exp)
        except Exception as e:
            print("FAIL", exp, repr(e)[:160], flush=True); continue
        d = d - L.background(d)
        w = L.wcs_of(exp)
        o = C[C.cid.isin(by_exp[exp])].reset_index(drop=True)
        xs, ys = w.invert(o.ra.values, o.dec.values)
        o = o.assign(x0=xs, y0=ys)
        for r in o.itertuples():
            if not np.isfinite(r.x0): continue
            p = par(m, r.x0, r.y0)
            # intercept correction at the candidate's row (per-frame median intercept + tilt)
            p["a"] = p["a"] + p["b"] * (r.y0 - m.get("med_y0", r.y0))
            h = int(np.ceil(2 * p["sig"]))
            yy = np.arange(max(int(r.y0) - 700, 4), min(int(r.y0) + 800, 4084))
            lam = L.lam_of_t("GRISM", yy - r.y0, p["t_ref"], p["k"])
            ok = np.isfinite(lam) & (lam >= LRANGE[0]) & (lam <= LRANGE[1])
            yy = yy[ok]; lam = lam[ok]
            if len(yy) < 30: continue
            t = yy - r.y0; xc = r.x0 + p["a"] + p["b"] * t
            X0 = int(np.floor(xc.min())) - 75; X1 = int(np.ceil(xc.max())) + 76
            if X0 < 4 or X1 > 4084: continue
            strip = d[yy[0]:yy[-1] + 1, X0:X1].astype(np.float64)
            xr = xc - X0
            cols = np.arange(X1 - X0)[None, :] - xr[:, None]
            side = (np.abs(cols) >= 12) & (np.abs(cols) <= 60)
            bg = np.nanmedian(np.where(side, strip, np.nan), axis=1)
            st = strip - bg[:, None]
            spec = np.array([sums(st, xr + of, h) for of in OFF])
            wv, av = L.aeff(det, "GRISM")
            ae = np.interp(lam, wv, av)
            ae = np.where(ae >= 0.05 * av.max(), ae, np.nan)
            dl = np.abs(L.dlam_dt("GRISM", t, p["t_ref"], p["k"]))
            out = dict(lam=lam, t=t, spec=spec.astype(np.float32), off=OFF, h=h,
                       K=float(np.exp(p["logK"])), aeff=ae, dlam=dl,
                       exptime=float(meta["exptime"]), start=str(meta["start"]), x0=r.x0, y0=r.y0,
                       a=p["a"], b=p["b"], t_ref=p["t_ref"], k=p["k"], sig=p["sig"])
            np.savez("spec/ext/%s__%s.npz" % (r.cid, exp), **out)
            n_done += 1
        print(exp, "done", len(o), flush=True)
    print("EXTRACT DONE", n_done, flush=True)
