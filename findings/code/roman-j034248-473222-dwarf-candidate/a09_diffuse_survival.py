"""Channel A rule A12 (second half): how much of an injected diffuse model survives compact-source masking (A1) and the
92 arcsec median background subtraction (A2). For each injected model: (injected mosaic - its background) minus
(real mosaic - its background), averaged over the blocks inside the model's 1 Re ellipse that are unmasked in both,
divided by the analytic model averaged over the same blocks.
usage: a09_diffuse_survival.py <tag> <filt>:<visit>
outputs: work/dwarfgal/<tag>/diffuse_survival_<filt>.csv (per model), diffuse_survival_<filt>_summary.csv (per Re, mu)"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, re, glob, numpy as np, pandas as pd, importlib
sys.path.insert(0, "code/dwarfgal"); import dwlib
a02 = importlib.import_module("a02_process_cells"); a04 = importlib.import_module("a04_mosaic_detect")
NB = 300; PIX = 0.055
if __name__ == "__main__":
    tag = sys.argv[1]; filt, vis = sys.argv[2].split(":"); W = dwlib.W + "/" + tag; DM = "%s/mos_%s_%s" % (W, filt, vis); CD = "%s/cells_%s_%s" % (W, filt, vis); rows = []
    for f in sorted(glob.glob(DM + "/*_mosaic.npz")):
        p = os.path.basename(f)[:6]; M = np.load(f, allow_pickle=True); o = M["origin"]; real = M["b16"] - M["bg"]; inj = np.full(real.shape, np.nan, "f4"); cells = []
        for g in sorted(glob.glob("%s/%s*.npz" % (CD, p))):
            c = os.path.basename(g)[:-4]; ix, iy = (int(v) for v in re.match(r".{6}x(\d+)y(\d+)", c).groups()); sl = (slice((iy - o[1]) * NB, (iy - o[1] + 1) * NB), slice((ix - o[0]) * NB, (ix - o[0] + 1) * NB))
            if sl[0].start < 0 or sl[1].start < 0 or sl[0].stop > real.shape[0] or sl[1].stop > real.shape[1]: continue
            inj[sl] = np.load(g, allow_pickle=True)["inj16_0"]; cells.append((c, ix, iy))
        injr = inj - a04.background(inj)
        for c, ix, iy in cells:
            for m in a02.inj_list(c, 0):
                X = (ix - o[0]) * NB + (m["x"] - 96) / 16.0 - 0.5; Y = (iy - o[1]) * NB + (m["y"] - 96) / 16.0 - 0.5; h = int(1.2 * m["re"] / 0.88) + 2; x0, y0 = int(round(X)), int(round(Y))
                y1, y2, x1, x2 = max(0, y0 - h), min(real.shape[0], y0 + h + 1), max(0, x0 - h), min(real.shape[1], x0 + h + 1)
                if y2 - y1 < 3 or x2 - x1 < 3: continue
                # analytic model on a 4x4 sub-grid of each 0.88 arcsec block, in full-resolution pixel units of the cell frame
                sub = (np.arange(4) + 0.5) / 4 - 0.5; by, bx = np.mgrid[y1:y2, x1:x2]; mod = np.zeros(by.shape); ell = np.zeros(by.shape, bool)
                for dy in sub:
                    for dx in sub:
                        fx = ((bx + dx) - (ix - o[0]) * NB + 0.5) * 16 + 96 - 0.5; fy = ((by + dy) - (iy - o[1]) * NB + 0.5) * 16 + 96 - 0.5
                        mod += a02.sersic_mjysr(fx, fy, m["x"], m["y"], m["re"], m["mu"], m["pa"], filt) / 16.0
                cpa, spa = np.cos(m["pa"]), np.sin(m["pa"]); ddx = (bx - X) * 0.88; ddy = (by - Y) * 0.88; rr = np.hypot(ddx * cpa + ddy * spa, (-ddx * spa + ddy * cpa) / a02.Q); ell = rr < m["re"]
                d = injr[y1:y2, x1:x2] - real[y1:y2, x1:x2]; ok = ell & np.isfinite(d)
                rows.append(dict(cell=c, re=m["re"], mu=m["mu"], n_blocks=int(ok.sum()), frac_unmasked=float(ok.sum() / max(ell.sum(), 1)), survival=float(d[ok].mean() / mod[ok].mean()) if ok.sum() >= 4 else np.nan))
    R = pd.DataFrame(rows); R.to_csv("%s/diffuse_survival_%s.csv" % (W, filt), index=False); U = R[np.isfinite(R.survival) & (R.frac_unmasked > 0.5)]
    S = U.groupby(["re", "mu"]).survival.agg(["size", "median", lambda v: np.percentile(v, 16), lambda v: np.percentile(v, 84)]).round(3).reset_index(); S.columns = ["re", "mu", "n", "median", "p16", "p84"]; S.to_csv("%s/diffuse_survival_%s_summary.csv" % (W, filt), index=False)
    print("models used:", len(U), "of", len(R)); print(U.groupby("re").survival.median().round(3).to_string()); print(S.pivot(index="mu", columns="re", values="median").to_string())
