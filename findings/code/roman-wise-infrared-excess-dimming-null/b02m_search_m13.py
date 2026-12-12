#!/usr/bin/env python
"""Channel B step 2 (M13 variant of b02_search.py; uses code/m13/lcsearch.py detrending: dither-cycle median on date 0, none on
date 1; PSF flux primary, 0.2 arcsec aperture as confirmation; 6-phase comb test; output in search_m13/).
Original docstring: box-trigger dip search of one (detector, date) set of the program 1018 LMC F146 time series,
with flux-inverted and time-scrambled controls and injected synthetic occulters.

  b02_search.py --det wfi01 --date 1 [--nproc 2] [--ninj 1500]

Reads the light-curve matrices of work/lmc/lc and the detrending chain of code/lmc/lcsearch.py (both read-only).
Writes work/dyson/chanB/search/{det}_d{date}_{stars,real,inv,scr,inj}.parquet and _lc.npz (stage-2 light curves).
Cuts are applied later (b04_select.py); only the trigger level and the D2/D3 prefilter are used here.
"""
import os, sys, time, argparse, json, warnings, importlib.util
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "m13"))
from lcsearch import *                      # noqa  (load_set, valid_flux, prep, finish, detrend_subset, EE02, WORK)
spec = importlib.util.spec_from_file_location("diplib", os.path.join(HERE, "b01_diplib.py"))
dl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dl)

OUT = os.path.join(ROOT, "work", "dyson", "chanB", "search_m13")
S_PRE = 10.0
QUAL_FRAC = 0.9
PREF = dict(dchi2_min=100.0, a_min=3.0, n_in_min=5, t14_max_frac=0.5, n_base_min=20)
CAD_MIN = 1.3677
NPHASE_M13 = 6
_G = {}


A_BOX_MIN = 1.5     # shortcut for D2: mean depth of the triggering box (sigma units) below this -> no fit (stage 0)


def a_box(S, W, ne):
    return S / np.sqrt(max(W * (1 - W / ne), 1e-9))


def _eval(job):
    mode, i, i0, W, Sb = job
    if a_box(Sb, W, len(_G["ti"])) < A_BOX_MIN:
        return dict(fit_ok=False, stage=0, sid=int(_G["sid"][i]), mode=mode, k_i0=int(i0), k_w=int(W))
    z = _G["z"][i]; za = _G["za"][i]; dx = _G["dx"][i]; dy = _G["dy"][i]
    if mode == "inv":
        z = -z; za = -za
    elif mode == "scr":
        p = np.random.default_rng(_G["seed"] + int(_G["sid"][i])).permutation(len(z))
        z = z[p]; za = za[p]; dx = dx[p]; dy = dy[p]
    aux = dict(z_ap=za, sig=_G["sig"][i], sig_ap=_G["siga"][i], med=_G["med"][i], med_ap=_G["meda"][i], dx=dx, dy=dy)
    try:
        o = dl.evaluate_dip(z, _G["ti"], i0, W, float(_G["sig"][i]), _G["widths"], aux, prefilter=PREF, nphase=NPHASE_M13)
    except Exception as e:      # noqa
        o = dict(fit_ok=False, err=repr(e)[:80])
    o["sid"] = int(_G["sid"][i]); o["mode"] = mode; o["k_i0"] = int(i0); o["k_w"] = int(W)
    return o


def run_eval(jobs, nproc):
    import multiprocessing as mp
    if not jobs: return pd.DataFrame()
    if nproc > 1:
        with mp.get_context("fork").Pool(nproc) as p:
            rows = p.map(_eval, jobs, chunksize=10)
    else:
        rows = [_eval(j) for j in jobs]
    return pd.DataFrame(rows)


def draw_injections(ne, rng, qual, ninj):
    cand = np.where(qual)[0]
    ids = np.sort(rng.choice(cand, min(ninj, len(cand)), replace=False)); n = len(ids)
    depth = 10 ** rng.uniform(np.log10(0.01), np.log10(0.5), n)
    T14 = 10 ** rng.uniform(np.log10(10.0), np.log10(600.0), n) / CAD_MIN            # cadences
    tc = rng.uniform(0, ne - 1, n)
    kind = rng.choice(["box", "asym", "sphere"], n, p=[0.45, 0.35, 0.20])
    f_in = np.zeros(n); f_eg = np.zeros(n)
    for j in range(n):
        if kind[j] == "box":
            f_in[j], f_eg[j] = rng.uniform(0.005, 0.03, 2)
        elif kind[j] == "asym":
            a_, b_ = rng.uniform(0.01, 0.03), rng.uniform(0.25, 0.70)
            f_in[j], f_eg[j] = (a_, b_) if rng.random() < 0.5 else (b_, a_)
        else:
            k = np.sqrt(depth[j]); f_in[j] = f_eg[j] = k / (1 + k)
    ti = np.arange(ne, dtype="f8")
    sh = np.zeros((n, ne), "f4")
    for j in range(n):
        sh[j] = dl.trap_shape(ti, tc[j] - 0.5 * T14[j], f_in[j] * T14[j], (1 - f_in[j] - f_eg[j]) * T14[j], f_eg[j] * T14[j])
    tab = pd.DataFrame(dict(sid_idx=ids, kind=kind, depth_inj=depth, T14_inj=T14, T14_inj_h=T14 * CAD_MIN / 60, tc_inj=tc,
                            f_in_inj=f_in, f_eg_inj=f_eg))
    return tab, sh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--det", required=True); ap.add_argument("--date", type=int, required=True)
    ap.add_argument("--ninj", type=int, default=300); ap.add_argument("--nproc", type=int, default=2)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    tag = f"{a.det}_d{a.date}"; donef = os.path.join(OUT, tag + ".done")
    if os.path.exists(donef) and not a.force: print(tag, "done"); return
    t0 = time.time()
    S = load_set(a.det, a.date)
    ref, inf, t = S["ref"], S["inf"], S["t"]
    ne = len(t); ti = np.arange(ne, dtype="f8")
    F = valid_flux(S, "psf"); Fa = valid_flux(S, "ap02"); Fa[~np.isfinite(F)] = np.nan
    P = prep(F, ref)
    decor = DECOR[a.date]
    D = finish(P["r"], ref, inf, good=P["good"], cm_med=P["cm_med"], decor=decor)
    D["sigma"][~P["usable"]] = np.nan
    Pa = prep(Fa, ref)
    nexp_ok = int((~D["bad_exp"]).sum())
    qual = P["usable"] & (D["nvalid"] >= QUAL_FRAC * nexp_ok) & np.isfinite(D["sigma"]) & (D["sigma"] > 0)
    z = D["z"]; sid = ref.sid.values
    widths = dl.box_widths(ne)
    qi = np.where(qual)[0]
    Tr = dl.box_trigger(z[qi], widths)
    zs = np.empty((len(qi), ne), "f4")
    for k, i in enumerate(qi):
        zs[k] = z[i][np.random.default_rng(777 + int(sid[i])).permutation(ne)]
    Ts = dl.box_trigger(zs, widths); del zs
    print(f"{tag}: detrended {len(qual)} stars, quality {qual.sum()}, {time.time() - t0:.0f}s", flush=True)
    full = lambda v, dt: (lambda o: (o.__setitem__(qi, v), o)[1])(np.zeros(len(qual), dt))
    dxa = np.asarray(S["dx"]); dya = np.asarray(S["dy"]); ifl = np.asarray(S["iflag"])
    stars = pd.DataFrame(dict(sid=sid, ra=ref.ra.values, dec=ref.dec.values, x=ref.x_psf.values, y=ref.y_psf.values,
                              mag=P["mag"], med=P["med"], sigma=D["sigma"], nvalid=D["nvalid"], qual=qual,
                              S_dip=full(Tr["S_neg"], "f4"), S_bump=full(Tr["S_pos"], "f4"), S_scr=full(Ts["S_neg"], "f4"),
                              med_ap=Pa["med"], nn=ref.nn_distance.values,
                              sat_frac=((ifl >> 1) & 1).mean(1).astype("f4"), jump_frac=((ifl >> 2) & 1).mean(1).astype("f4")))
    stars["det"] = a.det; stars["date"] = a.date
    stars.to_parquet(os.path.join(OUT, f"{tag}_stars.parquet"))
    pd.DataFrame(dict(t_h=t, mjd=inf.mjd_mid.values, s_exp=D["s_exp"], bad=D["bad_exp"])).to_csv(os.path.join(OUT, f"{tag}_epochs.csv"), index=False)
    anytr = (Tr["S_neg"] >= S_PRE) | (Tr["S_pos"] >= S_PRE) | (Ts["S_neg"] >= S_PRE)
    ev_idx = qi[anytr]
    Dav = finish(Pa["r"][ev_idx], ref.iloc[ev_idx], inf, s_exp=D["s_exp"], bad_exp=D["bad_exp"], decor=decor)
    pos = {int(i): k for k, i in enumerate(ev_idx)}; qpos = {int(i): k for k, i in enumerate(qi)}
    _G.update(ti=ti, widths=widths, seed=777, z=z[ev_idx], za=Dav["z"], dx=dxa[ev_idx], dy=dya[ev_idx], sig=D["sigma"][ev_idx],
              siga=Dav["sigma"], med=P["med"][ev_idx], meda=Pa["med"][ev_idx], sid=sid[ev_idx])
    cols = ["sid", "ra", "dec", "x", "y", "mag", "sigma", "nvalid", "nn", "S_dip", "S_bump", "S_scr", "sat_frac", "jump_frac"]
    keep_lc = set()
    for mode, TT, sk, wk, ik in (("real", Tr, "S_neg", "w_neg", "i_neg"), ("inv", Tr, "S_pos", "w_pos", "i_pos"), ("scr", Ts, "S_neg", "w_neg", "i_neg")):
        jobs = [(mode, pos[int(i)], int(TT[ik][qpos[int(i)]]), int(TT[wk][qpos[int(i)]]), float(TT[sk][qpos[int(i)]])) for i in ev_idx if TT[sk][qpos[int(i)]] >= S_PRE]
        ev = run_eval(jobs, a.nproc)
        ev["det"] = a.det; ev["date"] = a.date
        if len(ev):
            ev["S_box"] = [float(TT[sk][qpos[int(ev_idx[j[1]])]]) for j in jobs]
            ev = ev.merge(stars[cols], on="sid", how="left")
            if mode in ("real", "inv") and "stage" in ev:
                keep_lc |= set(ev.sid[ev.stage == 2].astype(int))
        ev.to_parquet(os.path.join(OUT, f"{tag}_{mode}.parquet"))
        print(f"{tag}: mode {mode}: {len(jobs)} triggers, {int((ev.get('stage', pd.Series(dtype=int)) == 2).sum())} stage 2, {time.time() - t0:.0f}s", flush=True)
    km = np.array([k for k, i in enumerate(ev_idx) if int(sid[i]) in keep_lc], int)
    np.savez_compressed(os.path.join(OUT, f"{tag}_lc.npz"), sid=sid[ev_idx][km], z=z[ev_idx][km], r=D["r"][ev_idx][km], z_ap=Dav["z"][km],
                        dx=dxa[ev_idx][km], dy=dya[ev_idx][km], iflag=ifl[ev_idx][km], t=t, mjd=inf.mjd_mid.values)
    # ---------------- injections
    if a.ninj > 0:
        rng = np.random.default_rng(42000 + 100 * a.date + int(a.det[3:]))
        inj, sh = draw_injections(ne, rng, qual, a.ninj)
        ids = inj.sid_idx.values
        dep = inj.depth_inj.values[:, None]
        Fi = F[ids] * (1 - dep * sh)
        Di = detrend_subset(Fi, ids, P, D, ref, inf, decor=decor)
        Ti = dl.box_trigger(Di["z"], widths)
        quali = (Di["nvalid"] >= QUAL_FRAC * nexp_ok) & np.isfinite(Di["sigma"]) & (Di["sigma"] > 0)
        inj["sid"] = sid[ids]; inj["qual_inj"] = quali; inj["S_box"] = Ti["S_neg"]; inj["mag"] = P["mag"][ids]
        inj["sigma0"] = D["sigma"][ids]; inj["sigma"] = Di["sigma"]; inj["S_dip0"] = stars.S_dip.values[ids]
        for c in ("x", "y", "ra", "dec", "sat_frac", "nn"): inj[c] = stars[c].values[ids]
        tr = np.where(quali & (Ti["S_neg"] >= S_PRE))[0]
        if len(tr):
            Fai = Fa[ids[tr]] - EE02 * dep[tr] * sh[tr] * P["med"][ids[tr], None]
            meda = np.nanmedian(Fai, axis=1)
            ra_ = (Fai / meda[:, None] - 1).astype("f4") - Pa["cm"][ids[tr]]
            Dai = finish(ra_, ref.iloc[ids[tr]], inf, s_exp=D["s_exp"], bad_exp=D["bad_exp"], decor=decor)
            _G.update(z=Di["z"][tr], za=Dai["z"], dx=dxa[ids[tr]], dy=dya[ids[tr]], sig=Di["sigma"][tr], siga=Dai["sigma"],
                      med=Di["med"][tr], meda=meda, sid=sid[ids[tr]])
            ev = run_eval([("real", k, int(Ti["i_neg"][j]), int(Ti["w_neg"][j]), float(Ti["S_neg"][j])) for k, j in enumerate(tr)], a.nproc)
            inj = inj.merge(ev.drop(columns=["mode"]), on="sid", how="left")
        inj["det"] = a.det; inj["date"] = a.date
        inj.to_parquet(os.path.join(OUT, f"{tag}_inj.parquet"))
        print(f"{tag}: inj: {len(inj)} injected, {len(tr)} triggered, {time.time() - t0:.0f}s", flush=True)
    json.dump(dict(tag=tag, nstar=int(len(qual)), nqual=int(qual.sum()), nexp=ne, nexp_ok=nexp_ok, seconds=time.time() - t0), open(donef, "w"))
    print(f"{tag}: finished {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
