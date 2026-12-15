"""Independent test of the 2025 NM236 orbit. Python 3.12.
pip install numpy==2.3.5 scipy==1.17.0 jplephem==2.24 rebound==4.6.0 pyerfa==2.0.1.5
Run in a fresh directory. Use --fetch to query the public archives instead of the snapshot.
"""

import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

import erfa
import numpy as np
import rebound
from jplephem.spk import SPK
from scipy.optimize import least_squares
from scipy.signal import find_peaks

if "--fetch" in sys.argv:
    for api, params in [
        ("get-obs", dict(desigs=["2025 NM236"], output_format=["ADES_DF"])),
        ("get-orb", dict(desig="2025 NM236")),
    ]:
        subprocess.run(
            [
                "curl",
                "-fsS",
                "--max-time",
                "60",
                "-X",
                "GET",
                "-H",
                "Content-Type: application/json",
                "-d",
                json.dumps(params),
                "https://data.minorplanetcenter.net/api/" + api,
                "-o",
                api + ".json",
            ],
            check=True,
        )
    rows = json.load(open("get-obs.json"))[0]["ADES_DF"]
    orb = json.load(open("get-orb.json"))[0]["mpc_orb"][0]
    control = json.load(
        urlopen(
            "https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2019%20UO14&cov=mat&full-prec=true"
        )
    )["orbit"]
    raw = dict(
        rows=[
            {k: r[k] for k in ("stn", "ra", "dec", "rmsra", "rmsdec", "obstime")}
            for r in rows
        ],
        car=orb["CAR"]["coefficient_values"],
        epoch=orb["epoch_data"]["epoch"] + 2400000.5,
        control={r["name"]: float(r["value"]) for r in control["elements"]},
        control_epoch=float(control["epoch"]),
    )
    Path("inputs.json").write_text(json.dumps(raw, indent=2))
raw = json.load(open("inputs.json" if "--fetch" in sys.argv else Path(__file__).with_name("inputs.json")))
for file, url in [
    ("de440s.bsp", "https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp"),
    ("gm.tpc", "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc"),
]:
    if not Path(file).exists():
        Path(file).write_bytes(urlopen(url, timeout=120).read())
assert (
    hashlib.sha256(Path("de440s.bsp").read_bytes()).hexdigest()
    == "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"
)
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


t0 = raw["epoch"]
assert t0 == 2461200.5 == raw["control_epoch"]
rows = sorted(raw["rows"], key=lambda r: r["obstime"])
obs = np.array([[float(r["ra"]), float(r["dec"])] for r in rows])
sigma = np.array([[max(0.08, float(r[k])) for k in ("rmsra", "rmsdec")] for r in rows])
utc = np.array(
    [2440587.5 + datetime.fromisoformat(r["obstime"]).timestamp() / 86400 for r in rows]
)
yr = np.array([int(r["obstime"][:4]) for r in rows])
jd = utc + 69.184 / 86400


# MPC observatory constants https://minorplanetcenter.net/iau/lists/ObsCodesF.html
def observer(t, u, station):
    lng, c, s = {
        "F51": (203.74409, 0.936241, 0.351543),
        "F52": (203.74409, 0.936239, 0.351545),
        "X05": (289.25058, 0.864981, -0.500958),
    }[station]
    lng = np.deg2rad(lng)
    site = 6378.137 / AU * np.array([c * np.cos(lng), c * np.sin(lng), s])
    return state(399, t)[0] + R @ erfa.c2t06a(t, 0.0, u, 0.0, 0.0, 0.0).T @ site


earth = np.array([observer(t, u, r["stn"]) for t, u, r in zip(jd, utc, rows)])
s = build(t0, [10, 1, 2, 3, 4, 5, 6, 7, 8, 9])
s.add(m=0.0)
x0 = np.array(raw["car"]) + state(10, t0).flatten()


def residual(x):
    z = s.copy()
    p = z.particles[-1]
    p.xyz = x[:3]
    p.vxyz = x[3:]
    z.ri_ias15.epsilon = 1e-10
    pos = []
    for i in reversed(range(len(jd))):
        dt = jd[i] - t0
        lt = 0.04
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


def refit(mask):
    fit = least_squares(
        lambda x: (residual(x)[mask] / sigma[mask]).flatten(),
        x0,
        jac=lambda x: jac(x)[mask.repeat(2)] / sigma[mask].reshape(-1, 1),
        x_scale="jac",
        xtol=1e-11,
    )
    assert fit.success
    return fit.x, np.linalg.pinv(fit.jac)


best, factor = refit(yr > 0)
err = residual(best)
states = [best, x0]


def rms(a):
    return np.sqrt(np.mean(np.sum(a * a, axis=1)))


print(
    "a,e,i", els(best), "2d residual RMS", rms(err), "chi2", np.sum((err / sigma) ** 2)
)
with open("holdouts.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["season", "withheld", "RMS_arcsec", "max_arcsec", "a_au", "e", "i_deg"])
    for y in np.unique(yr):
        x, _ = refit(yr != y)
        states.append(x)
        r = residual(x)[yr == y]
        w.writerow([y, len(r), rms(r), np.max(np.linalg.norm(r, axis=1)), *els(x)])
print(Path("holdouts.csv").read_text())
el = raw["control"]
s.add(
    primary=s.particles[0],
    a=el["a"],
    e=el["e"],
    inc=np.deg2rad(el["i"]),
    Omega=np.deg2rad(el["om"]),
    omega=np.deg2rad(el["w"]),
    M=np.deg2rad(el["ma"]),
)
states.append(np.r_[s.particles[-1].xyz, s.particles[-1].vxyz])
draws = (
    best
    + np.random.default_rng(20261215).standard_normal((100, factor.shape[1])) @ factor.T
)
print("std(a)", np.std([els(x)[0] for x in draws]))


def trajectory(X, off, step, full=False):
    bodies = [10, 1, 2, 3, 4, 5, 6, 7, 8, 9] if full else [10, 5, 6, 7, 8]
    sim = build(t0, bodies, [6] if off else [])
    inner = [10, 1, 2, 3, 4]
    m = sum(gm[b] for b in inner)
    q = sim.particles[0]
    q.m = m
    if full:
        q.m = gm[10]
    else:
        q.xyz, q.vxyz = sum(gm[b] * state(b, t0) for b in inner) / m
    for a, b, c, u, v, w in X:
        sim.add(x=a, y=b, z=c, vx=u, vy=v, vz=w)
    sim.move_to_com()
    if step:
        sim.integrator = "whfast"
        sim.dt = 365.25 * step
    else:
        sim.integrator = "ias15"
    log = []
    for sign, last in [(-1, 1800), (1, 7000)]:
        z = sim.copy()
        for t in range(0, last + 1, 2):
            if t == 0 and sign == -1:
                continue
            z.integrate(sign * t * 365.25)
            p = z.particles
            sat = p[bodies.index(6)].orbit(primary=p[0])
            orbits = [p[i].orbit(primary=p[0]) for i in range(len(bodies), z.N)]
            log.append(
                (
                    sign * t,
                    [np.rad2deg(o.l - sat.l) % 360 for o in orbits],
                    [o.a - sat.a for o in orbits],
                )
            )
    t, a, b = map(np.array, zip(*sorted(log)))
    return t, a, b


def arcs(t, a, b, prom):
    # Complete 31-sample windows at two-year cadence. Use prominence rather
    # than binning the angle or padding a clipped segment.
    q = np.convolve(np.rad2deg(np.unwrap(np.deg2rad(a))), np.ones(31) / 31, "valid")
    ix = (
        np.sort(
            np.r_[find_peaks(q, prominence=prom)[0], find_peaks(-q, prominence=prom)[0]]
        )
        + 15
    )
    out = {5: [], 4: []}
    for i, k in zip(ix, ix[2:]):
        x = a[i : k + 1]
        da = b[i : k + 1]
        if not (da.min() < 0 < da.max()) or abs(da.mean()) > 0.5:
            continue
        for key, low in [(4, 10), (5, 190)]:
            if np.all((x > low) & (x < low + 160)):
                out[key].append((int(t[i]), int(t[k])))
    return out


def test(t, a, b):
    result = []
    for prom in [20, 30, 40, 50]:
        flags = []
        for i, (x, dx) in enumerate(zip(a.T, b.T)):
            arcs_i = arcs(t, x, dx, prom)
            early = [v for v in arcs_i[5] if v[0] >= -500 and v[1] < 2000]
            late = [v for v in arcs_i[4] if v[0] >= 3500 and v[1] < 6200]
            ok = bool(
                early
                and late
                and np.all(
                    (x[(t >= 0) & (t < 5500)] > 10) & (x[(t >= 0) & (t < 5500)] < 350)
                )
            )
            flags.append(ok)
            control = any(l <= 0 <= r for l, r in arcs_i[4])
            result.append(
                [
                    prom,
                    i,
                    int(ok),
                    min(early)[0] if early else "",
                    max(early)[1] if early else "",
                    min(late)[0] if late else "",
                    max(late)[1] if late else "",
                    int(control),
                ]
            )
            if i == 0:
                print("nominal", prom, arcs_i)
            if i == 6:
                print("UO14", prom, control)
        print("pass", prom, flags[:6], sum(flags[7:]), len(flags[7:]))
    return result


# Indices 0, 1, 2–5, 6, 7–106 are the fit, MPC, four season omissions,
# 2019 UO14 control, then 100 new draws from the fitted linear covariance.
with open("tests.csv", "w") as f, open("tracks.csv", "w") as g:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "method",
            "massless_Saturn",
            "prominence_deg",
            "index",
            "sequence",
            "first_L5_turn",
            "last_L5_turn",
            "first_L4_turn",
            "last_L4_turn",
            "L4_now",
        ]
    )
    v = csv.writer(g, lineterminator="\n")
    v.writerow(["method", "massless_Saturn", "years", "phi_deg", "a_minus_Saturn_au"])
    for method, trials, step, full in [
        ("WHFast", np.vstack([states, draws]), 0.125, False),
        ("IAS15", states, 0, False),
        ("eight_planets", states, 4 / 365.25, True),
    ]:
        for off in [False, True]:
            print(method, off, flush=True)
            t, a, b = trajectory(trials, off, step, full)
            for row in test(t, a, b):
                w.writerow([method, int(off), *row])
            for ti, ai, bi in zip(t[::5], a[::5, 0], b[::5, 0]):
                v.writerow([method, int(off), ti, round(ai, 4), round(bi, 5)])
