"""Recompute every radio number in the follow-up from the attached tables. Needs numpy, scipy and astropy."""
import csv, json, os
import numpy as np
from astropy.cosmology import Planck18 as cosmo
from scipy.optimize import curve_fit

HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda n: list(csv.DictReader(open(os.path.join(HERE, n))))
out = {}

# 1. Change between 16 and 18 February 2026
two = read("two_day_sources.csv")
f = lambda r, k: float(r[k])
t = two[0]
ratio = f(t, "flux_18feb_mJy") / f(t, "flux_16feb_mJy")
err = ratio * np.hypot(f(t, "rms_16feb_mJy") / f(t, "flux_16feb_mJy"), f(t, "rms_18feb_mJy") / f(t, "flux_18feb_mJy"))
fld = [r for r in two[1:] if f(r, "flux_16feb_mJy") > 1]
q = np.array([f(r, "flux_18feb_mJy") / f(r, "flux_16feb_mJy") for r in fld])
e = q * np.array([np.hypot(f(r, "rms_16feb_mJy") / f(r, "flux_16feb_mJy"), f(r, "rms_18feb_mJy") / f(r, "flux_18feb_mJy")) for r in fld])
X = np.c_[np.ones(len(fld)), [f(r, "dx_arcmin") for r in fld], [f(r, "dy_arcmin") for r in fld]]
w = 1 / np.hypot(e, 0.02)
p = np.linalg.lstsq(X * w[:, None], q * w, rcond=None)[0]
scatter = (q - X @ p).std(ddof=3)
bright = np.array([f(r, "flux_16feb_mJy") > 3 for r in fld])
out["two_day"] = dict(target_ratio=ratio, noise_err=err, field_ratio_at_target=p[0], excess=ratio / p[0] - 1, n_field=len(fld),
                      field_scatter=scatter, sigma=(ratio / p[0] - 1) / np.hypot(scatter, err),
                      bright_field_range=[q[bright].min(), q[bright].max()], n_bright=int(bright.sum()),
                      neighbor_ratio=next(f(r, "flux_18feb_mJy") / f(r, "flux_16feb_mJy") for r in two if r["source"] == "neighbor"))

# 2. Change since 2024, with each image scaled to the same field sources
rad = read("radio_flux.csv")
def mean(sbs):
    v = np.array([[f(r, "flux_scaled_mJy"), f(r, "flux_scaled_err_mJy")] for r in rad if r["sbid"] in sbs])
    w = v[:, 1] ** -2.0
    return (w * v[:, 0]).sum() / w.sum(), w.sum() ** -0.5
for lab, a, b in (("0.94GHz", ("SB56735", "SB56736"), ("SB82309", "SB82358")), ("1.37GHz", ("SB67626", "SB67725"), ("SB82905",))):
    A, B = mean(a), mean(b)
    v = [f(r, "flux_scaled_mJy") for r in rad if r["sbid"] in b]
    out[f"since_2024_{lab}"] = dict(mean_2024=A[0], err_2024=A[1], values_2026=v, ratios=[x / A[0] for x in v], ratio_err=A[1] / A[0])
pre = mean(("SB21675", "SB21850"))
out["jan_2021_1.37GHz"] = dict(flux=pre[0], err=pre[1], upper_3sigma=max(pre[0], 0) + 3 * pre[1])

# 3. Spectrum across the 0.94 GHz band
nb = np.array([[f(r, "freq_MHz"), float(r["neighbor_mJy"]), f(r, "rms_mJy")] for r in rad if r["neighbor_mJy"] != "nan"])
W = 1 / np.hypot(nb[:, 2] / nb[:, 1], 0.07) ** 2
X = np.c_[np.ones(len(nb)), np.log(nb[:, 0] / 943.5)]
cov = np.linalg.inv((X * W[:, None]).T @ X)
out["neighbor_slope_other_images"] = [(cov @ ((X * W[:, None]).T @ np.log(nb[:, 1])))[1], cov[1, 1] ** 0.5]
def selfabs(x, a, v1, p=3.0):
    y = x / v1
    return a * y**2.5 * (1 - np.exp(-y ** (-(p + 4) / 2)))
def freefree(x, a, v1):
    return a * (x / 943.5) ** -0.7 * np.exp(-((x / v1) ** -2.1))
band = read("band_flux.csv")
grid = np.geomspace(400, 8000, 6000)
for sb in ("SB82309", "SB82358"):
    d = {s: np.array([[float(r["freq_MHz"]), float(r["flux_mJy"]), float(r["err_mJy"])] for r in band if r["sbid"] == sb and r["source"] == s]) for s in ("target", "neighbor")}
    o = {}
    for s, a in d.items():
        c, cv = curve_fit(lambda x, A, g: A * (x / 943.5) ** g, a[:, 0], a[:, 1], p0=(5, 0), sigma=np.hypot(a[:, 2], 0.01 * a[:, 1]), absolute_sigma=True)
        o[f"{s}_slope"] = [c[1], cv[1, 1] ** 0.5]
    a = d["target"]
    s = np.hypot(a[:, 2], 0.01 * a[:, 1])
    for nm, fn, p0 in (("self_absorption", selfabs, (6, 1000)), ("free_free", freefree, (8, 600))):
        c, cv = curve_fit(fn, a[:, 0], a[:, 1], p0=p0, sigma=s, absolute_sigma=True, maxfev=20000)
        m = fn(grid, *c)
        o[nm] = dict(chi2=(((a[:, 1] - fn(a[:, 0], *c)) / s) ** 2).sum(), dof=len(a) - 2, peak_mJy=m.max(), peak_MHz=grid[m.argmax()],
                     at_1367=fn(1367.5, *c), params=list(c))
    out[sb] = o
A, B = ([float(r["flux_mJy"]) for r in band if r["sbid"] == sb and r["source"] == "target"] for sb in ("SB82309", "SB82358"))
out["sub_band_ratio_range"] = [min(np.divide(B, A)), max(np.divide(B, A))]

# 4. Size from the self-absorption peak (Chevalier 1998, equipartition, p = 3, filling factor 0.5)
days = 61089 - 59270
for z in (0.05, 0.1, 0.15):
    DL, DA = cosmo.luminosity_distance(z).value, cosmo.angular_diameter_distance(z).value * 3.0857e24
    r = []
    for sb in ("SB82309", "SB82358"):
        S, v = out[sb]["self_absorption"]["peak_mJy"] / 1e3, out[sb]["self_absorption"]["peak_MHz"] / 1e3
        R = 8.8e15 * S ** (9 / 19) * DL ** (18 / 19) * (v / 5) ** -1 / (1 + z) ** (1 + 9 / 19)
        r.append(dict(radius_cm=R, diameter_mas=2 * R / DA * 206264806, mean_speed_c=R / (days * 86400 / (1 + z) * 2.998e10)))
    L = 5.1e-26 * 4 * np.pi * (DL * 3.0857e24) ** 2 / (1 + z)
    var = 0.17 * 5.1e-26 * (2.998e10 / 0.9435e9) ** 2 / (2 * 1.381e-16) * (1 + z) / (np.pi * (2.026 * 86400 / (1 + z) * 2.998e10 / DA) ** 2)
    out[f"z={z}"] = dict(size=r, L_0p94GHz=L, brightness_temperature_if_intrinsic_K=var)

# 5. Interstellar scintillation. NE2001 toward l = 276.61, b = +33.01 gives a transition frequency of 11.1 GHz,
#    1.08 mas (FWHM) of broadening at 1 GHz and an effective screen distance of 1.0 kpc.
nu, nu_t, fwhm, screen_kpc, dt = 0.9435, 11.12, 1.075, 0.995, 2.026
m = (nu / nu_t) ** (17 / 30)
theta = fwhm * nu ** -2.2
sc = dict(modulation_point_source=m, broadening_fwhm_mas=theta, two_day_rms={})
for v in (30, 50, 100):
    for lab, th in (("fwhm", theta), ("sigma", theta / 2.355)):
        T = th * screen_kpc * 1.496e8 / v / 86400
        sc["two_day_rms"][f"v={v} km/s, scale={lab}"] = dict(timescale_days=T, rms_change=m * np.sqrt(2 * (1 - np.exp(-((dt / T) ** 2)))))
# Chance that a constant source with this modulation shows the observed rises
rng = np.random.default_rng(1)
n = 400000
def draw(k, size):
    s2 = np.log(1 + m**2)
    return np.exp(rng.normal(-s2 / 2, np.sqrt(s2), (size, k)))
obs24, e24 = out["since_2024_0.94GHz"]["mean_2024"], out["since_2024_0.94GHz"]["err_2024"]
r22 = next(r for r in rad if r["sbid"] == "SB38950")
slope = 1.4
s22, e22 = (f(r22, k) * (943.5 / 887.5) ** slope for k in ("flux_scaled_mJy", "flux_scaled_err_mJy"))
fl = next(r for r in rad if r["sbid"] == "SB82927")
mar = f(fl, "flux_scaled_mJy") * (943.5 / 855.5) ** slope
feb = np.mean(out["since_2024_0.94GHz"]["values_2026"])
g = draw(2, n)
sc["flux_at_943MHz"] = {"2022": s22, "2024": obs24, "2026 Feb": feb, "2026 Mar": mar}
sc["chance_2024_to_2026Feb"] = float(np.mean(g[:, 1] / (g[:, 0] + rng.normal(0, e24 / obs24, n)) >= feb / obs24))
sc["chance_2022_to_2026Feb"] = float(np.mean(g[:, 1] / (g[:, 0] + rng.normal(0, e22 / s22, n)) >= feb / s22))
g = draw(3, n)
t = np.array([2022.26, 2024.01, 2026.13])
y = np.log(np.array([s22, obs24, feb]))
noise = np.array([e22 / s22, e24 / obs24, 0.02])
sim = np.log(g) + rng.normal(0, 1, (n, 3)) * noise
tt = t - t.mean()
sc["chance_of_trend_2022_2024_2026"] = float(np.mean(sim @ tt >= y @ tt))
out["scintillation"] = sc

# 6. Other flares in the ATLAS record, in 20-day bins
opt = [r for r in read("optical_nightly.csv") if r["survey"] == "ATLAS"]
peak = {"c": 80.0, "o": 92.0}
fl = dict(bins=0, bins_sensitive_to_half_peak=0, bins_above_4sigma=0)
for b in "co":
    a = np.array([[float(r["mjd"]), float(r["flux_uJy"]), float(r["err_uJy"])] for r in opt if r["band"] == b and not 59262 < float(r["mjd"]) < 59380])
    k = np.floor(a[:, 0] / 20)
    for u in np.unique(k):
        j = k == u
        if j.sum() > 1:
            w = a[j, 2] ** -2
            v, e = (w * a[j, 1]).sum() / w.sum(), w.sum() ** -0.5
            fl["bins"] += 1
            fl["bins_sensitive_to_half_peak"] += int(4 * e < peak[b] / 2)
            fl["bins_above_4sigma"] += int(v > 4 * e)
fl["mjd_range"] = [min(float(r["mjd"]) for r in opt), max(float(r["mjd"]) for r in opt)]
out["atlas_other_flares"] = fl

clean = lambda o: {k: clean(v) for k, v in o.items()} if isinstance(o, dict) else [clean(v) for v in o] if isinstance(o, list) else (round(o, 1) if 5e4 < o < 7e4 else float(f"{o:.4g}")) if isinstance(o, float) else o
out = clean(json.loads(json.dumps(out, default=float)))
json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
