#!/usr/bin/env python
"""Step 1: own detrending, Lomb-Scargle period search, dip filter, controls and injections for one
(detector, date) set, or all sets in parallel.

  01_search.py --nproc 6            (all 36 sets; resumable)
  01_search.py --det wfi01 --date 1

Outputs in work/lmcvar/s1/:  {det}_d{date}_stars.parquet  (one row per reference star: real, shuffled and
block-shuffled period-search statistics, dip statistics), {det}_d{date}_r.npy (detrended fractional
residuals, float16), {det}_d{date}_rap.npz (0.2" aperture residuals of loosely selected stars),
{det}_d{date}_meta.npz (times, rejected exposures), {det}_d1_inj_sin.parquet / _inj_ecl.parquet.
"""
import os, sys, argparse, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

OUT = os.path.join(V.W, "s1")
NINJ_SIN, NINJ_ECL = 3000, 1500


def ecl_signal(t, P, depth, durfrac, sec, ph0):
    """Trapezoidal eclipses: primary of `depth` at phase 0, secondary of depth*sec at phase 0.5."""
    ph = ((t[None] / P[:, None] + ph0[:, None] + 0.5) % 1.0) - 0.5
    def trap(x, d):
        h = d[:, None] / 2; ing = 0.2 * d[:, None]
        return np.clip((h - np.abs(x)) / ing, 0, 1)
    s = -depth[:, None] * trap(ph, durfrac)
    ph2 = ((t[None] / P[:, None] + ph0[:, None]) % 1.0) - 0.5
    s += -(depth * sec)[:, None] * trap(ph2, durfrac)
    return s


def analyse(t, r, good, gls, sig, tag, do_dip=True, rng=None):
    Q = gls.nuis.Q if gls.nuis is not None else None
    b = gls.best(r)
    d = {f"{tag}f": b["f"], f"{tag}p": b["p"], f"{tag}Z": b["Z"], f"{tag}con": b["contrast"], f"{tag}f_all": b["f_all"],
         f"{tag}p_all": b["p_all"], f"{tag}p2": b["p2"], f"{tag}f2nd": b["f2nd"], f"{tag}p2nd": b["p2nd"], f"{tag}edge": b["edge"]}
    rat = np.full(len(r), np.nan); dph = np.full(len(r), np.nan); amp = np.full(len(r), np.nan)
    for s0 in range(0, len(r), 5000):
        sl = slice(s0, s0 + 5000)
        rat[sl], dph[sl] = V.split_test(t, r[sl], b["f"][sl], good, Q=Q)
        c, _, _, _ = V.sinfit(t[good], r[sl][:, good], b["f"][sl], Q=Q); amp[sl] = np.hypot(c[:, 1], c[:, 2])
    d[f"{tag}split_ratio"] = rat; d[f"{tag}split_dph"] = dph; d[f"{tag}amp"] = amp
    if do_dip:
        S, i0, w = V.dip_filter(r, sig, good, -1.0)
        d[f"{tag}dipS"] = S; d[f"{tag}dip_i0"] = i0; d[f"{tag}dip_w"] = w
    return d


def run(det, date):
    tag = f"{det}_d{date}"; done = os.path.join(OUT, tag + ".done")
    if os.path.exists(done): return tag + " (skipped)"
    t0 = time.time()
    D = V.load(det, date)
    ref, t = D["ref"], D["t"]
    R = V.detrend_set(D, "F", use_nuis=(date == 1))
    r = R["r"]; good = ~R["badexp"]; nuis = R["nuis"]
    srch, nval = V.searched_mask(D, R)
    sig = V.mad(r, axis=1)
    idx = np.where(srch)[0]
    gls = V.GLS(t, good, nuis)
    if date == 0:      # short date: informational search only up to T/2.5
        gls.band = (gls.f >= 2.5 / gls.T) & (gls.f <= 1 / V.PMIN_D)
    st = pd.DataFrame(dict(sid=ref.sid.values, ra=ref.ra.values, dec=ref.dec.values, x=ref.x_psf.values, y=ref.y_psf.values,
                           mag=R["mag"].astype("f4"), med=R["med"].astype("f4"), sig=sig.astype("f4"), nval=nval, searched=srch,
                           satfrac=D["satfrac"], pp_amp=R["pp_amp"], nn=ref.nn_distance.values, sharp=ref.sharpness.values,
                           ext=ref.is_extended.values))
    st["det"] = det; st["date"] = date
    rs = r[idx]; ss = sig[idx]
    res = analyse(t, rs, good, gls, ss, "")
    rng = np.random.default_rng(1000 * int(det[3:]) + date)
    sh = V.shuffle_rows(rs, good, rng)
    if nuis is not None: sh = nuis.proj(sh)
    res.update(analyse(t, sh, good, gls, ss, "sh_"))
    bs = V.block_shuffle(rs, rng)
    res.update(analyse(t, bs, good, gls, ss, "bs_", do_dip=False))
    S, i0, w = V.dip_filter(rs, ss, good, +1.0)
    res.update(inv_dipS=S, inv_dip_i0=i0, inv_dip_w=w)
    del sh, bs
    # aperture series: own common mode, same pixel-phase treatment
    Ra = V.detrend_set(D, "Fap", badexp=R["badexp"], cm=None, nuis=nuis, use_nuis=(date == 1))
    ra_ = Ra["r"]
    amp_ap = np.full(len(idx), np.nan)
    for s0 in range(0, len(idx), 5000):
        sl = slice(s0, s0 + 5000)
        c, _, _, _ = V.sinfit(t[good], ra_[idx[sl]][:, good], res["f"][sl], Q=(nuis.Q if nuis is not None else None)); amp_ap[sl] = np.hypot(c[:, 1], c[:, 2])
    res["amp_ap"] = amp_ap; res["sig_ap"] = V.mad(ra_[idx], axis=1)
    Sa, ia, wa = V.dip_filter(ra_[idx], res["sig_ap"], good, -1.0)
    res.update(ap_dipS=Sa, ap_dip_i0=ia, ap_dip_w=wa)
    for k, v in res.items():
        col = np.full(len(st), np.nan); col[idx] = v; st[k] = col
    os.makedirs(OUT, exist_ok=True)
    st.to_parquet(os.path.join(OUT, tag + "_stars.parquet"))
    np.save(os.path.join(OUT, tag + "_r.npy"), r.astype("f2"))
    keep = idx[(res["Z"] >= 15) | (res["dipS"] >= 6) | (res["inv_dipS"] >= 8)]
    np.savez_compressed(os.path.join(OUT, tag + "_rap.npz"), sid=ref.sid.values[keep], rap=ra_[keep].astype("f2"))
    np.savez(os.path.join(OUT, tag + "_meta.npz"), t=t, mjd=D["mjd"], good=good, f=gls.f, T=gls.T, dt=gls.dt, fd=gls.fd, ret=gls.ret,
             band=gls.band, lab=(nuis.lab if nuis is not None else np.zeros(0)), npar=gls.npar)
    del ra_, Ra
    # ---- injections (date B only): through detrending with the ensemble common mode, then identical analysis
    if date == 1:
        rng = np.random.default_rng(777 + int(det[3:]))
        for kind, n in (("sin", NINJ_SIN), ("ecl", NINJ_ECL)):
            ii = rng.choice(idx, n, replace=False)
            if kind == "sin":
                P = np.exp(rng.uniform(np.log(V.PMIN_D), np.log(V.PMAX_D), n)); A = np.exp(rng.uniform(np.log(0.002), np.log(0.3), n))
                ph0 = rng.uniform(0, 1, n)
                s = A[:, None] * np.sin(2 * np.pi * (t[None] / P[:, None] + ph0[:, None]))
                inj = pd.DataFrame(dict(sid=ref.sid.values[ii], P=P, A=A, ph0=ph0))
            else:
                P = np.exp(rng.uniform(np.log(2 / 24), np.log(20 / 24), n)); dep = np.exp(rng.uniform(np.log(0.02), np.log(0.6), n))
                dur = rng.uniform(0.05, 0.15, n); sec = rng.uniform(0, 1, n); ph0 = rng.uniform(0, 1, n)
                s = ecl_signal(t, P, dep, dur, sec, ph0)
                inj = pd.DataFrame(dict(sid=ref.sid.values[ii], P=P, depth=dep, durfrac=dur, sec=sec, ph0=ph0))
            Fin = D["F"][ii] * (1 + s).astype("f4")
            Ri = V.detrend_set(D, "F", cm=R["cm"], idx=ii, Fin=Fin, badexp=R["badexp"], nuis=nuis, use_nuis=True)
            si = V.mad(Ri["r"], axis=1)
            ri = analyse(t, Ri["r"], good, gls, si, "")
            for k, v in ri.items(): inj[k] = v
            inj["mag"] = R["mag"][ii]; inj["sig0"] = sig[ii]; inj["sig"] = si; inj["det"] = det
            pos = {s_: k for k, s_ in enumerate(idx)}
            inj["Z0_noinj"] = res["Z"][[pos[i] for i in ii]]
            inj.to_parquet(os.path.join(OUT, f"{tag}_inj_{kind}.parquet"))
    open(done, "w").write(f"{time.time() - t0:.0f} s, {len(st)} stars, {int(srch.sum())} searched, {int((~good).sum())} exposures rejected\n")
    return f"{tag}: {len(st)} stars, {int(srch.sum())} searched, {int((~good).sum())} exp rejected, {time.time() - t0:.0f} s"


def _run(a):
    try: return run(*a)
    except Exception as e:
        import traceback; return f"{a} FAILED {e!r}\n{traceback.format_exc()}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--det"); ap.add_argument("--date", type=int); ap.add_argument("--nproc", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.det:
        print(run(a.det, a.date)); sys.exit()
    jobs = [(d, e) for e in (1, 0) for d in V.DETS]
    import multiprocessing as mp
    with mp.get_context("fork").Pool(a.nproc, maxtasksperchild=1) as pool:
        for m in pool.imap_unordered(_run, jobs): print(m, flush=True)
