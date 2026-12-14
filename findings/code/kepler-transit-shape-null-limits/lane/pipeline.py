"""occulter-shapes: non-circular transit shapes in Kepler long-cadence light curves (class `transit_shape`, family B).

Contract (lanekit.controls). Controls run on planted events in real Q5-Q8 noise of the prime-signals 275-star cache (read only): the null
plants limb-darkened spheres, the injection plants triangles/boxes of shape fraction f. The real search runs per target star
(shard = KIC id): stream the light curve, analyse, per-star pseudo-transit null, statistic z = max_t |S_t| / sigma_t.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [os.environ.get("LANEKIT_HOME", "")]
from lanekit import prereg  # noqa: E402

from . import transit as T  # noqa: E402

LANE = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("OS_DATA", Path.home() / "data/occulter-shapes"))
TH = prereg.thresholds(LANE / "PREREG.md")
THR = float(TH["stat_threshold"])
KEP = Path(os.environ.get("KEPLER_TABLES", Path.home() / "data/prime-signals/kepler"))
TEMPLATES = ("triangle", "box", "ie_excess", "ie_asym")


# ------------------------------------------------------------------ pseudo-transit null, per star
def pseudo_sigma(t, f, per, t0, dur, theta, n=None, seed=0, exclude=()):
    """Scale sigma_t of each template score on this star: the fitted sphere injected at random phases away from the real transits
    and from the secondary position, then the identical analysis. Returns (sigma dict, n_ok)."""
    n = int(TH["n_pseudo"]) if n is None else n
    rng = np.random.default_rng(seed)
    rp, a, b, q1, q2, off = theta
    S = {k: [] for k in TEMPLATES}
    tries = 0
    while len(S["triangle"]) < n and tries < 6 * n:
        tries += 1
        if per > 0.6 * (t.max() - t.min()):      # single-event mode (no repeat inside the data): pseudo-events at random times away from the real dip
            tp = float(rng.uniform(t.min() + 3 * dur, t.max() - 3 * dur))
            if abs(tp - t0) < 6 * dur:
                continue
        else:
            ph = rng.uniform(0.12, 0.88)
            if abs(ph - 0.5) * per < 1.5 * dur:
                continue
            tp = t0 + ph * per
        x = ((t - tp + per / 2) % per) - per / 2
        near = np.abs(x) < 1.2 * dur
        fi = f * T.model(np.where(near, x, 0.0), rp, a, b, q1, q2, per) if near.any() else f
        fi = np.where(near, fi, f)
        r = T.analyse(t, fi, per, tp, dur, 1 - T.model(np.zeros(1), rp, a, b, q1, q2, per)[0], ttv=False)
        if r is None:
            continue
        for k in TEMPLATES:
            S[k].append(r["scores"][k])
    sig = {k: float(np.std(v)) if len(v) >= 6 else float("nan") for k, v in S.items()}
    return sig, len(S["triangle"])


def star_z(t, f, per, t0, dur, depth, seed=0, cal=None):
    """Full per-star analysis -> dict(z, template, scores, sigma, theta, ...)."""
    r = T.analyse(t, f, per, t0, dur, depth)
    if r is None:
        return None
    sig, nok = cal if cal is not None else pseudo_sigma(t, f, per, t0, dur, r["theta"], seed=seed)
    z = {k: abs(r["scores"][k]) / sig[k] if sig.get(k, 0) > 0 else float("nan") for k in TEMPLATES}
    ok = {k: v for k, v in z.items() if np.isfinite(v)}
    if not ok:
        return None
    best = max(ok, key=ok.get)
    return {"z": float(ok[best]), "template": best, "scores": r["scores"], "sigma": sig, "n_pseudo": nok, "theta": [float(v) for v in r["theta"]],
            "chi2_red": r["chi2"] / max(r["dof"], 1), "n_events": r["n_events"]}


# ------------------------------------------------------------------ controls: planted events in cache-star noise
_pool: dict = {}


def pool():
    if not _pool:
        ids = sorted(int(p.stem) for p in T.CACHE.glob("*.npz") if p.stem.isdigit())
        _pool["ids"] = ids
        _pool["cal"] = {}
    return _pool


def _star(rng):
    p = pool()
    kid = p["ids"][int(rng.integers(0, len(p["ids"])))]
    t, f, q = T.load_cache_star(kid)
    return kid, t, f


def _shape(x, f_shape, rp, a, b, q1, q2, per, kind):
    """(1-f) sphere + f occulter of the same depth and t14 (triangle or box)."""
    m = T.model(x, rp, a, b, q1, q2, per)
    if f_shape <= 0:
        return m
    d = T.t14(per, a, rp, b)
    depth = 1 - T.model(np.zeros(1), rp, a, b, q1, q2, per)[0]
    if kind == "triangle":
        o = 1 - depth * np.clip(1 - np.abs(x) / (0.5 * d), 0, None)
    else:
        o = 1 - depth * (np.abs(x) < 0.5 * d)
        # box with an ingress of one tenth of t14 so it is not a delta in the supersampled model
        edge = 0.05 * d
        o = 1 - depth * np.clip((0.5 * d + edge - np.abs(x)) / (2 * edge), 0, 1)
    return (1 - f_shape) * m + f_shape * o


def _plant(rng, f_shape, snr=None, kind=None):
    kid, t, f = _star(rng)
    per = float(rng.uniform(float(TH["inject_period_min_d"]), float(TH["inject_period_max_d"])))
    dur = float(rng.uniform(float(TH["inject_dur_min_h"]), float(TH["inject_dur_max_h"]))) / 24.0
    b = float(rng.uniform(0.0, 0.6))
    q1, q2 = float(rng.uniform(0.2, 0.6)), float(rng.uniform(0.15, 0.5))
    sigma = 1.4826 * np.median(np.abs(f - np.median(f)))
    npts = dur / T.EXPT * (t.max() - t.min()) / per
    snr = float(TH["inject_snr"]) if snr is None else snr
    depth = snr * sigma / np.sqrt(max(npts, 1))
    rp = float(np.sqrt(depth))
    a = per / (np.pi * dur) * np.sqrt(max((1 + rp) ** 2 - b**2, 0.05))
    t0 = float(t[0] + rng.uniform(0, per))
    kind = kind or ("triangle" if rng.random() < 0.5 else "box")
    x = ((t - t0 + per / 2) % per) - per / 2
    near = np.abs(x) < 1.5 * dur
    fi = f.copy()
    fi[near] = f[near] * _shape(x[near], f_shape, rp, a, b, q1, q2, per, kind)
    return {"kid": kid, "t": t, "f": fi, "per": per, "t0": t0, "dur": T.t14(per, a, rp, b), "depth": depth, "kind": kind, "f_shape": f_shape}


def load_data():
    return {"pool": True}


def _cal_for(d):
    """Pseudo-null sigma of the star under the planted ephemeris (not cached across draws: the planted event differs)."""
    return None


def statistic(d) -> float:
    if "t" not in d:
        return 0.0
    r = star_z(d["t"], d["f"], d["per"], d["t0"], d["dur"], d["depth"], seed=int(d["kid"]))
    return 0.0 if r is None else r["z"]


def search(d):
    if "posctl" in d:
        pc = d["posctl"]
        return [{"stat": float(max([r["z"] for r in pc["stars"] if r.get("z")] or [0.0])), "frac_natural_detected": pc["frac_natural_detected"], "n": pc["n"]}]
    if "t" not in d:
        return []
    r = star_z(d["t"], d["f"], d["per"], d["t0"], d["dur"], d["depth"], seed=int(d["kid"]))
    return [] if r is None else [{"stat": r["z"], "template": r["template"], "kid": d["kid"]}]


def null_transform(d, rng):
    return _plant(rng, 0.0)


def inject(d, amp, rng):
    p = _plant(rng, float(amp), kind="triangle")        # the gated injection is the triangle; boxes enter the power map (kind axis), see PREREG
    return p, {"kid": p["kid"], "f": amp}


def inject_at(d, params, rng):
    p = _plant(rng, float(params["f"]), snr=float(params.get("snr", TH["inject_snr"])), kind="box" if float(params.get("kind", 0)) >= 0.5 else "triangle")
    return p, {"kid": p["kid"], "f": params["f"]}


def recovered(dets, truth):
    return bool(dets)


def known_object_data():
    from . import posctl
    return posctl.data()


# ------------------------------------------------------------------ real search
def targets():
    f = LANE / "data" / "targets.csv"
    if not f.exists():
        import subprocess
        raise RuntimeError("run scripts/select_targets.py first")
    import csv
    return list(csv.DictReader(open(f)))


def shards():
    return [r["kepid"] for r in targets()]


def process_shard(shard):
    row = next(r for r in targets() if r["kepid"] == shard)
    got = T.fetch_star(int(shard))
    if got is None:
        return []
    t, f, q = got
    per, t0, dur, depth = float(row["period"]), float(row["t0"]), float(row["duration_d"]), float(row["depth"])
    r = star_z(t, f, per, t0, dur, depth, seed=int(shard))
    if r is None:
        return []
    out = {"id": shard, "shard": shard, "kepid": int(shard), "stat": r["z"], "template": r["template"], "scores": r["scores"], "sigma": r["sigma"],
           "n_pseudo": r["n_pseudo"], "theta": r["theta"], "chi2_red": r["chi2_red"], "n_events": r["n_events"], "period": per, "t0": t0,
           "duration_d": dur, "depth": depth, "koi": row["koi"], "disposition": row["disposition"], "teff": float(row["teff"]) if row["teff"] else None,
           "ra": T.radec(int(shard))[0], "dec": T.radec(int(shard))[1]}
    (DATA / "stars").mkdir(parents=True, exist_ok=True)
    (DATA / "stars" / f"{shard}.json").write_text(json.dumps(out))      # every star's z, candidate or not (the sample distribution)
    return [out] if r["z"] >= THR else []
