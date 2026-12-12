"""M13 (1055) eclipse BLS search, one set (detector x date).
Usage: 01_m13.py --det wfi01 --date 0
Modes real / inverted / scrambled through identical code (RULES s3-s4).
Outputs: work/muse_eclipse/search/m13_<det>_d<date>.csv/.json
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time, zlib
import numpy as np

WS = (2, 4, 8, 16, 32)
S_TRIG = 9.0; DEPTH_TRIG = 0.08; S_WIN = 5.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--det", required=True); ap.add_argument("--date", type=int, required=True)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", ".."))
    os.environ["MUSE_LCSRC"] = os.path.join(root, "work", "m13", "lc")
    sys.path.insert(0, here)
    import lcprep as L
    import bls_lib as B

    t0 = time.time()
    S = L.load_set(args.det, args.date, names=("psf", "ap02", "ap04", "dx", "dy", "iflag", "pflag", "err"))
    ref, inf = S["ref"], S["inf"]
    t_h = S["t"]; t_d = inf.mjd_mid.values.astype("f8")
    F = L.valid_flux(S, "psf")
    D = L.detrend(F, ref, inf, decor=True, keep_cm=True)
    z, r = D["z"], D["r"]
    dxm = np.array(S["dx"], dtype="f4"); dym = np.array(S["dy"], dtype="f4")
    Fap = L.valid_flux(S, "ap02")
    medap = np.nanmedian(Fap, axis=1)
    rap = (Fap / medap[:, None] - 1).astype("f4") - D["cm"]
    usable = D["usable"]
    rap[~usable] = np.nan
    sigap = L._mad(rap, axis=1)
    with np.errstate(all="ignore"):
        zap = rap / sigap[:, None]
    zap[:, D["bad_exp"]] = np.nan; rap[:, D["bad_exp"]] = np.nan
    dxm[:, D["bad_exp"]] = np.nan; dym[:, D["bad_exp"]] = np.nan
    mag = D["mag"]; sigma = D["sigma"]; med = D["med"]
    sig_r = L._mad(r, axis=1)
    n, ne = z.shape
    rows = []; counts = {}

    def run_mode(mode, zz, rr, zapp, rapp):
        Sb, Wb, Ib = B.best_box_ext(zz, t_h, WS)
        trig_idx = np.where(usable & (Sb >= S_TRIG))[0]
        ntrig = 0; nA2 = 0; nsingle = 0; npass = 0
        for sidx in trig_idx:
            i0 = int(Ib[sidx]); W = int(Wb[sidx])
            dep = B.depth_at(rr[sidx], i0, W)
            if not (np.isfinite(dep) and dep >= DEPTH_TRIG):
                continue
            ntrig += 1
            wins = B.distinct_windows(zz[sidx], t_h, WS, S_WIN)
            base = dict(src="m13", det=args.det, date=args.date, mode=mode, sid=int(sidx),
                        ref_sid=int(ref.sid.values[sidx]) if "sid" in ref else int(sidx),
                        ra=float(ref.ra.values[sidx]) if "ra" in ref else np.nan,
                        dec=float(ref.dec.values[sidx]) if "dec" in ref else np.nan,
                        x=float(ref.x_psf.values[sidx]), y=float(ref.y_psf.values[sidx]),
                        mag=float(mag[sidx]), sigma_frac=float(sigma[sidx]), sigma_r=float(sig_r[sidx]),
                        med_flux=float(med[sidx]), S_box=float(Sb[sidx]), W_trig=W, istart_trig=i0,
                        depth_trig=float(dep), n_windows=len(wins),
                        windows_str=";".join(f"{a}:{b}:{c:.1f}" for a, b, c in wins))
            if len(wins) == 1 and dep >= 0.15 and Sb[sidx] >= 12:
                nsingle += 1
                base.update(cls="single_event")
                rows.append(base)
                continue
            if len(wins) < 2:
                continue
            nA2 += 1
            best = None
            for bb in B.bls_best(t_d, rr[sidx], float(sig_r[sidx]), B.M13_BANDS):
                m = B.folded_metrics(t_d, rr[sidx], zz[sidx], rapp[sidx], dxm[sidx], dym[sidx],
                                     bb["period"], bb["transit_time"], bb["duration"], float(sig_r[sidx]))
                if best is None or (np.isfinite(m.get("snr", -np.inf)) and m["snr"] > best[0].get("snr", -np.inf)):
                    best = (m, bb)
            if best is None:
                continue
            m, bb = best
            ok, stage = B.passes_fold(m)
            npass += int(ok)
            base.update(cls="periodic", bls_period=bb["period"], bls_duration=bb["duration"],
                        bls_t0=bb["transit_time"], bls_power=bb["power"],
                        bls_depth_astropy=bb["depth_astropy"], pass_all=int(ok), fail_stage=stage, **m)
            rows.append(base)
        counts[mode] = dict(n_usable=int(usable.sum()), n_trigger=ntrig, n_A2=nA2,
                            n_single=nsingle, n_pass=npass)
        print(args.det, args.date, mode, counts[mode], f"{time.time()-t0:.0f}s", flush=True)

    run_mode("real", z, r, zap, rap)
    run_mode("inverted", -z, -r, -zap, -rap)
    seed = 20261212 + zlib.crc32(f"m13_{args.det}_{args.date}".encode()) % 100000
    rng = np.random.default_rng(seed)
    perm = np.argsort(rng.random(z.shape), axis=1)
    run_mode("scrambled", np.take_along_axis(z, perm, axis=1), np.take_along_axis(r, perm, axis=1),
             np.take_along_axis(zap, perm, axis=1), np.take_along_axis(rap, perm, axis=1))

    outdir = os.path.join(root, "work", "muse_eclipse", "search"); os.makedirs(outdir, exist_ok=True)
    base = f"m13_{args.det}_d{args.date}"
    import pandas as pd
    pd.DataFrame(rows).to_csv(os.path.join(outdir, base + ".csv"), index=False)
    meta = dict(src="m13", det=args.det, date=args.date, n_stars=int(n), n_exp=int(ne),
                n_usable=int(usable.sum()), span_h=float(t_h.max() - t_h.min()),
                counts=counts, seconds=float(time.time() - t0), seed=int(seed))
    with open(os.path.join(outdir, base + ".json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(base, "done", meta["counts"], f"{meta['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
