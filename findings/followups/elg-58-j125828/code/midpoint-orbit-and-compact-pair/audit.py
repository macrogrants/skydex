import numpy as np
from pathlib import Path
from scipy.optimize import least_squares, minimize_scalar, brentq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
out = root.parents[1] / "assets" / root.name if root.parent.name == "code" else root
out.mkdir(parents=True, exist_ok=True)


def load(f):
    return np.loadtxt(root / (f + ".csv"), delimiter=",")


blue, red = "#166794", "#b84325"
fig, axs = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
a, b, c, d = axs.flat
from astropy.timeseries import LombScargle

P = 0.29567850
T = 59344.987526
exp, start, sec, t = load("times").T
rv = np.array([-204.72, 87.63, -109.08, 238.31, -122.83])


def orbit(t, v, p):
    x = 2 * np.pi * (t - T) / p
    D = np.c_[
        np.ones(len(t)),
        np.sin(x) * np.sinc(sec / 86400 / p),
        np.cos(x) * np.sinc(sec / 86400 / p),
    ]
    coef = np.linalg.lstsq(D, v, rcond=None)[0]
    return (
        np.hypot(*coef[1:]),
        T - np.arctan2(coef[2], coef[1]) * p / (2 * np.pi),
        np.std(D @ coef - v),
        coef[0],
    )


print("start and midpoint", orbit(start, rv, P), orbit(t, rv, P))
K, Tmid, sig, gamma = orbit(t, rv, P)
E, W, Y, V = load("spectra").T
for lo, hi in [(8100, 8450), (8450, 8800), (8070, 8850)]:
    pairs = []
    mat = []
    for i, ei in enumerate(exp):
        m = (E == ei) & (W > lo) & (W < hi) & (V > 0)
        x, y, q = W[m], Y[m], V[m]
        for j, ej in enumerate(exp[:i]):
            r = (E == ej) & (V > 0)

            def cost(u):
                temp = np.interp(x / (1 + u / 299792.458), W[r], Y[r])
                D = np.c_[temp, temp * (x - x.mean()) / 100, np.ones(len(x))] * np.sqrt(
                    q[:, None]
                )
                z = y * np.sqrt(q)
                return np.sum((z - D @ np.linalg.lstsq(D, z, rcond=None)[0]) ** 2)

            grid = np.arange(-520, 521, 10)
            g = grid[np.argmin(list(map(cost, grid)))]
            pairs.append(
                minimize_scalar(cost, bounds=(g - 12, g + 12), method="bounded").x
            )
            mat.append(np.eye(5)[i] - np.eye(5)[j])
    v = np.linalg.lstsq(mat, pairs, rcond=None)[0]
    print("spectral", lo, hi, (v - v[0]).round(2), orbit(t, v, P))
p = np.linspace(0, 1, 200)
a.scatter(((t - Tmid) / P) % 1, rv, color=blue, label="DESI velocities")
a.scatter(
    ((t - Tmid) / P) % 1,
    v + rv.mean(),
    marker="+",
    color=red,
    label="Relative CCF + mean",
)
a.plot(p, gamma + K * np.sin(2 * np.pi * p), lw=1, color="0.4")
a.set(title="A   Spectroscopic orbit", xlabel="Orbital phase", ylabel="RV (km/s)")
a.legend(fontsize=8)
band, day, mag, se = load("phot").T


def harmonic(j, period=P, epoch=Tmid, block=1):
    m = band == j
    x = day[m]
    y = mag[m] * 1000
    h = 2 * np.pi * (x - epoch) / period
    D = np.c_[x * 0 + 1, np.cos(h), np.sin(h), np.cos(2 * h), np.sin(2 * h)]
    e = se[m]

    def fit(k):
        Q = D[k] / e[k, None]
        return np.linalg.lstsq(Q, y[k] / e[k], rcond=None)[0]

    z = fit(x == x)
    groups = np.floor(x / block)
    jk = np.array([fit(groups != g) for g in np.unique(groups)])
    err = np.std(jk, axis=0) * np.sqrt(len(jk) - 1)
    return z, err


names = ["Gaia G", "ZTF g", "ZTF r", "ZTF i", "TESS 23", "TESS 49"]
vals = []
for j in range(6):
    z, u = harmonic(j)
    old, _ = harmonic(j, epoch=T)
    print(
        names[j],
        sum(band == j),
        "cos1 sin1 cos2 sin2 mmag",
        z[1:].round(2),
        u[1:].round(2),
        "old cos/sin",
        old[3:].round(2),
        "2d SE",
        harmonic(j, block=2)[1][3].round(2),
    )
    vals.append([z[3], u[3]])
    b.errorbar(z[3], 5 - j, xerr=u[3], color=blue, fmt="o")
    b.errorbar(z[4], 5 - j - 0.2, xerr=u[4], color=red, fmt=".")
b.set(
    yticks=np.arange(6),
    yticklabels=names[::-1],
    title="B   Twice-orbital signal by survey",
    xlabel="Cosine (blue) and sine (red), mmag",
)
b.axvline(0, ls=":", color="0.4")
for cut in [slice(1, None), slice(None), slice(1, 4), slice(4, None)]:
    y, e = np.array(vals)[cut].T
    print(cut, "pooled", np.average(y, weights=e**-2), 1 / np.sqrt(sum(e**-2)))
m = band == 0
l = LombScargle(day[m], mag[m], se[m])
ff, pp = l.autopower(minimum_frequency=0.1, maximum_frequency=15, samples_per_peak=20)
print("G peak", ff[pp.argmax()], pp.max(), l.power(2 / P))
phase = ((day[m] - Tmid) / P) % 1
z, u = harmonic(0)
c.scatter(phase, mag[m] * 1000 - z[0], color=blue, s=12)
c.plot(
    p,
    z[1] * np.cos(2 * np.pi * p)
    + z[2] * np.sin(2 * np.pi * p)
    + z[3] * np.cos(4 * np.pi * p)
    + z[4] * np.sin(4 * np.pi * p),
    color=red,
)
c.set_ylim(65, -65)
c.text(
    0.03, 0.94, "One high-error point outside range", transform=c.transAxes, fontsize=8
)
orig = band.copy()
band[m & (abs(mag - np.median(mag[m])) > 0.05)] = -1
print("84-point check", sum(band == 0), harmonic(0))
band[:] = orig
c.set(
    title="C   Gaia G epochs and two harmonics",
    xlabel="Orbital phase",
    ylabel="ΔG (mmag)",
)
m1 = 0.1823
R = 1.9515 - 0.352 * 7.97 + 0.01680 * 7.97**2
f = 1.03615e-7 * P * K**3


def model(i, r):
    m2 = brentq(
        lambda m: m**3 * np.sin(np.radians(i)) ** 3 / (m + m1) ** 2 - f, 0.01, 50
    )
    sep = 215.032 * ((m2 + m1) * (P / 365.25) ** 2) ** (1 / 3)
    A = (
        1.085736
        * 0.15
        * (15 + 0.55)
        * (1 + 0.35)
        / (3 - 0.55)
        * (m2 / m1)
        * (r / sep) ** 3
        * np.sin(np.radians(i)) ** 2
    )
    return m2, A * 1000


print("K f R", K, f, R)
for i in [90, 80, 75, 60, 52, 45]:
    print(i, model(i, R))
ii = np.arange(35, 91)
for fac in [0.9, 1, 1.1]:
    d.plot(ii, [model(i, R * fac)[1] for i in ii], label=f"R = {R * fac:.3f} solar")
d.axhspan(5.2, 7.4, color="0.8", alpha=0.5, label="Parent ±1σ")
d.set(
    title="D   Leading tidal term",
    xlabel="Inclination (degrees)",
    ylabel="Predicted cosine (mmag)",
)
d.legend(fontsize=8)
for tilt in [0, 180]:
    q = m1 / model(90, R)[0]
    limit = (
        P * 24 / (2.8 * (1 + q) ** 0.4 * (1 - 0.3 * tilt / 180)) ** 1.5 * np.sqrt(1 + q)
    )
    print("tilt, max inner hr", tilt, limit)
for hour in [0.5, 1]:
    m = model(90, R)[0] / 2
    sep = 215.032 * ((2 * m) * (hour / (24 * 365.25)) ** 2) ** (1 / 3)
    tg = (
        5
        / 256
        * 299792458.0**5
        * (sep * 6.957e8) ** 4
        / (1.3271244e20**3 * 2 * m**3)
        / 31557600
    )
    print("inner hr, sep, lobe, GW yr", hour, sep, 0.379 * sep, tg)
fig.suptitle("ELG-58   |   Five DESI spectra and six photometric series", weight="bold")
fig.savefig(out / "audit.webp", dpi=120, pil_kwargs={"quality": 86})
for he in (0, 1):
    for g in (8.5, 9):
        l = load("blue")
        rows = l[(l[:, 0] == he) & (l[:, 2] == g)]
        for mx in (6500, 8000):
            m = rows[rows[:, 1] <= mx]
            print("blue residuals", mx, m[np.argmin(np.linalg.norm(m[:, 4:], axis=1))])
for delta in [-0.00000230, 0.00000230]:
    print("Gaia P stress", P + delta, harmonic(0, P + delta)[0])
print("Gaia shifts", [(x, harmonic(0, P, Tmid + x)[0][3]) for x in [-0.001, 0.001]])
