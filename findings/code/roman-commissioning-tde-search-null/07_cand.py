"""Geometry of selected objects from their stamps: north-up stacks per filter and epoch, difference image, position of the difference source
against the host.  Used identically for candidates, controls and injections.
usage: 07_cand.py <field> <list.csv with oid,ea,eb[,sign]> <outtag> [--stamps stamps] [--png] [--max 400]
For each object, filter and the epoch pair (ea, eb):
  low / high = the epoch with the smaller / larger 0.3-arcsec flux in that filter (so the difference source is positive);
  diff = high - low (0.055 arcsec pixels, 2.25 arcsec across, bilinear resampling of each exposure with its own registered WCS, mean of the
  exposures of an epoch (median if >= 3));
  difference source: Gaussian fit (free width) started at the brightest smoothed pixel within 0.35 arcsec of the object's position;
  host: (g) Gaussian-fit peak and (m) first-moment centroid within 0.5 arcsec, both on the LOW-state stack of the same filter and of the
  field's reference (red) filter.
Output: work/tde/<field>/geom_<outtag>.csv ; with --png: work/tde/<field>/png_<outtag>/<oid>_<ea>_<eb>.png and .npz"""
import sys, glob, argparse, tdelib as L, stacklib as K
from tdelib import np, pd, os, json
G, SC = 41, 0.055
def load_frames(field, oids, stampdir="stamps"):
    OUT = L.field_dir(field); want = set(int(o) for o in oids); fr = {}
    for f in sorted(glob.glob("%s/%s/*.npz" % (OUT, stampdir))):
        b = os.path.basename(f)[:-4]; filt = b[26:]; z = np.load(f)
        if len(z["oid"]) == 0: continue
        m = np.isin(z["oid"], list(want))
        if not m.any(): continue
        meta = pd.read_csv(f.replace(".npz", ".meta.csv")).set_index("det"); idx = np.where(m)[0]
        st = z["stamp"][idx].astype(float); fl = z["flag"][idx]; x = z["x"][idx]; y = z["y"][idx]; jac = z["jac"][idx]; det = z["det"][idx]; oid = z["oid"][idx]
        for k in range(len(idx)):
            if not bool(meta.registered.get(det[k], False)): continue
            fr.setdefault((int(oid[k]), filt, int(meta.epoch[det[k]])), []).append(dict(img=st[k], bad=(fl[k] & L.BAD) > 0, flag=fl[k], cx=x[k] - np.rint(x[k]) + L.HALF, cy=y[k] - np.rint(y[k]) + L.HALF,
                                                                                    A=jac[k].reshape(2, 2).astype(float), exp=b[:25], det=int(det[k]), date=str(meta.date[det[k]])))
    return fr
def usable(frames):
    """frames without a never-use pixel within 0.3 arcsec of the object"""
    yy, xx = np.mgrid[0:L.NS, 0:L.NS]
    return [f for f in frames if not f["bad"][np.hypot(xx - f["cx"], yy - f["cy"]) <= 0.3 / L.PIX].any()]
def ap_sum(im, x, y, r):
    yy, xx = np.mgrid[0:G, 0:G]; m = np.hypot(xx - x, yy - y) <= r; return float(np.nansum(im[m])), int(m.sum())
def geometry(fr, oid, ea, eb, filts, ref):
    rows = []; ims = {}
    st = {}
    for f in filts:
        for e in (ea, eb):
            u = usable(fr.get((oid, f, e), [])); st[(f, e)] = (K.stack(u, G, SC)[0] if len(u) >= 1 else None, len(u))
    yy, xx = np.mgrid[0:G, 0:G]; c = G // 2
    for f in filts:
        (sa, na), (sb, nb) = st[(f, ea)], st[(f, eb)]
        if sa is None or sb is None: continue
        fa, _ = ap_sum(sa, c, c, 0.3 / SC); fb, _ = ap_sum(sb, c, c, 0.3 / SC); lo, hi = (sa, sb) if fb >= fa else (sb, sa); elo, ehi = (ea, eb) if fb >= fa else (eb, ea)
        d = hi - lo; ims[f] = (lo, hi, d, elo, ehi)
        rms = L.mad(d[(np.hypot(xx - c, yy - c) > 12) & np.isfinite(d)])
        sm = K.ndi.gaussian_filter(np.nan_to_num(d), 1.2); m = np.hypot(xx - c, yy - c) <= 0.35 / SC; k = np.argmax(np.where(m, sm, -np.inf)); py, px = np.unravel_index(k, sm.shape)
        gd = K.gauss2d_fit(d, px, py, rfit=4.0)
        if not gd.get("ok"): gd = dict(x=np.nan, y=np.nan, sigma=np.nan, flux=np.nan)
        fd, npx = ap_sum(d, gd["x"] if np.isfinite(gd["x"]) else px, gd["y"] if np.isfinite(gd["y"]) else py, 0.2 / SC)
        r = dict(oid=oid, ea=ea, eb=eb, filt=f, low=elo, high=ehi, n_low=na if elo == ea else nb, n_high=nb if elo == ea else na, diff_rms=rms, diff_ap02=fd, diff_sn02=fd / (rms * np.sqrt(npx) * 2.0) if rms > 0 else np.nan,
                 diff_sigma=gd["sigma"] * SC, diff_peak_sm=float(sm[py, px]))
        r["diff_dE"], r["diff_dN"] = K.pix2off(gd["x"], gd["y"], G, SC)
        for tag, hostim in (("", lo), ("ref_", st[(ref, elo)][0] if st.get((ref, elo), (None, 0))[0] is not None else None)):
            if hostim is None: continue
            gh = K.gauss2d_fit(hostim, rfit=5.0); hx, hy = K.centroid(hostim, r=0.5 / SC)
            if gh.get("ok"):
                r[tag + "hostg_dE"], r[tag + "hostg_dN"] = K.pix2off(gh["x"], gh["y"], G, SC); r[tag + "hostg_sigma"] = gh["sigma"] * SC
                r[tag + "off_g"] = float(np.hypot(r["diff_dE"] - r[tag + "hostg_dE"], r["diff_dN"] - r[tag + "hostg_dN"]))
            r[tag + "hostm_dE"], r[tag + "hostm_dN"] = K.pix2off(hx, hy, G, SC); r[tag + "off_m"] = float(np.hypot(r["diff_dE"] - r[tag + "hostm_dE"], r["diff_dN"] - r[tag + "hostm_dN"]))
        hostflux, _ = ap_sum(lo, c, c, 0.3 / SC); r["low_ap03"] = hostflux
        rows.append(r)
    return rows, ims
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("list"); ap.add_argument("outtag"); ap.add_argument("--stamps", default="stamps"); ap.add_argument("--png", action="store_true")
    ap.add_argument("--max", type=int, default=100000); ap.add_argument("--filters", default="")
    a = ap.parse_args(); F = L.FIELDS[a.field]; OUT = L.field_dir(a.field); C = pd.read_csv(a.list).head(a.max)
    filts = a.filters.split(",") if a.filters else F["filts"]
    fr = load_frames(a.field, C.oid.unique(), a.stamps); rows = []
    if a.png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        os.makedirs("%s/png_%s" % (OUT, a.outtag), exist_ok=True)
    for r in C.itertuples():
        rr, ims = geometry(fr, int(r.oid), int(r.ea), int(r.eb), filts, F["ref"]); rows += rr
        if a.png and ims:
            fig, ax = plt.subplots(len(ims), 3, figsize=(6.6, 2.3 * len(ims)), squeeze=False)
            for i, (f, (lo, hi, d, elo, ehi)) in enumerate(ims.items()):
                rms = L.mad(d[np.isfinite(d)]) / 1.4; vmax = max(np.nanpercentile(hi, 99.5), 6 * rms); q = [x for x in rr if x["filt"] == f][0]
                for j, (im, tt) in enumerate(((lo, "%s epoch %d (low)" % (f.upper(), elo)), (hi, "%s epoch %d (high)" % (f.upper(), ehi)), (d, "high - low"))):
                    ax[i, j].imshow(im, origin="lower", cmap="gray_r", vmin=-3 * rms if j < 2 else -5 * rms, vmax=vmax if j < 2 else max(10 * rms, 0.6 * np.nanmax(K.ndi.gaussian_filter(np.nan_to_num(d), 1.0))))
                    ax[i, j].set_title(tt, fontsize=7); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
                c = G // 2
                ax[i, 2].plot(c - q["diff_dE"] / SC, c + q["diff_dN"] / SC, "+", color="#ec4647", ms=10, mew=0.8)
                if "hostg_dE" in q: ax[i, 2].plot(c - q["hostg_dE"] / SC, c + q["hostg_dN"] / SC, "x", color="#257de0", ms=7, mew=0.8)
            fig.suptitle("%s oid %d  N up, E left, %.2f arcsec across; red + difference source, blue x host peak" % (a.field, r.oid, G * SC), fontsize=7)
            fig.tight_layout(); fig.savefig("%s/png_%s/%d_%d_%d.png" % (OUT, a.outtag, r.oid, r.ea, r.eb), dpi=100); plt.close(fig)
            np.savez_compressed("%s/png_%s/%d_%d_%d.npz" % (OUT, a.outtag, r.oid, r.ea, r.eb), **{"%s_%s" % (f, nm): im for f, v in ims.items() for nm, im in zip(("low", "high", "diff"), v[:3])})
    R = pd.DataFrame(rows); R.to_csv("%s/geom_%s.csv" % (OUT, a.outtag), index=False); print("geometry rows", len(R), "objects", R.oid.nunique() if len(R) else 0)
