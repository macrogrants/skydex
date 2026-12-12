#!/usr/bin/env python
"""Step 3 (LMC, program 1018; code/m13/03_search.py with the periodogram, the flare-triggered samples and
the sinusoid / eclipse injections switched off by default): detrend, trigger and cut metrics for one
(detector, date) set; real light curves, controls (flux-inverted, time-scrambled, time-reversed) and injected
samples (point-lens events, flares, sinusoids, eclipses), all through the same chain.

  03_search.py --det wfi02 --date 0

Photometry: three catalogue flux types (PSF, 0.2" and 0.4" apertures) are detrended independently;
each star is searched in the type with the lowest absolute noise per unit encircled energy
("primary"), and the next best type is the confirmation channel.
Detrending: median normalisation, per-exposure common mode (magnitude bin x 4x4 cells), then on the
dithered date the per-star median at each of the 72 dither positions is removed (date 1: nothing).

Outputs (work/m13/search/):
  {tag}_stars.parquet    one row per reference star (flux type, sigma, triggers, periodogram peaks ...)
  {tag}_epochs.csv       per-exposure noise scale / rejected exposures
  {tag}_{mode}.parquet   cut metrics of every quality star with a pre-trigger; mode =
                         real | inv (flux-inverted) | scr (time-scrambled)       [PSPL matched filter]
                         flr | rev (time-reversed) | fscr (scrambled)            [flare matched filter]
  {tag}_inj.parquet / _flare.parquet / _sin.parquet / _ecl.parquet    injections and what was recovered
  {tag}_lc.npz           detrended primary light curves of all quality stars
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, time, argparse, json, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from lcsearch import *

OUT = os.path.join(WORK, "search")
S_PRE = 7.0          # PSPL matched-filter S/N at which the full fit is run (final threshold in cuts.json, >= this)
F_PRE = 7.0          # flare matched-filter S/N at which the full fit is run
QUAL_FRAC = 0.9
FMIN, FMAX = 2.0, 360.0      # periodogram range, cycles/day (only with --ls)
_G = {}


def _eval(job):
    mode, i, k, i_on = job
    z = _G["z"][i]; za = _G["za"][i]; dx = _G["dx"][i]; dy = _G["dy"][i]
    if mode == "inv":
        z = -z; za = -za
    elif mode in ("scr", "fscr"):
        p = np.random.default_rng(_G["seed"] + int(_G["sid"][i])).permutation(len(z))
        z = z[p]; za = za[p]; dx = dx[p]; dy = dy[p]
    elif mode == "rev":
        z = z[::-1]; za = za[::-1]; dx = dx[::-1]; dy = dy[::-1]
    # per-exposure noise scales of the primary and confirmation flux types of this star, ordered like z
    sx = _G["sx"][int(_G["pt"][i])]; sxa = _G["sx"][int(_G["st"][i])] if int(_G["st"][i]) >= 0 else np.ones(len(z))
    if mode in ("scr", "fscr"): sx = sx[p]; sxa = sxa[p]
    elif mode == "rev": sx = sx[::-1]; sxa = sxa[::-1]
    aux = dict(z_ap=za, sig=_G["sig"][i], sig_ap=_G["siga"][i], med=_G["med"][i], med_ap=_G["meda"][i], dx=dx, dy=dy,
               k=_G["kk"][i], k_ap=_G["kka"][i])
    o = evaluate_star(z, (sx, sxa), _G["ti"], _G["T"], _G["Ttab"], _G["FB"], k, aux)
    if i_on is not None:
        o.update(evaluate_flare(z, _G["ti"], _G["FB"], int(i_on), aux, s_exp_w=(sx, sxa)))
    o["sid"] = int(_G["sid"][i]); o["mode"] = mode
    o["k_hw"], o["k_u0"], o["k_i0"] = [float(v) for v in _G["Ttab"][k]]
    return o


def run_eval(jobs, nproc):
    import multiprocessing as mp
    if not jobs: return pd.DataFrame()
    if nproc > 1:
        with mp.get_context("fork").Pool(nproc) as p:
            rows = p.map(_eval, jobs, chunksize=20)
    else:
        rows = [_eval(j) for j in jobs]
    return pd.DataFrame(rows)


def von_neumann(z):
    d = np.diff(z, axis=1)
    return np.nanmean(d * d, axis=1) / np.nanvar(z, axis=1)


def scramble(z, sid, seed=777):
    zs = np.full_like(z, np.nan)
    for i in range(len(z)):
        zs[i] = z[i][np.random.default_rng(seed + int(sid[i])).permutation(z.shape[1])]
    return zs


def flare_k(Ttab, i_on, tau_idx):
    """PSPL-bank template used to initialise the fit of a flare trigger."""
    tau = FLARE_TAUS[tau_idx]
    uh = np.unique(Ttab[:, 0]); out = np.zeros(len(i_on), int)
    for j in range(len(i_on)):
        h = uh[np.argmin(np.abs(uh - max(1.5, 0.7 * tau[j])))]
        c = np.where((Ttab[:, 0] == h) & (Ttab[:, 1] == 1.0))[0]
        out[j] = c[np.argmin(np.abs(Ttab[c, 2] - (i_on[j] + 0.5 * tau[j])))]
    return out


# ----------------------------------------------------------------------------- injections
def draw_pspl(t, rng, cand, n):
    ids = np.sort(rng.choice(cand, min(n, len(cand)), replace=False)); n = len(ids)
    tE = 10 ** rng.uniform(np.log10(0.02), np.log10(30.0), n)        # Einstein time, hours
    u0 = 10 ** rng.uniform(np.log10(0.01), np.log10(4.0), n)         # A0-1 from ~99 down to 0.006
    t0 = rng.uniform(t.min(), t.max(), n)
    u0e = np.maximum(u0, 1e-3)
    tab = pd.DataFrame(dict(sid_idx=ids, tE_h=tE, u0_inj=u0, t0_h=t0, A0=pspl_A(u0e),
                            fwhm_h=[2 * hwhm_over_tE(u) * te for u, te in zip(u0e, tE)]))
    ex = pspl_excess(t[None, :], t0[:, None], tE[:, None], u0e[:, None]).astype("f4")
    return tab, ex


def draw_flares(t, rng, cand, n):
    ids = np.sort(rng.choice(cand, min(n, len(cand)), replace=False)); n = len(ids)
    tau = 10 ** rng.uniform(np.log10(1.0 / 60), np.log10(3.0), n)       # decay e-folding time, hours (1 min - 3 h)
    amp = 10 ** rng.uniform(np.log10(0.01), np.log10(10.0), n)          # peak fractional excess (1% - x11)
    t1 = rng.uniform(t.min(), t.max(), n)
    rise = 0.15 * tau
    dt = t[None, :] - t1[:, None]
    ex = (amp[:, None] * np.where(dt >= 0, np.exp(-np.maximum(dt, 0) / tau[:, None]), np.exp(np.minimum(dt, 0) / rise[:, None]))).astype("f4")
    return pd.DataFrame(dict(sid_idx=ids, tau_h=tau, amp_inj=amp, t1_h=t1)), ex


def draw_sin(t, rng, cand, n):
    ids = np.sort(rng.choice(cand, min(n, len(cand)), replace=False)); n = len(ids)
    per = 10 ** rng.uniform(np.log10(5.0 / 60), np.log10(24.0), n)      # hours (5 min - 24 h)
    amp = 10 ** rng.uniform(np.log10(0.001), np.log10(0.3), n)          # semi-amplitude, fraction of the star's flux
    ph = rng.uniform(0, 2 * np.pi, n)
    ex = (amp[:, None] * np.sin(2 * np.pi * t[None, :] / per[:, None] + ph[:, None])).astype("f4")
    return pd.DataFrame(dict(sid_idx=ids, per_h=per, amp_inj=amp, phase=ph)), ex


def draw_ecl(t, rng, cand, n):
    """Eclipse-like dips: trapezoid (ingress = 20% of the duration), depth 1-60%, duration 0.2-4 h,
    period 2-48 h (often a single eclipse in the window), plus a secondary of random relative depth."""
    ids = np.sort(rng.choice(cand, min(n, len(cand)), replace=False)); n = len(ids)
    per = 10 ** rng.uniform(np.log10(2.0), np.log10(48.0), n)
    dur = np.minimum(10 ** rng.uniform(np.log10(0.2), np.log10(4.0), n), 0.2 * per)
    depth = 10 ** rng.uniform(np.log10(0.01), np.log10(0.6), n)
    sec = rng.uniform(0, 1, n)
    t0 = rng.uniform(0, 1, n) * per
    ex = np.zeros((n, len(t)), "f4")
    for j in range(n):
        for off, d in ((0.0, depth[j]), (0.5, depth[j] * sec[j])):
            ph = ((t - t0[j]) / per[j] - off + 0.5) % 1.0 - 0.5
            x = np.abs(ph) * per[j] / (0.5 * dur[j])                 # 0 at mid-eclipse, 1 at first contact
            ex[j] -= (d * np.clip((1 - x) / 0.4, 0, 1)).astype("f4")
    nin = (ex < -0.5 * depth[:, None]).sum(1)
    return pd.DataFrame(dict(sid_idx=ids, per_h=per, dur_h=dur, depth_inj=depth, sec_ratio=sec, t0_h=t0, n_in_primary=nin)), ex


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--det", required=True); ap.add_argument("--date", type=int, required=True)
    ap.add_argument("--ninj", type=int, default=12000); ap.add_argument("--nflare", type=int, default=6000)
    ap.add_argument("--nsin", type=int, default=0); ap.add_argument("--necl", type=int, default=0)
    ap.add_argument("--ls", action="store_true", help="also compute periodograms (off: columns are NaN)")
    ap.add_argument("--flaremodes", action="store_true", help="also evaluate the flare-triggered samples flr/rev/fscr")
    ap.add_argument("--noreal", action="store_true", help="pilot runs: do not evaluate or write the real (positive) sample")
    ap.add_argument("--nomodes", action="store_true", help="injection-only runs: evaluate no real or control sample")
    ap.add_argument("--injfile", default="", help="image-level injection file of imginj.py prepare: the same events are run at catalogue level (imgc) and image level (imgi)")
    ap.add_argument("--nproc", type=int, default=1)
    ap.add_argument("--outdir", default=""); ap.add_argument("--force", action="store_true")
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
    ne = len(t); ti = np.arange(ne, dtype="f8"); n = len(ref)
    decor = DECOR[a.date]
    # ---------------- detrend the three flux types
    Fs, Ps, Ds = {}, {}, {}
    for nm in FLUXES:
        Fs[nm] = valid_flux(S, nm)
        Ps[nm] = prep(Fs[nm], ref)
        Ds[nm] = finish(Ps[nm]["r"], ref, inf, good=Ps[nm]["good"], cm_med=Ps[nm]["cm_med"], decor=decor)
        Ds[nm]["sigma"][~Ps[nm]["usable"]] = np.nan
        del Ps[nm]["r"]
    bad_exp = np.zeros(ne, bool)
    for nm in FLUXES: bad_exp |= Ds[nm]["bad_exp"]
    nexp_ok = int((~bad_exp).sum())
    for nm in FLUXES:
        Ds[nm]["z"][:, bad_exp] = np.nan; Ds[nm]["r"][:, bad_exp] = np.nan
        Ds[nm]["nvalid"] = np.isfinite(Ds[nm]["z"]).sum(1)
    # ---------------- primary / secondary flux type per star
    medpsf = Ps["psf"]["med"]
    fstar = np.where(np.isfinite(medpsf) & (medpsf > 0), medpsf, Ps["ap04"]["med"] / EE["ap04"])       # the star's flux (nJy)
    N = np.full((len(FLUXES), n), np.inf)
    for j, nm in enumerate(FLUXES):
        ok = Ps[nm]["usable"] & (Ds[nm]["nvalid"] >= QUAL_FRAC * nexp_ok) & np.isfinite(Ds[nm]["sigma"]) & (Ds[nm]["sigma"] > 0)
        N[j, ok] = (Ds[nm]["sigma"] * Ps[nm]["med"] / EE[nm])[ok]
    order = np.argsort(N, axis=0)
    pri = order[0]; sec = order[1]
    qual = np.isfinite(N[pri, np.arange(n)]) & np.isfinite(fstar) & (fstar > 0)
    has_sec = np.isfinite(N[sec, np.arange(n)])
    sec = np.where(has_sec, sec, pri)

    def pick(key, which, src=None):
        out = np.empty((n,) + (Ds[FLUXES[0]][key].shape[1:] if src is None else ()), "f4")
        for j, nm in enumerate(FLUXES):
            m = which == j
            out[m] = (Ds[nm][key] if src is None else src[nm][key])[m]
        return out
    z = pick("z", pri); r = pick("r", pri); za = pick("z", sec)
    sig = pick("sigma", pri); siga = pick("sigma", sec)
    med = pick("med", pri, Ps); meda = pick("med", sec, Ps)
    kk = np.array([EE[nm] for nm in FLUXES])[pri]; kka = np.array([EE[nm] for nm in FLUXES])[sec]
    dil = kk * fstar / med                      # fractional amplitude in the primary flux per unit true fractional change
    sig_eff = sig / dil                         # noise per exposure relative to the star's own flux
    mag = ab_mag(np.where(qual, fstar, np.nan))
    z[~qual] = np.nan
    print(f"{tag}: detrended {n} stars, quality {qual.sum()}, primary type counts "
          f"{ {nm: int((qual & (pri == j)).sum()) for j, nm in enumerate(FLUXES)} }, bad exposures {int(bad_exp.sum())}, {time.time() - t_start:.0f}s", flush=True)
    # ---------------- triggers
    T, Ttab = template_bank(ne, bad_exp); FB = flare_bank(ne)
    sid = ref.sid.values
    Sp, kp, Sn, kn = trigger(z, T)
    zs = scramble(z, sid)
    Ss, ks, _, _ = trigger(zs, T)
    Sf, kf, i_f, Sr, kr, i_r = flare_trigger(z)
    Sfs, kfs, i_fs, _, _, _ = flare_trigger(zs)
    eta = von_neumann(z)
    iso = iso_outlier_frac(z)
    # slow trend (linear slope in sigma per hour and its S/N) and red-noise factor (12-exposure bins)
    wv = np.isfinite(z); zz0 = np.nan_to_num(z); nv = np.maximum(wv.sum(1), 1)
    tc = t[None, :] - (wv * t[None, :]).sum(1, keepdims=True) / nv[:, None]
    stt = (wv * tc * tc).sum(1)
    slope_z = (zz0 * tc).sum(1) / np.maximum(stt, 1e-9); slope_snr = slope_z * np.sqrt(stt)
    nb12 = ne // 12
    with np.errstate(all="ignore"):
        zb = np.nanmean(z[:, :nb12 * 12].reshape(n, nb12, 12), axis=2)
        beta12 = (1.4826 * np.nanmedian(np.abs(zb - np.nanmedian(zb, axis=1, keepdims=True)), axis=1) * np.sqrt(12)).astype("f4")
    del wv, zz0, tc
    # ---------------- periodograms (real and scrambled)
    td = t / 24.0
    if a.ls:
        fgrid, pf, pp = ls_batch(z, td, FMIN, FMAX)
        _, pfs, pps = ls_batch(zs, td, FMIN, FMAX, ntop=1)
    else:
        pf = np.full((n, 3), np.nan, "f4"); pp = pf.copy(); pfs = np.full((n, 1), np.nan, "f4"); pps = pfs.copy()
    del zs
    print(f"{tag}: triggers and periodograms, {time.time() - t_start:.0f}s", flush=True)
    dxa = np.asarray(S["dx"]); dya = np.asarray(S["dy"]); ifl = np.asarray(S["iflag"])
    stars = pd.DataFrame(dict(sid=sid, ra=ref.ra.values, dec=ref.dec.values, x=ref.x_psf.values, y=ref.y_psf.values,
                              mag=mag, fstar=fstar, med=med, sigma=sig, sig_eff=sig_eff, dil=dil, pri=pri, sec=sec, has_sec=has_sec,
                              nvalid=np.isfinite(z).sum(1), qual=qual, S_pos=Sp, S_neg=Sn, S_scr=Ss, S_flr=Sf, S_rev=Sr, S_fscr=Sfs,
                              flr_tau=FLARE_TAUS[kf], flr_i=i_f, eta=eta, iso_frac=iso, slope_frac_h=slope_z * sig / dil, slope_snr=slope_snr, beta12=beta12,
                              ls_f1=pf[:, 0], ls_p1=pp[:, 0], ls_f2=pf[:, 1], ls_p2=pp[:, 1], ls_f3=pf[:, 2], ls_p3=pp[:, 2],
                              ls_fs=pfs[:, 0], ls_ps=pps[:, 0],
                              sig_psf=Ds["psf"]["sigma"], sig_ap02=Ds["ap02"]["sigma"], sig_ap04=Ds["ap04"]["sigma"],
                              med_psf=Ps["psf"]["med"], med_ap02=Ps["ap02"]["med"], med_ap04=Ps["ap04"]["med"],
                              dith_amp=pick("phase_amp", pri),
                              nn=ref.nn_distance.values, ref_iflag=ref.image_flags.values, ref_pflag=ref.psf_flags.values,
                              is_ext=ref.is_extended.values, sharp=ref.sharpness.values, fwhm=(ref.fwhm.values if "fwhm" in ref else np.full(n, np.nan, "f4")),
                              jump_frac=((ifl >> 2) & 1).mean(1).astype("f4"), sat_frac=((ifl >> 1) & 1).mean(1).astype("f4"),
                              obp_frac=((ifl >> 15) & 1).mean(1).astype("f4")))
    stars["det"] = a.det; stars["date"] = a.date
    stars.to_parquet(os.path.join(OUT, f"{tag}_stars.parquet"))
    pd.DataFrame(dict(t_h=t, mjd=inf.mjd_mid.values, bad=bad_exp, **{f"s_exp_{nm}": Ds[nm]["s_exp"] for nm in FLUXES},
                      **{f"cm_{nm}": Ps[nm]["cm_med"] for nm in FLUXES})).to_csv(os.path.join(OUT, f"{tag}_epochs.csv"), index=False)
    qi = np.where(qual)[0]
    np.savez(os.path.join(OUT, f"{tag}_lc.npz"), sid=sid[qi], r=r[qi], pri=pri[qi], dil=dil[qi], sigma=sig[qi], t=t, mjd=inf.mjd_mid.values, bad=bad_exp)
    # ---------------- evaluate pre-triggers
    _G.update(ti=ti, T=T, Ttab=Ttab, FB=FB, seed=777, sx=np.array([np.where(bad_exp, 1.0, Ds[nm]["s_exp"]) for nm in FLUXES], "f8"))
    cols = ["sid", "ra", "dec", "x", "y", "mag", "sigma", "sig_eff", "dil", "pri", "sec", "has_sec", "nvalid", "nn", "S_pos", "S_neg", "S_scr",
            "S_flr", "S_rev", "S_fscr", "eta", "iso_frac", "beta12", "slope_snr", "ls_f1", "ls_p1", "jump_frac", "sat_frac", "obp_frac", "ref_iflag", "ref_pflag", "is_ext"]

    def set_globals(idx):
        _G.update(z=z[idx], za=za[idx], dx=dxa[idx], dy=dya[idx], sig=sig[idx], siga=siga[idx], med=med[idx], meda=meda[idx],
                  sid=sid[idx], kk=kk[idx], kka=kka[idx], pt=pri[idx], st=sec[idx])
    modes = (("real", Sp, kp, S_PRE, None), ("inv", Sn, kn, S_PRE, None), ("scr", Ss, ks, S_PRE, None),
             ("flr", Sf, flare_k(Ttab, i_f, kf), F_PRE, i_f), ("rev", Sr, flare_k(Ttab, i_r, kr), F_PRE, i_r),
             ("fscr", Sfs, flare_k(Ttab, i_fs, kfs), F_PRE, i_fs))
    if not a.flaremodes: modes = modes[:3]
    if a.noreal: modes = tuple(m for m in modes if m[0] != "real")
    if a.nomodes: modes = ()
    for mode, Sarr, karr, thr, ion in modes:
        idx = qi[Sarr[qi] >= thr]
        set_globals(idx)
        ev = run_eval([(mode, j, int(karr[i]), None if ion is None else int(ion[i])) for j, i in enumerate(idx)], a.nproc)
        ev["det"] = a.det; ev["date"] = a.date
        if len(ev): ev = ev.merge(stars[cols], on="sid", how="left")
        ev.to_parquet(os.path.join(OUT, f"{tag}_{mode}.parquet"))
        print(f"{tag}: mode {mode}: {len(idx)} pre-triggers evaluated, {time.time() - t_start:.0f}s", flush=True)
    # ---------------- injections
    seed0 = 100 * a.date + int(a.det[3:])
    tasks = [("inj", draw_pspl, a.ninj), ("flare", draw_flares, a.nflare), ("sin", draw_sin, a.nsin), ("ecl", draw_ecl, a.necl)]
    ZI = None
    if a.injfile:
        ZI = np.load(a.injfile, allow_pickle=True)
        assert np.array_equal(sid[ZI["row"]], ZI["sid"]), "injection file does not match this set"
        tasks += [("imgc", None, len(ZI["row"])), ("imgi", None, len(ZI["row"]))]
    for kind, draw, nwant in tasks:
        if nwant <= 0: continue
        resp = None; satur = None
        if kind in ("imgc", "imgi"):
            u0e = np.maximum(ZI["u0_inj"], 1e-3)
            inj = pd.DataFrame(dict(sid_idx=ZI["row"], tE_h=ZI["tE_h"], u0_inj=ZI["u0_inj"], t0_h=ZI["t0_h"], A0=pspl_A(u0e),
                                    fwhm_h=[2 * hwhm_over_tE(u) * te for u, te in zip(u0e, ZI["tE_h"])], inj_index=np.arange(len(ZI["row"]))))
            ex = ZI["ex"]
            if kind == "imgi": resp = {nm: ZI["r_" + nm] for nm in FLUXES}; satur = ZI["satur"]
        else:
            rng = np.random.default_rng({"inj": 1000, "flare": 5000, "sin": 7000, "ecl": 9000}[kind] + seed0)
            inj, ex = draw(t, rng, qi, nwant)
        ids = inj.sid_idx.values; m = len(ids)
        zi = np.empty((m, ne), "f4"); zai = np.empty((m, ne), "f4"); sgi = np.empty(m, "f4"); sgai = np.empty(m, "f4")
        medi = np.empty(m, "f4"); medai = np.empty(m, "f4")
        for which, zz, ss, mm in ((pri, zi, sgi, medi), (sec, zai, sgai, medai)):
            for j, nm in enumerate(FLUXES):
                sel = np.where(which[ids] == j)[0]
                if not len(sel): continue
                gain = EE[nm] if resp is None else resp[nm][sel]
                Fi = Fs[nm][ids[sel]] + gain * ex[sel] * fstar[ids[sel], None]
                if satur is not None: Fi[satur[sel]] = np.nan
                Fi[Fi <= 0] = np.nan
                Di = detrend_subset(Fi, ids[sel], Ps[nm], dict(s_exp=Ds[nm]["s_exp"], bad_exp=bad_exp), ref, inf, decor=decor)
                zz[sel] = Di["z"]; ss[sel] = Di["sigma"]; mm[sel] = Di["med"]
        quali = (np.isfinite(zi).sum(1) >= QUAL_FRAC * nexp_ok) & np.isfinite(sgi) & (sgi > 0)
        zi[~quali] = np.nan
        Spi, kpi, Sni, kni = trigger(zi, T)
        Sfi, kfi, ifi, _, _, _ = flare_trigger(zi)
        if a.ls: _, pfi, ppi = ls_batch(zi, td, FMIN, FMAX)
        else: pfi = np.full((m, 3), np.nan, "f4"); ppi = pfi.copy()
        inj["sid"] = sid[ids]; inj["qual_inj"] = quali; inj["S_inj"] = Spi; inj["S_neg_inj"] = Sni; inj["S_flr_inj"] = Sfi
        inj["flr_i_inj"] = ifi; inj["flr_tau_inj"] = FLARE_TAUS[kfi]
        for q_ in range(3): inj[f"ls_f{q_ + 1}_inj"] = pfi[:, q_]; inj[f"ls_p{q_ + 1}_inj"] = ppi[:, q_]
        inj["mag0"] = mag[ids]; inj["sigma0"] = sig[ids]; inj["sig_eff0"] = sig_eff[ids]; inj["dil0"] = dil[ids]; inj["sigma_inj"] = sgi
        inj["S_pos0"] = Sp[ids]; inj["S_neg0"] = Sn[ids]; inj["S_flr0"] = Sf[ids]; inj["ls_p10"] = pp[ids, 0]; inj["ls_f10"] = pf[ids, 0]
        for c in ("x", "y", "ra", "dec", "sat_frac", "pri", "sec", "has_sec", "nn", "eta", "iso_frac"): inj[c] = stars[c].values[ids]
        inj["iso_frac_inj"] = iso_outlier_frac(zi)
        # full evaluation: the PSPL-triggered (inj: positive; ecl: inverted) and the flare-triggered
        if kind == "ecl":
            sets = (("inv", np.where(quali & (Sni >= S_PRE))[0], kni, "", None),)
        elif kind == "sin":
            sets = ()
        else:
            sets = (("real", np.where(quali & (Spi >= S_PRE))[0], kpi, "", None),)
            if a.flaremodes: sets += (("flr", np.where(quali & (Sfi >= F_PRE))[0], flare_k(Ttab, ifi, kfi), "f_", ifi),)
        for mode, tr, karr, pre, ion in sets:
            if not len(tr): continue
            _G.update(z=zi[tr], za=zai[tr], dx=dxa[ids[tr]], dy=dya[ids[tr]], sig=sgi[tr], siga=sgai[tr], med=medi[tr], meda=medai[tr],
                      sid=np.arange(len(tr)), kk=kk[ids[tr]], kka=kka[ids[tr]], pt=pri[ids[tr]], st=sec[ids[tr]])
            ev = run_eval([(mode, j, int(karr[i]), None if ion is None else int(ion[i])) for j, i in enumerate(tr)], a.nproc)
            ev = ev.drop(columns=["mode"]).rename(columns={"sid": "_row"})
            ev["_row"] = tr[ev["_row"].values]
            ev = ev.set_index("_row").add_prefix(pre)
            inj = inj.join(ev, how="left")
        inj["det"] = a.det; inj["date"] = a.date
        inj.to_parquet(os.path.join(OUT, f"{tag}_{kind}.parquet"))
        print(f"{tag}: {kind}: {len(inj)} injected, {time.time() - t_start:.0f}s", flush=True)
    json.dump(dict(tag=tag, nstar=int(n), nqual=int(qual.sum()), nexp=ne, nexp_ok=nexp_ok, seconds=time.time() - t_start), open(donef, "w"))
    print(f"{tag}: finished, {time.time() - t_start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
