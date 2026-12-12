"""Frozen selection (work/muse_redcompact/RULES.md, 2026-12-12) on built samples.
EE-corrected aper02 colours; point-like calibration per (prog,filter) from bright
is_extended<0.5 stacked sources (RULES amendment 1). Controls: C1 colour-block
shuffle x20 (per cell), C2 blue mirror, C3 blackbody+reddening locus.
Outputs: work/muse_redcompact/funnel.csv, candidates.csv, calib.json, locus.csv
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys, numpy as np, pandas as pd

EE = dict(f062=0.80, f087=0.79, f106=0.78, f129=0.71, f158=0.62, f184=0.52, f213=0.52)
PROGS = sys.argv[1:] or ["1062", "1084", "1049"]
TAG = ("_" + "-".join(PROGS)) if len(PROGS) < 3 else ""
FILT = ["f062", "f087", "f106", "f129", "f158", "f184"]
rng = np.random.default_rng(20261212)

def magerr(f, e, filt):
    f = f.astype("f8"); e = e.astype("f8") / EE[filt]
    fc = f / EE[filt]
    m = 31.4 - 2.5 * np.log10(np.where(fc > 0, fc, np.nan))
    me = np.where((fc > 0) & (e > 0), 2.5 / np.log(10) * e / np.where(fc > 0, fc, np.nan), np.nan)
    return m, me

def colours(D, swap=None):
    """swap: optional dict filt->(f,e) arrays replacing raw fluxes (for shuffles)."""
    out = {}
    for filt in FILT:
        if f"f_{filt}" not in D:
            continue
        f = D[f"f_{filt}"].to_numpy("f8"); e = D[f"e_{filt}"].to_numpy("f8")
        if swap is not None and filt in swap:
            f, e = swap[filt]
        m, me = magerr(f, e, filt)
        out[f"m_{filt}"] = m; out[f"me_{filt}"] = me
        out[f"sn_{filt}"] = np.where(e > 0, f / np.where(e > 0, e, 1), np.nan)
    return out

def passes(D, C, mirror=False):
    n = len(D)
    def col(a, b):  # m_a - m_b
        if f"m_{a}" not in C or f"m_{b}" not in C:
            return np.full(n, np.nan), np.full(n, np.nan)
        c = C[f"m_{a}"] - C[f"m_{b}"]
        ce = np.sqrt(C[f"me_{a}"] ** 2 + C[f"me_{b}"] ** 2)
        return c, ce
    keep = np.ones(n, bool)
    steps = {}
    def step(name, mask):
        nonlocal keep
        keep = keep & mask
        steps[name] = int(keep.sum())
    prog0 = D.prog.iloc[0] if n else ""
    # R0
    m = np.isfinite(C.get("sn_f158", np.nan)) & (C["sn_f158"] >= 8)
    if prog0 != "1049":
        m &= np.isfinite(C.get("sn_f184", np.nan)) & (C["sn_f184"] >= 8)
    step("R0_detect", m)
    # R1
    if "m_f158" in C:
        step("R1_mag19_26", (C["m_f158"] >= 19.0) & (C["m_f158"] <= 26.0))
    # R2 point-like (calibration applied in caller via columns added to D)
    sharp = D["sharp_f158"].to_numpy("f8") if "sharp_f158" in D else np.full(n, np.nan)
    ext = D["ext_f158"].to_numpy("f8") if "ext_f158" in D else np.full(n, np.nan)
    r50ok = D["_r50ok"].to_numpy(bool) if "_r50ok" in D else np.ones(n, bool)
    fwhmok = D["_fwhmok"].to_numpy(bool) if "_fwhmok" in D else np.ones(n, bool)
    psff = D["psff_f158"].to_numpy("f8") if "psff_f158" in D else np.zeros(n)
    step("R2_point", (sharp >= 0.30) & (sharp <= 1.30) & (ext < 0.5) & r50ok & fwhmok & np.isin(psff, [0, 1]))
    # R3 repeatability
    if "ndet_f158" in D:
        rep = D["ndet_f158"].to_numpy("f8") >= 2
        if "ndet_f184" in D:
            rep = rep | (D["ndet_f184"].to_numpy("f8") >= 2)
        step("R3_repeat2visits", rep)
    # R4 artefacts
    if "nn_arcsec" in D:
        step("R4_neighbour>=1.2as", D["nn_arcsec"].to_numpy("f8") >= 1.2)
    if "brightdist_arcsec" in D:
        step("R4_brightstar>5as", D["brightdist_arcsec"].to_numpy("f8") > 5.0)
    # R5 redness
    if prog0 == "1049":
        c, ce = col("f062", "f158")
        if mirror:
            c, ce = -c, ce
        red = (c >= 2.0) & (c >= 3 * ce)
        if "sn_f062" in C:
            red &= C["sn_f062"] >= 3
        step("R5_red_F062-F158>=2.0", red)
    else:
        c1, ce1 = col("f158", "f184")
        c2a, ce2a = col("f129", "f158")
        c2b, ce2b = col("f106", "f158")
        if mirror:
            c1, c2a, c2b = -c1, -c2a, -c2b
        red1 = (c1 >= 0.80) & (c1 >= 3 * ce1)
        red2 = ((np.isfinite(c2a) & (C.get("sn_f129", np.full(n, np.nan)) >= 5) & (c2a >= 0.50) & (c2a >= 3 * ce2a)) |
                (np.isfinite(c2b) & (C.get("sn_f106", np.full(n, np.nan)) >= 5) & (c2b >= 0.80) & (c2b >= 3 * ce2b)))
        step("R5a_F158-F184>=0.80", red1)
        step("R5_red_both", red1 & red2)
    return keep, steps

def calib_for(D):
    cal = {}
    for filt in FILT:
        if f"f_{filt}" not in D or f"sharp_{filt}" not in D:
            continue
        f = D[f"f_{filt}"].to_numpy("f8"); e = D[f"e_{filt}"].to_numpy("f8")
        sn = np.where(e > 0, f / np.where(e > 0, e, 1), np.nan)
        ext = D[f"ext_{filt}"].to_numpy("f8")
        sel = (sn >= 30) & (ext < 0.5)
        cal[filt] = dict(r50=float(np.nanmedian(D[f"r50_{filt}"].to_numpy("f8")[sel])) if sel.sum() else np.nan,
                         fwhm=float(np.nanmedian(D[f"fwhm_{filt}"].to_numpy("f8")[sel])) if sel.sum() else np.nan,
                         n=int(sel.sum()))
    return cal

allcand = []
funnel = []
calib_all = {}
for prog in PROGS:
    fn = f"work/muse_redcompact/sample_{prog}.parquet"
    if not os.path.exists(fn):
        print("missing sample", prog); continue
    D = pd.read_parquet(fn)
    cal = calib_for(D); calib_all[prog] = cal
    print(prog, "sample", len(D), "calib", cal, flush=True)
    r50med = cal.get("f158", {}).get("r50", np.nan); fwhmmed = cal.get("f158", {}).get("fwhm", np.nan)
    if np.isfinite(r50med) and "r50_f158" in D:
        D["_r50ok"] = ((D.r50_f158 >= 0.5 * r50med) & (D.r50_f158 <= 1.6 * r50med)).fillna(False)
        D["_fwhmok"] = ((D.fwhm_f158 >= 0.5 * fwhmmed) & (D.fwhm_f158 <= 1.6 * fwhmmed)).fillna(False)
    C = colours(D)
    keep, steps = passes(D, C)
    n0 = len(D)
    print(prog, "real funnel", steps, flush=True)
    for k, v in steps.items():
        funnel.append(dict(prog=prog, control="real", step=k, n=v, n0=n0))
    # C2 mirror
    km, stepsm = passes(D, C, mirror=True)
    for k, v in stepsm.items():
        funnel.append(dict(prog=prog, control="blue_mirror", step=k, n=v, n0=n0))
    # C1 shuffle x20, per cell, block of non-F158 fluxes
    non158 = [f for f in FILT if f != "f158" and f"f_{f}" in D]
    # pool: F158 sn>=8 and all non158 present-finite required colours exist (flux finite)
    pool = np.isfinite(C["sn_f158"]) & (C["sn_f158"] >= 8)
    for f in non158:
        pool &= np.isfinite(D[f"f_{f}"].to_numpy("f8"))
    if prog == "1049":
        pool &= np.isfinite(D["f_f062"].to_numpy("f8"))
    shuf_counts = {k: [] for k in steps}
    cells = D.cell.to_numpy()
    pool_idx = np.where(pool)[0]
    pool_groups = {}
    for idx in pool_idx:
        pool_groups.setdefault(cells[idx], []).append(idx)
    pool_groups = {k: np.array(v) for k, v in pool_groups.items()}
    src_f = {f: D[f"f_{f}"].to_numpy("f8").copy() for f in non158}
    src_e = {f: D[f"e_{f}"].to_numpy("f8").copy() for f in non158}
    for it in range(20):
        swap = {}
        new_f = {f: src_f[f].copy() for f in non158}; new_e = {f: src_e[f].copy() for f in non158}
        for cell, idx in pool_groups.items():
            if len(idx) < 2:
                continue
            perm = rng.permutation(idx)
            for f in non158:
                new_f[f][idx] = src_f[f][perm]; new_e[f][idx] = src_e[f][perm]
        for f in non158:
            swap[f] = (new_f[f], new_e[f])
        Cs = colours(D, swap=swap)
        # pool members keep their F158; non-pool colours also shuffled only within pool (others unchanged except non158 where pool) - swap arrays default src copy above for non-pool? new_* initialized copy, so only pool permuted. Good.
        ks, stepss = passes(D, Cs)
        for k in shuf_counts:
            shuf_counts[k].append(stepss.get(k, 0))
    for k, arr in shuf_counts.items():
        funnel.append(dict(prog=prog, control="colour_shuffle_x20", step=k,
                           n=float(np.mean(arr)), n0=n0, sd=float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0))
    print(prog, "shuffle final mean", np.mean(shuf_counts[list(shuf_counts)[-1]]), "mirror final", list(stepsm.values())[-1], flush=True)
    # candidates real
    if keep.sum():
        sub = D[keep].copy()
        for kk in C:
            sub[kk] = C[kk][keep]
        # derived colours
        def cc(a, b):
            return C[f"m_{a}"][keep] - C[f"m_{b}"][keep]
        if prog != "1049":
            sub["c158_184"] = cc("f158", "f184"); sub["c129_158"] = cc("f129", "f158"); sub["c106_158"] = cc("f106", "f158")
        else:
            sub["c062_158"] = cc("f062", "f158")
        allcand.append(sub)

F = pd.DataFrame(funnel)
F.to_csv(f"work/muse_redcompact/funnel{TAG}.csv", index=False)
print(F.to_string())
json.dump(calib_all, open(f"work/muse_redcompact/calib{TAG}.json", "w"), indent=1)

if allcand:
    cand = pd.concat(allcand, ignore_index=True)
else:
    cand = pd.DataFrame()
cand.to_csv(f"work/muse_redcompact/candidates{TAG}.csv", index=False)
print("candidates", len(cand))
if len(cand):
    cols = [c for c in ["prog","cell","ra","dec","m_f158","sn_f158","m_f184","sn_f184","c158_184","c129_158","c106_158","c062_158","sharp_f158","r50_f158","fwhm_f158","ext_f158","nn_arcsec","brightdist_arcsec","ndet_f158","ndet_f184","ndates_f158","ndates_f184","t0_f158","t1_f158"] if c in cand]
    print(cand[cols].to_string())

# C3 reddened-star (blackbody) locus at pivots
piv = dict(f062=0.62, f087=0.87, f106=1.06, f129=1.29, f158=1.58, f184=1.84, f213=2.13)
rows = []
for T in [2000, 2500, 3000, 4000, 6000, 10000]:
    lam = np.array([piv[k] for k in piv])
    x = 1.439e4 / (T * lam)  # hc/k in um K
    Bnu = lam**-3 / np.expm1(np.clip(x, 1e-6, 700))  # proportional f_nu shape (nu^3/(exp-1) ~ lam^-3/(exp-1))
    mag = -2.5 * np.log10(Bnu)
    for Av in [0, 1, 3]:
        A = Av * (lam / 0.55) ** -1.7 * 0.83  # approx A_V normalisation scale
        mm = mag + A
        d = dict(T=T, Av=Av)
        ks = list(piv)
        for a in ks:
            for b in ks:
                if a < b:
                    d[f"{a}-{b}"] = mm[ks.index(a)] - mm[ks.index(b)]
        rows.append(d)
pd.DataFrame(rows).to_csv("work/muse_redcompact/locus.csv", index=False)
print(pd.DataFrame(rows)[["T","Av","f106-f158","f129-f158","f158-f184","f062-f158"]].to_string())
