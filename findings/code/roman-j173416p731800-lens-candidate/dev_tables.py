"""Development tables (aggregate only; no images viewed): segments of real red-sample targets in a few COSMOS development
cells, and of injections into the same targets. Used to choose the machine rule before the survey-wide run.
usage: dev_tables.py <ncells> <ninj_per_target> <tag>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, importlib, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L
inj = importlib.import_module("04_inject")
sc = importlib.import_module("03_score")
warnings.filterwarnings("ignore")
nc, nper, tag = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
prog = sys.argv[4] if len(sys.argv) > 4 else "1049"
files = sorted(glob.glob("work/lens/cut/%s/*.npz" % prog))[:nc]
rng = np.random.default_rng(11)
T = []; Sg = []; IT = []; IS = []; k = 0
for f in files:
    z = np.load(f, allow_pickle=True)
    if int(z["n"]) == 0:
        continue
    cell = os.path.basename(f)[:-4]
    filts = [str(x) for x in z["filts"]]; cut = z["cut"]; psf = z["psf"]; apm = z["apm"]; tab = pd.DataFrame(z["tab"])
    di = filts.index("f158")
    psfs = [psf[fi] if np.isfinite(psf[fi]).all() and psf[fi].sum() > 0 else inj.gauss_psf(inj.PSF_FWHM[x]) for fi, x in enumerate(filts)]
    for i in range(len(tab)):
        cols = {x: -2.5 * np.log10(apm[i, fi] / apm[i, di]) for fi, x in enumerate(filts) if x != "f158" and apm[i, fi] > 0 and apm[i, di] > 0}
        smp, col, cf = sc.sample_of(tab.mag15[i], tab.conc[i], cols)
        if smp == "none":
            continue
        if not np.isfinite(cut[i][di, 0]).mean() > 0.9:
            continue
        g0 = L.best_geom(cut[i][di, 0])
        for mode in ("real", "Q", "R", "X"):
            a = L.analyze(cut[i], filts, mode=mode, geom=g0)
            if a is None:
                continue
            key = "%s_%d_%s" % (cell, i, mode)
            T.append(dict(key=key, cell=cell, idx=i, mode=mode, sample=smp, gcol=a["gcol"], mag15=tab.mag15[i], ring_b=a["ring_b"], q=a["q"],
                          grade=a["grade"], pri=a["pri"], narc=a["narc"], npair=a["npair"], ring_a=a["ring_a"], narc_nocurv=a["narc_nocurv"]))
            if mode == "real":
                for s in a["segs"]:
                    s = dict(s); s["key"] = key; Sg.append(s)
        if smp != "red":
            continue
        xc, yc, q, pa = g0.xc, g0.yc, g0.q, g0.pa
        for rep in range(nper):
            r = inj.inject_one(cut[i], filts, psfs, rng, q, pa, xc, yc, cf)
            if r is None:
                continue
            new, par = r
            a = L.analyze(new, filts)
            if a is None:
                continue
            par.update(key="inj%d" % k, host="%s_%d_real" % (cell, i), gcol=a["gcol"], ring_b=a["ring_b"], mag15=tab.mag15[i],
                       grade=a["grade"], pri=a["pri"], narc=a["narc"], npair=a["npair"], ring_a=a["ring_a"], narc_nocurv=a["narc_nocurv"]); IT.append(par)
            for s in a["segs"]:
                s = dict(s); s["key"] = "inj%d" % k; IS.append(s)
            k += 1
os.makedirs("work/lens/dev", exist_ok=True)
for nm, d in (("t", T), ("s", Sg), ("it", IT), ("is", IS)):
    pd.DataFrame(d).to_parquet("work/lens/dev/%s_%s.parquet" % (tag, nm))
print("targets", len(T), "segments", len(Sg), "injections", len(IT), "inj segments", len(IS))
