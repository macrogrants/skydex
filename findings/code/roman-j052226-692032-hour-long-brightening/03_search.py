#!/usr/bin/env python
"""Step 3: detrend, trigger and evaluate cut metrics for one (detector, date) set: the real
light curves, the two control samples (flux-inverted, time-scrambled) and an injected sample.

  03_search.py --det wfi01 --date 1

Outputs (work/lmc/search/):
  {det}_d{date}_stars.parquet    one row per reference star (mag, sigma, nvalid, S+, S-, eta ...)
  {det}_d{date}_epochs.csv       per-exposure noise scale / rejected exposures
  {det}_d{date}_{mode}.parquet   cut metrics of every quality star with trigger S >= S_PRE,
                                 mode = real | inv (flux-inverted) | scr (time-scrambled)
  {det}_d{date}_inj.parquet      injected PSPL parameters + trigger + recovered cut metrics
  {det}_d{date}_flare.parquet    the same for flare-shaped injections (fast rise, exponential decay)
  {det}_d{date}_lc.npz           detrended light curves of triggered / smooth-variable stars
Cut thresholds live in cuts.json and are applied in 04_select.py; this script only uses the
pre-trigger level S_PRE (= S_trig).

Injection: PSPL events are added to the RAW catalogue fluxes (PSF and 0.2" aperture) of a
random subset of quality stars; those light curves then go through the identical per-star
chain (median normalisation, ensemble common-mode of the real data, pixel-phase
decorrelation, per-exposure noise scaling, trigger, fits, cuts).
"""
import os, sys, time, argparse, json, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from lcsearch import *

OUT = os.path.join(WORK, "search")
S_PRE = 8.0          # pre-trigger: matched-filter S/N at which the full fit is run
ETA_SAVE = 1.2       # von Neumann ratio below which a star's light curve is also saved
QUAL_FRAC = 0.9

_G = {}


def _eval(job):
    mode, i, k = job
    z = _G["z"][i]; za = _G["za"][i]; dx = _G["dx"][i]; dy = _G["dy"][i]
    if mode == "inv":
        z = -z; za = -za
    elif mode == "scr":
        p = np.random.default_rng(_G["seed"] + int(_G["sid"][i])).permutation(len(z))
        z = z[p]; za = za[p]; dx = dx[p]; dy = dy[p]
    aux = dict(z_ap=za, sig=_G["sig"][i], sig_ap=_G["siga"][i], med=_G["med"][i], med_ap=_G["meda"][i], dx=dx, dy=dy)
    o = evaluate_star(z, None, _G["ti"], _G["T"], _G["Ttab"], _G["FB"], k, aux)
    o["sid"] = int(_G["sid"][i]); o["mode"] = mode
    o["k_hw"], o["k_u0"], o["k_i0"] = [float(v) for v in _G["Ttab"][k]]
    return o


def von_neumann(z):
    d = np.diff(z, axis=1)
    return np.nanmean(d * d, axis=1) / np.nanvar(z, axis=1)


def run_eval(jobs, nproc):
    import multiprocessing as mp
    if not jobs: return pd.DataFrame()
    if nproc > 1:
        with mp.get_context("fork").Pool(nproc) as p:
            rows = p.map(_eval, jobs, chunksize=20)
    else:
        rows = [_eval(j) for j in jobs]
    return pd.DataFrame(rows)


def draw_injections(t, rng, qual, ninj):
    cand = np.where(qual)[0]
    ids = np.sort(rng.choice(cand, min(ninj, len(cand)), replace=False))
    n = len(ids)
    tE = 10 ** rng.uniform(np.log10(0.02), np.log10(30.0), n)        # Einstein time, hours
    u0 = 10 ** rng.uniform(np.log10(0.01), np.log10(4.0), n)         # log-uniform: A0-1 from ~99 to 0.006
    t0 = rng.uniform(t.min(), t.max(), n)
    u0e = np.maximum(u0, 1e-3)
    tab = pd.DataFrame(dict(sid_idx=ids, tE_h=tE, u0_inj=u0, t0_h=t0, A0=pspl_A(u0e),
                            fwhm_h=[2 * hwhm_over_tE(u) * te for u, te in zip(u0e, tE)]))
    ex = pspl_excess(t[None, :], t0[:, None], tE[:, None], u0e[:, None]).astype("f4")
    return tab, ex


def draw_flares(t, rng, qual, n):
    """Flare-shaped injections (fast exponential rise, slower exponential decay) used only to
    measure how often a flare would pass the microlensing selection."""
    cand = np.where(qual)[0]
    ids = np.sort(rng.choice(cand, min(n, len(cand)), replace=False)); n = len(ids)
    tau = 10 ** rng.uniform(np.log10(2.0 / 60), np.log10(3.0), n)       # decay e-folding time, hours
    amp = 10 ** rng.uniform(np.log10(0.01), np.log10(3.0), n)           # peak fractional excess
    t1 = rng.uniform(t.min(), t.max(), n)
    rise = 0.15 * tau                                                    # rise e-folding time
    dt = t[None, :] - t1[:, None]
    ex = (amp[:, None] * np.where(dt >= 0, np.exp(-np.maximum(dt, 0) / tau[:, None]), np.exp(np.minimum(dt, 0) / rise[:, None]))).astype("f4")
    tab = pd.DataFrame(dict(sid_idx=ids, tau_h=tau, amp_inj=amp, t1_h=t1))
    return tab, ex


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--det", required=True); ap.add_argument("--date", type=int, required=True)
    ap.add_argument("--ninj", type=int, default=10000)
    ap.add_argument("--nproc", type=int, default=3)
    ap.add_argument("--nflare", type=int, default=3000)
    ap.add_argument("--outdir", default="")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    global OUT
    if a.outdir: OUT = a.outdir
    os.makedirs(OUT, exist_ok=True)
    tag = f"{a.det}_d{a.date}"
    donef = os.path.join(OUT, f"{tag}.done")
    if os.path.exists(donef) and not a.force: print(tag, "done"); return
    t_start = time.time()
    S = load_set(a.det, a.date)
    ref, inf, t = S["ref"], S["inf"], S["t"]
    ne = len(t); ti = np.arange(ne, dtype="f8")
    F = valid_flux(S, "psf"); Fa = valid_flux(S, "ap02")
    Fa[~np.isfinite(F)] = np.nan
    P = prep(F, ref)
    D = finish(P["r"], ref, inf, good=P["good"], cm_med=P["cm_med"])
    D["sigma"][~P["usable"]] = np.nan
    Pa = prep(Fa, ref)
    nexp_ok = int((~D["bad_exp"]).sum())
    qual = P["usable"] & (D["nvalid"] >= QUAL_FRAC * nexp_ok) & np.isfinite(D["sigma"]) & (D["sigma"] > 0)
    T, Ttab = template_bank(ne, D["bad_exp"]); FB = flare_bank(ne)
    z = D["z"]
    Sp, kp, Sn, kn = trigger(z, T)
    sid = ref.sid.values
    print(f"{tag}: detrended {len(qual)} stars, quality {qual.sum()}, bad exposures {int(D['bad_exp'].sum())}, "
          f"{time.time() - t_start:.0f}s", flush=True)
    # scrambled trigger (independent permutation per star, reproducible from sid)
    zs = np.full_like(z, np.nan)
    qi = np.where(qual)[0]
    for i in qi:
        zs[i] = z[i][np.random.default_rng(777 + int(sid[i])).permutation(ne)]
    Ss, ks, Ssn, ksn = trigger(zs, T); del zs
    eta = von_neumann(z)
    dxa = np.asarray(S["dx"]); dya = np.asarray(S["dy"]); ifl = np.asarray(S["iflag"])
    stars = pd.DataFrame(dict(sid=sid, ra=ref.ra.values, dec=ref.dec.values, x=ref.x_psf.values, y=ref.y_psf.values,
                              mag=P["mag"], med=P["med"], sigma=D["sigma"], nvalid=D["nvalid"], qual=qual,
                              S_pos=Sp, S_neg=Sn, S_scr=Ss, eta=eta, phase_amp=D["phase_amp"], med_ap=Pa["med"],
                              nn=ref.nn_distance.values, ref_iflag=ref.image_flags.values, ref_pflag=ref.psf_flags.values,
                              jump_frac=((ifl >> 2) & 1).mean(1).astype("f4"), sat_frac=((ifl >> 1) & 1).mean(1).astype("f4")))
    stars["det"] = a.det; stars["date"] = a.date
    stars.to_parquet(os.path.join(OUT, f"{tag}_stars.parquet"))
    pd.DataFrame(dict(t_h=t, mjd=inf.mjd_mid.values, s_exp=D["s_exp"], bad=D["bad_exp"], cm=P["cm_med"])).to_csv(
        os.path.join(OUT, f"{tag}_epochs.csv"), index=False)
    # aperture light curves (detrended) for every star that will be evaluated in any mode
    ev_idx = qi[(Sp[qi] >= S_PRE) | (Sn[qi] >= S_PRE) | (Ss[qi] >= S_PRE)]
    Dav = finish(Pa["r"][ev_idx], ref.iloc[ev_idx], inf, s_exp=D["s_exp"], bad_exp=D["bad_exp"])
    pos = {int(i): k for k, i in enumerate(ev_idx)}
    _G.update(ti=ti, T=T, Ttab=Ttab, FB=FB, seed=777)
    _G.update(z=z[ev_idx], za=Dav["z"], dx=dxa[ev_idx], dy=dya[ev_idx], sig=D["sigma"][ev_idx], siga=Dav["sigma"],
              med=P["med"][ev_idx], meda=Pa["med"][ev_idx], sid=sid[ev_idx])
    cols = ["sid", "ra", "dec", "x", "y", "mag", "sigma", "nvalid", "nn", "S_pos", "S_neg", "S_scr", "eta",
            "jump_frac", "sat_frac", "ref_iflag", "ref_pflag"]
    for mode, Sarr, karr in (("real", Sp, kp), ("inv", Sn, kn), ("scr", Ss, ks)):
        jobs = [(mode, pos[int(i)], int(karr[i])) for i in ev_idx if Sarr[i] >= S_PRE]
        ev = run_eval(jobs, a.nproc)
        ev["det"] = a.det; ev["date"] = a.date
        if len(ev):
            ev = ev.merge(stars[cols], on="sid", how="left")
        ev.to_parquet(os.path.join(OUT, f"{tag}_{mode}.parquet"))
        print(f"{tag}: mode {mode}: {len(jobs)} pre-triggers evaluated, {time.time() - t_start:.0f}s", flush=True)
    # light curves of everything interesting (for plots, variables, vetting)
    keep = np.where(qual & ((Sp >= S_PRE) | (Sn >= S_PRE) | (eta < ETA_SAVE)))[0]
    Dak = finish(Pa["r"][keep], ref.iloc[keep], inf, s_exp=D["s_exp"], bad_exp=D["bad_exp"])
    np.savez_compressed(os.path.join(OUT, f"{tag}_lc.npz"), sid=sid[keep], r=D["r"][keep], z=z[keep], r_ap=Dak["r"],
                        dx=dxa[keep], dy=dya[keep], iflag=ifl[keep], pflag=np.asarray(S["pflag"])[keep], t=t, mjd=inf.mjd_mid.values)
    del Dak, Dav
    # ---------------- injection / recovery (PSPL events, then flare-shaped events)
    rng = np.random.default_rng(1000 + 100 * a.date + int(a.det[3:]))
    for kind in ("inj", "flare"):
        if kind == "inj":
            inj, ex = draw_injections(t, rng, qual, a.ninj)
        else:
            if a.nflare <= 0: continue
            inj, ex = draw_flares(t, np.random.default_rng(5000 + 100 * a.date + int(a.det[3:])), qual, a.nflare)
        ids = inj.sid_idx.values
        Fi = F[ids] + ex * P["med"][ids, None]                     # NaNs (invalid epochs) stay NaN
        Di = detrend_subset(Fi, ids, P, D, ref, inf)
        Spi, kpi, _, _ = trigger(Di["z"], T)
        quali = (Di["nvalid"] >= QUAL_FRAC * nexp_ok) & np.isfinite(Di["sigma"]) & (Di["sigma"] > 0)
        inj["sid"] = sid[ids]; inj["qual_inj"] = quali; inj["S_inj"] = Spi; inj["mag0"] = P["mag"][ids]
        inj["sigma0"] = D["sigma"][ids]; inj["sigma_inj"] = Di["sigma"]; inj["S_pos0"] = Sp[ids]
        for c in ("x", "y", "ra", "dec", "sat_frac"): inj[c] = stars[c].values[ids]
        tr = np.where(quali & (Spi >= S_PRE))[0]
        if len(tr):
            Fai = Fa[ids[tr]] + EE02 * ex[tr] * P["med"][ids[tr], None]
            meda = np.nanmedian(Fai, axis=1)
            ra_ = (Fai / meda[:, None] - 1).astype("f4") - Pa["cm"][ids[tr]]
            Dai = finish(ra_, ref.iloc[ids[tr]], inf, s_exp=D["s_exp"], bad_exp=D["bad_exp"])
            _G.update(z=Di["z"][tr], za=Dai["z"], dx=dxa[ids[tr]], dy=dya[ids[tr]], sig=Di["sigma"][tr], siga=Dai["sigma"],
                      med=Di["med"][tr], meda=meda, sid=sid[ids[tr]])
            ev = run_eval([("real", k, int(kpi[j])) for k, j in enumerate(tr)], a.nproc)
            inj = inj.merge(ev.drop(columns=["mode"]), on="sid", how="left")
        inj["det"] = a.det; inj["date"] = a.date
        inj.to_parquet(os.path.join(OUT, f"{tag}_{kind}.parquet"))
        print(f"{tag}: {kind}: {len(inj)} injected, {len(tr)} triggered, {time.time() - t_start:.0f}s", flush=True)
        del Fi, Di
    json.dump(dict(tag=tag, nstar=int(len(qual)), nqual=int(qual.sum()), nexp=ne, nexp_ok=nexp_ok,
                   seconds=time.time() - t_start), open(donef, "w"))
    print(f"{tag}: finished, {len(keep)} light curves saved, {time.time() - t_start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
