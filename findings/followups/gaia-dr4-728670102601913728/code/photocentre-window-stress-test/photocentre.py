"""Static photocentre fit and window sensitivity for Gaia DR4 728670102601913728."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, is_zipfile

import numpy as np
import pandas as pd
import requests

TARGET = 728670102601913728
BASE = "https://gea.esac.esa.int"
HASHES = {
    "target": "7a50080b8b76c454ead1591fc88a72e30ae49314898827cb6569073843236fcb",
    "ast": "f1f6ed83e59c63214909f2b2c292afdaf5dc76da8a629d7cbfe55842c82a15d0",
}


def read(path):
    if is_zipfile(path):
        with ZipFile(path) as z:
            return pd.concat(
                [
                    pd.read_csv(BytesIO(z.read(p)))
                    for p in z.namelist()
                    if p.endswith(".csv")
                ],
                ignore_index=True,
            )
    return pd.read_csv(path)


def fingerprint(data):
    key = ["source_id"] + (["transit_id"] if "transit_id" in data else [])
    return sha256(data.sort_values(key).to_csv(index=False).encode()).hexdigest()


def products(cache, online):
    def get(name, url, params):
        path = cache / name
        if online and not path.exists():
            response = requests.get(BASE + url, params=params, timeout=180)
            response.raise_for_status()
            path.write_bytes(response.content)
        table = read(path)
        if fingerprint(table) != HASHES[name]:
            raise ValueError(f"DR4 snapshot mismatch for {name}")
        return table

    def link(name, ids, kind="EPOCH_PHOTOMETRY"):
        return get(
            name,
            "/data-server/data",
            {
                "RETRIEVAL_TYPE": kind,
                "ID": ",".join(map(str, ids)),
                "DATA_RELEASE": "Gaia DR4",
                "FORMAT": "csv",
                "DATA_STRUCTURE": "DATAMODEL_GAIA",
            },
        )

    return link("target", [TARGET]), link("ast", [TARGET], "EPOCH_ASTROMETRY")


def prepare(t):
    t = t[(t.g_n_obs >= 7) & (t.g_flux_over_error >= 50)].copy()
    baseline = t.g_mag.quantile(0.1)
    t["fade"] = t.g_mag - baseline
    t["colour"] = t.bp_mag - t.rp_mag
    t["bright"] = t.fade <= 0.2
    t["good"] = (t.bp_flux_over_error >= 20) & (t.rp_flux_over_error >= 20)
    anchor = t[t.bright & t.good]
    t["red"] = t.colour - anchor.colour.median()
    return t


def reduce_astrometry(s, a):
    """One weighted along-scan coordinate per transit using AGIS flags."""
    t = s.sort_values("g_obs_time").merge(
        a, on=["source_id", "transit_id"], validate="1:1"
    )
    t["visit"] = t.g_obs_time.diff().gt(1).cumsum()

    def arr(name):
        return np.stack([np.array(r[1:-1].split(","), float) for r in t[name]])

    ok = np.stack([np.array(r[1:-1].split(", ")) == "true" for r in t.used_by_agis_al])
    k = ok.sum(axis=1) >= 5
    err = arr("centroid_pos_error_al")
    angle = np.deg2rad(arr("scan_pos_angle"))
    weight = np.where(
        ok, 1 / (err**2 + t.agis_source_excess_noise.to_numpy()[:, None] ** 2), 0
    )

    def avg(x):
        return np.where(ok, x * weight, 0).sum(axis=1)[k] / weight.sum(axis=1)[k]

    out = t.loc[k, ["g_obs_time", "visit", "fade", "parallax_factor_al"]].copy()
    out["east"] = avg(np.sin(angle))
    out["north"] = avg(np.cos(angle))
    out["al"] = avg(arr("centroid_pos_al"))
    out["sigma"] = 1 / np.sqrt(weight.sum(axis=1)[k])
    out["chromatic"] = avg(arr("colour_factor_al"))
    if not np.isfinite(out.to_numpy(dtype=float)).all():
        raise ValueError("invalid astrometric input")
    return out


Q = -2 * np.log(0.05)


def design(t, measured=False, step=False, fixed=False):
    """Astrometric terms and visit indicators in data order."""
    a, b = t.east.to_numpy(), t.north.to_numpy()
    dt = (t.g_obs_time.to_numpy() - 2557) / 365.25
    f = 10 ** (0.4 * t.fade.to_numpy()) - 1
    colour = t.red.to_numpy() if measured else f
    nuisance = [a, b, a * dt, b * dt, t.parallax_factor_al, colour * t.chromatic]
    if step:
        nuisance.append(t.g_class == 3)
    visits = pd.get_dummies(t.visit, dtype=float).to_numpy()
    if fixed:
        nuisance.extend(visits.T)
    x = np.column_stack([*nuisance, a * f, b * f])
    return x, visits


def noise(t, visits, rho):
    return np.diag(t.sigma.to_numpy() ** 2 + (1 - rho) * 0.1**2) + rho * 0.1**2 * (
        visits @ visits.T
    )


def solve(t, rho=0, **options):
    """GLS given the design. Return b, covariance and b's linear estimator."""
    x, visits = design(t, **options)
    cov = noise(t, visits, rho)
    L = np.linalg.cholesky(cov)
    w = np.linalg.solve(L, np.eye(len(t)))
    if np.linalg.matrix_rank(w @ x) < x.shape[1]:
        raise ValueError("rank deficient design")
    h = np.linalg.pinv(w @ x)[-2:] @ w
    return h @ t.al, h @ cov @ h.T, h, cov


def report(label, t, **options):
    b, cov, *_ = solve(t, **options)
    radius = np.sqrt(Q * np.linalg.eigvalsh(cov).max())
    print(
        label,
        len(t),
        t.visit.nunique(),
        "norm, envelope, delta chi2",
        np.linalg.norm(b),
        np.linalg.norm(b) + radius,
        b @ np.linalg.solve(cov, b),
    )


def coverage(cov, actual):
    """Probability that a centred 2D normal with actual covariance is in nominal ellipse."""
    u = np.linspace(0, 2 * np.pi, 8192, endpoint=False)
    directions = np.array([np.sin(u), np.cos(u)])
    z = (
        np.linalg.solve(np.linalg.cholesky(cov), np.linalg.cholesky(actual))
        @ directions
    )
    return np.mean(1 - np.exp(-Q / (2 * (z * z).sum(axis=0))))


def restricted(t):
    """Profile the fraction of the fixed floor variance shared within visits."""
    x, visits = design(t)
    contrasts = np.linalg.qr(x, mode="complete")[0][:, x.shape[1] :]
    y = contrasts.T @ t.al.to_numpy()
    grid = np.linspace(0, 1, 101)
    costs = []
    for rho in grid:
        cov = noise(t, visits, rho)
        c = contrasts.T @ cov @ contrasts
        costs.append(np.linalg.slogdet(c)[1] + y @ np.linalg.solve(c, y))
    return grid[np.argmin(costs)], np.array(costs)[[0, -1]] - np.min(costs)


def colours(s):
    """Independent of RP for BP minus G, including its signal-to-noise cut."""
    from scipy.stats import spearmanr

    s = s.sort_values("g_obs_time").copy()
    s["visit"] = s.g_obs_time.diff().gt(1).cumsum()
    s["blue"] = s.bp_mag - s.g_mag
    v = s[s.bp_flux_over_error >= 20].groupby("visit")[["fade", "blue"]].median()
    print("BP-G visits, rank correlation", len(v), spearmanr(v.fade, v.blue).statistic)
    print(
        "BP-G median deep minus bright",
        v[v.fade > 0.5].blue.median() - v[v.fade <= 0.2].blue.median(),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    cache = args.cache.resolve()
    if any((p / ".git").exists() for p in [cache, *cache.parents]):
        raise ValueError("Use an external cache")
    cache.mkdir(exist_ok=True, parents=True)
    target, ast = products(cache, args.fetch)
    s = prepare(target)
    colours(s)
    # reduce_astrometry retains the row indices of its sorted transit join.
    joined = s.sort_values("g_obs_time").merge(
        ast[["source_id", "transit_id", "g_class"]],
        on=["source_id", "transit_id"],
        validate="1:1",
    )
    t = reduce_astrometry(s, ast)
    assert t.g_obs_time.equals(joined.loc[t.index, "g_obs_time"])
    t = t.join(joined[["g_class", "good", "red"]])
    print(t.groupby("g_class").fade.agg(["size", "min", "max"]))
    X = design(t)[0][:, :5]
    print(
        "five-parameter parallax",
        np.linalg.lstsq(X / t.sigma.to_numpy()[:, None], t.al / t.sigma, rcond=None)[0][
            4
        ],
    )
    best, penalties = restricted(t)
    print("best rho and endpoint penalties", best, penalties)
    report("fitted rho", t, rho=best)
    report("replica", t)
    report("shared floor", t, rho=1)
    report("window step", t, step=True)
    report("large windows", t[t.g_class == 2])
    report("small windows", t[t.g_class == 3])
    report("visit offsets", t, fixed=True)
    good = t[t.good]
    report("colour subset", good)
    report("observed colour", good, measured=True)
    report("observed colour + shared floor", good, measured=True, rho=1)
    _, cov, h, _ = solve(t)
    actual = solve(t, rho=1)[3]
    print(
        "nominal ellipse coverage under shared floor", coverage(cov, h @ actual @ h.T)
    )


if __name__ == "__main__":
    main()
