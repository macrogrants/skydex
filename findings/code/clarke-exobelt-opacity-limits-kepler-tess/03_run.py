"""Run the exobelt pipeline for every target: real transits, shifted-phase controls, injections.
Usage: 03_run.py [--only NAME] [--workers 4] [--synthetic]
Outputs: work/exobelt/runs/<planet>.json (+ _detail.npz for the real run).
"""
import os, sys, json, re, time, argparse
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "exobelt")
N_CTRL, N_INJ_PH, N_INJ_R, LEVELS = 24, 4, 3, (3.0, 6.0)


def slug(name): return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")


def siblings_of(row, ps):
    out = []
    for _, s in ps[(ps.hostname == row.hostname) & (ps.pl_name != row.pl_name)].iterrows():
        if np.isfinite(s.pl_orbper) and np.isfinite(s.pl_tranmid):
            d = s.pl_trandur / 24 if np.isfinite(s.pl_trandur) and s.pl_trandur > 0 else 0.15
            k = s.pl_ratror if np.isfinite(s.pl_ratror) else (s.pl_rade * 6378.1 / (s.st_rad * 695700.0) if np.isfinite(s.pl_rade) and np.isfinite(s.st_rad) else np.nan)
            out.append((float(s.pl_orbper), float(s.pl_tranmid), float(d), float(k)))
    return out


def control_shifts(cfg, n_want=N_CTRL):
    P, Hm, Hb, T14 = cfg["P"], cfg["Hm"], cfg["Hb"], cfg["T14_0"]
    lo = 2 * Hm + Hb + cfg.get("S", 0.0); sec = T14 / 2 + Hm + Hb
    for N in (24, 48, 96, 192, 384):
        d = P * (np.arange(N) + 0.5) / N
        ok = (d >= lo) & (d <= P - lo) & (np.abs(d - P / 2) >= sec)
        if ok.sum() >= n_want or N == 384:
            d = d[ok]
            if d.size > n_want: d = d[np.round(np.linspace(0, d.size - 1, n_want)).astype(int)]
            return d
    return np.array([])


def all_centres(t, cfg, real):
    """Transit centre for every epoch inside the data, carrying the fitted timing offsets."""
    n, lin = pl.epochs(t, cfg["P"], cfg["tc0"], 0.0, 0.0)
    ep = np.array(real["ep"]); tc = np.array(real["tc"])
    off = tc - (cfg["tc0"] + ep * cfg["P"])
    o = np.argsort(ep)
    return n, lin + np.interp(n, ep[o], off[o])


def process(name, lc_override=None, verbose=False):
    t00 = time.time()
    tg = pd.read_csv(os.path.join(W, "targets", "targets.csv")); ps = pd.read_csv(os.path.join(W, "targets", "pscomppars_transiting.csv"))
    row = tg[tg.pl_name == name].iloc[0]
    sib = siblings_of(row, ps)
    host = slug(row.hostname) + "__" + row.cadence
    lc = lc_override if lc_override is not None else np.load(os.path.join(W, "lc", host + ".npz"))
    out_json = os.path.join(W, "runs", slug(name) + ".json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    res = {"name": name, "group": row.group, "cadence": row.cadence, "status": "ok", "tiers": {}}
    cfg0 = pl.make_cfg(row, sib)
    tiers = ["near", "far"] if cfg0["two_tier"] else ["single"]
    for tier in tiers:
        res["tiers"][tier] = process_tier(row, sib, lc, tier, out_json)
        json.dump(res, open(out_json, "w"))
    bad = [v["status"] for v in res["tiers"].values() if v["status"] != "ok"]
    if len(bad) == len(tiers): res["status"] = bad[0]
    res["runtime_s"] = time.time() - t00
    json.dump(res, open(out_json, "w"))
    if verbose: print(name, res["status"], f"{res['runtime_s']:.0f}s", flush=True)
    return res


def process_tier(row, sib, lc, tier, out_json):
    cfg = pl.make_cfg(row, sib, tier=tier)
    t, f = pl.prepare_lc(lc, cfg)
    res = {"status": "ok"}

    def fail(msg):
        res["status"] = msg; return res
    first = pl.run(t, f, cfg)
    if first is None: return fail("no usable transit windows")
    res["first_pass_theta"] = first["theta"]
    cfg = pl.make_cfg(row, sib, fit=first["theta"], tier=tier)           # windows and mask rebuilt from the fitted duration
    t, f = pl.prepare_lc(lc, cfg)
    res["cfg"] = {k: v for k, v in cfg.items()}
    real = pl.run(t, f, cfg, want_detail=True)
    if real is None: return fail("no usable transit windows")
    det = real.pop("_detail")
    np.savez_compressed(out_json.replace(".json", f"_{tier}_detail.npz"), **det)
    res["real"] = real
    if real["nwin"] < 2: return fail("fewer than 2 transits")
    if real["track"] is not None and real["track"][0] < 0.6 * sum(real["track"]):
        return fail(f"transit times not tracked ({real['track'][0]} found, {real['track'][1]} missed)")
    if real["dchi2_transit"] < 25: return fail("transit not recovered at 5 sigma with the archive ephemeris")
    mode = real["mode"]; theta = np.array(real["theta"])
    n_all, tc_all = all_centres(t, cfg, real)
    j = np.clip(np.searchsorted(tc_all, t), 1, tc_all.size - 1)
    near = np.where(np.abs(t - tc_all[j - 1]) < np.abs(t - tc_all[j]), tc_all[j - 1], tc_all[j])
    cut = np.abs(t - near) > cfg["Hm"]                                   # real transits (and any real belt) cut out
    tcut, fcut = t[cut], f[cut]
    shifts = control_shifts(cfg)
    res["shifts"] = shifts.tolist()
    if shifts.size < 8: return fail(f"only {shifts.size} control phases")
    T = pl.Templates(cfg["P"], cfg["Hm"] + cfg["Hb"], cfg["exp"])
    ctrl = []
    for d in shifts:
        fi = pl.inject(tcut, fcut, cfg, theta, tc_all + d, T=T)
        ctrl.append(pl.run(tcut, fi, cfg, shift=d, mode=mode))
    res["controls"] = ctrl
    good = [c for c in ctrl if c is not None]
    if len(good) < 8: return fail(f"only {len(good)} controls ran")
    c0 = np.array([c["stats"]["all"]["chi0"] for c in good])
    semp = c0.std(0, ddof=1)
    r_grid = np.array(cfg["r_grid"])
    ir = np.unique(np.round(np.linspace(0, r_grid.size - 1, N_INJ_R)).astype(int))
    iph = np.unique(np.round(np.linspace(0, shifts.size - 1, N_INJ_PH + 2)[1:-1]).astype(int))
    inj = []
    for ip in iph:
        if ctrl[ip] is None: continue
        for i in ir:
            for lev in LEVELS:
                chi = lev * semp[i]
                fi = pl.inject(tcut, fcut, cfg, theta, tc_all + shifts[ip], chi0=chi, r_Rp=r_grid[i], T=T)
                r = pl.run(tcut, fi, cfg, shift=shifts[ip], mode=mode)
                inj.append({"phase": int(ip), "ir": int(i), "r": float(r_grid[i]), "level": lev, "chi0_inj": float(chi),
                            "chi0_hat": (r["stats"]["all"]["chi0"][i] if r else None),
                            "chi0_ctrl": ctrl[ip]["stats"]["all"]["chi0"][i]})
    res["injections"] = inj
    return res


def synthetic():
    """Mechanical test on pure white noise: is the belt amplitude unbiased and is z ~ N(0,1)?"""
    rng = np.random.default_rng(1)
    row = pd.Series(dict(pl_name="synthetic b", hostname="synthetic", cadence="kepler_sc", pl_orbper=20.0, pl_tranmid=2454833.0 + 5.0,
                         k=0.09, b=0.3, T14_h=5.0, st_teff=6000.0, rmin_Rp=2.0, rH_Rp=14.0, ttv_flag=0))
    cfg = pl.make_cfg(row, [])
    t = np.arange(0, 400, cfg["exp"]); sig = 3e-4
    T = pl.Templates(cfg["P"], cfg["Hm"] + cfg["Hb"], cfg["exp"])
    q1, q2 = pl.u_to_q(0.4, 0.27)
    th = np.array([0.09, 5.0 / 24, 0.3, q1, q2, 0, 0])
    n, tcs = pl.epochs(t, cfg["P"], cfg["tc0"], 0.0, 0)
    rg = np.array(cfg["r_grid"]); print("r grid (R_p):", rg, "Hm, Hb (d):", cfg["Hm"], cfg["Hb"])
    Z = []; rec = []
    for trial in range(12):
        f = 1 + sig * rng.standard_normal(t.size) + 2e-4 * np.sin(2 * np.pi * t / 7.3 + trial)
        f0 = pl.inject(t, f, cfg, th, tcs, T=T)
        r0 = pl.run(t, f0, cfg)
        z0 = np.array(r0["stats"]["all"]["chi0"]) / np.array(r0["stats"]["all"]["sig"]); Z.append(z0)
        i = 4; chi = 8 * r0["stats"]["all"]["sig"][i]
        f1 = pl.inject(t, f, cfg, th, tcs, chi0=chi, r_Rp=rg[i], T=T)
        r1 = pl.run(t, f1, cfg, mode=r0["mode"])
        rec.append((r1["stats"]["all"]["chi0"][i] - r0["stats"]["all"]["chi0"][i]) / chi)
        if trial == 0: print("theta fit", np.round(r0["theta"], 5), "true", np.round(th, 5), "mode", r0["mode"], "nwin", r0["nwin"], "leak", r0["leak"],
                             "sigma_formal(chi0)", np.round(r0["stats"]["all"]["sig"], 6))
    Z = np.array(Z)
    print("null z: mean per radius", np.round(Z.mean(0), 2), "std per radius", np.round(Z.std(0, ddof=1), 2))
    print("injection slope (8 sigma at r index 4):", np.round(rec, 3), "median", np.median(rec))


def process_safe(n):
    try:
        r = process(n); return (n, r["status"], round(r.get("runtime_s", 0)))
    except Exception as e:
        import traceback; return (n, "ERROR " + repr(e), traceback.format_exc()[-600:])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--redo", action="store_true")
    a = ap.parse_args()
    if a.synthetic: synthetic(); sys.exit()
    tg = pd.read_csv(os.path.join(W, "targets", "targets.csv"))
    names = [a.only] if a.only else list(tg.pl_name)
    if not a.redo: names = [n for n in names if not os.path.exists(os.path.join(W, "runs", slug(n) + ".json")) or
                            "runtime_s" not in json.load(open(os.path.join(W, "runs", slug(n) + ".json")))]
    if len(names) == 1 or a.workers == 1:
        for n in names: process(n, verbose=True)
    else:
        import multiprocessing as mp
        with mp.Pool(a.workers, maxtasksperchild=1) as pool:
            for r in pool.imap_unordered(process_safe, names): print(r, flush=True)


