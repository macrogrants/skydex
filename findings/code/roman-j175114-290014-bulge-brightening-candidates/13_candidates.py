"""Per-candidate products from the forced pixel photometry (06_forced.py) and the VVV stage (09_virac.py):
 <id>_lightcurve.csv   per filter and date: relative flux, magnitude change, error in the 0.2" aperture (comparison-star
                       scale, empirical errors), plus the catalogue PSF magnitude (AB) of that date when it was clean;
                       a row 'E4' (10-12) is the F158-based estimate of 19_e4.py expressed in F184 (valid only if the
                       change is achromatic) and is marked from_colour_relation
 chromatic test        D = dm(filter) - dm(F213) for the date pairs observed in several filters, with the null from the
                       comparison stars of the same stamp measured exactly like the target (robust scatter of their D)
 fits                  achromatic point-lens A(t; t0, tE, u0) times one baseline per filter, against a Gaussian flux
                       bump 1 + a exp(-(t-t0)^2 / 2 s^2) with the same number of parameters, and a constant;
                       the VVV baseline (if matched) enters as one extra F213 point with error max(sigma_cal, 0.1 mag)
 <id>_lc.png, <id>_strip.png   light curve with both fits; cutout strip of every date in F213, F184, F146, F062
Usage: 13_candidates.py final.csv [s3_table.csv] [e4.csv] [tiles_dir_name]     (final.csv: id, ra, dec, tile, idx)
Output: work/bulge2/cand/"""
import os, sys, json, numpy as np, pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
# CAND_FORCED_DIR / CAND_OUT_DIR: other photometry and output directories (used for the control and known-variable runs)
FOR = os.path.join(WORK, os.environ.get("CAND_FORCED_DIR", "forced")); OUT = os.path.join(WORK, os.environ.get("CAND_OUT_DIR", "cand")); os.makedirs(OUT, exist_ok=True)
PAIRS = [("E3", "E5", ["F213", "F184", "F062"]), ("E1", "E2", ["F213", "F146", "F087"])]


def ensemble(Fm, ep, dist):
    """Zero-point normalised fluxes (exposures x stars) for one filter, as in 06_forced.reduce_target."""
    with np.errstate(all="ignore"):
        mag = np.where(Fm > 0, -2.5 * np.log10(Fm), np.nan)
    nE, nS = mag.shape; good = np.array([e != "E1" for e in ep]); good = good if good.any() else np.ones(nE, bool)
    cmp_ = (dist > 0.6) & (np.isfinite(mag).sum(0) >= max(1, int(0.7 * nE))); cmp_[0] = False
    zp = np.zeros(nE)
    for it in range(4):
        mu = np.nanmedian(np.where(good[:, None], mag - zp[:, None], np.nan), 0); mu = np.where(np.isfinite(mu), mu, np.nanmedian(mag - zp[:, None], 0))
        res = mag - mu[None, :]
        zp = np.array([np.nanmedian(res[j, cmp_]) if np.isfinite(res[j, cmp_]).sum() >= 3 else np.nan for j in range(nE)])
    return Fm * 10 ** (0.4 * zp[:, None]), cmp_


def chromatic(tid):
    """D statistics for the target and the null from comparison stars."""
    z = np.load(os.path.join(FOR, tid + ".npz"), allow_pickle=True)
    filt = np.array([str(x) for x in z["filt"]]); ep = np.array([str(x) for x in z["ep"]]); F = z["F02"]; dist = z["dist"]
    med = {}
    for f in np.unique(filt):
        k = filt == f; fn, cmp_ = ensemble(F[k], ep[k], dist)
        for e in np.unique(ep[k]):
            med[(f, e)] = np.nanmedian(fn[ep[k] == e], 0)
        med[(f, "cmp")] = cmp_
    rows = []
    for e1, e2, fl in PAIRS:
        if ("F213", e1) not in med or ("F213", e2) not in med:
            continue
        with np.errstate(all="ignore"):
            d213 = -2.5 * np.log10(med[("F213", e2)] / med[("F213", e1)])
        for f in fl[1:]:
            if (f, e1) not in med or (f, e2) not in med:
                continue
            with np.errstate(all="ignore"):
                df = -2.5 * np.log10(med[(f, e2)] / med[(f, e1)])
            D = df - d213
            base = med[("F213", e2)]; sim = med[("F213", "cmp")] & med[(f, "cmp")] & (base > base[0] / 3) & (base < base[0] * 3) & np.isfinite(D)
            if sim.sum() < 8:
                sim = med[("F213", "cmp")] & med[(f, "cmp")] & np.isfinite(D)
            null = 1.4826 * np.nanmedian(np.abs(D[sim] - np.nanmedian(D[sim]))) if sim.sum() >= 5 else np.nan
            rows.append(dict(id=tid, pair=f"{e1}->{e2}", filt=f, dm_F213=d213[0], dm_filt=df[0], D=D[0], null_sigma=null, n_null=int(sim.sum()), z=D[0] / null if null and np.isfinite(null) else np.nan,
                             null_p95=np.nanpercentile(np.abs(D[sim] - np.nanmedian(D[sim])), 95) if sim.sum() >= 5 else np.nan))
    return pd.DataFrame(rows)


def fit_models(L, vvv=None):
    """L: light-curve table (filt, mjd, flux, err) in arbitrary per-filter units.  vvv = (F213 baseline flux, error) or None."""
    L = L[np.isfinite(L.flux) & np.isfinite(L.err) & (L.err > 0)].copy()
    filts = sorted(L.filt.unique()); t = L.mjd.values; f = L.flux.values; fi = np.array([filts.index(x) for x in L.filt])
    e = np.hypot(L.err.values, 0.0184 * np.abs(f))          # 0.02 mag date-to-date floor (core scatter of constant stars between dates)
    def chi(A, full=False):
        r = []; B = np.zeros(len(filts))
        for k, fl in enumerate(filts):
            m = fi == k; a = A[m]; w = 1 / e[m] ** 2; num = np.sum(w * a * f[m]); den = np.sum(w * a * a)
            if vvv is not None and fl == "F213":
                num += vvv[0] / vvv[1] ** 2; den += 1 / vvv[1] ** 2            # baseline point: model = B
            B[k] = num / den; r += list((f[m] - B[k] * a) / e[m])
            if vvv is not None and fl == "F213":
                r.append((vvv[0] - B[k]) / vvv[1])
        return (np.array(r), B) if full else np.array(r)
    ndata = len(L) + (1 if vvv is not None and "F213" in filts else 0); nb = len(filts)
    out = {}
    out["const"] = dict(chi2=float(np.sum(chi(np.ones(len(t))) ** 2)), dof=ndata - nb)
    best = None
    for t0 in np.arange(61295, 61350, 9.0):
        for tE in (3, 15, 60):
            for u0 in (0.1, 0.7):
                try:
                    s = least_squares(lambda p: chi(pspl_A(abs(p[2]) + 1e-4, p[0], abs(p[1]) + 0.1, t)), [t0, tE, u0], bounds=([61200, 0.5, 0], [61450, 400, 3]))
                    if best is None or s.cost < best.cost:
                        best = s
                except Exception:
                    pass
    if best is not None:
        r, B = chi(pspl_A(abs(best.x[2]) + 1e-4, best.x[0], abs(best.x[1]) + 0.1, t), True)
        out["pspl"] = dict(chi2=float(np.sum(r ** 2)), dof=ndata - nb - 3, t0=float(best.x[0]), tE=float(best.x[1]), u0=float(best.x[2]), base={fl: float(b) for fl, b in zip(filts, B)},
                           max_abs_resid_sigma=float(np.max(np.abs(r))), resid_sigma=[round(float(x), 2) for x in r], resid_order="per filter (sorted names), points in table order, VVV baseline point last within F213")
    best = None
    for t0 in np.arange(61295, 61350, 9.0):
        for sg in (2, 8, 30):
            for a in (0.5, 5):
                try:
                    s = least_squares(lambda p: chi(1 + abs(p[2]) * np.exp(-0.5 * ((t - p[0]) / (abs(p[1]) + 0.1)) ** 2)), [t0, sg, a], bounds=([61200, 0.3, 0], [61450, 300, 1000]))
                    if best is None or s.cost < best.cost:
                        best = s
                except Exception:
                    pass
    if best is not None:
        r, B = chi(1 + abs(best.x[2]) * np.exp(-0.5 * ((t - best.x[0]) / (abs(best.x[1]) + 0.1)) ** 2), True)
        out["gauss"] = dict(chi2=float(np.sum(r ** 2)), dof=ndata - nb - 3, t0=float(best.x[0]), sigma=float(best.x[1]), amp=float(best.x[2]), base={fl: float(b) for fl, b in zip(filts, B)})
    out["ndata"] = ndata; out["nfilt"] = nb
    return out


# filter colours: default categorical palette of the dataviz guide in its fixed order (validator script not run: no node
# on this machine); marker shape repeats the identity so colour is never the only cue
FCOL = {"F213": ("#257de0", "o"), "F184": ("#f47230", "s"), "F146": ("#00b894", "^"), "F062": ("#f2a600", "D"), "F087": ("#ee7fac", "v")}


def lcplot(tid, L, fits, vvv_mag=None):
    """Magnitude change of every filter relative to its own point-lens baseline (one axis; filters share it because the
    model is achromatic).  Grey curve: best point-lens fit; dashed: Gaussian-bump alternative."""
    if "pspl" not in fits:
        return
    P = fits["pspl"]; G = fits.get("gauss")
    fig, ax = plt.subplots(figsize=(6.8, 4.4), dpi=110)
    tt = np.linspace(61290, 61342, 400)
    ax.plot(tt, -2.5 * np.log10(pspl_A(abs(P["u0"]) + 1e-4, P["t0"], abs(P["tE"]) + 0.1, tt)), color="#8a8a8a", lw=2, zorder=1, label="point-lens fit")
    if G:
        gb = 1 + abs(G["amp"]) * np.exp(-0.5 * ((tt - G["t0"]) / (abs(G["sigma"]) + 0.1)) ** 2)
        # shown on the point-lens baseline scale: shift by the mean baseline ratio of the two fits
        sh = np.mean([-2.5 * np.log10(G["base"][f] / P["base"][f]) for f in P["base"]])
        ax.plot(tt, -2.5 * np.log10(gb) + sh, color="#8a8a8a", lw=1.2, ls="--", zorder=1, label="Gaussian-bump fit")
    for f, (col, mk) in FCOL.items():
        g = L[(L.filt == f) & np.isfinite(L.flux) & (L.flux > 0)]
        g = g[1.0857 * g.err / g.flux < 0.3]          # points with errors above 0.3 mag (star not detected in that filter) are in the table, not drawn
        if not len(g) or f not in P["base"]:
            continue
        y = -2.5 * np.log10(g.flux / P["base"][f]); e = 1.0857 * g.err / g.flux; cr = g.from_colour_relation.values.astype(bool)
        ax.errorbar(g.mjd[~cr], y[~cr], yerr=e[~cr], fmt=mk, ms=7, color=col, mec="white", mew=1.0, elinewidth=1.2, capsize=0, zorder=3, label=f)
        if cr.any():
            ax.errorbar(g.mjd[cr], y[cr], yerr=e[cr], fmt=mk, ms=7, color=col, mfc="white", mec=col, mew=1.5, elinewidth=1.2, capsize=0, zorder=3, label="10-12 from F158 colour relation (as F184)")
    if vvv_mag is not None and "F213" in P["base"]:
        yb = -2.5 * np.log10(vvv_mag[0] / P["base"]["F213"]); eb = 1.0857 * vvv_mag[1] / vvv_mag[0]
        ax.axhspan(yb - eb, yb + eb, color="#e7e7e7", zorder=0, label="VVV 2010-19 Ks median (F213 scale)")
    ax.invert_yaxis(); ax.axhline(0, color="#c2c2c2", lw=1, zorder=0)
    ax.set_xlabel("MJD", color="#666666"); ax.set_ylabel("magnitude relative to fitted baseline", color="#666666")
    ax.tick_params(colors="#666666"); ax.grid(color="#e7e7e7", lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#c2c2c2")
    ax.legend(frameon=False, fontsize=7, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.02))
    ax.set_title(f"{tid}: t0 {P['t0']:.1f}, tE {P['tE']:.1f} d, u0 {P['u0']:.2f}; chi2 {P['chi2']:.1f}/{P['dof']} (lens) vs {G['chi2'] if G else float('nan'):.1f} (bump)", fontsize=8, color="#191919", y=1.22)
    plt.tight_layout(); plt.savefig(os.path.join(OUT, tid + "_lc.png")); plt.close()


def strip(tid):
    z = np.load(os.path.join(FOR, tid + ".npz"), allow_pickle=True)
    filt = np.array([str(x) for x in z["filt"]]); ep = np.array([str(x) for x in z["ep"]]); st = z["stamps"]; mjd = np.array(z["mjd"], float)
    panels = [(f, e) for f in ("F213", "F184", "F146", "F062") for e in ("E1", "E2", "E3", "E5") if ((filt == f) & (ep == e)).any()]
    if not panels:
        return
    fig, ax = plt.subplots(1, len(panels), figsize=(2.1 * len(panels), 2.5))
    ax = np.atleast_1d(ax)
    ref = {}
    for a, (f, e) in zip(ax, panels):
        ii = np.nonzero((filt == f) & (ep == e))[0]; i = ii[-1] if e == "E1" else ii[0]          # E1: the later, less smeared exposure
        s = st[i].astype(float); sky = np.nanpercentile(s, 25)
        if f not in ref:
            ee = np.nonzero((filt == f) & (ep != "E1"))[0]; rr = st[ee[0] if len(ee) else i].astype(float)
            ref[f] = np.nanpercentile(rr - np.nanpercentile(rr, 25), 99.5)
        a.imshow(np.arcsinh((s - sky) / (0.05 * ref[f])), origin="lower", cmap="gray_r", vmin=-0.5, vmax=np.arcsinh(20))
        c = (s.shape[0] - 1) / 2
        a.plot([c - 7, c - 3], [c, c], "r-", lw=1); a.plot([c, c], [c - 7, c - 3], "r-", lw=1)
        a.set_title(f"{f} {EP_DATE[e][5:]}", fontsize=8); a.set_xticks([]); a.set_yticks([])
    fig.suptitle(f"{tid}  (41 px = 4.5 arcsec; detector orientation, not north-up)", fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(OUT, tid + "_strip.png"), dpi=110); plt.close()


# inputs (module level so that worker processes see them)
C = pd.read_csv(sys.argv[1]); V = pd.read_csv(sys.argv[2], low_memory=False) if len(sys.argv) > 2 else None
E4 = pd.read_csv(sys.argv[3]).set_index("id") if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
TD = os.path.join(WORK, sys.argv[4] if len(sys.argv) > 4 else "tiles")


def one(k):
    """All products of one candidate (row k of the input list); returns (summary row, chromatic table)."""
    c = C.iloc[k]
    tid = str(c.id); pe = os.path.join(FOR, tid + "_epoch.csv")
    if not os.path.exists(pe):
        return None
    E = pd.read_csv(pe)
    L = E.rename(columns={"f02": "flux", "e02": "err", "fbase02": "fbase"})[["filt", "ep", "mjd", "n", "flux", "err", "fbase"]].copy()
    L["date"] = L.ep.map(EP_DATE); L["rel_flux"] = L.flux / L.fbase; L["rel_err"] = L.err / L.fbase; L["from_colour_relation"] = False
    with np.errstate(all="ignore"):
        L["dmag"] = -2.5 * np.log10(L.rel_flux); L["dmag_err"] = 1.0857 * L.rel_err / L.rel_flux
    # catalogue PSF magnitudes (AB) per date
    L["cat_mag_AB"] = np.nan; L["cat_mag_err"] = np.nan
    tp = os.path.join(WORK, str(c.get("tiles_dir", os.path.basename(TD))), f"{c.tile}.npz")          # bright-channel rows point at tiles_sat
    if os.path.exists(tp):
        z = np.load(tp); i = int(c.idx)
        for j, r in L.iterrows():
            k = f"r_{r.filt}_{r.ep}"
            if k in z.files and "ref_" + r.filt in z.files and np.isfinite(z[k][i]):
                L.loc[j, "cat_mag_AB"] = float(z["ref_" + r.filt][i]) + float(z[k][i]); L.loc[j, "cat_mag_err"] = float(z[f"s_{r.filt}_{r.ep}"][i]) if f"s_{r.filt}_{r.ep}" in z.files else np.nan
    # 10-12 estimate from the F158 colour relation, expressed as an F184 point
    if E4 is not None and tid in E4.index:
        q = E4.loc[tid]; a3 = L[(L.filt == "F184") & (L.ep == "E3")]; a5 = L[(L.filt == "F184") & (L.ep == "E5")]
        for anchor, col, nul in ((a3, "d_F158_E4_minus_E3", "null_F158_E3"), (a5, "d_F158_E4_minus_E5", "null_F158_E5")):
            if len(anchor) and col in q.index and np.isfinite(q.get(col, np.nan)) and np.isfinite(anchor.flux.iloc[0]):
                f4 = anchor.flux.iloc[0] * 10 ** (-0.4 * q[col]); e4 = f4 * 0.921 * np.hypot(max(q[nul], 0.03), 1.0857 * anchor.err.iloc[0] / anchor.flux.iloc[0])
                fb = anchor.fbase.iloc[0]
                L = pd.concat([L, pd.DataFrame([dict(filt="F184", ep="E4", mjd=q.mjd_E4, n=1, flux=f4, err=e4, fbase=fb, date="2026-10-12", rel_flux=f4 / fb, rel_err=e4 / fb, from_colour_relation=True,
                                                     dmag=-2.5 * np.log10(f4 / fb), dmag_err=1.0857 * e4 / f4, cat_mag_AB=np.nan, cat_mag_err=np.nan)])], ignore_index=True)
                break
    L = L.sort_values(["filt", "mjd"]).reset_index(drop=True)
    L.insert(0, "id", tid); L.to_csv(os.path.join(OUT, tid + "_lightcurve.csv"), index=False)
    ch = chromatic(tid)
    vvv = None; vrow = None
    if V is not None:
        v = V[V.id == tid] if "id" in V else V[(V.tile == c.tile) & (V.idx == c.idx)]
        b213 = L[(L.filt == "F213")].fbase
        if len(v) and v.iloc[0].virac == "match" and np.isfinite(v.iloc[0].get("exc_ref", np.nan)) and len(b213):
            vrow = v.iloc[0]; fb = b213.iloc[0] * 10 ** (0.4 * vrow.exc_ref)          # F213 flux of the VVV median on the pixel scale
            vvv = (fb, fb * 0.921 * max(vrow.sigma_cal, 0.10))
    # F087 on the smeared 09-15/16 night is left out of the fits (186 of 216 F087 units of that night are degraded or
    # unusable and the point is a >4 sigma outlier for constant comparison stars as well); it stays in the table
    Lf = L[~((L.filt == "F087") & (L.ep == "E1"))][["filt", "mjd", "flux", "err"]]
    fits = fit_models(Lf, None)
    fits_v = fit_models(Lf, vvv) if vvv is not None else None
    json.dump(dict(id=tid, ra=c.ra, dec=c.dec, fits_roman_only=fits, fits_with_vvv_baseline=fits_v), open(os.path.join(OUT, tid + "_fits.json"), "w"), indent=1)
    try:
        lcplot(tid, L, fits_v if fits_v and "pspl" in fits_v else fits, vvv)
    except Exception as e:
        print("lc plot failed", tid, repr(e)[:80])
    try:
        strip(tid)
    except Exception as e:
        print("strip failed", tid, repr(e)[:80])
    s = dict(id=tid, ra=c.ra, dec=c.dec, n_points=fits["ndata"], chi2_const=fits["const"]["chi2"], dof_const=fits["const"]["dof"])
    for m in ("pspl", "gauss"):
        if m in fits:
            s[f"chi2_{m}"] = fits[m]["chi2"]; s[f"dof_{m}"] = fits[m]["dof"]
    if "pspl" in fits:
        s.update(t0=fits["pspl"]["t0"], tE=fits["pspl"]["tE"], u0=fits["pspl"]["u0"])
    if fits_v and "pspl" in fits_v:
        s.update(chi2_pspl_vvv=fits_v["pspl"]["chi2"], chi2_gauss_vvv=fits_v.get("gauss", {}).get("chi2", np.nan), dof_vvv=fits_v["pspl"]["dof"], t0_vvv=fits_v["pspl"]["t0"], tE_vvv=fits_v["pspl"]["tE"], u0_vvv=fits_v["pspl"]["u0"])
    if len(ch):
        s["max_abs_z_chrom"] = float(np.nanmax(np.abs(ch.z))) if np.isfinite(ch.z).any() else np.nan
    return s, ch


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(int(os.environ.get("NPROC", "6"))) as pool:
        res = [r for r in pool.map(one, range(len(C)), chunksize=1) if r is not None]
    summ = [r[0] for r in res]; chrom = [r[1] for r in res]
    S = pd.DataFrame(summ); S.to_csv(os.path.join(OUT, "summary.csv"), index=False)
    if chrom:
        pd.concat(chrom, ignore_index=True).to_csv(os.path.join(OUT, "chromatic.csv"), index=False)
    pd.set_option("display.width", 250); print(S.round(3).to_string(index=False))
