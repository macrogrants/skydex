"""[p93 copy, 2026-12-11 ~04:10 EST: a QLP file that downloads but cannot be parsed (old format) is an error at once instead of
being retried 5 times with back-off; network failures are still retried. Grades and measurements unchanged.]
Step 25: all-sector check of pixel-clean, unlisted transit hits. For each star: every QLP sector that has it (sector list from
TESScut, file tried for each sector up to the newest QLP sector), DET_FLUX with QUALITY == 0, normalised per sector; ephemeris
refined by BLS within 1 per cent of the search period; then depth per sector, odd/even, deepest box anywhere between phase 0.15 and
0.85 (secondary), trapezoid flat fraction, implied radius. Grades (thresholds as used by the sibling batch tess-dropped-signal-vetting,
fixed here before this script was run on any star):
  planet-candidate grade = at least 2 sectors with the dip at >= 4 sigma, per-sector depths (those with error < depth/3) within a
  factor 1.6 of each other, odd/even difference < 3 sigma, no secondary >= 4 sigma, implied radius <= 1.6 Rjup, Gaia RUWE < 1.4,
  not in Gaia NSS. Anything else is listed with the reason and not staged as a planet candidate.
Usage: 25_deep.py clean_unlisted.csv outdir"""
import sys, os, io, csv, json, numpy as np, requests
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
import vetlib as V, core
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "DejaVu Sans"], "font.size": 8, "axes.facecolor": "#FAFAFA", "figure.facecolor": "#FAFAFA", "axes.spines.top": False, "axes.spines.right": False})
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}; S = requests.Session()
def qlp(tic, sec):
    s = "%016d" % int(tic); u = "https://archive.stsci.edu/hlsps/qlp/s%04d/%s/%s/%s/%s/hlsp_qlp_tess_ffi_s%04d-%s_tess_v01_llc.fits" % (sec, s[0:4], s[4:8], s[8:12], s[12:16], sec, s)
    for k in range(5):
        try:
            r = S.get(u, headers=UA, timeout=90)
            if r.status_code == 404: return "absent"
            r.raise_for_status()
        except Exception as e:
            import time; time.sleep(6 * (k + 1)); continue
        try:
            with fits.open(io.BytesIO(r.content)) as h:
                d = h[1].data; q = np.asarray(d["QUALITY"]) == 0
                c = core.clean(np.asarray(d["TIME"], "f8")[q], np.asarray(d["DET_FLUX"], "f4")[q])
                return None if c is None else (c[0], c[1])
        except Exception as e:
            return "error"
    return "error"
def box(t, f, P, t0, dur, sel=None):
    ph = ((t - t0 + 0.5 * P) % P) - 0.5 * P; i = np.abs(ph) < 0.5 * dur; o = (np.abs(ph) > dur) & (np.abs(ph) < 3 * dur)
    if sel is not None: i &= sel; o &= sel
    if i.sum() < 3 or o.sum() < 6: return np.nan, np.nan, int(i.sum())
    return float(np.mean(f[o]) - np.mean(f[i])), float(np.hypot(np.std(f[i]) / np.sqrt(i.sum()), np.std(f[o]) / np.sqrt(o.sum()))), int(i.sum())
def trapezoid(x, y, depth):
    """best total duration and flat fraction (0 = V shape, 1 = box) on the folded points x (days from mid-transit)"""
    best = (np.inf, np.nan, np.nan)
    for T in np.linspace(0.02, 0.4, 39):
        for q in np.linspace(0, 1, 11):
            a = np.abs(x); m = np.where(a <= 0.5 * q * T, 1.0, np.where(a >= 0.5 * T, 0.0, (0.5 * T - a) / max(0.5 * T * (1 - q), 1e-9)))
            den = np.sum(m * m)
            if den <= 0: continue
            d = np.sum(m * (1 - y)) / den; c = np.sum((1 - y - d * m) ** 2)
            if c < best[0]: best = (c, T, q, d)
    return best[1], best[2], best[3]
rows = list(csv.DictReader(open(sys.argv[1]))); out = sys.argv[2]; os.makedirs(out, exist_ok=True); res = []
for r in rows:
    tic = int(r["tic"]); ra, dec = float(r["ra"]), float(r["dec"]); P, t0, dur, R = float(r["P"]), float(r["t0"]), float(r["dur"]), float(r["rad"])
    o = dict(tic=tic, P_search=P); T, F, SC = [], [], []; absent = []; errs = []
    try: secs = sorted(V.sectors(ra, dec))
    except Exception as e: secs = []; errs.append("sector list " + repr(e)[:60])
    for s in secs:
        x = qlp(tic, s)
        if x == "absent" or x is None: absent.append(s); continue
        if x == "error": errs.append("qlp s%d" % s); continue
        T.append(x[0]); F.append(x[1]); SC.append(np.full(len(x[0]), s))
    o["tesscut_sectors"] = " ".join(map(str, secs)); o["errors"] = "|".join(errs)
    if not T: o["grade"] = "no data"; res.append(o); continue
    t = np.concatenate(T); f = np.concatenate(F); sc = np.concatenate(SC); o["qlp_sectors"] = " ".join(str(int(s)) for s in np.unique(sc)); o["n_sectors"] = len(np.unique(sc))
    sig = 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2); base = t.max() - t.min()
    g = np.arange(P * 0.99, P * 1.01, max(0.1 * dur * P / base, 2e-7))
    if len(g) > 400000: g = np.linspace(P * 0.99, P * 1.01, 400000)
    b = BoxLeastSquares(t, f, dy=np.full(len(t), sig)).power(g, np.array([0.7, 1.0, 1.4, 2.0]) * dur, objective="likelihood"); i = int(np.argmax(b.power))
    P2, t02, d2 = float(b.period[i]), float(b.transit_time[i]), float(b.duration[i]); o.update(P=P2, t0=t02, box_dur_d=d2)
    dep, err, n = box(t, f, P2, t02, d2); o.update(depth=dep, depth_err=err, depth_snr=dep / err if err > 0 else np.nan)
    ep = np.round((t - t02) / P2).astype(int); do, eo, _ = box(t, f, P2, t02, d2, ep % 2 == 1); de, ee, _ = box(t, f, P2, t02, d2, ep % 2 == 0)
    o.update(depth_odd=do, depth_even=de, odd_even_sigma=abs(do - de) / np.hypot(eo, ee) if np.isfinite(do + de) else np.nan)
    sec_best = (0, 0, 0)
    for phs in np.arange(0.15, 0.851, 0.01):
        ds, es, _ = box(t, f, P2, t02 + phs * P2, d2)
        if np.isfinite(ds) and es > 0 and ds / es > sec_best[0]: sec_best = (ds / es, ds, phs)
    o.update(secondary_sigma=sec_best[0], secondary_depth=sec_best[1], secondary_phase=sec_best[2])
    per = []
    for s in np.unique(sc):
        ds, es, ns = box(t, f, P2, t02, d2, sc == s)
        if np.isfinite(ds): per.append((int(s), ds, es, ns))
    o["per_sector"] = " ".join("%d:%.2f+-%.2f" % (s, 1e3 * a, 1e3 * e) for s, a, e, _ in per)
    det = [p for p in per if p[2] > 0 and p[1] / p[2] >= 4]; good = [p for p in per if p[2] > 0 and p[2] < dep / 3]
    o["n_sectors_4sigma"] = len(det); o["n_sectors_measured"] = len(per)
    o["depth_ratio_max_min"] = (max(p[1] for p in good) / max(min(p[1] for p in good), 1e-6)) if len(good) >= 2 else np.nan
    ph = ((t - t02 + 0.5 * P2) % P2) - 0.5 * P2; k = np.abs(ph) < 3 * d2
    T14, q, dtr = trapezoid(ph[k], f[k] / np.median(f[(np.abs(ph) > d2) & k]), dep); o.update(trap_T14_d=T14, trap_flat_fraction=q, trap_depth=dtr)
    o["rp_rjup"] = float(np.sqrt(max(dtr, 0)) * R * 9.731); o["rad_star"] = R; o["ruwe"] = r.get("gaia_ruwe", ""); o["nss"] = r.get("dr3_nss_flag", "")
    o["dur_over_expected"] = T14 / (0.0757 * P2 ** (1 / 3) * R ** (2 / 3))
    why = []
    if len(det) < 2: why.append("fewer than 2 sectors at 4 sigma")
    if np.isfinite(o["depth_ratio_max_min"]) and o["depth_ratio_max_min"] > 1.6: why.append("depth varies by sector x%.1f" % o["depth_ratio_max_min"])
    if o["odd_even_sigma"] >= 3: why.append("odd/even %.1f sigma" % o["odd_even_sigma"])
    if sec_best[0] >= 4: why.append("secondary %.1f sigma at phase %.2f" % (sec_best[0], sec_best[2]))
    if o["rp_rjup"] > 1.6: why.append("radius %.1f Rjup" % o["rp_rjup"])
    try:
        if float(o["ruwe"]) >= 1.4: why.append("RUWE %.1f" % float(o["ruwe"]))
    except ValueError: why.append("RUWE unknown")
    if str(o["nss"]) not in ("0", "0.0", ""): why.append("Gaia NSS flag")
    o["grade"] = "planet-candidate grade" if not why else "not staged: " + "; ".join(why)
    np.savez_compressed(os.path.join(out, "lc_%d.npz" % tic), t=t, f=f.astype("f4"), sc=sc.astype("i2"))
    fig, ax = plt.subplots(1, 3, figsize=(11, 3))
    ax[0].scatter(ph / P2, f, s=0.3, c="#8A8A85", alpha=0.3, rasterized=True); ax[0].set_ylim(1 - 4 * max(dep, 3 * sig / 3), 1 + 3 * max(dep, sig)); ax[0].set_title("TIC %d  P=%.5f d  %d QLP sectors" % (tic, P2, o["n_sectors"])); ax[0].set_xlabel("phase")
    bb = np.linspace(-3 * d2, 3 * d2, 37); ix = np.digitize(ph[k], bb); xm = [ph[k][ix == j].mean() * 24 for j in range(1, 37) if (ix == j).sum() > 2]; ym = [np.median(f[k][ix == j]) for j in range(1, 37) if (ix == j).sum() > 2]
    ax[1].scatter(ph[k] * 24, f[k], s=0.5, c="#C9C7BF", rasterized=True); ax[1].plot(xm, ym, "o-", c="#C2603F", ms=3, lw=1); ax[1].set_xlabel("hours from mid-transit"); ax[1].set_ylim(1 - 3 * max(dep, sig), 1 + 2 * max(dep, sig))
    ax[1].set_title("depth %.2f ppt, flat fraction %.1f, Rp %.2f Rjup" % (1e3 * dtr, q, o["rp_rjup"]))
    ax[2].errorbar(range(len(per)), [1e3 * p[1] for p in per], [1e3 * p[2] for p in per], fmt="o", c="#3D6A8A", ms=3); ax[2].set_xticks(range(len(per))); ax[2].set_xticklabels([p[0] for p in per], rotation=90, fontsize=6); ax[2].axhline(1e3 * dep, c="#C2603F", lw=0.8); ax[2].axhline(0, c="#8A8A85", lw=0.5)
    ax[2].set_title("depth by sector (ppt)"); fig.tight_layout(); fig.savefig(os.path.join(out, "deep_%d.png" % tic), dpi=90); plt.close(fig)
    res.append(o); print(json.dumps({k_: (round(v, 5) if isinstance(v, float) else v) for k_, v in o.items() if k_ not in ("tesscut_sectors",)}), flush=True)
keys = []
for o in res:
    for k_ in o:
        if k_ not in keys: keys.append(k_)
w = csv.DictWriter(open(os.path.join(out, "deep.csv"), "w"), fieldnames=keys, restval=""); w.writeheader(); w.writerows(res)
