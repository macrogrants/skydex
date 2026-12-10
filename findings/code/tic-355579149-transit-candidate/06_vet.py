"""Step 6: per-candidate vetting from TESS pixels (TESScut) and Gaia DR3 neighbours.
For each row of the input CSV (tic, ra, dec, tmag, kind[ecl|ls], P, t0, dur, depth):
  - sector-104 pixel cutout (9x9 pixels): signal image (eclipse difference image, or sinusoid amplitude image), Gaussian centroid of the signal
    against the catalogue position and against the star's own image centroid; the same on each half of the data;
  - an independent 3x3-pixel aperture light curve from the same pixels (not the QLP reduction), folded on the QLP ephemeris;
  - the same aperture photometry in one other sector, searched only near the sector-104 period;
  - Gaia DR3 sources within 42 arcsec and the eclipse depth each would need to produce the observed signal.
Writes vet/<tic>.json and vet/<tic>.png. Usage: 06_vet.py cands.csv [other_sector_count=1]"""
import sys, os, json, csv, time, io, requests
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.timeseries import BoxLeastSquares, LombScargle
from astropy.table import Table
import vetlib as V, core
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
SECTOR = int(os.environ.get("D6_SECTOR", "104"))      # the sector the detection was made in
def gaia_cone(ra, dec, rad=63.0):
    q = ("SELECT source_id, ra, dec, phot_g_mean_mag, phot_rp_mean_mag, phot_variable_flag, non_single_star, ruwe, parallax, "
         "DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.7f, %.7f))*3600 AS sep FROM gaiadr3.gaia_source "
         "WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) ORDER BY sep" % (ra, dec, ra, dec, rad / 3600))
    for k in range(3):
        try:
            r = requests.post(GAIA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=V.UA, timeout=120)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return Table.read(r.text, format="ascii.csv")
        except Exception as e: pass
        time.sleep(5 * (k + 1))
    return None
def fold_stats_ecl(t, f, P, t0, dur):
    ph = ((t - t0 + 0.5 * P) % P) - 0.5 * P
    intr = np.abs(ph) < 0.4 * dur; oot = np.abs(ph) > 1.0 * dur
    if intr.sum() < 5 or oot.sum() < 50: return None
    base = np.median(f[oot]); sig = 1.4826 * np.median(np.abs(f[oot] - base))
    d = base - np.mean(f[intr])
    return dict(depth=float(d / base), snr=float(d / (sig / np.sqrt(intr.sum()))), n_in=int(intr.sum()))
def run(c, n_other=1):
    tic = int(c["tic"]); ra, dec = float(c["ra"]), float(c["dec"]); kind = c["kind"]
    P, t0, dur, depth = float(c["P"]), float(c["t0"]), float(c["dur"]), float(c["depth"])
    o = dict(tic=tic, kind=kind, P=P, errors=[])
    # ---------- Gaia neighbours
    g = gaia_cone(ra, dec)
    if g is None or len(g) == 0: o["errors"].append("gaia_cone"); nb = []
    else:
        fm = lambda col: np.array([float(x) if str(x) not in ("", "--", "nan", "None") else np.nan for x in g[col]])
        rp_, g_ = fm("phot_rp_mean_mag"), fm("phot_g_mean_mag")
        mag = np.where(np.isfinite(rp_), rp_, np.where(np.isfinite(g_), g_ - 0.5, 99.0))
        # target = brightest source within 3 arcsec, else nearest
        near = np.where(np.array(g["sep"], float) < 3.0)[0]
        it = int(near[np.argmin(mag[near])]) if len(near) else 0
        o["gaia_source_id"] = str(g["source_id"][it]); o["gaia_sep"] = float(g["sep"][it]); o["gaia_rp"] = float(mag[it]); o["gaia_g"] = float(g_[it])
        o["gaia_nss_flag"] = int(g["non_single_star"][it]); o["gaia_ruwe"] = float(g["ruwe"][it]) if str(g["ruwe"][it]) not in ("", "--", "nan") else None
        o["gaia_plx"] = float(g["parallax"][it]) if str(g["parallax"][it]) not in ("", "--", "nan") else None
        nb = []
        for i in range(len(g)):
            if i == it: continue
            fr = 10 ** (-0.4 * (mag[i] - mag[it]))
            nb.append(dict(source_id=str(g["source_id"][i]), ra=float(g["ra"][i]), dec=float(g["dec"][i]), sep=round(float(g["sep"][i]), 2), dmag=round(float(mag[i] - mag[it]), 2),
                           depth_needed=round(float(depth / fr), 4), capable=bool(depth / fr <= 1.0)))
        o["n_gaia_42"] = sum(1 for n in nb if n["sep"] <= 42); o["n_gaia_63"] = len(nb); o["neighbours_capable"] = [n for n in nb if n["capable"]]
        o["n_capable"] = len(o["neighbours_capable"])
        o["nearest_capable_sep"] = min([n["sep"] for n in nb if n["capable"]], default=None)
    # ---------- sector 104 pixels
    fig, ax = plt.subplots(2, 3, figsize=(13, 7.5)); fig.patch.set_facecolor("#FAFAFA")
    try:
        c4 = V.cutout(ra, dec, SECTOR, size=9)
        t, cube = c4["t"], c4["cube"]; x0, y0 = c4["x0"], c4["y0"]
        mean = np.median(cube, axis=0)
        mx, my, msig, _ = V.gfit(mean, x0, y0, half=2, maxshift=1.0)
        o["direct_centroid_minus_wcs_arcsec"] = [round((mx - x0) * V.PIX, 2), round((my - y0) * V.PIX, 2)]
        def sig_img(which=None):
            if kind == "ecl": return V.ecl_image(t, cube, P, t0, dur, which)[0]
            s, co = V.sin_image(t, cube, P, which)
            xi, yi = int(round(x0)), int(round(y0))
            a, b = s[yi - 1:yi + 2, xi - 1:xi + 2].sum(), co[yi - 1:yi + 2, xi - 1:xi + 2].sum()
            return (s * a + co * b) / np.hypot(a, b)
        S = sig_img()
        if S is None: raise RuntimeError("no usable events for the difference image")
        # the signal source: brightest peak of the signal image anywhere in the cutout, then Gaussian fit there
        jy, jx = np.unravel_index(np.argmax(S[1:-1, 1:-1]), S[1:-1, 1:-1].shape); jy += 1; jx += 1
        sx, sy, ssig, samp = V.gfit(S, jx, jy, half=2)
        o["signal_peak_pixel_offset"] = [int(jx - round(x0)), int(jy - round(y0))]
        o["signal_minus_wcs_arcsec"] = round(float(np.hypot(sx - x0, sy - y0) * V.PIX), 2)
        o["signal_minus_direct_arcsec"] = round(float(np.hypot(sx - mx, sy - my) * V.PIX), 2)
        hs = []
        for wh in ("h1", "h2"):
            Sh = sig_img(wh)
            if Sh is not None:
                jy2, jx2 = np.unravel_index(np.argmax(Sh[1:-1, 1:-1]), Sh[1:-1, 1:-1].shape)
                hx, hy, _, _ = V.gfit(Sh, jx2 + 1, jy2 + 1, half=2); hs.append((hx, hy))
        if len(hs) == 2:
            o["signal_half_split_arcsec"] = round(float(np.hypot(hs[0][0] - hs[1][0], hs[0][1] - hs[1][1]) * V.PIX), 2)
            o["signal_halves_minus_wcs_arcsec"] = [round(float(np.hypot(h[0] - x0, h[1] - y0) * V.PIX), 2) for h in hs]
        # distance from the signal centroid to every Gaia neighbour
        if nb:
            pp = c4["wcs"].all_world2pix([[n["ra"], n["dec"]] for n in nb], 0)
            for n, (px, py) in zip(nb, pp):
                n["px"], n["py"] = float(px), float(py); n["signal_dist_arcsec"] = round(float(np.hypot(sx - px, sy - py) * V.PIX), 2)
            cl = [n for n in nb if n["capable"] and n["signal_dist_arcsec"] < o["signal_minus_wcs_arcsec"]]
            o["capable_neighbours_closer_to_signal"] = [dict(source_id=n["source_id"], sep=n["sep"], dmag=n["dmag"], depth_needed=n["depth_needed"], signal_dist_arcsec=n["signal_dist_arcsec"]) for n in cl]
        # independent aperture light curve, sector 104
        ta, fa = V.aperture_lc(c4)
        if kind == "ecl":
            fd = V.detrend(ta, fa, max(1.5, 6 * dur))
            st = fold_stats_ecl(ta, fd, P, t0, dur); o["ap104"] = st
        else:
            cc = core.clean(ta, fa)
            st = core.ls_one(cc[0], cc[1]); o["ap104"] = dict(ls_P=st["ls_P"], ls_pow=st["ls_pow"], ls_amp=st["ls_amp"]); fd = fa / np.median(fa)
        ax[0, 1].scatter(((ta - t0) / P + 0.5) % 1 - 0.5, fd, s=1, c="#5B7B9A", alpha=0.4); ax[0, 1].set_title("S104 own 3x3 aperture (TESScut)", fontsize=9)
        lo, hi = np.percentile(fd, [0.5, 99.5]); ax[0, 1].set_ylim(lo - 0.3 * (hi - lo), hi + 0.3 * (hi - lo))
        for a_, im, ti in ((ax[1, 0], mean, "S104 median image"), (ax[1, 1], S, "S104 signal image")):
            a_.imshow(im, origin="lower", cmap="Greys_r" if im is mean else "viridis"); a_.set_title(ti, fontsize=9)
            a_.plot(x0, y0, "+", c="#D97757", ms=14, mew=2)
            for n in nb:
                if "px" in n and n["dmag"] < 4: a_.plot(n["px"], n["py"], "o", mfc="none", mec="#C2A24C" if n["capable"] else "#999999", ms=5)
        ax[1, 1].plot(sx, sy, "x", c="white", ms=10, mew=2)
    except Exception as e:
        o["errors"].append("s104_pixels: " + repr(e)[:200])
    # ---------- QLP fold (from the stored chunk)
    try:
        z = np.load(c["chunk"]); tq = z["%d_t" % tic]; fq = z["%d_%s" % (tic, "det" if kind == "ecl" else "sys")]
        cc = core.clean(tq, fq)
        ax[0, 0].scatter(((cc[0] - t0) / P + 0.5) % 1 - 0.5, cc[1], s=1, c="#3D3D3A", alpha=0.4); ax[0, 0].set_title("TIC %d  QLP S%d  P=%.5f d  Tmag %.1f" % (tic, SECTOR, P, float(c["tmag"])), fontsize=9)
        ax[0, 2].scatter(((cc[0] - t0) / (2 * P) + 0.25) % 1 - 0.25, cc[1], s=1, c="#3D3D3A", alpha=0.4); ax[0, 2].set_title("QLP folded on 2P", fontsize=9)
    except Exception as e:
        o["errors"].append("qlp_fold: " + repr(e)[:100])
    # ---------- another sector
    try:
        if o.get("signal_minus_wcs_arcsec") is not None and o["signal_minus_wcs_arcsec"] > 21.0:
            o["other_skipped"] = "signal more than one pixel from the target in sector 104"; raise StopIteration
        secs = [s for s in V.sectors(ra, dec) if s != SECTOR]
        o["other_sectors_available"] = secs; o["other"] = []
        for s in sorted(secs, reverse=True)[:n_other]:
            co_ = V.cutout(ra, dec, s, size=5)
            ta, fa = V.aperture_lc(co_)
            if kind == "ecl":
                fd = V.detrend(ta, fa, max(1.5, 6 * dur))
                m = np.isfinite(fd); ta, fd = ta[m], fd[m]
                tb, fb = core.binlc(ta, fd)
                per = np.linspace(0.97 * P, 1.03 * P, 600)
                r = BoxLeastSquares(tb, fb, dy=np.full(len(tb), 1.4826 * np.median(np.abs(np.diff(fb))) / np.sqrt(2))).power(per, [0.5 * dur, dur, min(2 * dur, 0.2 * P)], objective="snr")
                i = int(np.nanargmax(r.power))
                res = dict(sector=s, P=float(per[i]), depth=float(r.depth[i]), depth_snr=float(r.depth_snr[i]), t0=float(r.transit_time[i]), n=len(tb))
                ax[1, 2].scatter(((ta - res["t0"]) / res["P"] + 0.5) % 1 - 0.5, fd, s=1, c="#788C5D", alpha=0.4)
                lo, hi = np.percentile(fd, [0.5, 99.5]); ax[1, 2].set_ylim(lo - 0.3 * (hi - lo), hi + 0.3 * (hi - lo))
            else:
                cc = core.clean(ta, fa); tb, fb = core.binlc(cc[0], cc[1])
                gap = np.argmax(np.diff(tb)); 
                for hh in (np.arange(len(tb)) <= gap, np.arange(len(tb)) > gap):
                    if hh.sum() > 10: fb[hh] -= np.polyval(np.polyfit(tb[hh] - tb[hh].mean(), fb[hh], 3), tb[hh] - tb[hh].mean()) - 1
                fr = np.linspace(1 / (1.05 * P), 1 / (0.95 * P), 400); ls = LombScargle(tb, fb); pw = ls.power(fr)
                i = int(np.argmax(pw)); th = ls.model_parameters(fr[i])
                # reference: same statistic over the full grid, to see if the peak near P is the global one
                pw_all = ls.power(core.LS_FREQ, method="fast")
                res = dict(sector=s, P=float(1 / fr[i]), ls_pow=float(pw[i]), ls_amp=float(np.hypot(th[1], th[2])), global_peak_P=float(1 / core.LS_FREQ[np.argmax(pw_all)]), global_peak_pow=float(pw_all.max()), n=len(tb))
                ax[1, 2].scatter((tb * fr[i]) % 1, fb, s=1, c="#788C5D", alpha=0.5)
            o["other"].append(res); ax[1, 2].set_title("S%d own aperture, P=%.5f" % (s, res["P"]), fontsize=9)
    except StopIteration:
        pass
    except Exception as e:
        o["errors"].append("other_sector: " + repr(e)[:200])
    for a_ in ax.ravel(): a_.set_facecolor("#FAFAFA"); a_.tick_params(labelsize=7)
    fig.tight_layout(); fig.savefig("vet/%d.png" % tic, dpi=70); plt.close(fig)
    json.dump(o, open("vet/%d.json" % tic, "w"), indent=1)
    return o
if __name__ == "__main__":
    os.makedirs("vet", exist_ok=True)
    rows = list(csv.DictReader(open(sys.argv[1]))); n_other = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    sh = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    for i, c in enumerate(rows):
        if i % sh[1] != sh[0] or os.path.exists("vet/%s.json" % c["tic"]): continue
        t1 = time.time()
        try:
            o = run(c, n_other)
            print(i, c["tic"], c["kind"], "sig-wcs", o.get("signal_minus_wcs_arcsec"), "sig-direct", o.get("signal_minus_direct_arcsec"), "ncap", o.get("n_capable"), "ap104", o.get("ap104"),
                  "other", o.get("other"), "err", o["errors"], "%.0fs" % (time.time() - t1), flush=True)
        except Exception as e:
            print(i, c["tic"], "FAILED", repr(e)[:200], flush=True)
