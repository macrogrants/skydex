"""Bulge (1054) night-2 eclipse BLS search, one unit f*_n2_wfi*.npz.
Detrending copied from code/muse_occulters/02_bulge.py prep() (RULES s2).
Usage: 02_bulge.py --unit f0_n2_wfi01
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time, zlib
import numpy as np
import pandas as pd

WS = (1, 2, 3)
S_TRIG = 9.0; DEPTH_TRIG = 0.08; S_WIN = 4.5
BAD_PFLAG = (1 << 1) | (1 << 12)


def prep(F, Fap):
    n, ne = F.shape
    med = np.nanmedian(F, axis=1)
    nval = np.isfinite(F).sum(1)
    usable = (nval >= 0.6 * ne) & np.isfinite(med) & (med > 0)
    r = (F / med[:, None] - 1).astype("f4")
    r[~usable] = np.nan
    cm = np.nanmedian(r, axis=0)
    r = (r - cm[None, :]).astype("f4")
    r -= np.nanmedian(r, axis=1, keepdims=True)
    sig = 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r, axis=1, keepdims=True)), axis=1)
    with np.errstate(all="ignore"):
        z = r / sig[:, None]
    meda = np.nanmedian(Fap, axis=1)
    with np.errstate(all="ignore"):
        ra = (Fap / meda[:, None] - 1).astype("f4") - cm[None, :]
    ra[~usable] = np.nan
    ra -= np.nanmedian(np.where(np.isfinite(ra), ra, np.nan), axis=1, keepdims=True)
    siga = 1.4826 * np.nanmedian(np.abs(ra - np.nanmedian(ra, axis=1, keepdims=True)), axis=1)
    with np.errstate(all="ignore"):
        za = ra / siga[:, None]
    return dict(r=r, z=z.astype("f4"), rap=ra, zap=za.astype("f4"), med=med, meda=meda,
                sig=sig, siga=siga, usable=usable, cm=cm)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--unit", required=True)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", ".."))
    sys.path.insert(0, here)
    import bls_lib as B
    t0 = time.time()
    d = np.load(os.path.join(root, "work", "bulge", "lc", args.unit + ".npz"))
    F = np.array(d["psf_flux"], dtype="f4")
    bad = ~np.isfinite(F) | (F <= 0) | ((np.asarray(d["psf_flags"]) & BAD_PFLAG) != 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    F[bad] = np.nan
    Fap = np.array(d["aper02_flux"], dtype="f4")
    badap = ~np.isfinite(Fap) | (Fap <= 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    Fap[badap] = np.nan
    P = prep(F, Fap)
    z, r, zap, rap = P["z"], P["r"], P["zap"], P["rap"]
    mjd = np.asarray(d["mjd"], "f8"); t_d = mjd; t_h = (mjd - mjd.min()) * 24.0
    usable = P["usable"]
    mag = 31.4 - 2.5 * np.log10(np.where(P["med"] > 0, P["med"], np.nan))
    dxm = np.asarray(d["dx"], dtype="f4"); dym = np.asarray(d["dy"], dtype="f4")
    sig_r = P["sig"]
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
            base = dict(src="bulge1054", det=args.unit, date=2, mode=mode, sid=int(sidx),
                        ref_sid=int(sidx), ra=float(d["ra"][sidx]), dec=float(d["dec"][sidx]),
                        x=float(d["x"][sidx]), y=float(d["y"][sidx]),
                        mag=float(mag[sidx]), sigma_frac=float(sig_r[sidx]), sigma_r=float(sig_r[sidx]),
                        med_flux=float(P["med"][sidx]), S_box=float(Sb[sidx]), W_trig=W, istart_trig=i0,
                        depth_trig=float(dep), n_windows=len(wins),
                        windows_str=";".join(f"{a}:{b}:{c:.1f}" for a, b, c in wins))
            if len(wins) == 1 and dep >= 0.15 and Sb[sidx] >= 12:
                nsingle += 1
                base.update(cls="single_event"); rows.append(base); continue
            if len(wins) < 2:
                continue
            nA2 += 1
            best = None
            for bb in B.bls_best(t_d, rr[sidx], float(sig_r[sidx]), B.BULGE_BANDS):
                m = B.folded_metrics(t_d, rr[sidx], zz[sidx], rapp[sidx], dxm[sidx], dym[sidx],
                                     bb["period"], bb["transit_time"], bb["duration"], float(sig_r[sidx]))
                if best is None or (np.isfinite(m.get("snr", -np.inf)) and m["snr"] > best[0].get("snr", -np.inf)):
                    best = (m, bb)
            if best is None:
                continue
            m, bb = best
            ok, stage = B.passes_fold(m, src="bulge1054")
            npass += int(ok)
            base.update(cls="periodic", bls_period=bb["period"], bls_duration=bb["duration"],
                        bls_t0=bb["transit_time"], bls_power=bb["power"],
                        bls_depth_astropy=bb["depth_astropy"], pass_all=int(ok), fail_stage=stage, **m)
            rows.append(base)
        counts[mode] = dict(n_usable=int(usable.sum()), n_trigger=ntrig, n_A2=nA2,
                            n_single=nsingle, n_pass=npass)
        print(args.unit, mode, counts[mode], f"{time.time()-t0:.0f}s", flush=True)

    run_mode("real", z, r, zap, rap)
    run_mode("inverted", -z, -r, -zap, -rap)
    seed = 20261212 + zlib.crc32(args.unit.encode()) % 100000
    rng = np.random.default_rng(seed)
    perm = np.argsort(rng.random(z.shape), axis=1)
    run_mode("scrambled", np.take_along_axis(z, perm, axis=1), np.take_along_axis(r, perm, axis=1),
             np.take_along_axis(zap, perm, axis=1), np.take_along_axis(rap, perm, axis=1))

    outdir = os.path.join(root, "work", "muse_eclipse", "search"); os.makedirs(outdir, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(outdir, args.unit + ".csv"), index=False)
    meta = dict(src="bulge1054", det=args.unit, date=2, n_stars=int(n), n_exp=int(ne),
                n_usable=int(usable.sum()), span_h=float(t_h.max() - t_h.min()),
                mjd_min=float(mjd.min()), mjd_max=float(mjd.max()),
                counts=counts, seconds=float(time.time() - t0), seed=int(seed))
    with open(os.path.join(outdir, args.unit + ".json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(args.unit, "done", counts, f"{meta['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
