"""How much of HSC 44261340's January 2004 light was left in April 2011?

Run:  uv run --with numpy --with scipy python measure.py            (add --with matplotlib and --figure OUT.png for the figure)

Each April 2011 image is fitted with a VLT Ks image convolved with a flexible kernel plus a sloping background.
The kernel absorbs differences in seeing and filter. The target (radius 1.4 arcsec) is left out of the fit.
The lost light is the target in the 2004 VLT image minus the 2013 VLT image, put through the same kernel.
A light fraction of 1 means that all of the light lost by 2013 was still there in April 2011, and 0 means none was.
The noise is the scatter of the same measurement at random positions 2.5 to 14 arcsec away.
Reads only the CSV tables beside this file. Writes results.csv.
"""
import argparse, csv
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
PX, C = 0.2, 120
yy, xx = np.mgrid[:241, :241]
R = np.hypot(xx - C, yy - C) * PX
FIT, NULL, RAP = 20.0, 14.0, 0.5
# The J fit assumes equal J and Ks flux densities. Published January 2004 values are 12.6 and 12.5 uJy, or 3.59 and 9.0 uJy.
J_TO_KS = {"both, J 12.6 uJy": 1.0, "both, J 3.6 uJy": 3.59 / 9.0}
rng = np.random.default_rng(11)
load = lambda n: np.genfromtxt(HERE / n, delimiter=",")
t04, t13 = load("ks2004.csv"), load("ks2013.csv")
STAR = np.where(R < 0.7, t04 - t13, 0)
KERNEL = []
ky, kx = np.mgrid[-12:13, -12:13]
for s, order in ((1.0, 2), (2.0, 2), (3.5, 1)):
    for a in range(order + 1):
        for b in range(order + 1 - a):
            k = np.exp(-(kx**2 + ky**2) / 2 / s**2) * kx**a * ky**b
            KERNEL.append(k / abs(k).sum())
g = np.linspace(-2.6, 2.6, 61) / PX
DX, DY = np.meshgrid(g, g)
RAD = np.hypot(DX, DY) * PX


def aperture(img, pos):
    """Sum within 0.5 arcsec minus the median of a 1.4 to 2.6 arcsec ring, on a fine sub-pixel grid."""
    pos = np.atleast_2d(pos)
    v = map_coordinates(np.nan_to_num(img), [pos[:, 1, None, None] + DY, pos[:, 0, None, None] + DX], order=1)
    ring = np.median(v[:, (RAD > 1.4) & (RAD < 2.6)], 1)
    return (v[:, RAD <= RAP].mean(1) - ring) * np.pi * (RAP / PX) ** 2


def fit(data, template):
    M = np.array([fftconvolve(template, k, "same").ravel() for k in KERNEL] + [np.ones(data.size), (xx - C).ravel() / C, (yy - C).ravel() / C]).T
    D = np.nan_to_num(data).ravel()
    base = (np.isfinite(data) & (R < FIT) & (R > 1.4)).ravel()
    w = base
    for _ in range(5):
        co = np.linalg.lstsq(M[w], D[w], rcond=None)[0]
        r = D - M @ co
        w = base & (abs(r) < 5 * 1.4826 * np.median(abs(r[w])))
    star = sum(c * fftconvolve(STAR, k, "same") for c, k in zip(co, KERNEL))
    return (M @ co).reshape(data.shape), np.where(np.isfinite(data), r.reshape(data.shape), np.nan), star


def measure(data, template, present):
    model, res, star = fit(data, template)
    P = rng.uniform(C - 70, C + 70, (8000, 2))
    q = np.hypot(*(P - C).T) * PX
    P = P[(q > 2.5) & (q < NULL)]
    gap = fftconvolve((~np.isfinite(res)).astype(float), np.hypot(*np.mgrid[-13:14, -13:14]) <= 13, "same") > 0.5
    P = P[~gap[np.rint(P[:, 1]).astype(int), np.rint(P[:, 0]).astype(int)]]
    S = aperture(star, [C, C])[0]
    out = {"aperture": (aperture(res, [C, C])[0] / S, aperture(res, P) / S)}
    n = 7
    T = star[C - n:C + n + 1, C - n:C + n + 1]
    T = np.where(R[C - n:C + n + 1, C - n:C + n + 1] <= 1.2, T - T[R[C - n:C + n + 1, C - n:C + n + 1] <= 1.2].mean(), 0)
    m = fftconvolve(np.nan_to_num(res), T[::-1, ::-1], "same") / np.sum(T * T)
    i = np.rint(P).astype(int)
    out["profile"] = (m[C, C], m[i[:, 1], i[:, 0]])
    return {k: (v + present, e) for k, (v, e) in out.items()}, model, res, star


def steady_stars():
    """Isolated stars within 20 arcsec with similar Ks brightness in 2004 and 2013, 0.6 to 5 times the lost light."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    z = gaussian_filter(t04, 1.2)
    y, x = np.where((z == maximum_filter(z, 7)) & (z > 5 * 1.4826 * np.median(abs(z - np.median(z)))) & (R < 20) & (R > 2.5))
    P = np.c_[x, y].astype(float)
    d = np.hypot(*(P[:, None] - P[None]).transpose(2, 0, 1)) + 99 * np.eye(len(P))
    P = P[d.min(1) * PX > 1.2]
    a, b, s = aperture(t04, P), aperture(t13, P), aperture(STAR, [C, C])[0]
    return P[(a > 0.6 * s) & (a < 5 * s) & (b > 0.5 * a) & (b < 2 * a)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure")
    args = ap.parse_args()
    data = {"Ks and 2.168 um": load("ks2011.csv"), "J": load("j2011.csv")}
    rows, keep, view = [], {}, {}
    print("How much of the light lost by 2013 was still there on 14-16 April 2011 (1 = all, 0 = none)\n")
    for tname, template, present in (("2013", t13, 0), ("2004", t04, 1)):
        for band, d in data.items():
            res, *rest = measure(d, template, present)
            view[(tname, band)] = rest
            for how, (f, e) in res.items():
                keep[(tname, how, band)] = (f, e.std())
                faint = np.mean(1 + e <= f)
                rows.append((band, tname, how, f, e.std(), (1 - f) / e.std(), 100 * faint, len(e)))
        for label, ratio in J_TO_KS.items():
            for how in ("aperture", "profile"):
                fj, sj = keep[(tname, how, "J")]
                v = [keep[(tname, how, "Ks and 2.168 um")], ((fj - present) / ratio + present, sj / ratio)]
                w = np.array([1 / s**2 for _, s in v])
                f, s = float(np.sum(w * [x for x, _ in v]) / w.sum()), float(w.sum() ** -0.5)
                rows.append((label, tname, how, f, s, (1 - f) / s, None, None))
    with open(HERE / "results.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["band", "vlt_template", "method", "light_fraction", "noise", "sigma_below_full", "percent_of_artificial_stars_as_faint", "positions"])
        for r in rows:
            w.writerow([*r[:3], *(f"{x:.2f}" for x in r[3:6]), "" if r[6] is None else f"{r[6]:.2f}", r[7] or ""])
            print("%-16s template %s  %-9s %+.2f +- %.2f   full star %.1f sigma away%s" % (*r[:6], "" if r[6] is None else "   %.2f%% of artificial stars this faint" % r[6]))
    P = steady_stars()
    print("\nSteady comparison stars, measured over expected light")
    for band in data:
        model, res, _ = view[("2013", band)]
        ok = np.array([np.isfinite(res[int(y) - 13:int(y) + 14, int(x) - 13:int(x) + 14]).all() for x, y in P])
        q = aperture(model + np.nan_to_num(res), P[ok]) / aperture(model, P[ok])
        boot = np.std([np.median(rng.choice(q, len(q))) for _ in range(2000)])
        print("%-16s %d stars, median %.2f +- %.2f" % (band, ok.sum(), np.median(q), boot))
    if args.figure:
        figure(args.figure, data, view)


def figure(path, data, view):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = data["Ks and 2.168 um"]
    m13, _, star = view[("2013", "Ks and 2.168 um")]
    m04 = view[("2004", "Ks and 2.168 um")][0]
    H = 30
    c = slice(C - H, C + H + 1)
    ext = [-H * PX, H * PX, -H * PX, H * PX]
    lo, hi = np.nanpercentile(ks[c, c], [4, 99.3])
    fig, ax = plt.subplots(1, 4, figsize=(14, 4.1), facecolor="#0b0d12")
    for a, (img, t1, t2) in zip(ax, ((m04, "January 2004", "VLT, blurred to match"), (ks, "April 2011", "CTIO 4 m, as observed"),
                                     (ks + star, "April 2011 test", "2004 star added to the image"), (m13, "January 2013", "VLT, blurred to match"))):
        a.imshow(img[c, c], origin="lower", cmap="gray", vmin=lo, vmax=hi, extent=ext, interpolation="nearest")
        a.invert_xaxis()
        a.axis("off")
        a.plot([0.8, 1.9], [0, 0], color="#f5b63f", lw=2.4)
        a.plot([0, 0], [0.8, 1.9], color="#f5b63f", lw=2.4)
        a.set_title(t1, color="white", fontsize=15, pad=24)
        a.text(0.5, 1.025, t2, color="#b9c0cc", fontsize=11.5, ha="center", transform=a.transAxes)
    ax[0].plot([5.2, 3.2], [-5.3, -5.3], color="white", lw=2.4)
    ax[0].text(4.2, -5.0, "2\u2033", color="white", ha="center", va="bottom", fontsize=12)
    fig.subplots_adjust(left=0.008, right=0.992, bottom=0.02, top=0.84, wspace=0.03)
    fig.savefig(path, dpi=110, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    main()
