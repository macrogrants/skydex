"""Run from any directory. The output directory must be new or empty.
Use Python 3.12, numpy 2.3.5 and scipy 1.17.0. See the follow-up for additional packages.
"""

import hashlib
import json
import os
import shutil
import subprocess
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
# SBDB snapshot from https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2025%20NZ546&cov=mat&full-prec=true
shutil.copyfile(here / "2025_NZ546.json", "2025_NZ546.json")
"""Independent Newtonian cross-checks. AU, day, J2000 ecliptic."""
import re

import rebound
from jplephem.spk import SPK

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


# Re-fetch MPC and Fink data. Snapshot mode uses only the required public columns.
if os.environ.get("REFETCH") == "1":

    def query(method, url, params, out):
        subprocess.run(
            [
                "curl",
                "-fsS",
                "--max-time",
                "90",
                "-X",
                method,
                "-H",
                "Content-Type: application/json",
                "--data",
                json.dumps(params),
                url,
                "-o",
                out,
            ],
            check=True,
        )

    query(
        "GET",
        "https://data.minorplanetcenter.net/api/get-obs",
        {"desigs": ["2025 NZ546"], "output_format": ["ADES_DF", "OBS80"]},
        "mpcdata",
    )
    for name, radius in [("f1", 16), ("wide900", 900)]:
        query(
            "POST",
            "https://api.lsst.fink-portal.org/api/v1/conesearch",
            {
                "ra": 302.299526,
                "dec": -27.967267,
                "radius": radius,
                "startdate": 61227.25,
                "window": 0.1,
                "output-format": "json",
                "n": 100,
            },
            name,
        )
else:
    for k, v in json.load(open(here / "rubin.json")).items():
        Path(k).write_text(json.dumps(v))


def field(a0, C):
    a = json.load(open("wide900"))
    ref = json.load(open("f1"))[0]
    assert len(a) < 100 and all(x["r:visit"] == ref["r:visit"] for x in a)
    xy = (
        np.array(
            [
                [
                    (x["r:ra"] - ref["r:ra"]) * np.cos(np.deg2rad(ref["r:dec"])),
                    x["r:dec"] - ref["r:dec"],
                ]
                for x in a
            ]
        )
        * 3600
    )

    def distances(d):
        return np.sqrt(np.sum((d @ np.linalg.inv(C)) * d, axis=-1))

    v = distances(xy - a0)
    for k in np.argsort(v)[:5]:
        print(a[k]["r:diaSourceId"], v[k], xy[k], a[k]["r:reliability"], a[k]["r:band"])
    print("counts within 1,2,3", [(v < r).sum() for r in range(1, 4)])
    ang = np.arange(1, 360) * np.pi / 180
    # Rotate ellipse about predicted centre, excluding the proposed match.
    rot = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]).transpose(
        2, 0, 1
    )
    dist = distances((xy[v != v[0]] - a0) @ rot)
    print(
        "background min <=target",
        sum(np.min(dist, 1) <= v[0]),
        "<=1",
        sum(np.min(dist, 1) <= 1),
    )
    np.savetxt(
        "field_test.csv",
        np.c_[np.arange(1, 360), np.min(dist, 1)],
        delimiter=",",
        fmt="%.6f",
        header="angle_deg,nearest_background_mahalanobis",
    )


from datetime import datetime

import erfa
from scipy.optimize import least_squares

t0 = 2461200.5
raw = json.load(open("mpcdata"))[0]["ADES_DF"]
assert len(raw) == 14 and all(r["stn"] == "X05" for r in raw)
alert = json.load(open("f1"))[0]
assert alert["r:diaSourceId"] == 170631102050336863
print(
    "alert",
    alert["r:psfFlux"] / alert["r:psfFluxErr"],
    31.4 - 2.5 * np.log10(alert["r:psfFlux"]),
)
obs = np.array(
    [[float(r["ra"]), float(r["dec"])] for r in raw] + [[alert["r:ra"], alert["r:dec"]]]
)
sigma = np.array(
    [[max(0.05, float(r[k])) for k in ("rmsra", "rmsdec")] for r in raw] + [[0.1, 0.1]]
)
utc = np.array(
    [2440587.5 + datetime.fromisoformat(r["obstime"]).timestamp() / 86400 for r in raw]
    + [alert["r:midpointMjdTai"] + 2400000.5 - 37 / 86400]
)
jd = utc + 69.184 / 86400
# MPC X05, rotate ITRS to GCRS. UT1 approximated by UTC, TT by TDB.
lng = np.deg2rad(289.25058)
site = (
    6378.137
    / AU
    * np.array([0.864981 * np.cos(lng), 0.864981 * np.sin(lng), -0.500958])
)
earth = np.array(
    [
        state(399, t)[0] + R @ erfa.c2t06a(t, 0.0, u, 0.0, 0.0, 0.0).T @ site
        for t, u in zip(jd, utc)
    ]
)
s = build(t0, [10, 1, 2, 3, 4, 5, 6, 7, 8, 9])
el = {
    r["name"]: float(r["value"])
    for r in json.load(open("2025_NZ546.json"))["orbit"]["elements"]
}
s.add(
    primary=s.particles[0],
    a=el["a"],
    e=el["e"],
    inc=np.deg2rad(el["i"]),
    Omega=np.deg2rad(el["om"]),
    omega=np.deg2rad(el["w"]),
    M=np.deg2rad(el["ma"]),
)
x0 = np.r_[s.particles[-1].xyz, s.particles[-1].vxyz]


def residual(x):
    z = s.copy()
    p = z.particles[-1]
    p.xyz = x[:3]
    p.vxyz = x[3:]
    z.ri_ias15.epsilon = 1e-10
    pos = []
    for i in reversed(range(len(jd))):
        dt = jd[i] - t0
        lt = 0.18
        for j in range(3):
            z.integrate(dt - lt)
            v = p.xyz - earth[i]
            lt = np.linalg.norm(v) * AU / 299792.458 / 86400
        a, b, c = v @ R
        pos.append(
            (
                np.rad2deg(np.arctan2(b, a)) % 360,
                np.rad2deg(np.arctan2(c, np.hypot(a, b))),
            )
        )
    diff = (np.array(pos[::-1]) - obs) * 3600
    diff[:, 0] *= np.cos(np.deg2rad(obs[:, 1]))
    return diff


def jac(x):
    h = [1e-6] * 3 + [1e-9] * 3
    return np.column_stack(
        [
            ((residual(x + d) - residual(x - d)) / (2 * j)).flatten()
            for d, j in zip(np.diag(h), h)
        ]
    )


def els(c):
    a, b, d, u, v, w = c
    q = rebound.Particle(x=a, y=b, z=d, vx=u, vy=v, vz=w)
    o = q.orbit(primary=rebound.Particle(m=sum(gm[i] for i in range(1, 11))), G=s.G)
    return o.a, o.e, np.rad2deg(o.inc)


for n in [14, 15]:
    fit = least_squares(
        lambda x: (residual(x)[:n] / sigma[:n]).flatten(),
        x0,
        jac=lambda x: jac(x)[: 2 * n] / sigma[:n].reshape(-1, 1),
        x_scale="jac",
        xtol=1e-11,
    )
    x = fit.x
    factor = np.linalg.pinv(fit.jac)
    cov = factor @ factor.T
    offsets = residual(x)
    draws = x + np.random.default_rng(461).standard_normal((100, 2 * n)) @ factor.T
    print(
        "fit",
        n,
        fit.message,
        2 * fit.cost,
        "a,e,i",
        els(x),
        "sd",
        np.std([els(c) for c in draws], axis=0),
        "alert",
        offsets[-1],
        flush=True,
    )
    if n == 14:
        J = jac(x)[-2:]
        C = J @ cov @ J.T + 0.01 * np.eye(2)

        field(offsets[-1], C)
        print(
            "held out axes arcsec",
            np.sqrt(np.linalg.eigvalsh(C)),
            "Mahalanobis (linearized)",
            np.sqrt(offsets[-1] @ np.linalg.inv(C) @ offsets[-1]),
        )
    np.savetxt(
        "residuals%d.csv" % n,
        np.c_[utc, obs, sigma, offsets],
        delimiter=",",
        fmt="%.9f",
        header="JD_UTC,ra,dec,sigma_ra,sigma_dec,model_minus_ra_cosdec_asec,model_minus_dec_asec",
    )
    x0 = x
# Fold inner planets into Sun and propagate 100 covariance samples plus nominal.
sim = build(t0, [10, 5, 6, 7, 8])
inner = [10, 1, 2, 3, 4]
m = sum(gm[b] for b in inner)
q = sim.particles[0]
q.m = m
q.xyz, q.vxyz = sum(gm[b] * state(b, t0) for b in inner) / m
for a, b, c, u, v, w in np.vstack([x, draws]):
    sim.add(x=a, y=b, z=c, vx=u, vy=v, vz=w)
sim.integrator = "whfast"
sim.dt = 365.25 * 0.4
sim.move_to_com()
out = []
for t in range(0, 100001, 100):
    sim.integrate(t * 365.25, exact_finish_time=0)
    p = sim.particles
    lam = p[4].orbit(primary=p[0]).l
    out.append(
        [
            t,
            *[
                np.rad2deg(p[i].orbit(primary=p[0]).l - lam) % 360
                for i in range(5, sim.N)
            ],
        ]
    )
a = np.array(out)[:, 1:]
np.savetxt(
    "nz_angles.csv",
    np.array(out)[:, :2],
    delimiter=",",
    fmt="%.5f",
    header="years_since_epoch,nominal_angle",
)
lo, hi = a.min(0), a.max(0)
cycles = [len(find_peaks(v, prominence=5, distance=40)[0]) for v in a.T]
good = (lo > 180) & (hi < 360) & (np.array(cycles) >= 3)
np.savetxt(
    "nz_test.csv",
    np.c_[range(len(lo)), lo, hi, cycles, good],
    delimiter=",",
    fmt="%.5f",
    header="index,min,max,peaks,pass",
)
print("nominal", lo[0], hi[0], cycles[0], good[0], "draws", good[1:].sum(), flush=True)
