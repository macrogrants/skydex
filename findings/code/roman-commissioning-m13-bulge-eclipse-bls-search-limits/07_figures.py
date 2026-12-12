"""Folded-curve figures for every catalogue passer (RULES s8).
Usage: 07_figures.py
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)


def load_m13(det, date):
    os.environ["MUSE_LCSRC"] = os.path.join(ROOT, "work/m13/lc")
    import lcprep as L
    S = L.load_set(det, date, names=("psf", "ap02", "dx", "dy", "iflag", "pflag", "err"))
    F = L.valid_flux(S, "psf")
    D = L.detrend(F, S["ref"], S["inf"], decor=True, keep_cm=True)
    return D["r"], S["inf"].mjd_mid.values.astype("f8")


def load_bulge(unit):
    sys.path.insert(0, here)
    import importlib.util
    spec = importlib.util.spec_from_file_location("bulge02", os.path.join(here, "02_bulge.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    d = np.load(os.path.join(ROOT, "work/bulge/lc", unit + ".npz"))
    F = np.array(d["psf_flux"], dtype="f4")
    bad = ~np.isfinite(F) | (F <= 0) | ((np.asarray(d["psf_flags"]) & mod.BAD_PFLAG) != 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    F[bad] = np.nan
    Fap = np.array(d["aper02_flux"], dtype="f4")
    badap = ~np.isfinite(Fap) | (Fap <= 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    Fap[badap] = np.nan
    P = mod.prep(F, Fap)
    return P["r"], np.asarray(d["mjd"], "f8")


def main():
    pas = pd.read_csv(os.path.join(ROOT, "work/muse_eclipse/results/passers_dedup.csv"))
    pas = pas.sort_values(["src","det","date","snr"], ascending=[True,True,True,False]).reset_index(drop=True)  # grouped by set: each detrending computed once (continuation speedup, same detrend)
    outdir = os.path.join(ROOT, "work/muse_eclipse/figs"); os.makedirs(outdir, exist_ok=True)
    cache = {}
    for k, (_, r) in enumerate(pas.iterrows()):
        key = (r["src"], r["det"], int(r["date"]))
        if key not in cache:
            if r["src"] == "bulge1054":
                cache[key] = load_bulge(str(r["det"]))
            else:
                cache[key] = load_m13(str(r["det"]), int(r["date"]))
            if len(cache) > 1:
                cache.pop(next(iter(cache)))  # grouped order: keep only current set
        rr_all, t_d = cache[key]
        sid = int(r["sid"]); y = rr_all[sid]
        P = float(r["bls_period"]); t0 = float(r["bls_t0"]); dur = float(r["bls_duration"])
        dphase = ((t_d - t0) / P + 0.5) % 1.0 - 0.5
        inm = np.abs(dphase) < dur / (2 * P)
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
        ax[0].plot(t_d - t_d.min(), y, ".", ms=2, color="0.6")
        ax[0].plot((t_d - t_d.min())[inm], y[inm], ".", ms=4, color="r")
        ax[0].set_xlabel("days into series"); ax[0].set_ylabel("r (frac)")
        ax[0].set_title(f"{r['src']} {r['det']} d{int(r['date'])} sid{sid} t")
        ax[1].plot(dphase, y, ".", ms=2, color="0.6")
        ax[1].plot(dphase[inm], y[inm], ".", ms=4, color="r")
        ax[1].axvspan(-dur / (2 * P), dur / (2 * P), color="r", alpha=0.15)
        ax[1].set_xlabel("phase (cycles, eclipse at 0)"); ax[1].set_ylabel("r (frac)")
        ax[1].set_title(f"P={P:.5f}d dur={dur:.4f}d depth={r['depth']:.3f} SNR={r['snr']:.1f}")
        fig.tight_layout()
        fn = os.path.join(outdir, f"passer_{k:03d}_{r['src']}_{str(r['det']).replace('/','_')}_d{int(r['date'])}_sid{sid}.png")
        fig.savefig(fn, dpi=110); plt.close(fig)
        print(k, fn, flush=True)


if __name__ == "__main__":
    main()
