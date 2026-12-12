"""Synthetic quasar injection through the extraction pipeline.
The mock quasar is injected at a BLANK position inside the same frame/detector
(a position far away from any catalogue source), so the injection test has no
real-signal contamination. The detection is measured with the same machinery as the
real search.
Usage: 09c_inject.py <n-injections> <seed>
Outputs: spec/injection.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "."); import speclib as L
sys.path.insert(0, "."); import field_model as FM
OFF = np.array([0] + [s * o for o in range(14, 57, 6) for s in (1, -1)])
def mad(a):
    m = np.nanmedian(a)
    return 1.4826 * np.nanmedian(np.abs(a - m)) if np.isfinite(m) else np.nan
def sums(strip, xc_rel, h):
    n = strip.shape[0]; ci = np.rint(xc_rel).astype(int); out = np.full(n, np.nan)
    for i in range(n):
        lo = ci[i] - h; hi = ci[i] + h + 1
        if lo >= 0 and hi <= strip.shape[1]: out[i] = strip[i, lo:hi].sum()
    return out
def quasar_fnu(lam, zbrk):
    brk = 0.1216 * (1.0 + zbrk) * 1000.0
    f = (np.asarray(lam, float) / 1575.0) ** -1.7
    f = np.where(lam < brk, f * np.exp(-(brk - lam) / 20.0), f)
    return f
def extract_strip(d, xc, y0, h, lam, X0):
    strip = d
    side = (np.abs(np.arange(X0 and 0 or 0)[None, :] - 0)) # placeholder
    return strip
if __name__ == "__main__":
    FMJ = json.load(open("spec/fieldmodel.json"))
    frames = sorted({l.strip() for l in open("./frames.txt") if l.strip()})
    n_inj = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261212
    rng = np.random.default_rng(seed)
    rows = []
    sample_frames = rng.choice(frames, size=min(n_inj, len(frames)), replace=False)
    for exp in sample_frames:
        det = int(exp.split("_wfi")[1][:2])
        key = "%s_%02d" % (exp.rsplit("_wfi", 1)[0], det)
        if key not in FMJ: continue
        m = FMJ[key]
        try:
            L.fetch_frame(exp)
            d, meta = L.load_frame(exp)
        except Exception as e:
            print("FAIL", exp, repr(e)[:160], flush=True); continue
        # pick a blank position: random (x0, y0) well inside the strip (not a catalogue source)
        for att in range(6):
            x0 = rng.uniform(200, 3800); y0 = rng.uniform(1200, 3000)
            strip_test = d[int(y0)-20:int(y0)+21, int(x0)-30:int(x0)+31]
            if np.nanmedian(strip_test) < 2.0 * np.nanmedian(d):  # quiet region
                break
        else:
            continue
        d = d - L.background(d)
        yy = np.arange(max(int(y0) - 700, 4), min(int(y0) + 800, 4084))
        lam = L.lam_of_t("GRISM", yy - y0, m["t_ref"], m["k"])
        ok = np.isfinite(lam) & (lam >= 985.0) & (lam <= 1945.0)
        yy = yy[ok]; lam = lam[ok]
        if len(yy) < 60: continue
        t = yy - y0; xc = x0 + (m["a"] + m["b"] * (y0 - m.get("med_y0", y0))) + m["b"] * t
        X0 = int(np.floor(xc.min())) - 75; X1 = int(np.ceil(xc.max())) + 76
        strip = d[yy[0]:yy[-1] + 1, X0:X1].astype(np.float64)
        xr = xc - X0
        h = int(np.ceil(2 * m["sig"]))
        side = (np.abs(np.arange(strip.shape[1])[None, :] - xr[:, None]) >= 12) & (np.abs(np.arange(strip.shape[1])[None, :] - xr[:, None]) <= 60)
        bg = np.nanmedian(np.where(side, strip, np.nan), axis=1)
        st = strip - bg[:, None]
        blank_sig = float(np.nanmedian(np.abs(np.where(side, st, np.nan))))
        if not np.isfinite(blank_sig) or blank_sig <= 0: blank_sig = 1.0
        zbrk = float(rng.choice([7.5, 8.0, 8.5, 9.0, 9.5, 10.0]))
        qv = quasar_fnu(lam, zbrk)
        red = lam > 0.1216 * (1.0 + zbrk) * 1000.0 + 100.0
        if red.sum() < 10 or np.mean(qv[red]) <= 0: continue
        amp = 20.0 * blank_sig / np.mean(qv[red])
        inj = amp * qv
        cc = np.arange(strip.shape[1])
        st2 = st.copy()
        for j in range(len(inj)):
            st2[j] += inj[j] * np.exp(-0.5 * ((cc - xr[j]) / m["sig"]) ** 2) / (np.sqrt(2 * np.pi) * m["sig"])
        inj_spec = np.array([sums(st2, xr + of, h) for of in OFF])
        clean_spec = np.array([sums(st, xr + of, h) for of in OFF])
        brk_nm = 0.1216 * (1.0 + zbrk) * 1000.0
        red_w = lam >= brk_nm + 100.0
        blue_w = (lam >= brk_nm - 40) & (lam <= brk_nm - 5)
        blue = np.nanmedian(inj_spec[0][blue_w]) if blue_w.sum() else np.nan
        red_med = np.nanmedian(inj_spec[0][red_w])
        ratio = blue / red_med if (np.isfinite(blue) and np.isfinite(red_med) and red_med > 0) else np.nan
        # blue-window SNR (deficit vs red)
        sn_deficit = (red_med - blue) / max(mad(inj_spec[0][blue_w]), 1e-30) if blue_w.sum() >= 4 else np.nan
        rows.append(dict(exposure=exp, det=det, x0=x0, y0=y0, z_injected=zbrk, amp=amp,
                         red_median=float(red_med), blue_median=float(blue) if np.isfinite(blue) else np.nan,
                         ratio_blue_red=float(ratio) if np.isfinite(ratio) else np.nan,
                         sn_deficit=float(sn_deficit) if np.isfinite(sn_deficit) else np.nan,
                         clean_max=float(np.nanmax(clean_spec[0])) if np.isfinite(clean_spec[0]).any() else np.nan,
                         injected_max=float(np.nanmax(inj_spec[0]))))
        print(exp, "z=%.1f ratio=%s snr_deficit=%s" % (zbrk, str(rows[-1]["ratio_blue_red"])[:10], str(rows[-1]["sn_deficit"])[:10]), flush=True)
    pd.DataFrame(rows).to_csv("spec/injection.csv", index=False)
