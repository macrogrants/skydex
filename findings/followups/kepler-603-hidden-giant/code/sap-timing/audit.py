"""Run from repo root with numpy, scipy, astropy and matplotlib."""

from pathlib import Path
import hashlib
from urllib.request import urlopen
import csv
import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
CACHE = Path("k603_cache")
CACHE.mkdir(exist_ok=True)
BASE = "https://stpubdata.s3.amazonaws.com/kepler/public/lightcurves/0067/006786037/"
DATES = """2009166043257 2009259160929 2009350155506 2010078095331 2010174085026
2010265121752 2010355172524 2011073133259 2011177032512 2011271113734 2012004120508
2012088054726 2012179063303 2012277125453 2013011073258 2013098041711 2013131215648"""
quarters = []
for q, stamp in enumerate(DATES.split(), 1):
    path = CACHE / f"kplr006786037-{stamp}_llc.fits"
    if not path.exists():
        with urlopen(BASE + path.name, timeout=60) as response:
            data = response.read()
        assert data.startswith(b"SIMPLE")
        path.write_bytes(data)
    with fits.open(path) as hd:
        h = hd[0].header
        assert h["KEPLERID"] == 6786037 and h["QUARTER"] == q
        tab = hd[1].data
        good = (tab["SAP_QUALITY"] == 0) & np.isfinite(tab["TIME"] + tab["SAP_FLUX"])
        quarters.append((tab["TIME"][good], tab["SAP_FLUX"][good].astype(float)))
        print(
            q, h["DATA_REL"], good.sum(), hashlib.sha256(path.read_bytes()).hexdigest()
        )


# Only linear predictions enter the extraction. Include epochs before and after
# the published list if the mission covers them.
def measure(x, y, degree, ingress):
    def residual(par):
        center, depth = par[:2]
        shape = np.clip((7.3 - abs(x - center)) / ingress, 0, 1)
        return np.polyval(par[2:], x / 24) - depth * shape - y

    start = [0, 3900] + [0] * (degree + 1)
    result = least_squares(residual, start, loss="soft_l1", f_scale=400)
    return result.x[0], result.x[1], residual(result.x)


rows = []
for n in range(-2, 10):
    prediction = 374.350444 + 127.9103390 * n
    t, flux = max(quarters, key=lambda pair: np.sum(abs(pair[0] - prediction) < 1))
    mask = abs(t - prediction) < 1
    x = (t[mask] - prediction) * 24
    print("coverage", n, len(x))
    if len(x) < 65 or min(sum(abs(x - edge) < 2) for edge in [-6, 6]) < 6:
        continue
    y = (flux[mask] / np.median(flux[mask]) - 1) * 1e6
    center, depth, r = measure(x, y, 2, 2)
    # Cyclic residual shifts approximate local correlations but ignore cadence gaps.
    shifts = [measure(x, y - r + np.roll(r, k), 2, 2)[0] for k in range(len(x))]
    rows.append(
        [
            n,
            len(x),
            prediction + center / 24,
            depth,
            center,
            np.std(shifts),
            measure(x, y, 1, 2)[0],
            measure(x, y, 2, 3)[0],
        ]
    )
    print("fit", n, center, depth)

# Comparison only after measuring c.
source = HERE.parents[3] / "code/kepler-603-hidden-giant/transit_times.csv"
with source.open() as stream:
    original = list(csv.DictReader(line for line in stream if not line.startswith("#")))
b = [row for row in original if row["planet"] == "b"]
c = {
    int(row["epoch"]): float(row["tc_bkjd"]) for row in original if row["planet"] == "c"
}
for row in rows:
    row.append((row[2] - c.get(row[0], np.nan)) * 1440)
np.savetxt(
    HERE / "times.csv",
    rows,
    delimiter=",",
    fmt=["%d", "%d", "%.8f", "%.1f"] + ["%.5f"] * 5,
    header="epoch,n,tc_bkjd,depth_ppm,oc_h,shift_sd_h,linear_baseline_h,ingress3_h,delta_parent_min",
    comments="",
)


# Egress only. Compare each exit to a linear prediction with a free
# local slope and free depth, with no points from before predicted center.
def exit_fit(x, y, end, width):
    take = (x >= 0) & (x <= end)
    z = x[take]

    def residual(par):
        mid, depth, intercept, slope = par
        return (
            intercept
            + slope * z
            - depth * np.clip(0.5 + (mid - z) / width, 0, 1)
            - y[take]
        )

    fit = least_squares(residual, [6.3, 3700, 0, 0], loss="soft_l1", f_scale=400)
    return fit.x[0], fit.x[1], len(z)


exits = []
for n, *_ in rows:
    pred = 374.350444 + 127.9103390 * n
    t, flux = max(quarters, key=lambda pair: np.sum(abs(pair[0] - pred) < 1))
    x = (t - pred) * 24
    y = (flux / np.median(flux[(x > 10) & (x < 20)]) - 1) * 1e6
    fits_grid = [
        exit_fit(x, y, end, width) for end in [20, 16, 23] for width in [2, 1.5, 2.5]
    ]
    print(
        n,
        np.round(fits_grid[0], 3),
        np.round([a[0] - (c.get(n, pred) - pred) * 24 for a in fits_grid], 3),
    )
    exits.append([n] + [a[0] for a in fits_grid])

# Calibrate exit midpoint minus transit center using the eight parent times.
assert [r[0] for r in rows] == [-1, 0, 1, 3, 4, 5, 6, 7, 8]
grid = np.array(exits)[:, 1:]
ns = np.array([r[0] for r in rows[1:]])
parent_oc = np.array([(c[n] - 374.350444 - 127.9103390 * n) * 24 for n in ns])
lag = grid[1:] - parent_oc[:, None]
estimate = grid[0] - np.median(lag, axis=0)
loo = np.array(
    [v - np.median(np.delete(lag, i, axis=0), axis=0) for i, v in enumerate(lag)]
)
pred = 374.350444 - 127.9103390
early = pred + estimate[0] / 24
# Holczer et al. (2016), VizieR J/ApJS/225/9/table3, KOI 564.02, N=0
hol = 179.466881 + 67 + 24 / 1440
print(
    "exit",
    early,
    estimate,
    hol,
    (early - hol) * 1440,
    np.median(lag[:, 0]),
    loo[:, 0] * 60,
    np.sqrt(np.mean(loo[:, 0] ** 2)) * 60,
)
np.savetxt(
    HERE / "egress.csv",
    exits,
    delimiter=",",
    fmt="%.6f",
    header="epoch,"
    + ",".join(
        f"exit_h_end{end}_width{w}" for end in [20, 16, 23] for w in [2, 1.5, 2.5]
    ),
    comments="",
)

t = np.array([r[2] for r in rows[1:]])
obs = np.array([r[4] for r in rows[1:]])
b_oc = np.interp(t, [float(v["tc_bkjd"]) for v in b], [float(v["oc_hours"]) for v in b])


def compare(ix):
    def detrend(y):
        return y[ix] - np.polyval(np.polyfit(ns[ix], y[ix], 1), ns[ix])

    x, y = detrend(b_oc), detrend(obs)
    return np.corrcoef(x, y)[0, 1], x @ y / (x @ x)


print("correlations", compare(np.arange(8)), [float(compare(ns != n)[0]) for n in ns])
print("median abs min", np.median(abs(np.array(rows[1:])[:, -1])))
fig, (ax, bx) = plt.subplots(2, 1, figsize=(8, 6), layout="constrained")
te, fe = quarters[1]
x = (te - pred) * 24
sel = abs(x) < 20
ax.scatter(
    x[sel],
    (fe[sel] / np.median(fe[(x > 10) & (x < 20)]) - 1) * 1e3,
    s=13,
    color="#204761",
)
ax.axvspan(-20, 0, color="#eeeae3", zorder=0, label="Excluded from exit fit")
ax.axvline(grid[0, 0], color="#bb4729", label="Fitted exit midpoint")
ax.set(
    xlabel="Hours from linear prediction at BKJD 246.440105",
    ylabel="Relative flux (ppt)",
    xlim=(-20, 20),
)
ax.set_title(
    "Kepler-603 c   /   The baseline shifts across the early transit", loc="left"
)
ax.legend(fontsize=9, loc="lower left")
bx.axhline(0, color=".75", lw=1)
bx.errorbar(
    t,
    60 * obs,
    yerr=60 * np.array(rows[1:])[:, 5],
    fmt="o",
    color="#204761",
    label="SAP refit ± residual-shift SD",
)
bx.scatter(
    t, 60 * parent_oc, marker="x", s=55, color="#bb4729", label="SkyDex times", zorder=4
)
bx.errorbar(
    early,
    estimate[0] * 60,
    yerr=np.sqrt(np.mean(loo[:, 0] ** 2)) * 60,
    fmt="D",
    color="#158174",
    label="Exit only ± calibration RMS",
)
bx.set(xlabel="Transit time (BKJD)", ylabel="Observed − calculated (min)")
bx.set_title("Eight refits recover the timing arc", loc="left")
bx.legend(fontsize=8, loc="upper center", ncol=3)
bx.set_ylim(-60, 85)
fig.savefig(HERE.parents[1] / "assets/sap-timing/timing.png", dpi=130)
