"""ASAS-SN Sky Patrol V3 light curves (CSV from asassn-v3.ifa.hawaii.edu, default aperture, all quality) folded on the TESS ephemeris.
Each camera/band/field curve is divided by its median; points with mag_err > 0.05 or not detected are dropped; 5-sigma clipped.
Box depth inside +-0.5 T14 against the rest; null = the same box at 500 random phases; injection of the TESS depth (diluted as given)
must be recovered. Control (separate star): RR Lyr folded on its 0.566788-d period must show its ~1 mag amplitude.
Usage: asn_fold.py csv P T0_bjd T14_h depth_ppt out.json   (P=0 -> control mode, prints amplitude only)"""
import sys, json, numpy as np, csv
fn, P, T0, T14, dep_in, outp = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]) / 24, float(sys.argv[5]) / 1e3, sys.argv[6]
R = [r for r in csv.DictReader(l for l in open(fn) if not l.startswith("#"))]
t = np.array([float(r["bjd"]) for r in R]); m = np.array([float(r["mag"]) if r["mag"] else np.nan for r in R]); e = np.array([float(r["mag_err"]) if r["mag_err"] else np.nan for r in R])
det = np.array([r["detected"] == "1" for r in R]); grp = np.array([r["camera"] + r["band"] + r["field"] for r in R]); band = np.array([r["band"] for r in R])
ok = det & np.isfinite(m) & (e < 0.05)
out = dict(file=fn.split("/")[-1], n_all=len(R), n_used=int(ok.sum()), bands={b: int((ok & (band == b)).sum()) for b in set(band)}, jd=[round(float(t[ok].min()), 1), round(float(t[ok].max()), 1)])
if P == 0:
    Pc = 0.566788; ph = (t[ok] / Pc) % 1; y = m[ok]; bins = [np.median(y[(ph >= a) & (ph < a + 0.1)]) for a in np.arange(0, 1, 0.1)]
    out["control_RR_Lyr_binned_amplitude_mag"] = round(float(max(bins) - min(bins)), 2); print(out); json.dump(out, open(outp, "w"), indent=1); sys.exit()
f = np.full(len(t), np.nan)
for g in np.unique(grp[ok]):
    s = ok & (grp == g)
    if s.sum() > 20: f[s] = 10 ** (-0.4 * (m[s] - np.median(m[s])))
k = np.isfinite(f); mad = 1.4826 * np.nanmedian(np.abs(f[k] - 1)); k &= np.abs(f - 1) < 5 * mad; t, f, band = t[k], f[k], band[k]
def box(y, T0_, sel):
    ph = ((t[sel] - T0_) / P + 0.5) % 1 - 0.5; it = np.abs(ph * P) < 0.5 * T14
    return float(np.median(y[sel][~it]) - np.mean(y[sel][it])), int(it.sum())
rng = np.random.default_rng(5); out["robust_rms_ppt"] = round(1e3 * mad, 1); out["per_band"] = {}
for b in sorted(set(band)) + ["all"]:
    sel = np.ones(len(t), bool) if b == "all" else band == b
    d, n = box(f, T0, sel); nul = np.array([box(f, T0 + rng.uniform(0.1, 0.9) * P, sel)[0] for _ in range(500)])
    ph = ((t - T0) / P + 0.5) % 1 - 0.5; inj = f - dep_in * (np.abs(ph * P) < 0.5 * T14)
    out["per_band"][b] = dict(n=int(sel.sum()), n_in=n, box_depth_ppt=round(1e3 * d, 2), null_sd_ppt=round(1e3 * float(np.std(nul)), 2), null_p_ge=round(float(np.mean(nul >= d)), 3),
                              injected_recovered_ppt=round(1e3 * box(inj, T0, sel)[0], 2), sigma_below_tess=round((dep_in - d) / float(np.std(nul)), 2))
out["ephemeris"] = dict(P=P, T0=T0, T14_h=T14 * 24, injected_depth_ppt=dep_in * 1e3)
print(json.dumps(out)); json.dump(out, open(outp, "w"), indent=1)
