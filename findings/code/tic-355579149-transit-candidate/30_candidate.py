"""Step 30: products for one candidate. Uses the joined QLP light curve (deep/lc_<tic>.npz from 25_deep.py) and the fitted ephemeris
(fit_<tic>.json from 28_fit.py). Measures each transit at its predicted time, repeats the difference image (out-of-transit minus
in-transit, TESScut 11x11 pixels) in every listed sector with a Gaussian centroid, and for each sector compares the difference-image
value at the target pixel with the scatter of the same statistic at 40 shifted phases (null). Writes candidate_<tic>.json,
epochs_<tic>.csv, fold_<tic>.csv and <tic>.png.
Usage: 30_candidate.py <tic> <ra> <dec> <deep dir> <sectors for pixels, comma-separated> <outdir>"""
import sys, os, csv, json, numpy as np
import vetlib as V
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "DejaVu Sans"], "font.size": 8, "axes.facecolor": "#FAFAFA", "figure.facecolor": "#FAFAFA", "axes.spines.top": False, "axes.spines.right": False})
tic, ra, dec, d, secs, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], [int(x) for x in sys.argv[5].split(",")], sys.argv[6]; os.makedirs(out, exist_ok=True)
F = json.load(open(os.path.join(d, "fit_%s.json" % tic))); D = {r["tic"]: r for r in csv.DictReader(open(os.path.join(d, "deep.csv")))}[tic]
P, t0 = F["P"], F["t0"]; T14 = float(D["trap_T14_d"]); z = np.load(os.path.join(d, "lc_%s.npz" % tic)); t, f, sc = z["t"], z["f"].astype(float), z["sc"]
def box(sel):
    ph = ((t - t0 + 0.5 * P) % P) - 0.5 * P; i = (np.abs(ph) < 0.35 * T14) & sel; o = (np.abs(ph) > 0.75 * T14) & (np.abs(ph) < 3 * T14) & sel
    if i.sum() < 3 or o.sum() < 6: return None
    return float(np.mean(f[o]) - np.mean(f[i])), float(np.hypot(np.std(f[i]) / np.sqrt(i.sum()), np.std(f[o]) / np.sqrt(o.sum()))), int(i.sum())
ep = np.round((t - t0) / P).astype(int); rows = []
for n in range(int(ep.min()), int(ep.max()) + 1):
    tc = t0 + n * P; k = ep == n
    if not k.any() or np.min(np.abs(t - tc)) > 0.5: continue
    b = box(k); s = int(sc[np.argmin(np.abs(t - tc))])
    rows.append(dict(epoch=n, mid_btjd=round(tc, 4), sector=s, depth_ppt=round(1e3 * b[0], 2) if b else "", err_ppt=round(1e3 * b[1], 2) if b else "", n_in=b[2] if b else 0))
w = csv.DictWriter(open(os.path.join(out, "epochs_%s.csv" % tic), "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
m = [r for r in rows if r["depth_ppt"] != ""]; dep = np.array([r["depth_ppt"] for r in m]); er = np.array([r["err_ppt"] for r in m])
ph = ((t - t0 + 0.5 * P) % P) - 0.5 * P; sig = 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2)
# fold for the page: 15-minute median bins within 6 h of mid-transit
bins = np.arange(-0.25, 0.2501, 15 / 1440); fold = []
for a, b_ in zip(bins[:-1], bins[1:]):
    k = (ph >= a) & (ph < b_)
    if k.sum() >= 5: fold.append((round(0.5 * (a + b_) / P, 5), round(1e3 * (np.median(f[k]) - 1), 2), round(1e3 * 1.2533 * np.std(f[k]) / np.sqrt(k.sum()), 2)))
csv.writer(open(os.path.join(out, "fold_%s.csv" % tic), "w")).writerows([("phase", "flux_ppt", "err_ppt")] + fold)
# null test on the light curve: same box at 2000 random phases
rng = np.random.default_rng(1); null = []
for x in rng.uniform(0.1, 0.9, 2000):
    p2 = ((t - t0 - x * P + 0.5 * P) % P) - 0.5 * P; i = np.abs(p2) < 0.35 * T14; o = (np.abs(p2) > 0.75 * T14) & (np.abs(p2) < 3 * T14)
    null.append(np.mean(f[o]) - np.mean(f[i]))
allb = box(np.ones(len(t), bool))
C = dict(tic=int(tic), P=P, t0=t0, T14_h=round(24 * T14, 2), depth_box_ppt=round(1e3 * allb[0], 2), depth_box_err_ppt=round(1e3 * allb[1], 2), n_transits_measured=len(m),
         n_transits_3sigma=int(np.sum(dep / er >= 3)), per_transit_chi2=round(float(np.sum(((dep - np.average(dep, weights=1 / er ** 2)) / er) ** 2)), 1), per_transit_dof=len(m) - 1,
         random_phase_box_max_ppt=round(1e3 * float(np.max(null)), 2), random_phase_box_rms_ppt=round(1e3 * float(np.std(null)), 3), pixels=[])
fig, ax = plt.subplots(1, 2 + min(len(secs), 3), figsize=(4.2 + 2.6 * min(len(secs), 3), 2.9))
k = np.abs(ph) < 0.5; ax[0].scatter(ph[k] / P, 1e3 * (f[k] - 1), s=0.2, c="#9A9A94", alpha=0.25, rasterized=True); ax[0].set_ylim(-4 * C["depth_box_ppt"] / 2 - 3, 2 * C["depth_box_ppt"]); ax[0].set_xlabel("phase"); ax[0].set_ylabel("flux (ppt)")
ax[0].set_title("TIC %s, P = %.5f d, %d QLP sectors" % (tic, P, len(np.unique(sc))), fontsize=8)
k = np.abs(ph) < 0.25; ax[1].scatter(24 * ph[k], 1e3 * (f[k] - 1), s=0.3, c="#C9C7BF", rasterized=True); ax[1].errorbar([24 * x[0] * P for x in fold], [x[1] for x in fold], [x[2] for x in fold], fmt="o", c="#C2603F", ms=2.5, lw=0.8)
ax[1].set_xlim(-6, 6); ax[1].set_ylim(-2.5 * C["depth_box_ppt"], 1.5 * C["depth_box_ppt"]); ax[1].set_xlabel("hours from mid-transit"); ax[1].set_title("15-minute median bins", fontsize=8)
for j, s in enumerate(secs):
    o = dict(sector=s)
    try:
        c = V.cutout(ra, dec, s, size=11); tt, cube, x0, y0 = c["t"], c["cube"], c["x0"], c["y0"]
        S, nev = V.ecl_image(tt, cube, P, t0, T14); o["events"] = nev
        jy, jx = np.unravel_index(np.argmax(S[1:-1, 1:-1]), S[1:-1, 1:-1].shape); jy += 1; jx += 1
        gx, gy, gs, ga = V.gfit(S, jx, jy, half=2); o["centroid_minus_target_arcsec"] = round(float(np.hypot(gx - x0, gy - y0) * V.PIX), 1); o["peak_pixel_is_target_pixel"] = bool(jx == int(round(x0)) and jy == int(round(y0)))
        xi, yi = int(round(x0)), int(round(y0)); val = S[yi, xi]; nul = []
        for x in np.linspace(0.1, 0.9, 40):
            N_, _ = V.ecl_image(tt, cube, P, t0 + x * P, T14)
            if N_ is not None: nul.append(N_[yi, xi])
        o["target_pixel_over_null_scatter"] = round(float(val / np.std(nul)), 1) if len(nul) > 5 else None
        mean = np.median(cube, axis=0); o["difference_over_mean_at_target_ppt"] = round(float(1e3 * S[yi - 1:yi + 2, xi - 1:xi + 2].sum() / mean[yi - 1:yi + 2, xi - 1:xi + 2].sum()), 2)
        if j < 3:
            a = ax[2 + j]; a.imshow(S, origin="lower", cmap="viridis"); a.plot(x0, y0, "+", c="#F4F1EA", ms=9, mew=1.3); a.plot(gx, gy, "x", c="#C2603F", ms=6, mew=1.3)
            a.set_title("S%d difference image (%d transits)" % (s, nev), fontsize=8); a.set_xticks([]); a.set_yticks([])
    except Exception as e: o["error"] = repr(e)[:150]
    C["pixels"].append(o); print(json.dumps(o), flush=True)
fig.tight_layout(); fig.savefig(os.path.join(out, "%s.png" % tic), dpi=80); plt.close(fig)
json.dump(C, open(os.path.join(out, "candidate_%s.json" % tic), "w"), indent=1); print(json.dumps({k_: v for k_, v in C.items() if k_ != "pixels"}))
