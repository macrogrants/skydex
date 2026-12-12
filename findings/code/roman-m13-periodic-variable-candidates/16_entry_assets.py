#!/usr/bin/env python
"""Step 16: assets of the Skydex draft of the M13 periodic-variable candidates (skydex/m13var/).
  16_entry_assets.py lc        light-curve tables (compact, one file per tier), phase-fold figures, plot series of the lead object
  16_entry_assets.py cutouts   north-up 512 x 512 WebP cutouts from the program-1055 F146 images of the staring date (range requests)
Inputs: skydex/m13var/objects.csv and independent_recoveries.csv (15_entry_tables.py), the light curves of 01_build_lc.py / 03_search.py."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perlib
from common import WORK
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "skydex", "m13var"); RES = os.path.join(WORK, "results")
C0, C1, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"       # date 0, date 1, text, secondary text
MJD0 = 61300.0
obj = pd.read_csv(os.path.join(OUT, "objects.csv")); rec = pd.read_csv(os.path.join(OUT, "independent_recoveries.csv"))


def lcs(r):
    out = {}
    for d in (0, 1):
        det = r.get(f"det_d{d}")
        if not isinstance(det, str): continue
        L = perlib.load_lc(det, d, int(r[f"sid_d{d}"]))
        if L is None: continue
        t, y, e = L; g = np.isfinite(y); out[d] = (t[g], y[g] - np.median(y[g]), e)
    return out


def fold_period(r):
    """Period (d) used for folding: the coherent two-date solution where there is one, times two for double-wave stars."""
    mult = r.P_orbital_or_pulsation_min / r.P_min
    p = r.P_joint_min * mult if np.isfinite(r.P_joint_min) else r.P_orbital_or_pulsation_min
    return p / 1440.0


def phase_zero(L, P):
    """Time of the deepest minimum of a 3-harmonic fit to all points (both dates)."""
    t = np.concatenate([L[d][0] for d in L]); y = np.concatenate([L[d][1] for d in L]); bl = np.concatenate([np.full(len(L[d][0]), d) for d in L])
    t0 = t.min(); A = perlib.design(t - t0, 1 / P, 3, bl); c, *_ = np.linalg.lstsq(A, y, rcond=None)
    ph = np.linspace(0, 1, 400, endpoint=False); nb = len(np.unique(bl)); m = sum(c[nb + 2 * h] * np.cos(2 * np.pi * (h + 1) * ph) + c[nb + 2 * h + 1] * np.sin(2 * np.pi * (h + 1) * ph) for h in range(3))
    return t0 + ph[int(np.argmin(m))] * P


def binned(x, y, edges, nmin=4):
    k = np.digitize(x, edges) - 1; X, Y, E = [], [], []
    for b in range(len(edges) - 1):
        w = k == b
        if w.sum() >= nmin:
            X.append(0.5 * (edges[b] + edges[b + 1])); Y.append(np.mean(y[w])); E.append(np.std(y[w], ddof=1) / np.sqrt(w.sum()))
    return np.array(X), np.array(Y), np.array(E)


def do_lc():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from PIL import Image
    allo = pd.concat([obj.assign(tier_file=obj.tier), rec.assign(tier_file="recovered")], ignore_index=True)
    # by-product D231348 from the dip table
    dips = pd.read_csv(os.path.join(RES, "bycatch_dips_final.csv")); extra = []
    for nm in ("M13-D231348",):
        dd = dips[dips.name == nm]
        if len(dd):
            a = dict(name=nm, tier_file="recovered", ra=dd.ra.iloc[0], dec=dd.dec.iloc[0])
            for q in dd.itertuples(): a[f"det_d{int(q.date)}"] = q.det; a[f"sid_d{int(q.date)}"] = q.sid
            extra.append(a)
    for nm, a in (("M13-D231348", None),):
        pass
    allo = pd.concat([allo, pd.DataFrame(extra)], ignore_index=True)
    # D231348 date-1 light curve: nearest star of the other date if the dip table has one date only
    for i, r in allo.iterrows():
        for d in (0, 1):
            if not isinstance(r.get(f"det_d{d}"), str):
                best = None
                for det in [f"wfi{k:02d}" for k in range(1, 19)]:
                    f = os.path.join(WORK, "search", f"{det}_d{d}_stars.parquet")
                    if not os.path.exists(f): continue
                    s = pd.read_parquet(f, columns=["sid", "ra", "dec"]); sp = np.hypot((s.ra - r.ra) * np.cos(np.radians(r.dec)), s.dec - r.dec) * 3600
                    j = int(np.argmin(sp.values))
                    if sp.values[j] < 0.3 and (best is None or sp.values[j] < best[0]): best = (sp.values[j], det, int(s.sid.values[j]))
                if best is not None and perlib.load_lc(best[1], d, best[2]) is not None:
                    allo.loc[i, f"det_d{d}"] = best[1]; allo.loc[i, f"sid_d{d}"] = best[2]
    for tf, g in allo.groupby("tier_file"):
        fn = os.path.join(OUT, f"lightcurves_{'tier' + tf if tf in 'ABC' else tf}.csv")
        with open(fn, "w") as fh:
            fh.write("# F146 light curves, Roman program 1055. Columns: name, date (0 = 2026-10-02 dithered, 1 = 2026-11-04/05 staring), detector, mjd_minus_61300 (mid-exposure, UTC), "
                     "flux_change (fraction of the star's own median flux on that date, corrected for catalogue dilution as in the search; exposure-wide and dither-position trends removed on date 0)\n")
            fh.write("name,date,det,mjd_minus_61300,flux_change\n")
            for _, r in g.iterrows():
                L = lcs(r)
                for d in L:
                    t, y, e = L[d]
                    for a, b in zip(t, y): fh.write(f"{r['name'][4:]},{d},{r[f'det_d{d}'][3:]},{a - MJD0:.5f},{b:.4f}\n")
        print(os.path.basename(fn), os.path.getsize(fn) // 1024, "KB", len(g), "objects")

    def panel(ax, r):
        L = lcs(r); meas = bool(r.period_measured)
        if meas:
            P = fold_period(r); T0 = phase_zero(L, P); ed = np.linspace(-0.25, 1.25, 31 if r.f146 < 22 else 25)
            for d, c in ((0, C0), (1, C1)):
                if d not in L: continue
                ph = ((L[d][0] - T0) / P) % 1.0; ph2 = np.r_[ph - 1, ph, ph + 1]; y2 = np.r_[L[d][1], L[d][1], L[d][1]]
                X, Y, E = binned(ph2, y2, ed); ax.errorbar(X, 100 * Y, 100 * E, fmt="o", ms=2.6, lw=0.7, color=c, mec="white", mew=0.3, zorder=3)
            ax.set_xlim(-0.25, 1.25); ax.set_xticks([0, 0.5, 1.0]); lab = f"P {r.P_orbital_or_pulsation_min:.4g} min"
        else:
            for d, c, off in ((0, C0, 0.0), (1, C1, 19.0)):
                if d not in L: continue
                h = (L[d][0] - L[d][0].min()) * 24; X, Y, E = binned(h, L[d][1], np.arange(0, 18.01, 0.5 if r.f146 < 22 else 0.75))
                ax.errorbar(X + off, 100 * Y, 100 * E, fmt="o", ms=2.6, lw=0.7, color=c, mec="white", mew=0.3, zorder=3)
            ax.axvline(18.25, color="#d0d0d0", lw=0.6); ax.set_xlim(-0.5, 37); ax.set_xticks([0, 9, 19, 28]); ax.set_xticklabels(["0", "9 h", "0", "9 h"]); lab = "time, no period"
        ax.set_title(f"{r['name'][4:]} · F146 {r.f146:.1f} · {lab}", fontsize=7.2, color=INK, pad=2.5)
        ax.axhline(0, color="#d9d9d9", lw=0.6, zorder=1); ax.tick_params(labelsize=6, colors=INK2, length=2, width=0.5)
        for s in ax.spines.values(): s.set_color("#c8c8c8"); s.set_linewidth(0.6)
        ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)

    def grid(rows, ncol, fn, title, wpx):
        n = len(rows) + 1; nr = int(np.ceil(n / ncol)); fig, axs = plt.subplots(nr, ncol, figsize=(wpx / 100, 1.55 * nr + 0.55), dpi=100); axs = np.atleast_2d(axs)
        for ax, (_, r) in zip(axs.flat, rows.iterrows()): panel(ax, r)
        k = axs.flat[len(rows)]; k.axis("off")
        k.plot([0.06], [0.82], "o", color=C0, ms=5, transform=k.transAxes); k.text(0.14, 0.82, "2026-10-02 (dithered)", fontsize=7.2, color=INK, va="center", transform=k.transAxes)
        k.plot([0.06], [0.64], "o", color=C1, ms=5, transform=k.transAxes); k.text(0.14, 0.64, "2026-11-04/05 (staring)", fontsize=7.2, color=INK, va="center", transform=k.transAxes)
        k.text(0.02, 0.44, "y: flux change, percent\n(each panel has its own scale)\nx: phase, or hours from the\nstart of each date", fontsize=6.6, color=INK2, va="top", transform=k.transAxes)
        for ax in axs.flat[len(rows) + 1:]: ax.axis("off")
        fig.suptitle(title, fontsize=8.5, color=INK, x=0.01, ha="left", y=0.995)
        fig.tight_layout(rect=(0, 0, 1, 0.975), h_pad=0.6, w_pad=0.5); tmp = fn + ".png"; fig.savefig(tmp, facecolor="white"); plt.close(fig)
        im = Image.open(tmp).convert("RGB")
        for q in (90, 82, 72, 60):
            im.save(fn, "WEBP", quality=q)
            if os.path.getsize(fn) < 148000: break
        os.remove(tmp); print(os.path.basename(fn), im.size, os.path.getsize(fn) // 1024, "KB q", q)
    ab = obj[obj.tier.isin(["A", "B"])]
    grid(ab, 6, os.path.join(OUT, "fold_tiers_AB.webp"), "M13 periodic-variable candidates, tiers A (first 11) and B (last 6): binned F146 light curves, folded on each star's period", 1500)
    grid(obj[obj.tier == "C"], 6, os.path.join(OUT, "fold_tier_C.webp"), "Tier C (seen on both dates in the catalogue photometry; not localised at pixel level)", 1500)
    grid(rec, 6, os.path.join(OUT, "fold_recovered.webp"), "Independent recoveries of objects already in published Skydex tables", 1500)
    # plot series: lead object, both dates, folded on the coherent orbital period
    r = obj[obj.name == "M13-R037922"].iloc[0]; L = lcs(r); P = fold_period(r); T0 = phase_zero(L, P); ser = []
    for d, c, lab in ((0, C0, "2026-10-02 (dithered visit)"), (1, C1, "2026-11-04/05 (staring visit)")):
        ph = ((L[d][0] - T0) / P) % 1.0; X, Y, E = binned(np.r_[ph, ph + 1], np.r_[L[d][1], L[d][1]], np.linspace(0, 2, 81))
        ser.append(dict(label=f"M13-R037922, {lab}", color=c, style="points", points=[[round(float(a), 4), round(float(100 * b), 3), round(float(100 * e), 3)] for a, b, e in zip(X, Y, E)]))
    json.dump(dict(object="M13-R037922", fold_period_min=P * 1440, phase_zero_mjd=T0, bins_per_cycle=40, series=ser), open(os.path.join(OUT, "plot_series.json"), "w"), indent=1)
    print("plot series", [len(s["points"]) for s in ser], "P", P * 1440, "T0", T0)


CUT = [("M13-R037922", "wfi14", 7213), ("M13-R164440", "wfi10", 74), ("M13-R370521", "wfi14", 7319), ("M13-R344388", "wfi09", 574)]   # date 1 (staring) star ids
FOV = 6.0; NPIX = 512; HALF = 40; NSEL = 24


def do_cutouts():
    from scipy.ndimage import map_coordinates
    from PIL import Image
    from pixlib import get_cutouts
    from lcsearch import load_set
    meta = dict(field_of_view_arcsec=FOV, pixels=NPIX, arcsec_per_output_pixel=FOV / NPIX, orientation="north up, east left", filter="F146", program=1055,
                visit="staring visit of 2026-11-04/05 (no dither; pointing stable to about 0.15 detector pixel)",
                note="resampled from the detector frame with a cubic spline using a local affine fit to the catalogue positions of the stars within 400 detector pixels; "
                     f"each image is the mean of up to {NSEL} exposures of 66 s chosen by the phase of the fitted variation", images=[])
    for name, det, sid in CUT:
        r = obj[obj.name == name].iloc[0]; S = load_set(det, 1, names=("dx",)); ref, inf = S["ref"], S["inf"]; mjd = inf.mjd_mid.values
        L = perlib.load_lc(det, 1, sid); t, y, e = L; g = np.isfinite(y)
        P = fold_period(r); A = perlib.design(t[g] - t[g][0], 1 / P, 3); c, *_ = np.linalg.lstsq(A, y[g] - np.median(y[g]), rcond=None)
        mod = perlib.design(mjd - t[g][0], 1 / P, 3) @ c; ok = np.isin(np.round(mjd, 6), np.round(t[g], 6))
        order = np.argsort(mod); lo = [k for k in order if ok[k]][:NSEL]; hi = [k for k in order[::-1] if ok[k]][:NSEL]
        sel = np.array(sorted(set(lo) | set(hi)))
        C = get_cutouts(det, 1, [sid], half=HALF, nthreads=6, exp_sel=sel, tag=f"entry{NSEL}", want_dq=False)[sid]
        data = C["data"] * C["zp"][:, None, None]; h = HALF
        yy, xx = np.mgrid[0:2 * h + 1, 0:2 * h + 1]; ann = (xx - h) ** 2 + (yy - h) ** 2 > 32 ** 2
        def stack(ix):
            ims = []
            for k in ix:
                im = data[k]
                if np.isfinite(im).sum() < im.size * 0.5: continue
                ims.append(im - np.nanmedian(im[ann]))
            return np.nanmean(ims, axis=0), len(ims)
        m_hi, n_hi = stack(hi); m_lo, n_lo = stack(lo)
        i = int(np.flatnonzero(ref.sid.values == sid)[0]); d2 = (ref.x_psf.values - ref.x_psf.values[i]) ** 2 + (ref.y_psf.values - ref.y_psf.values[i]) ** 2
        nb = np.flatnonzero((d2 < 400 ** 2) & (d2 > 0)); ra0, dec0 = ref.ra.values[i], ref.dec.values[i]
        xi = (ref.ra.values[nb] - ra0) * np.cos(np.radians(dec0)) * 3600.0; eta = (ref.dec.values[nb] - dec0) * 3600.0
        Am = np.c_[ref.x_psf.values[nb] - ref.x_psf.values[i], ref.y_psf.values[nb] - ref.y_psf.values[i]]
        cx, *_ = np.linalg.lstsq(Am, xi, rcond=None); cy, *_ = np.linalg.lstsq(Am, eta, rcond=None); M = np.array([cx, cy]); Mi = np.linalg.inv(M); scale = float(np.sqrt(abs(np.linalg.det(M))))
        fx = float(np.nanmean(C["px"][sel])); fy = float(np.nanmean(C["py"][sel])); sp = FOV / NPIX
        rr, cc = np.mgrid[0:NPIX, 0:NPIX]; xi_o = (NPIX / 2 - 0.5 - cc) * sp; eta_o = (NPIX / 2 - 0.5 - rr) * sp
        dx = Mi[0, 0] * xi_o + Mi[0, 1] * eta_o; dy = Mi[1, 0] * xi_o + Mi[1, 1] * eta_o
        rs = lambda im: map_coordinates(np.nan_to_num(im), [fy + dy, fx + dx], order=3, mode="constant", cval=0.0)
        def save(im, vmin, vmax, fn, asinh=False):
            a = np.clip((im - vmin) / (vmax - vmin), 0, 1)
            if asinh: a = np.arcsinh(a * 30) / np.arcsinh(30)
            for q in (90, 82, 70):
                Image.fromarray((255 * a).astype("u1")).save(os.path.join(OUT, fn), "WEBP", quality=q)
                if os.path.getsize(os.path.join(OUT, fn)) < 150000: break
            return dict(file=fn, bytes=os.path.getsize(os.path.join(OUT, fn)), quality=q, stretch_min_nJy_per_pix=float(vmin), stretch_max_nJy_per_pix=float(vmax), stretch="asinh" if asinh else "linear")
        tag = name[4:].lower(); mean = rs(0.5 * (m_hi + m_lo)); diff = rs(m_hi - m_lo)
        core = np.nanmax(np.abs(diff[NPIX // 2 - 20:NPIX // 2 + 20, NPIX // 2 - 20:NPIX // 2 + 20])); pk = np.nanmax(mean[NPIX // 2 - 20:NPIX // 2 + 20, NPIX // 2 - 20:NPIX // 2 + 20])
        common = dict(object=name, ra=float(ra0), dec=float(dec0), detector=det, star_id_date1=int(sid), native_pixel_arcsec=scale, n_bright=n_hi, n_faint=n_lo, fold_period_min=P * 1440)
        meta["images"].append(dict(save(mean, -0.02 * pk, 1.2 * pk, f"{tag}_mean.webp", asinh=True), description=f"mean of the {n_hi} brightest-phase and {n_lo} faintest-phase exposures", **common))
        meta["images"].append(dict(save(diff, -1.3 * core, 1.3 * core, f"{tag}_diff.webp"), description="bright-phase mean minus faint-phase mean; white = light that varies; mid-grey = zero", **common,
                                   diff_peak_nJy_per_pix=float(core)))
        print(name, det, sid, "scale", round(scale, 4), "n", n_hi, n_lo, "diff peak", round(float(core), 1), "star peak", round(float(pk), 1), flush=True)
    json.dump(meta, open(os.path.join(OUT, "assets.json"), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "lc": do_lc()
    if sys.argv[1] == "cutouts": do_cutouts()
