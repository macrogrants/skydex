"""Run from any directory. The output directory must be new or empty.
Use Python 3.12, numpy 2.3.5 and scipy 1.17.0. See the follow-up for additional packages.
"""

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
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
fetch("gm.tpc", "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc")
# SBDB snapshot from https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2026%20RF64&cov=mat&full-prec=true
shutil.copyfile(here / "2026_RF64.json", "2026_RF64.json")
# SBDB snapshot from https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=5261&cov=mat&full-prec=true
shutil.copyfile(here / "5261.json", "5261.json")
"""Independent Newtonian cross-checks. AU, day, J2000 ecliptic."""
import re

import rebound
from jplephem.spk import SPK
from scipy.ndimage import uniform_filter1d

AU = 149597870.7
gm = {
    int(i): float(m.replace("D", "E"))
    for i, m in re.findall(
        r"BODY(\d+)_GM\s*=\s*\(\s*([\d.+ED-]+)", Path("gm.tpc").read_text()
    )
}
K = SPK.open("de440s.bsp")
eps = np.deg2rad(84381.448 / 3600)
R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])


def state(b, t):
    s = np.array(K[0, b if b < 100 else 3].compute_and_differentiate(t))
    if b > 100:
        s += np.array(K[3, b].compute_and_differentiate(t))
    return s @ R.T / AU


def build(t, bodies, off=()):
    s = rebound.Simulation()
    s.G = 86400**2 / AU**3
    for b in bodies:
        (x, y, z), (u, v, w) = state(b, t)
        s.add(m=0 if b in off else gm[b], x=x, y=y, z=z, vx=u, vy=v, vz=w)
    s.N_active = len(bodies)
    return s


def add(s, e, q, tp, node, peri, i, t):
    a = q / (1 - e)
    s.add(
        primary=s.particles[0],
        a=a,
        e=e,
        inc=np.deg2rad(i),
        Omega=np.deg2rad(node),
        omega=np.deg2rad(peri),
        M=(t - tp) * np.sqrt(s.G * gm[10] / a**3),
    )


def draws(n, k):
    d = json.load(open(n + ".json"))["orbit"]["covariance"]
    assert d["labels"][:6] == ["e", "q", "tp", "node", "peri", "i"]
    vals = {
        el["label"]: float(el["value"])
        for el in d.get("elements", json.load(open(n + ".json"))["orbit"]["elements"])
    }
    x = np.array([vals[l] for l in d["labels"][:6]])
    L = np.linalg.cholesky(np.array(d["data"], float)[:6, :6])
    return float(d["epoch"]), np.vstack(
        [x, x + np.random.default_rng(15122026).normal(size=(k, 6)) @ L.T]
    )


def check(n, k, off=False, dt=0):
    earth = n in ("469219", "2025_XN6")
    trojan = n in ("5261", "2026_RF64")
    bodies = (
        [10, 1, 2, 399, 301, 4, 5, 6, 7, 8, 9]
        if earth
        else [10, 1, 2, 3, 4, 5, 6, 7, 8]
    )
    t, xx = draws(n, k)
    s = build(t, bodies, ([399, 301] if earth else [4]) if off else [])
    for row in xx:
        add(s, *row, t)
    if dt:
        s.integrator = "whfast"
        s.dt = dt
    year = 2000 + (t - 2451545) / 365.25
    lo, hi, h = (
        (-3000, 3000, 5) if trojan else ((0, 280, 0.2) if earth else (-650, 350, 0.5))
    )
    rows = []
    for side, end in [(-1, lo), (1, hi)]:
        z = s.copy()
        for j in range(int(abs(end) / h) + 1):
            if j == 0 and side == -1:
                continue
            z.integrate(side * j * h * 365.25, exact_finish_time=int(not dt))
            p = z.particles
            if earth:
                ref = (
                    z.com(first=3, last=5)
                    if not off
                    else rebound.Particle(
                        x=(p[3].x * gm[399] + p[4].x * gm[301]) / gm[3],
                        y=(p[3].y * gm[399] + p[4].y * gm[301]) / gm[3],
                        z=(p[3].z * gm[399] + p[4].z * gm[301]) / gm[3],
                        vx=(p[3].vx * gm[399] + p[4].vx * gm[301]) / gm[3],
                        vy=(p[3].vy * gm[399] + p[4].vy * gm[301]) / gm[3],
                        vz=(p[3].vz * gm[399] + p[4].vz * gm[301]) / gm[3],
                    )
                )
            else:
                ref = p[4]
            lam = ref.orbit(primary=p[0], G=z.G).l
            ang = [
                (np.rad2deg(p[i].orbit(primary=p[0]).l - lam) + 180) % 360 - 180
                for i in range(len(bodies), z.N)
            ]
            rows.append([year + z.t / 365.25, *ang])
    data = np.array(sorted(rows))
    label = n + ("_off" if off else "_on") + str(dt)
    np.savetxt(
        label + ".csv",
        data,
        fmt="%.6f",
        delimiter=",",
        header="year,nominal" + "".join(",draw" + str(i + 1) for i in range(k)),
    )
    report(label, data, h, trojan, earth)


def report(label, data, h, trojan, earth):
    yrs = data[:, 0]
    now = np.argmin(abs(yrs - 2026.95))
    for bound in [180] if trojan else [50, 60, 75, 90]:
        passed = []
        for col, x in enumerate(data[:, 1:].T):
            ok = (x < 0) if trojan else (abs(x) < bound)
            a = np.flatnonzero(~ok[: now + 1])
            b = np.flatnonzero(~ok[now:])
            left = a[-1] + 1 if len(a) else 0
            right = now + b[0] if len(b) else len(x)
            y = x[left:right]
            years = yrs[left:right]
            sm = (
                uniform_filter1d(
                    y,
                    round((150 if trojan else 1 if earth else 10) / h),
                    mode="nearest",
                )
                if len(y)
                else y
            )
            peaks = find_peaks(sm, prominence=3 if trojan else 2)[0]
            dips = find_peaks(-sm, prominence=3 if trojan else 2)[0]
            use = np.sort(np.r_[peaks, dips])
            valid = (
                (len(use) >= 4 and np.median(np.diff(years[use])) >= 450)
                if trojan
                else (np.any(sm[peaks] > 0) and np.any(sm[dips] < 0))
            )
            passed.append(int(valid))
            if col == 0:
                print(
                    label,
                    bound,
                    "nom",
                    valid,
                    "now",
                    x[now],
                    "span",
                    years[:1],
                    years[-1:],
                    "turns",
                    list(zip(years[use].round(1).tolist(), sm[use].round(2).tolist())),
                    flush=True,
                )
        with open(label + "_flags.csv", "a") as f:
            if f.tell() == 0:
                print(
                    "angle_limit,nominal,"
                    + ",".join("draw" + str(i) for i in range(1, len(passed))),
                    file=f,
                )
            print(bound, *passed, sep=",", file=f)
        print("draws", sum(passed[1:]), "/", len(passed) - 1, flush=True)


for off in [False, True]:
    check("2026_RF64", 32, off, 3)
check("5261", 0, False, 3)
check("5261", 0, True, 3)
