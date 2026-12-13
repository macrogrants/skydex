"""Single-cluster brightening search, one unit. RULES frozen 2026-12-13.
Usage: 01_search.py --unit f0_n2_wfi01
Modes real/inverted/shuffled through identical screen()."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time, zlib
import numpy as np
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import prep_lib as PL

BAD_PFLAG = (1 << 1) | (1 << 12)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--unit", required=True)
    args = ap.parse_args(); t0 = time.time()
    d = np.load(os.path.join(ROOT, "work", "bulge", "lc", args.unit + ".npz"))
    F = np.array(d["psf_flux"], dtype="f4")
    bad = ~np.isfinite(F) | (F <= 0) | ((np.asarray(d["psf_flags"]) & BAD_PFLAG) != 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    F[bad] = np.nan
    Fap = np.array(d["aper02_flux"], dtype="f4")
    badap = ~np.isfinite(Fap) | (Fap <= 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    Fap[badap] = np.nan
    P = PL.prep(F, Fap)
    r, rap, sig = P["r"], P["rap"], P["sig"]
    mjd = np.asarray(d["mjd"], "f8")
    lab, clist = PL.clusters_of(mjd)
    dxm = np.asarray(d["dx"], dtype="f4"); dym = np.asarray(d["dy"], dtype="f4")
    usable = P["usable"]
    searched = usable & np.isfinite(sig) & (sig > 0) & (sig <= 0.025)
    with np.errstate(all="ignore"):
        mag = 31.4 - 2.5 * np.log10(np.where(P["med"] > 0, P["med"], np.nan))
    sharp_med = np.nanmedian(np.asarray(d["sharpness"], dtype="f4"), axis=1)

    def run(mode, rr, ra, dxx, dyy):
        rows = PL.screen(rr, ra, sig, dxx, dyy, clist, searched)
        for row in rows:
            i = row["sid"]
            row.update(unit=args.unit, mode=mode, ra=float(d["ra"][i]), dec=float(d["dec"][i]),
                       x=float(d["x"][i]), y=float(d["y"][i]), mag=float(mag[i]),
                       sigma_frac=float(sig[i]), nn_distance=float(d["nn_distance"][i]),
                       sharpness_med=float(sharp_med[i]), med_flux=float(P["med"][i]),
                       cluster_mjd=float(np.nanmean(mjd[clist[row["cluster"]]])))
        cnt = dict(n_stars=int(len(sig)), n_usable=int(usable.sum()),
                   n_searched=int(searched.sum()), n_clusters=len(clist),
                   n_multi=int(sum(1 for c in clist if len(c) >= 3)),
                   n_C123=int(len(rows)),
                   n_pass_C1C6=int(sum(x["pass_C1_C6"] for x in rows)),
                   n_pass_allcat=int(sum(x["pass_all_cat"] for x in rows)))
        print(args.unit, mode, cnt, f"{time.time()-t0:.0f}s", flush=True)
        return rows, cnt

    allrows = []; counts = {}
    rows, counts["real"] = run("real", r, rap, dxm, dym); allrows += rows
    rows, counts["inverted"] = run("inverted", -r, -rap, dxm, dym); allrows += rows
    seed = 20261213 + zlib.crc32(args.unit.encode()) % 100000
    rng = np.random.default_rng(seed)
    perm = np.argsort(rng.random(r.shape), axis=1)
    rs = np.take_along_axis(r, perm, axis=1); ras = np.take_along_axis(rap, perm, axis=1)
    dxs = np.take_along_axis(dxm, perm, axis=1); dys = np.take_along_axis(dym, perm, axis=1)
    rows, counts["shuffled"] = run("shuffled", rs, ras, dxs, dys); allrows += rows

    outdir = os.path.join(ROOT, "work/muse_bulgesn/search"); os.makedirs(outdir, exist_ok=True)
    if allrows:
        pd.DataFrame(allrows).to_csv(os.path.join(outdir, args.unit + ".csv"), index=False)
    meta = dict(unit=args.unit, counts=counts, exps=[str(e) for e in d["exp"]],
                mjd=mjd.tolist(), clusters=[c.tolist() for c in clist], seconds=time.time() - t0)
    json.dump(meta, open(os.path.join(outdir, args.unit + "_meta.json"), "w"))
    print("DONE", args.unit, counts)


if __name__ == "__main__":
    main()
