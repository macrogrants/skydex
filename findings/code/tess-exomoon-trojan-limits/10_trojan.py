"""Channel B: Trojan (L4/L5) transit search for one planet list slice; real data, controls, injections.
usage: python -I code/exomoon/10_trojan.py <part> <nparts> [--noinj]      (from the project root)
Output: work/exomoon/trojan/<planet>.json (statistics) and <planet>.npz (2-deg stack profiles, depth maps near windows)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import json, math, os, sys
import numpy as np
from scipy.special import erf
sys.path.insert(0, "code/exomoon")
import xlib as X

OUT = X.W + "/trojan"; os.makedirs(OUT, exist_ok=True)
WRONG = [0.0137, -0.0137, 0.0291, -0.0291, 0.0473, -0.0473, 0.0719, -0.0719, 0.1031, -0.1031]
RADII = [0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
ZTHR = 5.0

def windows(P, e, D0):
    ew = max(e if np.isfinite(e) else 0.0, 0.03)
    hw = 20.0 / 360 + 0.318 * ew + 0.5 * D0 / P                 # half-width in phase
    cc = 60.0 / 360 + 2 * hw
    return dict(L4=(-1 / 6, hw), L5=(1 / 6, hw), C4=(-cc, hw), C5=(cc, hw)), ew

def fold_maps(t, f, w, t0, P, D0, widths_ph, excl):
    """Binned fold and box matched-filter depth maps. excl: list of (centre_phase, halfwidth_phase) to zero-weight.
    Returns centres (phase), depth[width_index, bin], coverage[width_index, bin]."""
    nb = int(math.ceil(P / (D0 / 5.0)))
    ph = ((t - t0) / P + 0.5) % 1.0 - 0.5
    ww = w.copy()
    for c, h in excl:
        d = (ph - c + 0.5) % 1.0 - 0.5
        ww[np.abs(d) < h] = 0.0
    ib = np.minimum(((ph + 0.5) * nb).astype(int), nb - 1)
    sw = np.bincount(ib, weights=ww, minlength=nb); swf = np.bincount(ib, weights=ww * f, minlength=nb)
    cen = (np.arange(nb) + 0.5) / nb - 0.5
    csw = np.concatenate([[0], np.cumsum(np.tile(sw, 3))]); cswf = np.concatenate([[0], np.cumsum(np.tile(swf, 3))])
    depth = np.full((len(widths_ph), nb), np.nan); cov = np.zeros((len(widths_ph), nb))
    typ = np.median(sw[sw > 0]) if (sw > 0).any() else 1.0
    for j, wph in enumerate(widths_ph):
        hb = max(int((wph * nb - 1.0) / 2.0 + 0.5), 0)     # half-width in bins; box = 2*hb+1 bins ~ wph
        i0 = np.arange(nb) + nb - hb; i1 = np.arange(nb) + nb + hb + 1
        S = csw[i1] - csw[i0]; SF = cswf[i1] - cswf[i0]
        cov[j] = S / (typ * (2 * hb + 1))
        good = cov[j] > 0.6
        depth[j, good] = -SF[good] / S[good]
    return cen, depth, cov

def stack_profile(t, f, w, t0, P, excl):
    ph = ((t - t0) / P + 0.5) % 1.0 - 0.5
    ww = w.copy()
    for c, h in excl:
        d = (ph - c + 0.5) % 1.0 - 0.5
        ww[np.abs(d) < h] = 0.0
    ib = np.minimum(((ph + 0.5) * 180).astype(int), 179)
    return np.bincount(ib, weights=ww * f, minlength=180), np.bincount(ib, weights=ww, minlength=180)

def zmax(cen, z, c, h):
    d = (cen - c + 0.5) % 1.0 - 0.5
    m = np.abs(d) <= h
    zz = z[:, m]
    if not np.isfinite(zz).any(): return float("nan"), float("nan"), -1
    k = np.nanargmax(zz); j, i = np.unravel_index(k, zz.shape)
    return float(zz[j, i]), float(cen[m][i]), int(j)

def inject(t, t0, P, D0, depth, side, lib_deg, P_lib, phi, swarm_deg):
    """Flux decrement of a Trojan: side=-1 for L4 (leads, transits earlier), +1 for L5."""
    n = np.round((t - (t0 + side * P / 6.0)) / P)
    tc = t0 + n * P + side * P / 6.0
    if lib_deg > 0:
        tc = tc - lib_deg / 360.0 * P * np.sin(2 * np.pi * tc / P_lib + phi)
    tau = t - tc
    if swarm_deg > 0:
        s = swarm_deg / 360.0 * P * math.sqrt(2.0)
        return depth * 0.5 * (erf((tau + D0 / 2) / s) - erf((tau - D0 / 2) / s))
    return depth * (np.abs(tau) < D0 / 2)

def analyse(lc, rows, r, inj=None, want_stack=True, noise=None):
    """One pass of the pipeline. inj: dict(depth, side, lib, P_lib, phi, swarm) or None.
    noise: per-width noise from an earlier pass (used for injection runs, see PREREG amendment 1)."""
    t, f, sec = lc["t"], lc["f"].copy(), lc["sec"]
    P, t0, T14d, D0 = r["P_fit"], r["t0_fit"], r["T14_h"] / 24.0, r["D0"]
    if inj: f = f - inject(t, t0, P, D0, inj["depth"], inj["side"], inj["lib"], inj["P_lib"], inj["phi"], inj["swarm"])
    mask_all = X.transit_mask(t, rows)
    fl = X.flatten(t, f, sec, mask_all, max(3 * T14d, 0.5))
    ok = np.isfinite(fl)
    w = np.zeros(t.size)
    for s in np.unique(sec):
        m = (sec == s) & ok
        if m.sum() < 50: continue
        sg = X.robust_sigma(fl[m & ~mask_all])
        if not np.isfinite(sg) or sg <= 0: continue
        m2 = m & (fl < 5 * sg)                      # remove upward outliers only
        w[m2] = 1.0 / sg ** 2
    fl = np.where(ok, fl, 0.0)
    wins, ew = windows(P, r["e"], D0)
    widths = [D0 / P, D0 / P + 10.0 / 360, D0 / P + 30.0 / 360]
    sech = 0.637 * ew + 0.75 * T14d / P
    sib = [x for x in rows if x["pl_name"] != r["pl_name"]]
    msib = X.transit_mask(t, sib) if sib else np.zeros(t.size, bool)
    w_nosib = np.where(msib, 0.0, w)                                  # siblings always masked
    w_notr = np.where(mask_all, 0.0, w)                               # all transits masked (wrong-period folds)
    excl = [(0.0, 0.5 * T14d / P * 1.3 + 0.02 / P), (0.5, sech)]
    res = {}
    cen, dep, cov = fold_maps(t, fl, w_nosib, t0, P, D0, widths, excl)
    if noise is None:
        pool = [[] for _ in widths]; wz = []
        wmaps = []
        for d in WRONG:
            c2, d2, _ = fold_maps(t, fl, w_notr, t0, P * (1 + d), D0, widths, [])
            wmaps.append((c2, d2))
            for j in range(len(widths)): pool[j].append(d2[j][np.isfinite(d2[j])])
        noise = [float(X.robust_sigma(np.concatenate(p))) for p in pool]
        for c2, d2 in wmaps:
            z2 = d2 / np.array(noise)[:, None]
            wz.append([zmax(c2, z2, *wins["L4"])[0], zmax(c2, z2, *wins["L5"])[0]])
        res["wrong_Z"] = wz
    z = dep / np.array(noise)[:, None]
    res["noise"] = noise
    for k_, (c, h) in wins.items():
        zz, cc, jj = zmax(cen, z, c, h)
        res["Z_" + k_] = zz; res["cen_" + k_] = cc; res["wid_" + k_] = jj
        res["depth_" + k_] = float(zz * noise[jj]) if jj >= 0 else float("nan")
        zi = zmax(cen, -z, c, h)[0]; res["Zinv_" + k_] = zi
    if want_stack:
        res["stack"] = stack_profile(t, fl, w_nosib, t0, P, excl)
    res["_maps"] = (cen, dep, z)
    res["_fl"] = (fl, w_nosib)
    return res

def run_planet(r, lc, rows, do_inj=True):
    name = r["pl_name"]
    k, b = r["k"], r["b"]
    T14d = r["T14_h"] / 24.0
    r["D0"] = X.d0_days(r["T14_h"], k, b)
    out = dict(pl_name=name, tic=int(r["tic"]), P_cat=r["P"], t0_cat_btjd=r["t0b"], T14_h=r["T14_h"], D0_h=r["D0"] * 24,
               k=k, Rs=r["Rs"], Rp_e=r["Rp_e"], e=r["e"], tmag=r["tmag"], nsec=int(len(np.unique(lc["sec"]))), npts=int(lc["t"].size))
    # --- ephemeris refinement on a first flattened copy (all catalogued transits masked for the trend)
    t = lc["t"]
    m0 = X.transit_mask(t, rows, scale=2.0, pad=0.05)
    fl0 = X.flatten(t, lc["f"], lc["sec"], m0, max(3 * T14d, 0.5))
    g = np.isfinite(fl0)
    msib = X.transit_mask(t, [x for x in rows if x["pl_name"] != name]) if len(rows) > 1 else np.zeros(t.size, bool)
    g &= ~msib
    eb = X.refine_best(t[g], fl0[g], r, T14d)
    r["P_fit"], r["t0_fit"] = eb["P"], eb["t0"]; snr = eb["snr"]
    out.update(P_fit=r["P_fit"], t0_fit_btjd=r["t0_fit"], eph_snr=float(snr), eph_source=eb["source"], eph_refined=bool(eb["refined"]),
               P_toi=r.get("P_toi"), toi=r.get("toi"), masked_extra_tois=[x["pl_name"] for x in rows if x.get("toi_only")])
    for x in rows:
        if x["pl_name"] == name: x["P"], x["t0b"] = r["P_fit"], r["t0_fit"]
    # --- positive control: the planet itself, same matched filter, transit unmasked in the fold
    real = analyse(lc, rows, r)
    fl, wns = real["_fl"]
    cenp, depp, _ = fold_maps(t, fl, wns, r["t0_fit"], r["P_fit"], r["D0"], [r["D0"] / r["P_fit"]], [])
    i0 = np.argmin(np.abs(cenp))
    out["planet_depth_ppm"] = float(depp[0, i0] * 1e6); out["planet_Z"] = float(depp[0, i0] / real["noise"][0])
    out["planet_depth_cat_ppm"] = float(k * k * 1e6)
    out["planet_recovered"] = bool(out["planet_Z"] >= 5.0)
    for key in real:
        if not key.startswith("_") and key != "stack": out[key] = real[key]
    wins, ew = windows(r["P_fit"], r["e"], r["D0"])
    out["windows_phase"] = {k_: [float(v[0]), float(v[1])] for k_, v in wins.items()}
    ntr_eff = float(np.sum(wns > 0) * 2.0 / 1440.0 / r["P_fit"])     # observed orbits (duty-cycle weighted)
    out["n_orbits_obs"] = ntr_eff
    save = dict(stack_swf=real["stack"][0], stack_sw=real["stack"][1], cen=real["_maps"][0], depth=real["_maps"][1])
    # wrong-period stack profiles
    wst = []
    w_notr = np.where(X.transit_mask(t, rows), 0.0, wns)
    for d in WRONG:
        a_, b_ = stack_profile(t, fl, w_notr, r["t0_fit"], r["P_fit"] * (1 + d), [])
        wst.append(np.array([a_, b_]))
    save["wrong_stack"] = np.array(wst)
    # --- injections
    if do_inj:
        mu = (r["Mp_e"] if np.isfinite(r["Mp_e"]) and r["Mp_e"] > 0 else max(r["Rp_e"], 0.5) ** 2.06) * X.ME / (r["Ms"] * X.MSUN)
        P_lib = r["P_fit"] / math.sqrt(27 * mu / 4.0)
        import zlib; rng = np.random.default_rng(zlib.crc32(name.encode()))
        inj = {}; inj_stack = {}
        for mode, lib, sw in (("body", 0.0, 0.0), ("lib10", 10.0, 0.0), ("swarm5", 0.0, 5.0)):
            for R in RADII:
                depth = (R * X.RE / (r["Rs"] * X.RSUN)) ** 2
                zs = []
                for side, key in ((-1, "L4"), (1, "L5")):
                    q = analyse(lc, rows, r, inj=dict(depth=depth, side=side, lib=lib, P_lib=P_lib, phi=rng.uniform(0, 2 * np.pi), swarm=sw),
                                want_stack=(mode != "body" and R in (0.5, 1.0)), noise=real["noise"])
                    zs.append(q["Z_" + key])
                    if "stack" in q: inj_stack["%s_%s_%s" % (mode, R, key)] = np.array(q["stack"])
                inj["%s_%s" % (mode, R)] = zs
        out["inj"] = inj; out["P_lib_d"] = P_lib; out["mu"] = mu
        lim = {}
        for mode in ("body", "lib10", "swarm5"):
            rr = [R for R in RADII if all(np.isfinite(z) and z >= ZTHR for z in inj["%s_%s" % (mode, R)])]
            # smallest radius recovered at both points, requiring all larger radii recovered too
            okR = None
            for R in sorted(RADII, reverse=True):
                if R in rr: okR = R
                else: break
            lim[mode] = okR
        out["limit_Re"] = lim
        for k_, v in inj_stack.items(): save["inj_" + k_] = v
    np.savez_compressed("%s/%s.npz" % (OUT, name.replace(" ", "_")), **save)
    json.dump(out, open("%s/%s.json" % (OUT, name.replace(" ", "_")), "w"), indent=0)
    return out

if __name__ == "__main__":
    import pandas as pd
    part, nparts = int(sys.argv[1]), int(sys.argv[2]); do_inj = "--noinj" not in sys.argv
    only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
    T = pd.read_csv(X.W + "/cat/targets_B.csv")
    for i, (_, row) in enumerate(T.iterrows()):
        if i % nparts != part: continue
        name = row["pl_name"]
        if only and name not in only: continue
        fo = "%s/%s.json" % (OUT, name.replace(" ", "_"))
        if os.path.exists(fo) and not only: continue
        if not os.path.exists("%s/lc/%s.npz" % (X.W, row["tic"])):
            print("no light curve", name, flush=True); continue
        try:
            rows, extra = X.rows_with_toi(row["tic"])
            r = [x for x in rows if x["pl_name"] == name]
            if not r: print("no t0", name, flush=True); continue
            for x in rows:                                   # siblings: TESS-era (TOI) ephemeris for the masks where available
                if x["pl_name"] != name and "P_toi" in x: x["P"], x["t0b"] = x["P_toi"], x["t0b_toi"]
            rows = rows + extra
            lc = X.load_lc(row["tic"])
            o = run_planet(r[0], lc, rows, do_inj)
            print("%-18s nsec %2d planetZ %6.1f depth %7.0f/%7.0f ppm refined %d  limit %s" % (
                name, o["nsec"], o["planet_Z"], o["planet_depth_ppm"], o["planet_depth_cat_ppm"], o["eph_refined"], o.get("limit_Re")), flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print("FAILED", name, repr(e)[:200], flush=True)
