"""Injection-recovery of point-lens events through the catalogue-level selection (07_select.py, cuts.json).
In each tile 3% of the sample stars (max 600) receive an achromatic point-lens magnification A(t) at the actual
mid-times of every filter/epoch: PSF residuals shift by -2.5 log10 A, 0.4" aperture residuals by the diluted amount
-2.5 log10(1 + (A-1) phi), phi = star flux / aperture flux from the two reference magnitudes (clipped to 1).
t0 uniform in MJD 61269-61363, tE log-uniform 1-100 d, u0 uniform 0-1; second pass with a blend (source flux fraction
uniform 0.1-1, same in all filters).  The noise and all systematics are those of the real star.
NOT tested here: source detection and deblending (injections are not made in the pixels).
Output: work/bulge2/inject/injections.csv, efficiency_classA.csv, efficiency_any.csv
Usage: 08_inject.py NPROC [every_nth_tile=3]"""
import os, sys, glob, importlib, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
S = importlib.import_module("07_select")
OUT = os.path.join(WORK, "inject"); os.makedirs(OUT, exist_ok=True)
TMID = {("F213", "E1"): 61299.012, ("F146", "E1"): 61298.957, ("F087", "E1"): 61298.998, ("F146", "E2"): 61312.95, ("F087", "E2"): 61313.10, ("F213", "E2"): 61313.15,
        ("F062", "E3"): 61320.87, ("F184", "E3"): 61320.97, ("F213", "E3"): 61321.07, ("F213", "E5"): 61332.94, ("F062", "E5"): 61332.98, ("F184", "E5"): 61333.02}


def run_tile(tile):
    d = S.load(tile)
    if d is None:
        return None
    ix, iy = map(int, tile.split("_")); rng = np.random.default_rng(777 + 1000 * ix + iy)
    smp = S.sample(d) & np.isfinite(d["r_F213_E3"]) & np.isfinite(d["r_F213_E5"])
    ii = np.nonzero(smp)[0]
    if len(ii) < 50:
        return None
    rA = S.class_A(d, "real"); sigA = (rA["s213"], rA["s184"], rA["s062"])
    rB = S.class_B(d, "E2"); sigB = (rB["sa"], rB["sb"])
    rC = S.class_C(d, "real"); sigC = (rC["s146"], rC["s213c"])
    out = []
    for blend in (False, True):
        pick = rng.choice(ii, min(600, max(10, int(0.03 * len(ii)))), replace=False)
        t0 = rng.uniform(61269, 61363, len(pick)); tE = 10 ** rng.uniform(0, 2, len(pick)); u0 = rng.uniform(0, 1, len(pick))
        fs = rng.uniform(0.1, 1.0, len(pick)) if blend else np.ones(len(pick))
        e = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in d.items()}
        Aep = {}
        for (f, ep), t in TMID.items():
            A = 1 + fs * (pspl_A(np.clip(u0, 1e-3, None), t0, tE, t) - 1); Aep[(f, ep)] = A
            dm = (-2.5 * np.log10(A)).astype(np.float32)
            for p in ("r_", "ra_", "rb_"):
                e[f"{p}{f}_{ep}"][pick] += dm
            with np.errstate(all="ignore"):
                phi = np.clip(10 ** (-0.4 * (d["ref_" + f][pick] - d["refap_" + f][pick])), 0, 1) if "refap_" + f in d else np.ones(len(pick))
            phi = np.where(np.isfinite(phi), phi, 1.0)
            dma = (-2.5 * np.log10(1 + (A - 1) * phi)).astype(np.float32)
            for p in ("ap_", "apa_", "apb_"):
                e[f"{p}{f}_{ep}"][pick] += dma
        a = S.class_A(e, "real", sig=sigA); b = S.class_B(e, "E2", sig=sigB); c = S.class_C(e, "real", sig=sigC)
        o = pd.DataFrame(dict(tile=tile, idx=pick, blend=blend, t0=t0, tE=tE, u0=u0, fs=fs, ref_F213=d["ref_F213"][pick],
                              dm35=-2.5 * np.log10(Aep[("F213", "E5")] / Aep[("F213", "E3")]), dm23=-2.5 * np.log10(Aep[("F213", "E3")] / Aep[("F213", "E2")]),
                              dm25=-2.5 * np.log10(Aep[("F213", "E5")] / Aep[("F213", "E2")]), dm12=-2.5 * np.log10(Aep[("F213", "E2")] / Aep[("F213", "E1")]),
                              inA0=a["a0"][pick], A1=a["a1"][pick], A2=a["a2"][pick], A3=a["a3"][pick], A4=a["a4"][pick], A5=a["a5"][pick], A6=a["a6"][pick],
                              obsD213=a["D213"][pick], inB0=b["b0"][pick], B1=b["b1"][pick], B4=b["b4"][pick], inC0=c["c0"][pick], C1=c["c1"][pick],
                              preA=rA["a6"][pick], preB=rB["b4"][pick], preC=rC["c1"][pick]))
        out.append(o)
    return pd.concat(out)


if __name__ == "__main__":
    nproc = int(sys.argv[1]); nth = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    tiles = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(S.TILES, "*.npz")))[::nth]
    with Pool(nproc) as p:
        R = [r for r in p.imap_unordered(run_tile, tiles, chunksize=4) if r is not None]
    I = pd.concat(R, ignore_index=True); I.to_csv(os.path.join(OUT, "injections.csv"), index=False)
    print("injections:", len(I), "in", len(R), "tiles; already selected before injection: A", int(I.preA.sum()), "B", int(I.preB.sum()), "C", int(I.preC.sum()))
    bins = [0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0, 9]
    rows = []
    for blend in (False, True):
        J = I[(I.blend == blend) & I.inA0]
        J = J.assign(b=pd.cut(J.dm35.abs(), bins))
        g = J.groupby("b", observed=True).agg(n=("A6", "size"), A1=("A1", "mean"), A2=("A2", "mean"), A3=("A3", "mean"), A4=("A4", "mean"), A5=("A5", "mean"), A6=("A6", "mean")).reset_index()
        g["blend"] = blend; rows.append(g)
    E = pd.concat(rows); E.to_csv(os.path.join(OUT, "efficiency_classA.csv"), index=False)
    pd.set_option("display.width", 200); print("class A efficiency vs true |dm(E3,E5)| (stars measured in F213+F184 at both dates):"); print(E.round(3).to_string(index=False))
    rows = []
    for blend in (False, True):
        J = I[I.blend == blend].copy()
        J["dmax"] = np.where(J.inB0, np.maximum.reduce([J.dm35.abs(), J.dm23.abs(), J.dm25.abs()]), J.dm35.abs())
        J["any"] = J.A6 | J.B4 | J.C1
        J = J.assign(b=pd.cut(J.dmax, bins), tb=pd.cut(J.tE, [1, 3, 10, 30, 100]))
        g = J.groupby("b", observed=True).agg(n=("any", "size"), A=("A6", "mean"), B=("B4", "mean"), C=("C1", "mean"), any=("any", "mean")).reset_index(); g["blend"] = blend; g["by"] = "dmax"
        h = J[J.dmax > 0.3].groupby("tb", observed=True).agg(n=("any", "size"), A=("A6", "mean"), B=("B4", "mean"), C=("C1", "mean"), any=("any", "mean")).reset_index().rename(columns={"tb": "b"}); h["blend"] = blend; h["by"] = "tE (dmax>0.3)"
        rows += [g, h]
    E2 = pd.concat(rows); E2.to_csv(os.path.join(OUT, "efficiency_any.csv"), index=False)
    print("any class vs largest true change among the good F213 dates covering the star:"); print(E2.round(3).to_string(index=False))
