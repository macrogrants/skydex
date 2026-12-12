"""Stage B: score every stored target with the declared rules, in the real mode and the R, Q, X control modes.
usage: 03_score.py <prog> <worker> <nworkers>
out:   work/lens/score/<prog>/<cell>.parquet (targets) and <cell>_segs.parquet (segments, real mode)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L
warnings.filterwarnings("ignore")

MODES = ("real", "R", "Q", "X")


def sample_of(m15, conc, cols):
    """cols: dict filter-> (blue - F158) colour from 0.6" apertures. returns 'red', 'blue' or 'none' and the colour used."""
    if not (m15 <= 20.5 and 0.12 <= conc <= 0.55):
        return "none", np.nan, ""
    for bf in ("f062", "f106", "f129"):
        c = cols.get(bf, np.nan)
        if np.isfinite(c):
            return ("red" if c >= L.RED_CUT[bf] else "blue"), c, bf
    return "none", np.nan, ""


def score_cell(path, outdir):
    cell = os.path.basename(path)[:-4]
    out = os.path.join(outdir, cell + ".parquet")
    if os.path.exists(out):
        return
    z = np.load(path, allow_pickle=True)
    n = int(z["n"])
    if n == 0 or "cut" not in z.files:
        pd.DataFrame().to_parquet(out); return
    filts = [str(f) for f in z["filts"]]
    tab = pd.DataFrame(z["tab"]); cut = z["cut"]; apm = z["apm"]; sig = z["sig"]
    di = filts.index("f158")
    rows = []; segrows = []
    for i in range(n):
        cols = {}
        for fi, f in enumerate(filts):
            if f != "f158" and apm[i, fi] > 0 and apm[i, di] > 0:
                cols[f] = -2.5 * np.log10(apm[i, fi] / apm[i, di])
        smp, col, cf = sample_of(tab.mag15[i], tab.conc[i], cols)
        row = dict(cell=cell, idx=i, ra=tab.ra[i], dec=tab.dec[i], x=tab.x[i], y=tab.y[i], mag15=tab.mag15[i], conc=tab.conc[i],
                   sample=smp, gcol=col, gcolf=cf, sig158=sig[i, di, 0], nfilt=int(np.isfinite(apm[i]).sum()))
        for f in filts:
            if f != "f158":
                row["col_" + f] = cols.get(f, np.nan)
        if smp != "none" and np.isfinite(cut[i][di, 0]).mean() > 0.9:
            try:
                g0 = L.best_geom(cut[i][di, 0])
            except Exception:
                g0 = None
            res = {}
            try:
                r = L.analyze(cut[i], filts, mode="real", geom=g0, also=("R", "X")) if g0 is not None else None
                if r is not None:
                    res["real"] = r; res["R"] = r["alt"]["R"]; res["X"] = r["alt"]["X"]
                    res["Q"] = L.analyze(cut[i], filts, mode="Q", geom=g0)
            except Exception as e:
                res = {}
            for mode in MODES:
                r = res.get(mode)
                if r is None:
                    row["g_" + mode] = "U"; continue
                row["g_" + mode] = r["grade"]
                row["narc_" + mode] = r["narc"]; row["npair_" + mode] = r["npair"]; row["nnc_" + mode] = r["narc_nocurv"]
                if mode == "real":
                    row.update(q=r["q"], pa=r["pa"], ring_a=r["ring_a"], ring_b=r["ring_b"], ring_r=r["ring_r"], narc=r["narc"], nsig=r["nsig"],
                               nseg=len(r["segs"]), bname=r["bname"], nuse=r["nuse"], pri=r["pri"], gcol_core=r["gcol"])
                    for k, s in enumerate(r["segs"]):
                        d = dict(cell=cell, idx=i, seg=k); d.update(s); segrows.append(d)
        rows.append(row)
    pd.DataFrame(rows).to_parquet(out)
    pd.DataFrame(segrows).to_parquet(out.replace(".parquet", "_segs.parquet"))


if __name__ == "__main__":
    prog, wi, nw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    outdir = "work/lens/score/%s" % prog
    os.makedirs(outdir, exist_ok=True)
    files = sorted(glob.glob("work/lens/cut/%s/*.npz" % prog))[wi::nw]
    for f in files:
        try:
            score_cell(f, outdir)
        except Exception as e:
            import traceback
            print("FAILED", f); traceback.print_exc()
    print("done", prog, wi, len(files))
