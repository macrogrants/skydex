"""M13 eclipse injections (RULES s6): box eclipses into raw fluxes of sampled
usable stars, identical detrending (detrend_subset) + trigger/A2/BLS/cuts.
Usage: 03_inject_m13.py --det wfi05 --date 0
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time
import numpy as np
import pandas as pd

WS = (2, 4, 8, 16, 32)
PERIODS = [0.06, 0.12, 0.30, 0.60]; DEPTHS = [0.10, 0.25, 0.50]; DUTIES = [0.05, 0.15]
NSAMP = 600


def run_star(B, t_d, t_h, zz_row, rr_row, rap_row, dx_row, dy_row, sig_r):
    Sb, Wb, Ib = B.best_box_ext(zz_row[None, :], t_h, WS)
    S = float(Sb[0]); W = int(Wb[0]); i0 = int(Ib[0])
    dep = B.depth_at(rr_row, i0, W) if i0 >= 0 else np.nan
    if not (S >= 9.0 and np.isfinite(dep) and dep >= 0.08):
        return dict(stage="trigger_fail", S_box=S, depth_trig=dep)
    wins = B.distinct_windows(zz_row, t_h, WS, 5.0)
    if len(wins) < 2:
        return dict(stage="A2_fail", S_box=S, depth_trig=dep, n_windows=len(wins))
    best = None
    for bb in B.bls_best(t_d, rr_row, float(sig_r), B.M13_BANDS):
        m = B.folded_metrics(t_d, rr_row, zz_row, rap_row, dx_row, dy_row,
                             bb["period"], bb["transit_time"], bb["duration"], float(sig_r))
        if best is None or (np.isfinite(m.get("snr", -np.inf)) and m["snr"] > best[0].get("snr", -np.inf)):
            best = (m, bb)
    if best is None:
        return dict(stage="bls_fail", S_box=S, depth_trig=dep, n_windows=len(wins))
    m, bb = best
    ok, stage = B.passes_fold(m, src="m13")
    return dict(stage=("pass" if ok else f"fold:{stage}"), S_box=S, depth_trig=dep,
                n_windows=len(wins), rec_period=bb["period"], rec_duration=bb["duration"],
                rec_depth=m.get("depth", np.nan), rec_snr=m.get("snr", np.nan))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--det", required=True); ap.add_argument("--date", type=int, default=0)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", ".."))
    os.environ["MUSE_LCSRC"] = os.path.join(root, "work", "m13", "lc")
    sys.path.insert(0, here)
    import lcprep as L
    import bls_lib as B
    t0 = time.time()
    S = L.load_set(args.det, args.date, names=("psf", "ap02", "dx", "dy", "iflag", "pflag", "err"))
    ref, inf = S["ref"], S["inf"]
    t_h = S["t"]; t_d = inf.mjd_mid.values.astype("f8")
    F = L.valid_flux(S, "psf")
    P = L.prep(F, ref, keep_cm=True)
    D = L.finish(P["r"], ref, inf, good=P["good"], cm_med=P["cm_med"], decor=True)
    usable = P["usable"]
    Fap = L.valid_flux(S, "ap02")
    rng = np.random.default_rng(20261212 + args.date * 1000 + int(args.det[3:]))
    ids_all = np.where(usable)[0]
    ids = np.sort(rng.choice(ids_all, size=min(NSAMP, len(ids_all)), replace=False))
    cells = [(p, d, q) for p in PERIODS for d in DEPTHS for q in DUTIES]
    assign = cells * (len(ids) // len(cells) + 1)
    rng.shuffle(assign); assign = assign[:len(ids)]
    Finj = np.array(F[ids], dtype="f4"); Fapinj = np.array(Fap[ids], dtype="f4")
    dxm = np.array(S["dx"], dtype="f4")[ids]; dym = np.array(S["dy"], dtype="f4")[ids]
    truth = []
    tmin = float(t_d.min())
    for k, (per, dep, duty) in enumerate(assign):
        ph0 = rng.uniform(0, per)
        phase = ((t_d - (tmin + ph0)) / per) % 1.0
        model = np.where(phase < duty, 1.0 - dep, 1.0).astype("f4")
        Finj[k] = Finj[k] * model; Fapinj[k] = Fapinj[k] * model
        truth.append(dict(P_inj=per, depth_inj=dep, duty_inj=duty, ph0=ph0))
    out = L.detrend_subset(Finj, ids, P, D, ref, inf, decor=True)
    zz, rr = out["z"], out["r"]
    medap = np.nanmedian(Fapinj, axis=1)
    with np.errstate(all="ignore"):
        rap = (Fapinj / medap[:, None] - 1).astype("f4") - P["cm"][ids]
    rap[:, D["bad_exp"]] = np.nan
    dxm[:, D["bad_exp"]] = np.nan; dym[:, D["bad_exp"]] = np.nan
    sig_r = L._mad(rr, axis=1)
    rows = []
    for k in range(len(ids)):
        res = run_star(B, t_d, t_h, zz[k], rr[k], rap[k], dxm[k], dym[k], sig_r[k])
        per = truth[k]["P_inj"]
        rec = res.get("rec_period", np.nan)
        harm = np.nan
        if np.isfinite(rec):
            harm = 1.0 if abs(rec - per) / per <= 0.03 else (2.0 if abs(rec - 2 * per) / (2 * per) <= 0.03 or abs(rec - per / 2) / (per / 2) <= 0.03 else 0.0)
        rows.append(dict(src="m13", det=args.det, date=args.date, sid=int(ids[k]),
                         mag=float(out["mag"][k]), sigma_r=float(sig_r[k]),
                         **truth[k], **res, period_match=harm,
                         recovered=int(res["stage"] == "pass" and harm == 1.0)))
    base = f"inj_m13_{args.det}_d{args.date}"
    od = os.path.join(root, "work", "muse_eclipse", "results"); os.makedirs(od, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(od, base + ".csv"), index=False)
    rec = pd.DataFrame(rows)
    print(base, "n", len(rows), "recovered", int(rec.recovered.sum()),
          "pass_anyperiod", int((rec.stage == "pass").sum()), f"{time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
