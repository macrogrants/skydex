"""Fluctuation statistic (s01_sbf.measure) of model galaxies whose stars are drawn from the NGC 300 red-giant luminosity
function at 9.04 and 18.63 Mpc (the same models as in s06_points_control.py), injected at comparison positions of the
two F158 images: what the statistic would read for the object if it were such a galaxy.
usage: s08_sbf_mock.py [nplace=16]      output: work/dwarfgal/sbf/sbf_mock.csv, sbf_mock.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, warnings, numpy as np, pandas as pd
from scipy import ndimage as ndi
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); from s01_sbf import PIX, UJY, RAP, B1, BIN, apcorr, measure, smooth_model
O = "work/dwarfgal/sbf"; RE = 4.27; QAX = 0.87; re_px = RE / PIX; NPL = int(sys.argv[1]) if len(sys.argv) > 1 else 16; RNG = np.random.default_rng(99); FL = lambda m: 3631e6 * 10 ** (-0.4 * m); L = []
def P(s=""): L.append(s); print(s, flush=True)
lp = pd.read_csv("work/dwarfgal/N1433/detail/N1433_r_0392_legacy_phot.csv").set_index("band").mag; Vtot = lp["g"] - 0.59 * (lp["g"] - lp["r"]) - 0.01 + 2.5 * np.log10(0.848)
per = float(open("work/dwarfgal/n300/lum_scale.txt").read().split("luminosity: ")[1].split()[0]); p = json.load(open("work/dwarfgal/n300/b0_params.json")); M = pd.read_parquet("work/dwarfgal/n300/merged.parquet"); col = M.m062 - M.m158; rid = np.interp(M.m158 - p["trgb"], p["ridge_dm"], p["ridge_col"])
st = (M.sep_062 < 0.1) & (M.is_extended_158 == False) & (M.conc > p["conc_lo"]) & (M.conc < p["conc_hi"]) & (col > rid - p["blue_w"]) & (col < rid + p["red_w"]) & (M.r_arcmin > 14); dm = (M.m158 - p["trgb"])[st]; box = dm[(dm > p["dm_bright"]) & (dm < 3.0)].values
def mags(d, norm):
    LV = 10 ** (-0.4 * (Vtot - 5 * np.log10(d * 1e5) - 4.83)); return RNG.choice(box, RNG.poisson(LV * per * norm)) + p["trgb"] + 5 * np.log10(d / 1.94)
def star_gal(n, ftot, mg, spsf):
    k = len(mg); r = RNG.gamma(2.0, re_px / B1, k); t = RNG.uniform(0, 2 * np.pi, k); x = np.rint(n / 2 + r * np.cos(t)).astype(int); y = np.rint(n / 2 + r * np.sin(t)).astype(int); g = (x >= 0) & (x < n) & (y >= 0) & (y < n)
    a = np.zeros((n, n), "f4"); fs = FL(mg); np.add.at(a, (y[g], x[g]), fs[g]); return ndi.gaussian_filter(a, spsf) + smooth_model(n, re_px, max(ftot - fs.sum(), 0), QAX, RNG.uniform(0, np.pi)), float((fs ** 2).sum() / ftot)
MODELS = ((9.04, 1 / 1.6), (9.04, 1.0), (9.04, 1.6), (18.63, 1.0), (18.63, 1.6)); rows = []
for visit in ("03032001001001", "05033001001001"):
    fn = "%s/cand_f158_%s" % (O, visit); im = np.load(fn + ".npy").astype("f4") * UJY; im[im == 0] = np.nan; J = json.load(open(fn + ".json")); x0, y0 = int(round(J["x"])), int(round(J["y"])); h = int(9 * re_px) // BIN * BIN
    S = pd.read_csv(fn + "_sbf.csv"); o = S[S.kind == "object"].iloc[0]; sq = S[S.kind == "smoothq"]; zero, err = sq.f.mean(), sq.f.std(); ftot = o.flux_2re / 0.848; ac = json.load(open(fn + "_sbf.json"))["ac"]; spsf = RAP / np.sqrt(-2 * np.log(1 - ac))
    for (x, y) in list(sq[["x", "y"]].itertuples(index=False))[:NPL]:
        s = im[y - h:y + h, x - h:x + h]
        for d, nrm in MODELS:
            g, fb = star_gal(2 * h, ftot, mags(d, nrm), spsf); f, _, dd = measure(s + g, ac, re_px); rows.append(dict(visit=visit, x=x, y=y, dist=d, norm=nrm, fbar_true=fb, f=f, net=f - zero, obj_net=o.f - zero, err=err))
    R = pd.DataFrame(rows); k = R[R.visit == visit]; P("F158 %s: object net %+.5f +- %.5f uJy (zero and error from the smooth models)" % (visit, o.f - zero, err))
    for (d, nrm), t in k.groupby(["dist", "norm"]):
        P("   star model %5.2f Mpc, number x %.2f: true fbar (stars within 3 mag of the tip) %.4f uJy = mbar %.2f; statistic net median %+.5f, mean %+.5f, rms %.5f; object is %+.1f sigma from the model mean (error of the image; the model scatter over positions already contains it); models reading as low as the object: %d of %d"
          % (d, nrm, t.fbar_true.mean(), -2.5 * np.log10(t.fbar_true.mean() / 3631e6), t.net.median(), t.net.mean(), t.net.std(), (o.f - zero - t.net.mean()) / err, (t.net <= o.f - zero).sum(), len(t)))
pd.DataFrame(rows).to_csv(O + "/sbf_mock.csv", index=False); open(O + "/sbf_mock.txt", "w").write("\n".join(L) + "\n")
