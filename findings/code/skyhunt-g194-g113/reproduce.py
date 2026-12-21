"""Recompute G194 and G113 fits locally from catalog.json. No HTTP or submission code."""

import datetime as dt
import gzip
import hashlib
import json
import math
import sys
from pathlib import Path

import assist
import numpy as np
import rebound
import scipy.optimize
from astropy.coordinates import EarthLocation
from astropy.time import Time
from astropy.utils import iers

if not __debug__:
    raise RuntimeError("Run Python without -O so every verification is active.")
iers.conf.auto_download = False
iers.conf.auto_max_age = None

KERNELS = {
    "linux_p1550p2650.440": "29915576d0a6555766b99485ac3056ee415e86df4fce282611c31afb329ad062",
    "sb441-n16.bsp": "919d612ce3c72a78fc7158f9120156542d0f21e6b8b052e4c1339c759747fd90",
}
# Digests of the selected 80-column observations and the training tracklet IDs.
EXPECTED = {
    "G194": [
        "4793527b568b0f7351330babd6058d6dfc84c2ba24375dbb7bb355cf853e0f7d",
        "7849bbd91b774b4fcbe7a4c514ceeb7b8bd1ea5a5c354c9de9e4c4192fd2926e"
    ],
    "G113": [
        "da89e7cf92a556a623fc2f5109c4f64e096970e90f26bee413c20924cbe0d1f9",
        "c361c1ffda67fee19be83c4eb181cf174570de4c9032cb4ea79686ecd53a86fd"
    ]
}


def digest(lines):
    return hashlib.sha256(("\n".join(sorted(lines)) + "\n").encode("ascii")).hexdigest()


def read_catalog(path):
    groups = json.loads(Path(path).read_text(encoding="utf8"))
    assert isinstance(groups, list) and sorted(g["group"] for g in groups) == sorted(EXPECTED)
    stations = {r[:3]: r for r in Path("ObsCodes.html").read_text().splitlines() if len(r) > 30}
    tracks = [tr for g in groups for tr in g["tracklets"]]
    codes = {t["station"] for t in tracks}
    assert (
        digest([stations[c][:30] for c in codes])
        == "3a32088ee96cf8bfb67646a7ac38af43ce69de84a36d0b8b31d000a35ae5e7d8"
    ), "MPC station coordinates changed"
    index = {(t["trkSub"], t["station"], str(t["utc_date"])): t for t in tracks}
    assert len(index) == len(tracks) == len(set(t["id"] for t in tracks))
    if any(not tr.get("mpc80") for tr in tracks):
        labels = {tr["trkSub"].encode("ascii") for tr in tracks}
        for tr in tracks:
            tr["mpc80"] = []
        with gzip.open("itf.txt.gz", "rb") as f:
            for line in f:
                if line[5:12].strip() not in labels:
                    continue
                r = line.rstrip(b"\r\n").decode("ascii")
                key = (r[5:12].strip(), r[77:80], r[15:25].replace(" ", ""))
                if key in index:
                    index[key]["mpc80"].append(r)
    for g in groups:
        obs_hash, split_hash = EXPECTED[g["group"]]
        f = g["repeated_fit"]
        assert digest(f["retained"]) == split_hash, "Retained track ID mismatch"
        assert len(f["state_au_auday"]) == 6 and np.isfinite(f["state_au_auday"]).all()
        assert 51544 <= f["epoch_mjd_tt"] <= 62000
        for tr in g["tracklets"]:
            assert len(tr["mpc80"]) >= 2, "Missing tracklet. Check ITF snapshot."
            for r in tr["mpc80"]:
                assert (
                    len(r) == 80 and r[5:12].strip() == tr["trkSub"] and r[77:80] == tr["station"]
                )
                assert r[15:25].replace(" ", "") == str(tr["utc_date"])
                mjd, *_ = mpc_obs(r, stations)
                lon = float(stations[tr["station"]][4:13])
                if lon >= 180:
                    lon -= 360
                night = math.floor(mjd + lon / 360 - 0.5)
                assert tr["id"] == f"{tr['trkSub']}@{tr['station']}:{night}"
        assert digest([r for tr in g["tracklets"] for r in tr["mpc80"]]) == obs_hash, (
            "Observation mismatch. Check ITF snapshot."
        )
    return groups


for filename, expected in KERNELS.items():
    with open(filename, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == expected, (
            f"Kernel mismatch {filename}"
        )
ep = assist.Ephem("linux_p1550p2650.440", "sb441-n16.bsp")
D = 180 / math.pi * 3600
MU = ep.get_particle("Sun", 0.0).m
R_E = 6378.137
C = ep.c_AU_per_day
assert abs(C - 173.14463) < 1.0e-5


def particle(obj, t):
    p = ep.get_particle(obj, float(t))
    return np.array([p.x, p.y, p.z, p.vx, p.vy, p.vz])


def day(t):
    return (t.tdb.jd1 - ep.jd_ref) + t.tdb.jd2


def mpc_obs(raw, stations):
    # MPC 80-column optical record. Days are fractions of UTC civil dates.
    assert len(raw) == 80
    mjd = (
        (dt.date(int(raw[15:19]), int(raw[20:22]), 1) - dt.date(1858, 11, 17)).days
        + float(raw[23:32])
        - 1
    )
    a = math.radians(15 * (int(raw[32:34]) + int(raw[35:37]) / 60 + float(raw[38:44]) / 3600))
    d = math.radians(
        (int(raw[45:47]) + int(raw[48:50]) / 60 + float(raw[51:56]) / 3600)
        * (-1 if raw[44] == "-" else 1)
    )
    r = stations[raw[77:80]]
    lon = math.radians(float(r[4:13]))
    rc = float(r[13:21])
    rs = float(r[21:30])
    assert abs(math.hypot(rc, rs) - 1) < 0.01
    return mjd, a, d, [rc * math.cos(lon), rc * math.sin(lon), rs]


def convert(target):
    stations = {r[:3]: r for r in Path("ObsCodes.html").read_text().splitlines() if len(r) > 30}
    retained = set(target["repeated_fit"]["retained"])
    lines = sorted(
        [(raw, t["id"]) for t in target["tracklets"] for raw in t["mpc80"]],
        key=lambda r: r[0][15:32],
    )
    mjd, a, d, xyz = map(np.array, zip(*[mpc_obs(r, stations) for r, _ in lines]))
    loc = EarthLocation.from_geocentric(*(xyz.T * R_E), unit="km")
    times = Time(mjd, format="mjd", scale="utc", location=loc)
    pos, _ = loc.get_gcrs_posvel(times)
    epochs = day(times)
    observer = pos.xyz.to_value("au").T + np.array([particle("Earth", t)[:3] for t in epochs])
    u = np.array([np.cos(a) * np.cos(d), np.sin(a) * np.cos(d), np.sin(d)]).T
    east = np.array([-np.sin(a), np.cos(a), np.zeros_like(a)]).T
    north = np.cross(u, east)
    ids = np.array([id for _, id in lines])
    used = np.array([id in retained for id in ids])
    return dict(
        epochs=epochs,
        observer=observer,
        u=u,
        east=east,
        north=north,
        used=used,
        ids=ids,
        utc=np.array(times.utc.isot),
    )


def integrate(X, et, times):
    # Barycentric ICRF. Each column of the perturbation batch is a separate test particle.
    P = np.empty((len(times), len(X), 6))
    for forward in [False, True]:
        ix = np.nonzero((times >= et) == forward)[0]
        if not len(ix):
            continue
        order = ix[np.argsort(times[ix])]
        sim = rebound.Simulation()
        ex = assist.Extras(sim, ep)
        ex.forces = ["SUN", "PLANETS", "ASTEROIDS", "EARTH_HARMONICS", "SUN_HARMONICS", "GR_EIH"]
        sim.t = et
        for x in X:
            sim.add(x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
        for i in order if forward else order[::-1]:
            sim.integrate(float(times[i]), exact_finish_time=1)
            if abs(sim.t - times[i]) > 1.0e-9:
                raise ValueError("time error")
            for j, p in enumerate(sim.particles):
                P[i, j] = [p.x, p.y, p.z, p.vx, p.vy, p.vz]
    if not np.isfinite(P).all():
        raise ValueError("not finite")
    return P


def residual(X, et, data, verify=False):
    ts = data["epochs"]
    site = data["observer"][:, None, :]
    P = integrate(X, et, ts)
    r = P[:, :, :3]
    v = P[:, :, 3:]
    z = r - np.array([particle("Sun", a)[:3] for a in ts])[:, None, :]
    acc = -MU * z / np.linalg.norm(z, axis=-1, keepdims=True) ** 3
    y = r - site
    for rep in range(4):
        lt = np.linalg.norm(y, axis=-1, keepdims=True) / C
        y = r - site - v * lt + 0.5 * acc * lt**2
    if verify:
        assert len(X) == 1
        emitted = integrate(X, et, ts - lt[:, 0, 0])[:, :, :3] - site
        err = np.max(np.linalg.norm(emitted - y, axis=-1) / np.linalg.norm(y, axis=-1)) * D
        if err >= 0.0001:
            raise ValueError(err)

    def dot(k):
        return np.einsum("ijk,ik->ij", y, data[k])

    den = dot("u")
    assert np.all(den > 0)
    return D * np.array([dot("east") / den, dot("north") / den]).transpose(1, 0, 2)


def stat(r):
    dr = np.linalg.norm(r, axis=1)
    return dict(n=len(r), rms_arcsec=float(np.sqrt(np.mean(dr**2))), max_arcsec=float(np.max(dr)))


def solve(t):
    f = t["repeated_fit"]
    data = convert(t)
    used = data["used"]
    assert sum(used) == f["used_positions"]
    et = day(Time(f["epoch_mjd_tt"], scale="tt", format="mjd"))
    sun = particle("Sun", et)
    x0 = np.array(f["state_au_auday"]) + sun
    # Scaled coordinates. Finite differences propagated as a batch for accuracy.
    scales = np.r_[np.full(3, 1e-6), np.full(3, 1e-8)]
    offset = np.array([51.0, -32.0, 18.0, -6.0, 2.0, -4.0])
    cache = {}

    def evaluate(s):
        if "s" in cache and (s == cache["s"]).all():
            return cache["r"], cache["jac"]
        batch = np.vstack([s, s + np.eye(6) * 0.01, s - np.eye(6) * 0.01])
        pred = residual(x0 + scales * batch, et, data)
        r = pred[:, :, 0]
        jac = (pred[:, :, 1:7] - pred[:, :, 7:]) / 0.02
        cache.update(s=s.copy(), r=r, jac=jac)
        return r, jac

    result = scipy.optimize.least_squares(
        lambda s: evaluate(s)[0][used].ravel(),
        offset,
        jac=lambda s: evaluate(s)[1][used].reshape((-1, 6)),
        method="lm",
        xtol=1.0e-8,
        ftol=1.0e-8,
        gtol=1.0e-8,
        max_nfev=30,
    )
    if not result.success:
        raise RuntimeError(result.message)
    x = x0 + scales * result.x
    r, jac = evaluate(result.x)
    check = residual(x[None, :], et, data, verify=True)[:, :, 0]
    diff = np.max(np.linalg.norm(check - r, axis=1))
    assert diff < 1.0e-4
    return dict(
        retained=stat(check[used]),
        omitted=stat(check[~used]),
        heliocentric_icrf_au_auday=(x - sun).tolist(),
        epoch_jd_tdb=float(et + ep.jd_ref),
    )


def audit(group):
    from copy import deepcopy
    reference = group["independent"]
    result = solve(group)
    for key, side in (("retained", "fit"), ("omitted", "omitted")):
        assert result[key]["n"] == reference[side]["n"]
        for metric in ("rms_arcsec", "max_arcsec"):
            assert abs(result[key][metric] - reference[side][metric]) < 0.001
    keep = set(group["repeated_fit"]["retained"])
    tracks = [t for t in group["tracklets"] if t["id"] in keep]
    assert len(tracks) == len(keep)
    tracks.sort(key=lambda t: str(t["utc_date"]))
    seasons = []
    previous = None
    for t in tracks:
        date = dt.datetime.strptime(str(t["utc_date"]), "%Y%m%d").date()
        if previous is None or (date - previous).days > 237:
            seasons.append([])
        seasons[-1].append(t["id"])
        previous = date
    assert all(len(s) >= 2 for s in seasons)
    result["seasons"] = []
    for excluded in seasons:
        trial = deepcopy(group)
        trial["tracklets"] = tracks
        restriction = trial["repeated_fit"]
        remaining = keep.difference(excluded)
        restriction["retained"] = sorted(remaining)
        restriction["used_positions"] = sum(len(t["mpc80"]) for t in tracks if t["id"] in remaining)
        held_out = solve(trial)["omitted"]
        result["seasons"].append({"excluded": excluded, "test": held_out})
    return result


if __name__ == "__main__":
    groups = read_catalog(sys.argv[1] if len(sys.argv) == 2 else "catalog.json")
    print(json.dumps({t["group"]: audit(t) for t in groups}, indent=2, allow_nan=False))
