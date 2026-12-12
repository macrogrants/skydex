"""Bulge eclipse injections (RULES s6): box eclipses into raw fluxes of sampled
usable stars, identical detrending (ensemble cm fixed) + trigger/A2/BLS/cuts.
Usage: 04_inject_bulge.py --unit f0_n2_wfi05
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, time, zlib
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bls_lib as B

WS = (1, 2, 3)
PERIODS = [0.06, 0.12, 0.20]; DEPTHS = [0.10, 0.25, 0.50]; DUTIES = [0.05, 0.15]
NSAMP = 500
BAD_PFLAG = (1 << 1) | (1 << 12)


def run_star(t_d, t_h, zz_row, rr_row, rap_row, dx_row, dy_row, sig_r):
    Sb, Wb, Ib = B.best_box_ext(zz_row[None, :], t_h, WS)
    S = float(Sb[0]); W = int(Wb[0]); i0 = int(Ib[0])
    dep = B.depth_at(rr_row, i0, W) if i0 >= 0 else np.nan
    if not (S >= 9.0 and np.isfinite(dep) and dep >= 0.08):
        return dict(stage="trigger_fail", S_box=S, depth_trig=dep)
    wins = B.distinct_windows(zz_row, t_h, WS, 4.5)
    if len(wins) < 2:
        return dict(stage="A2_fail", S_box=S, depth_trig=dep, n_windows=len(wins))
    best = None
    for bb in B.bls_best(t_d, rr_row, float(sig_r), B.BULGE_BANDS):
        m = B.folded_metrics(t_d, rr_row, zz_row, rap_row, dx_row, dy_row,
                             bb["period"], bb["transit_time"], bb["duration"], float(sig_r))
        if best is None or (np.isfinite(m.get("snr", -np.inf)) and m["snr"] > best[0].get("snr", -np.inf)):
            best = (m, bb)
    if best is None:
        return dict(stage="bls_fail", S_box=S, depth_trig=dep, n_windows=len(wins))
    m, bb = best
    ok, stage = B.passes_fold(m, src="bulge1054")
    return dict(stage=("pass" if ok else f"fold:{stage}"), S_box=S, depth_trig=dep,
                n_windows=len(wins), rec_period=bb["period"], rec_duration=bb["duration"],
                rec_depth=m.get("depth", np.nan), rec_snr=m.get("snr", np.nan))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--unit", required=True)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", ".."))
    t0 = time.time()
    d = np.load(os.path.join(root, "work", "bulge", "lc", args.unit + ".npz"))
    F = np.array(d["psf_flux"], dtype="f4")
    bad = ~np.isfinite(F) | (F <= 0) | ((np.asarray(d["psf_flags"]) & BAD_PFLAG) != 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    F[bad] = np.nan
    Fap = np.array(d["aper02_flux"], dtype="f4")
    badap = ~np.isfinite(Fap) | (Fap <= 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    Fap[badap] = np.nan
    med = np.nanmedian(F, axis=1); nval = np.isfinite(F).sum(1); ne = F.shape[1]
    usable = (nval >= 0.6 * ne) & np.isfinite(med) & (med > 0)
    rfull = (F / med[:, None] - 1).astype("f4"); rfull[~usable] = np.nan
    cm = np.nanmedian(rfull, axis=0)
    mjd = np.asarray(d["mjd"], "f8"); t_d = mjd; t_h = (mjd - mjd.min()) * 24.0
    rng = np.random.default_rng(20261212 + zlib.crc32(args.unit.encode()) % 100000)
    ids_all = np.where(usable)[0]
    ids = np.sort(rng.choice(ids_all, size=min(NSAMP, len(ids_all)), replace=False))
    cells = [(p, dd, q) for p in PERIODS for dd in DEPTHS for q in DUTIES]
    assign = cells * (len(ids) // len(cells) + 1); rng.shuffle(assign); assign = assign[:len(ids)]
    Finj = np.array(F[ids], dtype="f4"); Fapinj = np.array(Fap[ids], dtype="f4")
    dxm = np.asarray(d["dx"], dtype="f4")[ids]; dym = np.asarray(d["dy"], dtype="f4")[ids]
    truth = []; tmin = float(t_d.min())
    for k, (per, dep, duty) in enumerate(assign):
        ph0 = float(rng.uniform(0, per))
        phase = ((t_d - (tmin + ph0)) / per) % 1.0
        model = np.where(phase < duty, 1.0 - dep, 1.0).astype("f4")
        Finj[k] *= model; Fapinj[k] *= model
        truth.append(dict(P_inj=per, depth_inj=dep, duty_inj=duty, ph0=ph0))
    with np.errstate(all="ignore"):
        rr = (Finj / med[ids][:, None] - 1).astype("f4") - cm[None, :]
        meda = np.nanmedian(Fapinj, axis=1)
        rap = (Fapinj / meda[:, None] - 1).astype("f4") - cm[None, :]
    rr -= np.nanmedian(rr, axis=1, keepdims=True)
    rap -= np.nanmedian(np.where(np.isfinite(rap), rap, np.nan), axis=1, keepdims=True)
    sig_r = 1.4826 * np.nanmedian(np.abs(rr - np.nanmedian(rr, axis=1, keepdims=True)), axis=1)
    with np.errstate(all="ignore"):
        zz = rr / sig_r[:, None]
    mag = 31.4 - 2.5 * np.log10(np.where(med[ids] > 0, med[ids], np.nan))
    rows = []
    for k in range(len(ids)):
        res = run_star(t_d, t_h, zz[k], rr[k], rap[k], dxm[k], dym[k], sig_r[k])
        per = truth[k]["P_inj"]; rec = res.get("rec_period", np.nan); harm = np.nan
        if np.isfinite(rec):
            harm = 1.0 if abs(rec - per) / per <= 0.03 else (2.0 if abs(rec - 2 * per) / (2 * per) <= 0.03 or abs(rec - per / 2) / (per / 2) <= 0.03 else 0.0)
        rows.append(dict(src="bulge1054", unit=args.unit, sid=int(ids[k]), mag=float(mag[k]),
                         sigma_r=float(sig_r[k]), **truth[k], **res, period_match=harm,
                         recovered=int(res["stage"] == "pass" and harm == 1.0)))
    od = os.path.join(root, "work", "muse_eclipse", "results"); os.makedirs(od, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(od, f"inj_{args.unit}.csv"), index=False)
    recdf = pd.DataFrame(rows)
    print(args.unit, "n", len(rows), "recovered", int(recdf.recovered.sum()),
          "pass_any", int((recdf.stage == "pass").sum()), f"{time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
