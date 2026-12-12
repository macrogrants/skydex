#!/usr/bin/env python
"""Step 9: pixel-level verification of periodic variables.

For each star (CSV rows with det, date, sid, freq_cpd; label free) all exposures of that detector/date
are cut out of the calibrated images, difference images are formed against frames at the same sub-pixel
position (pixlib.diff_series) and
  * the aperture difference flux is fitted with a sinusoid at the catalogue frequency (and the frequency
    is re-determined independently from the pixel light curve),
  * every pixel of the difference cube is projected on that sinusoid: the resulting "variable-flux image"
    is a picture of whatever varies at this frequency; its centroid relative to the star tells whether the
    catalogued star or a neighbour / blend is the variable.
Outputs (work/m13/vet/): per_{label}_{det}_d{date}_{sid}.png, per_summary_{label}.csv
"""
import os, sys, argparse, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from lcsearch import *
from pixlib import *

RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet"); SEARCH = os.path.join(WORK, "search")


def sinfit(t, y, f, nharm=1):
    g = np.isfinite(y)
    if g.sum() < 20:                       # e.g. a saturated neighbour without catalogue fluxes
        return np.nan, np.nan, np.full(1 + 2 * nharm, np.nan), np.full(len(t), np.nan), np.nan
    cols = [np.ones(g.sum())]
    for h in range(1, nharm + 1):
        cols += [np.cos(2 * np.pi * h * f * t[g]), np.sin(2 * np.pi * h * f * t[g])]
    A = np.c_[tuple(cols)]
    c, *_ = np.linalg.lstsq(A, y[g], rcond=None)
    res = y[g] - A @ c
    s = 1.4826 * np.median(np.abs(res - np.median(res)))
    cov = np.linalg.pinv(A.T @ A) * s * s
    amp = float(np.hypot(c[1], c[2])); eamp = float(np.sqrt(0.5 * (cov[1, 1] + cov[2, 2])))
    model = np.full(len(t), np.nan); Af = [np.ones(len(t))]
    for h in range(1, nharm + 1): Af += [np.cos(2 * np.pi * h * f * t), np.sin(2 * np.pi * h * f * t)]
    model = np.c_[tuple(Af)] @ c
    return amp, eamp, c, model, s


def best_freq(t, y, f0, half=3.0, n=1201):
    """Least-squares sinusoid frequency within +-half c/d of f0 and its 1-sigma uncertainty (delta chi2 = 1)."""
    g = np.isfinite(y); tt = t[g]; yy = y[g] - np.median(y[g])
    fs = np.linspace(max(0.2, f0 - half), f0 + half, n); c2 = np.empty(n)
    for k, f in enumerate(fs):
        A = np.c_[np.ones(len(tt)), np.cos(2 * np.pi * f * tt), np.sin(2 * np.pi * f * tt)]
        c, *_ = np.linalg.lstsq(A, yy, rcond=None); c2[k] = ((yy - A @ c) ** 2).sum()
    k = int(np.argmin(c2)); s2 = c2[k] / max(len(tt) - 3, 1)
    inside = np.where(c2 <= c2[k] + s2)[0]
    lo = fs[inside[inside <= k].min()]; hi = fs[inside[inside >= k].max()]
    return float(fs[k]), float(max(0.5 * (hi - lo), fs[1] - fs[0]))


def cut_args(det, date, step):
    ne = len(pd.read_csv(os.path.join(SEARCH, f"{det}_d{date}_epochs.csv")))
    return dict(exp_sel=np.arange(0, ne, step), tag=f"s{step}", want_dq=False) if step > 1 else {}


def vet_periodic(row, label, nthreads=6, make_plot=True, step=1):
    det, date, sid, f = row["det"], int(row["date"]), int(row["sid"]), float(row["freq_cpd"])
    S = load_set(det, date, names=("psf", "ap02", "ap04", "dx", "dy", "iflag", "pflag"))
    ref, inf, t = S["ref"], S["inf"], S["t"]; td = t / 24.0; ne = len(t)
    ep = pd.read_csv(os.path.join(SEARCH, f"{det}_d{date}_epochs.csv")); okexp = ~ep.bad.values
    st = pd.read_parquet(os.path.join(SEARCH, f"{det}_d{date}_stars.parquet")); me = st[st.sid == sid].iloc[0]
    nm = FLUXES[int(me.pri)] if me.qual else "ap04"; cmv = 1 + ep[f"cm_{nm}"].values
    r_ = int(ref[ref.sid == sid].index[0])
    out = dict(det=det, date=date, sid=sid, label=label, ra=float(me.ra), dec=float(me.dec), mag=float(me.mag), freq_in=f)
    F = np.array(S[nm][r_], "f8") / cmv; F[~okexp] = np.nan
    if date == 0:                                    # remove the dither-position medians as in the search
        m0 = np.nanmedian(F)
        F = m0 * (1 + dither_median((F / m0 - 1)[None, :].astype("f4"), DITHER_PERIOD)[0].astype("f8"))
    a_c, ea_c, cc, mod_c, s_c = sinfit(td, F, f)
    out.update(cat_amp_nJy=a_c / EE[nm], e_cat_amp=ea_c / EE[nm], cat_amp_frac=a_c / EE[nm] / float(me.fstar) if me.fstar > 0 else np.nan)
    C = get_cutouts(det, date, [sid], nthreads=nthreads, **cut_args(det, date, step))[sid]
    P = diff_series(C, date, cmv, okexp, np.ones(ne, bool), r_ap=3.0)
    dF = P["dF"]; Fp = P["F_ap"]; D = P["D"]
    if np.isfinite(dF).sum() < 20:              # saturated (NaN) pixels inside the aperture: no pixel-level photometry possible
        out.update(pix_note="no pixel photometry: NaN (saturated) pixels inside the aperture"); return out
    k_ap = 0.80
    a_p, ea_p, cp, mod_p, s_p = sinfit(td, dF, f)
    fb, efb = best_freq(td, dF, f)
    out.update(pix_amp_nJy=a_p / k_ap, e_pix_amp=ea_p / k_ap, pix_snr=a_p / ea_p if ea_p > 0 else np.nan, pix_freq=fb, e_pix_freq=efb,
               pix_period_min=1440.0 / fb, amp_ratio_pix_cat=(a_p / k_ap) / (a_c / EE[nm]) if a_c > 0 else np.nan,
               phase_diff_deg=float(np.degrees(np.angle(np.exp(1j * (np.arctan2(cp[2], cp[1]) - np.arctan2(cc[2], cc[1])))))))
    # variable-flux image: projection of every pixel on the fitted sinusoid of the aperture light curve
    sgn = (mod_p - cp[0]); g = np.isfinite(dF) & okexp & np.isfinite(D).reshape(ne, -1).all(1)
    sgn = sgn / max(np.sqrt((sgn[g] ** 2).mean()), 1e-12)
    Vimg = np.tensordot(sgn[g], D[g], axes=(0, 0)) / g.sum()
    direct = np.nanmedian(P["cen"][g][:: max(1, g.sum() // 80)], axis=0)
    vx, vy, vpk = centroid(Vimg); sx, sy, spk = centroid(direct - np.nanmedian(direct))
    out.update(var_cx=vx, var_cy=vy, var_peakfrac=vpk, star_cx=sx, star_cy=sy, star_peakfrac=spk,
               var_offset_pix=float(np.hypot(vx - sx, vy - sy)) if np.isfinite(vx) else np.nan)
    # where is the maximum of the variable-flux image (smoothed 3x3) relative to the centre?
    from scipy.ndimage import uniform_filter
    sm = uniform_filter(np.nan_to_num(Vimg), 3); j = np.unravel_index(np.argmax(sm), sm.shape); c0 = Vimg.shape[0] // 2
    out.update(var_peak_dx=int(j[1] - c0), var_peak_dy=int(j[0] - c0))
    out["on_star"] = bool(np.isfinite(out["var_offset_pix"]) and out["var_offset_pix"] < 0.7 and np.hypot(j[1] - c0, j[0] - c0) <= 1.5)
    out["pixel_confirms"] = bool(out["pix_snr"] >= 6 and abs(fb - f) <= max(3 * efb, 0.7))
    if make_plot:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, axs = plt.subplots(2, 4, figsize=(17, 8))
        ph = (td * f) % 1.0
        ax = axs[0, 0]; y = (F / np.nanmedian(F) - 1) * 100
        ax.plot(t, y, ".", ms=2.5, color="0.35"); ax.set_xlabel("hours"); ax.set_ylabel(f"catalogue {nm} flux change (%)")
        lo, hi = np.nanpercentile(y, [0.5, 99.5]); ax.set_ylim(lo - 0.2 * (hi - lo), hi + 0.2 * (hi - lo))
        ax.set_title(f"{label} {det} d{date} sid {sid}  F146 {me.mag:.2f}", fontsize=9)
        ax = axs[0, 1]; ax.plot(np.r_[ph, ph + 1], np.r_[y, y], ".", ms=2.5, color="0.35"); ax.set_ylim(lo - 0.2 * (hi - lo), hi + 0.2 * (hi - lo))
        ax.set_xlabel("phase"); ax.set_title(f"catalogue, folded at {1440 / f:.3f} min ({f:.3f} c/d)", fontsize=9)
        ax = axs[0, 2]; ax.plot(np.r_[ph, ph + 1], np.r_[dF, dF], ".", ms=2.5, color="C2")
        o = np.argsort(ph); ax.plot(np.r_[ph[o], ph[o] + 1], np.r_[mod_p[o], mod_p[o]], "-", color="C3", lw=1)
        l2, h2 = np.nanpercentile(dF, [0.5, 99.5]); ax.set_ylim(l2 - 0.2 * (h2 - l2), h2 + 0.2 * (h2 - l2))
        ax.set_xlabel("phase"); ax.set_ylabel("difference flux (nJy)"); ax.set_title(f"pixel difference photometry; own best {1440 / fb:.3f} min", fontsize=9)
        ax = axs[0, 3]; ax.axis("off")
        txt = [f"RA {me.ra:.6f}  Dec {me.dec:.6f}", f"cat amp {out['cat_amp_nJy']:.0f} nJy ({100 * out['cat_amp_frac']:.2f}% of star)",
               f"pix amp {out['pix_amp_nJy']:.0f} +- {out['e_pix_amp']:.0f} nJy  (S/N {out['pix_snr']:.1f})", f"pix/cat amplitude ratio {out['amp_ratio_pix_cat']:.2f}",
               f"pixel frequency {fb:.3f} +- {efb:.3f} c/d", f"variable-flux centroid - star: {out['var_offset_pix']:.2f} pix",
               f"variable-flux peak pixel offset: ({out['var_peak_dx']:+d},{out['var_peak_dy']:+d})", f"peak fraction: var {vpk:.2f}  star {spk:.2f}",
               f"on star: {out['on_star']}   pixel confirms: {out['pixel_confirms']}"]
        ax.text(0, 1, "\n".join(txt), va="top", fontsize=9, family="monospace")
        for k_, (im, ttl, cmap) in enumerate(((direct, "direct image (median)", "gray"), (Vimg, "variable-flux image (projection on sinusoid)", "RdBu_r"))):
            ax = axs[1, k_]
            if k_ == 0: ax.imshow(im, origin="lower", cmap=cmap, vmin=np.nanpercentile(im, 5), vmax=np.nanpercentile(im, 99.7))
            else:
                v = np.nanmax(np.abs(im)); ax.imshow(im, origin="lower", cmap=cmap, vmin=-v, vmax=v)
            ax.plot(c0, c0, "+", color="lime", ms=12, mew=0.8); ax.set_title(ttl, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
        ax = axs[1, 2]
        d = np.hypot(ref.x_psf.values - ref.x_psf.values[r_], ref.y_psf.values - ref.y_psf.values[r_]); nb = np.where((d < 2.0 / 0.11) & (d > 0))[0]
        cm_psf = 1 + ep["cm_psf"].values; nbr = []
        for j_ in nb[np.argsort(d[nb])][:6]:
            Fj = np.array(S["psf"][j_], "f8") / cm_psf; Fj[~okexp] = np.nan
            if np.isfinite(Fj).sum() < 100: continue
            aj, eaj, _, _, _ = sinfit(td, Fj, f)
            nbr.append((d[j_] * 0.11, ab_mag(np.nanmedian(Fj)), aj, aj / eaj if eaj > 0 else np.nan))
            ax.plot(np.r_[ph, ph + 1], np.r_[Fj - np.nanmedian(Fj), Fj - np.nanmedian(Fj)], ".", ms=2, label=f"{d[j_] * 0.11:.2f}\" m={ab_mag(np.nanmedian(Fj)):.1f} A={aj:.0f} ({aj / eaj:.0f}s)")
        if nbr:
            ax.legend(fontsize=6); kbest = int(np.nanargmax([x[3] for x in nbr]))
            out.update(nb_best_sep=float(nbr[kbest][0]), nb_best_mag=float(nbr[kbest][1]), nb_best_amp_nJy=float(nbr[kbest][2]), nb_best_snr=float(nbr[kbest][3]))
        ax.set_title("neighbours within 2\" (PSF flux, nJy), same fold", fontsize=9)
        ax = axs[1, 3]; ax.plot(t, dF, ".", ms=2.5, color="C2"); ax.plot(t, mod_p, "-", color="C3", lw=0.6); ax.set_ylim(l2 - 0.2 * (h2 - l2), h2 + 0.2 * (h2 - l2))
        ax.set_xlabel("hours"); ax.set_title("pixel difference flux versus time", fontsize=9)
        fig.tight_layout(); os.makedirs(VET, exist_ok=True)
        fig.savefig(os.path.join(VET, f"per_{label}_{det}_d{date}_{sid}.png"), dpi=75); plt.close(fig)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", required=True); ap.add_argument("--label", default="per"); ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--step", type=int, default=1, help="use every step-th exposure (3 keeps all 10 repeats of 24 dither positions on date 0)")
    a = ap.parse_args()
    L = pd.read_csv(a.list)
    if a.max: L = L.head(a.max)
    for (det, date), g in L.groupby(["det", "date"]):          # fetch all stars of a detector/date together: shared image chunks
        get_cutouts(det, int(date), [int(v) for v in g.sid.unique()], nthreads=a.threads, **cut_args(det, int(date), a.step))
        print("cutouts ready", det, date, len(g), flush=True)
    rows = []
    for _, r in L.iterrows():
        try:
            rows.append(vet_periodic(r.to_dict(), a.label, a.threads, step=a.step)); print(a.label, r["det"], r["date"], r["sid"], "ok", flush=True)
        except Exception as ex:      # noqa
            import traceback; traceback.print_exc()
            rows.append(dict(det=r["det"], date=r["date"], sid=r["sid"], label=a.label, error=repr(ex)))
        pd.DataFrame(rows).to_csv(os.path.join(VET, f"per_summary_{a.label}.csv"), index=False)
