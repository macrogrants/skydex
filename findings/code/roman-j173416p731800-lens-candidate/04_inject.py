"""Control I: inject simulated SIE-lensed sources into real red-sample targets that are M-N by themselves and rescore.
usage: 04_inject.py <prog> <n_inject> <seed> [save_n]
out:   work/lens/inject_<prog>_<seed>.parquet ; optionally work/lens/inject_<prog>_<seed>_cut.npz (cutouts of the first save_n
       injections that reach M-A or M-B, for the blind viewing)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L
warnings.filterwarnings("ignore")
LAM = {"f062": 0.62, "f087": 0.87, "f106": 1.06, "f129": 1.29, "f146": 1.46, "f158": 1.58, "f184": 1.84, "f213": 2.13}
PSF_FWHM = {"f062": 0.15, "f087": 0.16, "f106": 0.17, "f129": 0.18, "f158": 0.19, "f184": 0.21, "f213": 0.23}


def gauss_psf(fwhm):
    yy, xx = np.mgrid[-20:21, -20:21]
    s = fwhm / L.PIX / 2.355
    p = np.exp(-(xx ** 2 + yy ** 2) / (2 * s * s))
    return p / p.sum()


def inject_one(cut, filts, psfs, rng, q_l, pa_l, xc, yc, bname):
    thE = rng.uniform(0.4, 3.0)
    ql = rng.uniform(0.6, 1.0)
    b = 0.95 * thE * np.sqrt(rng.uniform()); ba = rng.uniform(0, 2 * np.pi)
    reff = rng.uniform(0.05, 0.30); qs = rng.uniform(0.4, 1.0); pas = rng.uniform(0, np.pi)
    mag = rng.uniform(21.5, 25.5)
    col = rng.uniform(0.0, L.RED_CUT[bname])
    img = L.lensed_image(thE / L.PIX, ql, pa_l, b / L.PIX * np.cos(ba), b / L.PIX * np.sin(ba), reff / L.PIX, qs, pas, xc, yc)
    if img is None:
        return None
    f158 = 10 ** ((31.4 - mag) / 2.5) / L.NJY
    new = cut.copy()
    for fi, f in enumerate(filts):
        c = col * np.log(LAM[f] / 1.58) / np.log(LAM[bname] / 1.58)
        im = L.convolve_psf(img, psfs[fi]) * f158 * 10 ** (-0.4 * c)
        new[fi] += im[None].astype(np.float32)
    return new, dict(thE=thE, ql=ql, beta=b, reff=reff, mag=mag, col=col)


if __name__ == "__main__":
    prog, ninj, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    save_n = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    rng = np.random.default_rng(seed)
    sc = pd.read_parquet("work/lens/score_%s.parquet" % prog)
    pool = sc[(sc["sample"] == "red") & (sc.g_real == "N")].reset_index(drop=True)
    pick = pool.sample(n=min(ninj, len(pool)), random_state=seed, replace=False).sort_values("cell")
    rows = []; saved = []; savemeta = []
    for cell, gp in pick.groupby("cell"):
        z = np.load("work/lens/cut/%s/%s.npz" % (prog, cell), allow_pickle=True)
        filts = [str(f) for f in z["filts"]]; cut = z["cut"]; psf = z["psf"]
        psfs = [psf[fi] if np.isfinite(psf[fi]).all() and psf[fi].sum() > 0 else gauss_psf(PSF_FWHM[f]) for fi, f in enumerate(filts)]
        for _, t in gp.iterrows():
            c = cut[int(t.idx)]
            g0 = L.best_geom(c[filts.index("f158"), 0]); xc, yc, q, pa = g0.xc, g0.yc, g0.q, g0.pa
            r = inject_one(c, filts, psfs, rng, q, pa, xc, yc, t.bname)
            if r is None:
                continue
            new, par = r
            a = L.analyze(new, filts, mode="real")
            par.update(cell=cell, idx=int(t.idx), mag15=t.mag15, gcol=t.gcol, grade=a["grade"] if a else "U", narc=a["narc"] if a else 0,
                       npair=a["npair"] if a else 0, ring_a=a["ring_a"] if a else False, pri=a["pri"] if a else 0.0,
                       ring_b=a["ring_b"] if a else 0, nsig=a["nsig"] if a else 0)
            rows.append(par)
            if a and a["grade"] in ("A", "B") and len(saved) < save_n:
                saved.append(new); savemeta.append(par)
    d = pd.DataFrame(rows); d.to_parquet("work/lens/inject_%s_%d.parquet" % (prog, seed))
    if saved:
        # ragged filter sets are not expected within one program
        np.savez_compressed("work/lens/inject_%s_%d_cut.npz" % (prog, seed), cut=np.array(saved), meta=pd.DataFrame(savemeta).to_records(index=False), filts=np.array(filts))
    print(prog, "injected", len(d)); print(d.grade.value_counts().to_dict())
    d["ab"] = d.grade.isin(["A", "B"]); d["a"] = d.grade == "A"
    print(d.groupby(pd.cut(d.mag, [21.5, 22.5, 23.5, 24.5, 25.5]), observed=True)[["ab", "a"]].mean().round(3))
    print(d.groupby(pd.cut(d.thE, [0.4, 0.7, 1.0, 1.5, 2.0, 3.0]), observed=True)[["ab", "a"]].mean().round(3))
