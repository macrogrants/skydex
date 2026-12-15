"""Run from any directory. The output directory must be new or empty.
Use Python 3.12, numpy 2.3.5 and scipy 1.17.0. See the follow-up for additional packages.
"""

import csv
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from scipy.signal import find_peaks

here = Path(__file__).resolve().parent
work = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) > 1
    else Path.cwd() / (here.name + "-results")
)
work.mkdir(exist_ok=True)
if any(work.iterdir()):
    raise SystemExit("Please use a new output directory")
os.chdir(work)


def fetch(name, url):
    with urlopen(url, timeout=120) as stream:
        data = stream.read()
    Path(name).write_bytes(data)


spk = os.environ.get("DE440S")
if spk:
    shutil.copyfile(spk, "de440s.bsp")
else:
    fetch("de440s.bsp", "https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp")
if (
    hashlib.sha256(Path("de440s.bsp").read_bytes()).hexdigest()
    != "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"
):
    raise ValueError("DE440s checksum mismatch")
# SBDB snapshot from https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2012%20YY6&cov=mat&full-prec=true
shutil.copyfile(here / "2012_YY6.json", "2012_YY6.json")

# Run the original integration in an isolated directory using its pinned inputs.
base = here.parents[3] / "code" / "2012-yy6-mars-quasi-satellite"
for module in ["clones.py", "eph.py", "qs_phase.py"]:
    shutil.copyfile(base / module, module)
shutil.copyfile("2012_YY6.json", "sbdb_2012_YY6.json")
os.environ["DE440S"] = str(work / "de440s.bsp")
subprocess.run(
    [sys.executable, "clones.py", "2012 YY6", "M", "200", "1000", "yy6.npz"], check=True
)
subprocess.run([sys.executable, "qs_phase.py", "yy6.npz", "60"], check=True)

z = np.load("yy6.npz")
t = z["t"] + 2000 + (float(z["jd_epoch"]) - 2451545) / 365.25
now = np.argmin(abs(z["t"]))


def turns(s):
    d = np.sign(np.diff(s))
    i = np.flatnonzero(d[1:] * d[:-1] < 0) + 1
    return i[(s[i] < 0) & (d[i - 1] < 0)], i[(s[i] > 0) & (d[i - 1] > 0)]


out = []
for j, p in enumerate(z["PHI"].T):
    bad = np.flatnonzero(abs(p) >= 60)
    l = max([-1, *bad[bad < now]]) + 1
    r = min([len(t), *bad[bad > now]])
    y = p[l:r]
    a = t[l:r]
    assert len(y) > 60
    kernel = np.ones(20) / 20
    padded = np.convolve(y, kernel, "same")
    valid = np.convolve(y, kernel, "valid")
    past, high = turns(padded)
    trimmed, top = turns(valid)

    def prominent(s):
        return [k for k in find_peaks(s, prominence=2)[0] if s[k] > 0]

    out.append(
        [
            j,
            a[0],
            a[-1],
            len(past),
            len(high),
            len(trimmed),
            len(top),
            len(prominent(-valid)),
            len(prominent(valid)),
        ]
    )
    if j == 0:
        print(
            "nominal padded min/year",
            list(zip(a[past], padded[past])),
            "max/year",
            list(zip(a[high], padded[high])),
            "valid minima",
            len(trimmed),
        )
        np.savetxt(
            "yy6_nominal.csv",
            np.c_[a, y, padded, np.r_[np.full(10, np.nan), valid, np.full(9, np.nan)]],
            fmt="%.6f",
            delimiter=",",
            header="year,phi_deg,zero_padded_mean,full_window_mean",
        )
np.savetxt(
    "yy6_replay.csv",
    out,
    fmt=["%d", "%.3f", "%.3f"] + ["%d"] * 6,
    delimiter=",",
    header="index,first_year,last_year,padded_low,padded_high,valid_low,valid_high,prominent_valid_low,prominent_valid_high",
)
q = np.array(out)[1:]
print("sample", len(q))
for k in [3, 5, 7]:
    print(
        k,
        ((q[:, k] > 0) & (q[:, k + 1] > 0)).sum(),
        "both",
        (q[:, k] > 0).sum(),
        "low",
        (q[:, k + 1] > 0).sum(),
        "high",
    )


# External, nominal JPL trajectory at 365-day spacing.
def elements(n):
    p = dict(
        COMMAND=n,
        EPHEM_TYPE="ELEMENTS",
        CENTER="500@10",
        START_TIME="1600-01-01",
        STOP_TIME="2250-01-01",
        STEP_SIZE="365d",
        CSV_FORMAT="YES",
        OUT_UNITS="AU-D",
    )
    return "https://ssd.jpl.nasa.gov/api/horizons.api?format=text&" + urlencode(
        {k: "'" + str(v) + "'" for k, v in p.items()}
    )


for k, n in [("yy6s", "DES=2012 YY6;"), ("marss", "4")]:
    fetch(k + ".txt", elements(n))


def horizon(n):
    txt = Path(n + ".txt").read_text()
    return list(
        csv.reader(txt.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines())
    )


def yy6():
    def longitude(k):
        rows = horizon(k)
        return np.array(
            [[float(r[0]), sum(float(r[i]) for i in (5, 6, 9))] for r in rows]
        ).T

    jd, u = longitude("yy6s")
    jd2, v = longitude("marss")
    assert np.all(jd == jd2)
    yr = 2000 + (jd - 2451545) / 365.25
    a = (u - v + 180) % 360 - 180
    np.savetxt(
        "horizons_YY6.csv",
        np.c_[yr, a],
        fmt="%.5f",
        delimiter=",",
        header="Year,phi_deg",
    )
    print("Horizons", len(a), yr[a.argmax()], a.max(), yr[np.where(a < -60)[0][0]])
    for f in ["horizons_YY6.csv"]:
        d = np.loadtxt(f, delimiter=",")
        yr = d[:, 0]
        w = round(10 / np.median(np.diff(yr)))
        res = []
        for j, x in enumerate(d[:, 1:].T):
            now = np.argmin(abs(yr - 2026.95))
            lim = np.flatnonzero(abs(x) >= 60)
            l = max([-1, *lim[lim < now]]) + 1
            r = min([len(x), *lim[lim > now]])
            y = x[l:r]
            t = yr[l:r]

            def count(s):
                return (
                    np.where((np.diff(np.sign(np.diff(s))) > 0) & (s[1:-1] < 0))[0] + 1
                )

            pad = np.convolve(y, np.ones(w) / w, "same")
            valid = np.convolve(y, np.ones(w) / w, "valid")
            i = count(pad)
            if j == 0:
                print(
                    f,
                    "window",
                    w,
                    "negative minima",
                    list(zip(t[i].tolist(), pad[i].tolist())),
                    "valid",
                    len(count(valid)),
                    "prominence 2 deg",
                    len(find_peaks(-valid, prominence=2)[0]),
                )
            res.append(
                [
                    j,
                    t[0],
                    t[-1],
                    len(i),
                    len(count(valid)),
                    len(find_peaks(-valid, prominence=2)[0]),
                    len(find_peaks(valid, prominence=2)[0]),
                ]
            )


yy6()
