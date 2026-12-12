"""Measure stage of cls_lightcurve.py: everything is computed from the stored cutouts and star tables (no network).
See the docstring of cls_lightcurve.py for the definitions.  run(OUT, cands, recenter=False)"""
import os, glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
R2 = 0.2 / 0.11; R4 = 0.4 / 0.11; HALF = 60
FILTS = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
# categorical slots of the documented palette, fixed per filter (entity-fixed; one filter per panel so pairs never share a panel)
COL = dict(zip(FILTS, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]))

BADBITS = 1 | 1024 | 2048      # DO_NOT_USE, DEAD, HOT: a HOT pixel without DO_NOT_USE was seen to carry -280 nJy/pix (T03 ring test)
def apw(x, y, r, shape):
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]; sub = (np.arange(5) + 0.5) / 5 - 0.5; w = np.zeros(shape)
    for dy in sub:
        for dx in sub: w += ((xs + dx - x) ** 2 + (ys + dy - y) ** 2) <= r * r
    return w / 25.0
_yy, _xx = np.mgrid[-18:19, -18:19]; _ANN = (np.hypot(_xx, _yy) >= 9) & (np.hypot(_xx, _yy) <= 18)
def bkg_at(img, x, y):
    x0, y0 = int(round(x)), int(round(y)); v = img[y0 - 18:y0 + 19, x0 - 18:x0 + 19]
    if v.shape != _ANN.shape: return np.nan
    v = v[_ANN]; v = v[np.isfinite(v)]
    for _ in range(3):
        if len(v) < 10: break
        m = np.median(v); s = 1.4826 * np.median(np.abs(v - m)); v = v[np.abs(v - m) < 3 * s + 1e-12]
    return float(np.median(v)) if len(v) else np.nan
def apflux(img, x, y, r):
    """aperture sum minus annulus background, on a small stamp around (x, y) (cutout pixel coordinates)"""
    x0, y0 = int(round(x)), int(round(y)); k = int(np.ceil(r)) + 1
    st = img[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1]; w = apw(x - (x0 - k), y - (y0 - k), r, st.shape)
    return float((st * w).sum()), w, (y0 - k, y0 + k + 1, x0 - k, x0 + k + 1)

def measure_cut(z, dx=0.0, dy=0.0, rng=None):
    """z: loaded npz of one cutout; (dx,dy): pixel shift applied to the nominal position"""
    img = z["data"].astype(float); dq = z["dq"]; bad = ((dq & BADBITS) > 0) | ~np.isfinite(img)
    good = img[~bad]
    if good.size < 200: return None
    med = np.median(good); imf = np.where(bad, med, img)
    x = HALF + (z["xy"][0] - z["x0y0"][0]) + dx; y = HALF + (z["xy"][1] - z["x0y0"][1]) + dy
    b = bkg_at(imf, x, y); o = dict(bkg=b, xc=x, yc=y)
    if rng is None: rng = np.random.default_rng(12345)
    for nm, r in (("ap02", R2), ("ap04", R4)):
        s, w, (ya, yb, xa, xb) = apflux(imf, x, y, r); o["f_" + nm] = s - b * w.sum()
        o["nbad_" + nm] = int(bad[ya:yb, xa:xb][w > 0].sum()); o["dqor_" + nm] = int(np.bitwise_or.reduce(dq[ya:yb, xa:xb][w > 0]))
        yy_, xx_ = np.mgrid[ya:yb, xa:xb]; o["ncore_" + nm] = int((bad[ya:yb, xa:xb] & (np.hypot(xx_ - x, yy_ - y) < 1.3)).sum())
        # empirical noise and zero level: the same measurement on a fixed 5-px grid of positions in the cutout (clipped)
        v = []
        for py in np.arange(y - HALF + 20, y + HALF - 19, 5.0):
            for px in np.arange(x - HALF + 20, x + HALF - 19, 5.0):
                if np.hypot(px - x, py - y) < 10 or not (19 < px < 2 * HALF - 19 and 19 < py < 2 * HALF - 19): continue
                s2, w2, (ya, yb, xa, xb) = apflux(imf, px, py, r)
                if bad[ya:yb, xa:xb][w2 > 0].any(): continue
                v.append(s2 - bkg_at(imf, px, py) * w2.sum())
        v = np.array(v); v = v[np.isfinite(v)]
        for _ in range(4):
            if len(v) < 8: break
            m = np.median(v); mad = 1.4826 * np.median(np.abs(v - m)); v = v[np.abs(v - m) < 3 * mad + 1e-12]
        o["e_" + nm] = float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) >= 8 else np.nan
        o["sky_" + nm] = float(np.median(v)) if len(v) >= 8 else np.nan; o["nsky_" + nm] = len(v)
    # centroid of the background-subtracted light within 2.5 px (meaningful only at high S/N)
    x0, y0 = int(round(x)), int(round(y)); st = imf[y0 - 3:y0 + 4, x0 - 3:x0 + 4] - b; yy, xx = np.mgrid[y0 - 3:y0 + 4, x0 - 3:x0 + 4]
    m = (np.hypot(xx - x, yy - y) <= 2.5) & (st > 0)
    if m.sum() >= 3 and st[m].sum() > 0: o["cdx"] = float((st[m] * (xx[m] - x)).sum() / st[m].sum()); o["cdy"] = float((st[m] * (yy[m] - y)).sum() / st[m].sum())
    else: o["cdx"] = o["cdy"] = np.nan
    return o

def star_calib(OUT, plan):
    """per detector-exposure: aperture corrections (catalogue PSF flux / aperture flux) and relative zero point from repeat stars"""
    rows = []; allst = []
    for name, filt in plan.drop_duplicates("name")[["name", "filt"]].itertuples(index=False):
        f = "%s/stars/%s.parquet" % (OUT, name)
        if not os.path.exists(f): rows.append(dict(name=name, filt=filt, nstar=0)); continue
        s = pd.read_parquet(f); s = s[(s.nbad_ap02 == 0) & (s.ap02 > 0) & (s.ap04 > 0)]
        if len(s) < 5: rows.append(dict(name=name, filt=filt, nstar=len(s))); continue
        r2 = s.psf_flux / s.ap02; r4 = s.psf_flux / s.ap04
        rows.append(dict(name=name, filt=filt, nstar=len(s), apc02=float(np.median(r2)), apc04=float(np.median(r4)),
                         apc02_sd=float(1.4826 * np.median(np.abs(r2 - np.median(r2)))), apc04_sd=float(1.4826 * np.median(np.abs(r4 - np.median(r4))))))
        allst.append(s.assign(name=name, filt=filt))
    C = pd.DataFrame(rows); C["zp_rel"] = np.nan; C["zp_n"] = 0
    if allst:
        A = pd.concat(allst, ignore_index=True)
        for filt, a in A.groupby("filt"):
            a = a.reset_index(drop=True); cd = np.cos(np.radians(a.dec.median()))
            xy = np.c_[(a.ra - a.ra.median()) * cd * 3600, (a.dec - a.dec.median()) * 3600]
            # friends-of-friends at 0.15" -> star ids
            from scipy.sparse import coo_matrix
            from scipy.sparse.csgraph import connected_components
            pr = cKDTree(xy).query_pairs(0.15, output_type="ndarray")
            lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(a), len(a))), directed=False)[1]
            a["sid"] = lab; zp = {n: 1.0 for n in a.name.unique()}
            for it in range(6):                          # alternate: star reference flux <-> exposure scale
                a["fc"] = a.psf_flux * a.name.map(zp); ref = a.groupby("sid").fc.agg(["median", "size"])
                a["ref"] = a.sid.map(ref["median"]); a["nrep"] = a.sid.map(ref["size"])
                g = a[a.nrep >= 3]
                if not len(g): break
                new = (g.ref / g.psf_flux).groupby(g.name).median()
                for n, v in new.items(): zp[n] = float(v)
            g = a[a.nrep >= 3]; cnt = g.groupby("name").size()
            for n in a.name.unique():
                C.loc[C.name == n, "zp_rel"] = zp[n] if n in cnt.index and cnt[n] >= 5 else np.nan; C.loc[C.name == n, "zp_n"] = int(cnt.get(n, 0))
    return C

def run(OUT, cands, recenter=False):
    plan = pd.read_csv(OUT + "/plan.csv", dtype={"id": str, "prog": str}); plan = plan[plan.id.isin(set(cands.id))].copy()
    plan["name"] = plan.key.map(lambda k: os.path.basename(k)[:-9])
    C = star_calib(OUT, plan); C.to_csv(OUT + "/calib.csv", index=False)
    rows = []; shifts = {}
    for cid, g in plan.groupby("id"):
        meas = []
        for r in g.itertuples():
            f = "%s/cut/%s/%s.npz" % (OUT, cid, r.name)
            if not os.path.exists(f): continue
            with np.load(f) as z: z = {k: z[k] for k in z.files}
            o = measure_cut(z)
            if o is None: continue
            meas.append((r, z, o))
        # position refinement from the S/N>10 detections (sky offset via the stored Jacobian)
        off = []
        for r, z, o in meas:
            if np.isfinite(o["e_ap02"]) and o["f_ap02"] > 10 * o["e_ap02"] and o["nbad_ap02"] == 0 and np.isfinite(o["cdx"]):
                off.append(z["J"] @ np.array([o["cdx"], o["cdy"]]))
        sh = np.median(np.array(off), axis=0) if len(off) >= 3 else np.array([np.nan, np.nan]); shifts[cid] = (sh, len(off))
        for r, z, o in meas:
            if recenter and np.isfinite(sh).all():
                d = np.linalg.solve(z["J"], sh); o = measure_cut(z, d[0], d[1])
            o.update(id=cid, prog=r.prog, exp=r.exp, det=r.det, filt=r.filt, mjd=r.mjd, start=r.start, exptime=r.exptime, roll=r.roll, epoch=r.epoch, x=r.x, y=r.y, name=r.name)
            rows.append(o)
    F = pd.DataFrame(rows).merge(C.drop(columns="filt"), on="name", how="left")
    # fall-back aperture correction: median of the filter over the detector-exposures that have one
    for nm in ("apc02", "apc04"):
        med = F.groupby("filt")[nm].transform("median"); F[nm + "_src"] = np.where(F[nm].notna(), "own", "filter-median"); F[nm] = F[nm].fillna(med)
    F["zp_used"] = F.zp_rel.fillna(1.0)
    # (i) zero level: the clipped median of the blank-sky grid measurements of the same cutout is subtracted (the annulus median
    #     sits slightly below the mean sky, which biases small-aperture sums high by a few nJy);
    # (ii) noise: single-cutout scatter estimates are noisy, so every exposure of one object, epoch, filter and exposure time gets
    #      the median of the group's estimates (raw values kept in e_ap02/e_ap04).
    for nm in ("ap02", "ap04"):
        F["eg_" + nm] = F.groupby(["id", "filt", "epoch", F.exptime.round()])["e_" + nm].transform("median")
        F["F_" + nm] = (F["f_" + nm] - F["sky_" + nm].fillna(0)) * F["apc" + nm[2:]] * F.zp_used; F["E_" + nm] = F["eg_" + nm] * F["apc" + nm[2:]] * F.zp_used
    F.to_csv(OUT + "/forced.csv", index=False)
    summ = []
    for cid, f in F.groupby("id"):
        lc = lightcurve(f, cid); lc.to_csv("%s/lc_%s.csv" % (OUT, cid), index=False)
        sh, n = shifts[cid]
        summ.append(dict(id=cid, n_meas=len(f), n_epoch_filter=len(lc), centroid_dE_arcsec=sh[0], centroid_dN_arcsec=sh[1], n_centroid=n, recentered=bool(recenter and np.isfinite(sh).all())))
        try: plot_lc(lc, cid, OUT); plot_cut(OUT, cid, f, lc)
        except Exception as e: print("  plot failed for", cid, repr(e)[:120])
    S = pd.DataFrame(summ); S.to_csv(OUT + "/measure_summary.csv", index=False); pd.set_option("display.width", 250); print(S.to_string(index=False))
    return F

def lightcurve(f, cid, ap="ap02"):
    if "ncore_" + ap in f.columns: f = f[f["ncore_" + ap] == 0]       # no bad pixel within 1.3 px of the position
    f = f[(f["nbad_" + ap] <= 2) & np.isfinite(f["F_" + ap]) & np.isfinite(f["E_" + ap]) & (f["E_" + ap] > 0)]
    rows = []
    for (filt, ep), g in f.groupby(["filt", "epoch"]):
        w = 1 / g["E_" + ap] ** 2; m = (g["F_" + ap] * w).sum() / w.sum(); e = w.sum() ** -0.5; chi2 = (((g["F_" + ap] - m) / g["E_" + ap]) ** 2).sum()
        w4 = 1 / g.E_ap04 ** 2; m4 = (g.F_ap04 * w4).sum() / w4.sum(); e4 = w4.sum() ** -0.5
        rows.append(dict(id=cid, epoch=ep, mjd=round(g.mjd.mean(), 4), filt=filt, n_exp=len(g), exptime_s=round(g.exptime.median()), progs=",".join(sorted(set(g.prog.astype(str)))),
                         detectors=",".join(str(x) for x in sorted(set(g.det))), flux_nJy=m, err_nJy=e, sn=m / e, ab=31.4 - 2.5 * np.log10(m) if m > 3 * e else np.nan,
                         ab_err=1.0857 * e / m if m > 3 * e else np.nan, ab_3sig_limit=31.4 - 2.5 * np.log10(3 * e), chi2=chi2, dof=len(g) - 1,
                         flux04_nJy=m4, err04_nJy=e4, zp_rel_applied=bool(g.zp_rel.notna().all())))
    o = pd.DataFrame(rows)
    if not len(o): return o
    o = o.sort_values(["filt", "mjd"]).reset_index(drop=True); o["ref_epoch"] = ""; o["dflux_nJy"] = np.nan; o["derr_nJy"] = np.nan
    for filt, g in o.groupby("filt"):
        if len(g) < 2: continue
        ok = g[g.err_nJy <= 1.5 * g.err_nJy.median()]; ref = ok.loc[ok.flux_nJy.idxmin()]
        o.loc[g.index, "ref_epoch"] = ref.epoch; o.loc[g.index, "dflux_nJy"] = g.flux_nJy - ref.flux_nJy
        o.loc[g.index, "derr_nJy"] = np.where(g.index == ref.name, 0.0, np.hypot(g.err_nJy, ref.err_nJy))
    for c in ("flux_nJy", "err_nJy", "flux04_nJy", "err04_nJy", "dflux_nJy", "derr_nJy"): o[c] = o[c].round(2)
    for c in ("sn", "chi2"): o[c] = o[c].round(1)
    for c in ("ab", "ab_err", "ab_3sig_limit"): o[c] = o[c].round(3)
    return o

def plot_lc(lc, cid, OUT):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fl = [f for f in FILTS if f in set(lc.filt)]
    if not fl: return
    n = len(fl); nc = min(n, 4); nr = int(np.ceil(n / nc))
    fig, axs = plt.subplots(nr, nc, figsize=(3.3 * nc, 2.6 * nr), sharex=True, squeeze=False)
    t0 = np.floor(lc.mjd.min())
    for k, f in enumerate(fl):
        ax = axs[k // nc][k % nc]; g = lc[lc.filt == f]
        ax.axhline(0, color="#9c9c9c", lw=0.8, zorder=0)
        ax.errorbar(g.mjd - t0, g.flux_nJy, yerr=g.err_nJy, fmt="o", ms=5, color=COL[f], ecolor=COL[f], elinewidth=1.2, capsize=0, mec="white", mew=0.8)
        ax.set_title(f.upper(), fontsize=10, loc="left", color="#222222"); ax.tick_params(labelsize=8, colors="#555555")
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        for s in ("left", "bottom"): ax.spines[s].set_color("#bbbbbb")
        ax.grid(axis="y", color="#eeeeee", lw=0.6)
    for k in range(n, nr * nc): axs[k // nc][k % nc].axis("off")
    fig.supxlabel("days since MJD %.0f" % t0, fontsize=9, color="#333333"); fig.supylabel("forced flux in 0.2\" aperture, corrected to total (nJy)", fontsize=9, color="#333333")
    fig.suptitle("%s  forced photometry (per-epoch weighted means, 1 sigma)" % cid, fontsize=10, x=0.01, ha="left", color="#222222")
    fig.tight_layout(); fig.savefig("%s/lc_%s.png" % (OUT, cid), dpi=110); plt.close(fig)

def northup(z, size=41, scale=0.11):
    """resample a cutout north-up/east-left on a grid of `scale` arcsec using the stored local Jacobian (bilinear)"""
    from scipy.ndimage import map_coordinates
    img = z["data"].astype(float); bad = ((z["dq"] & 1) > 0) | ~np.isfinite(img); img = np.where(bad, np.nanmedian(img[~bad]) if (~bad).any() else 0, img)
    Ji = np.linalg.inv(z["J"]); h = size // 2
    jj, ii = np.mgrid[-h:h + 1, -h:h + 1]; E = -ii * scale; N = jj * scale        # east to the left
    dx = Ji[0, 0] * E + Ji[0, 1] * N; dy = Ji[1, 0] * E + Ji[1, 1] * N
    xc = HALF + (z["xy"][0] - z["x0y0"][0]); yc = HALF + (z["xy"][1] - z["x0y0"][1])
    return map_coordinates(img, [yc + dy, xc + dx], order=1, mode="nearest")

def plot_cut(OUT, cid, f, lc):
    """per filter: reference epoch, brightest epoch, difference (median stacks of north-up cutouts, background-subtracted)"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fl = [x for x in FILTS if x in set(lc.filt)]
    if not fl: return
    fig, axs = plt.subplots(len(fl), 3, figsize=(6.6, 2.25 * len(fl)), squeeze=False)
    for k, filt in enumerate(fl):
        g = lc[lc.filt == filt]; ref = g.ref_epoch.iloc[0] if g.ref_epoch.iloc[0] else g.epoch.iloc[0]; top = g.loc[g.flux_nJy.idxmax()].epoch
        st = {}
        for ep in {ref, top}:
            ims = []
            for r in f[(f.filt == filt) & (f.epoch == ep)].itertuples():
                p = "%s/cut/%s/%s.npz" % (OUT, cid, r.name)
                if not os.path.exists(p): continue
                with np.load(p) as z: z = {q: z[q] for q in z.files}
                ims.append((northup(z) - r.bkg) * r.zp_used)
            st[ep] = np.median(ims, axis=0) if ims else np.zeros((41, 41))
        s = 1.4826 * np.median(np.abs(st[ref] - np.median(st[ref]))) or 1.0
        for j, (im, lab) in enumerate(((st[ref], "%s %s (reference)" % (filt.upper(), ref)), (st[top], "%s %s (brightest)" % (filt.upper(), top)), (st[top] - st[ref], "difference"))):
            ax = axs[k][j]; ax.imshow(im, origin="lower", cmap="gray_r", vmin=-3 * s, vmax=12 * s, interpolation="nearest")
            ax.set_xticks([]); ax.set_yticks([]); ax.set_title(lab, fontsize=8, loc="left", color="#222222")
            ax.plot([20 - 9, 20 - 4], [20, 20], color="#ec4647", lw=1); ax.plot([20, 20], [20 + 4, 20 + 9], color="#ec4647", lw=1)
    fig.suptitle("%s  north up, east left, 4.5\" across; ticks mark the position" % cid, fontsize=9, x=0.01, ha="left", color="#222222")
    fig.tight_layout(); fig.savefig("%s/cut_%s.png" % (OUT, cid), dpi=110); plt.close(fig)
