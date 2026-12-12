"""Verify the fixed ZTF ephemeris and refit the TESS eclipse times. Python 3 + NumPy."""
import json
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
data = json.loads((root / "events.json").read_text())
z = np.genfromtxt(root / "ztf.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
assert len(z) == len(np.unique(z["expid"])) == 1906
period, epoch = 3.99549105, 2459726.8975685
time = z["hjd_minus_2450000"] + 2450000
phase = ((time - epoch) / period + .25) % 1 - .25
mag = z["mag_minus_18"] + 18
quiet = (abs(phase) > .03) & (abs(phase - .5) > .03)
core = abs(phase) < .002
base = np.empty_like(mag)
for oid in np.unique(z["oid"]):
    use = z["oid"] == oid
    base[use] = np.median(mag[quiet & use])
print("ZTF input counts and SHA256", data["ztf_inputs"])
print("Span (days)", np.ptp(time))
for band in "rg":
    b = z["band"] == band
    low, high = mag[core & b], mag[quiet & b]
    print(band, b.sum(), "quiet", len(high), high.mean(), high.std(ddof=1),
          "core", len(low), low.mean(), "+/-", low.std(ddof=1)/np.sqrt(len(low)),
          "fractional loss", 1-10**(-.4*(low.mean()-high.mean())))
    w = 1/z["magerr"][b]**2
    delta = (mag-base)[b]

    def depth(center):
        hours = np.abs((phase[b]-center+.5) % 1-.5)*period*24
        x = np.clip((1.37-hours)/(1.37-.15), 0, 1)
        return (w*x*delta).sum()/(w*x*x).sum(), 1/np.sqrt((w*x*x).sum())

    secondary, err = depth(.5)
    ctrl = np.array([depth(i/100)[0] for i in range(8, 93, 2) if abs(i-50)>5])
    print("Secondary depth (mag)", secondary, "+/-", err,
          "controls >= depth", (ctrl >= secondary).sum(), "of", len(ctrl), "max", ctrl.max())

# Plot medians using narrower phase intervals around each minimum.
r = z["band"] == "r"
flux = 10**(-.4*(mag-base))
bins = {}
for x, y in zip(phase[r], flux[r]):
    width = .004 if min(abs(x), abs(x-.5)) < .02 else .02
    bins.setdefault((width, int(np.floor(x/width))), []).append((x, y))
points = sorted([[round(float(u), 6) for u in np.median(v, axis=0)] for v in bins.values()])
print("Plot", json.dumps(points))
for part in np.array_split(np.flatnonzero(r)[np.argsort(time[r])], 2):
    ix = part[abs(phase[part]) < .01]
    print("Time split: r points inside +/-0.01", len(ix), "median flux", np.median(flux[ix]))
# Post-selection check only. Shuffle within ZTF series at the fixed period.
rng = np.random.default_rng(118893274)
groups = [np.flatnonzero(z["oid"] == oid) for oid in np.unique(z["oid"][r])]
inside = r & (abs(phase) < .01)
target = flux[inside].mean()
hits = 0
for _ in range(1000):
    test = np.concatenate([rng.permutation(flux[g])[inside[g]] for g in groups])
    hits += test.mean() <= target
print("r mean flux", target, "as deep in", hits, "of 1000 shuffles")

# How closely do the same faint measurements align at the Gaia rotation period?
faint = r & (mag-base > .3)
for trial in (period, 2.1559841357557525):
    ph = (time[faint]/trial) % 1
    most = max(np.sum((ph-start) % 1 < .03) for start in ph)
    print(trial, "most r points >0.3 mag faint in any 0.03-cycle window", most, "of", len(ph))

# Independent timing slope with cycle assignments and shape taken from ZTF.
rows = data["primary_timings"]
n, pred, offset, error = np.array([[a[k] for k in ("n","pred","off_min","err_min")] for a in rows]).T
assert np.allclose(pred, epoch-2457000+69.184/86400+n*period, rtol=0, atol=1e-8)
fit, cov = np.polyfit(n, pred+offset/1440, 1, w=1/error, cov=True)
print("TESS period (d)", fit[0], "+/-", np.sqrt(cov[0,0]), "N", len(n),
      "weighted offset (min)", np.average(offset, weights=1/error**2))
for kind in ("primary", "secondary"):
    events = [a for a in data["tess_events"] if a["kind"] == kind]
    loss = [a["loss"] for a in events if a["loss"] is not None]
    print(kind, len(loss), "of", len(events), "median and range (e-/s)",
          np.median(loss), min(loss), max(loss))
    diff = data["diff"]
    for star in ("target", "neighbor"):
        print(star, "offset (px)", np.linalg.norm(np.subtract(diff[kind]["centroid"], diff[star])))
control = [x[2] for x in data["tess_controls"]]
print("TESS controls", len(control), "median (e-/s)", np.median(control))
