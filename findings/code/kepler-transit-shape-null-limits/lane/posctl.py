"""Positive control: the pre-registered odd-shape Kepler stars (controls/posctl_stars.json) go through the full star statistic (stream all quarters,
sphere fit, templates, per-star pseudo-null). A star is 'detected' at z >= stat_threshold; its pre-registered cause class is natural (gravity
darkening, disintegrating planet, known irregular object), so a detection counts as 'natural detected'. Results: results/posctl.json."""
from __future__ import annotations

import json

import numpy as np

from . import pipeline as P
from . import transit as T


def rows():
    spec = json.loads((P.LANE / "controls" / "posctl_stars.json").read_text())["stars"]
    import pandas as pd
    koi = pd.read_csv(P.KEP / "koi.csv").set_index("kepoi_name")
    out = []
    for s in spec:
        rec = {"name": s["name"], "kepid": s["kepid"], "cause": s["cause"], "mode": s["mode"]}
        got = T.fetch_star(int(s["kepid"]))
        if got is None:
            rec.update(z=None, note="light curve not retrievable")
            out.append(rec)
            continue
        t, f, q = got
        if s["mode"] == "periodic":
            k = koi.loc[s["koi"]]
            per, t0, dur, depth = float(k.koi_period), float(k.koi_time0bk), float(k.koi_duration) / 24.0, float(k.koi_depth) * 1e-6
        else:
            per, t0, dur, depth = 2000.0, float(s["t0"]), float(s["dur_d"]), float(s["depth"])
        r = P.star_z(t, f, per, t0, dur, depth, seed=int(s["kepid"]))
        if r is None:
            rec.update(z=None, note="analysis failed")
        else:
            rec.update(z=r["z"], template=r["template"], scores=r["scores"], sigma=r["sigma"], n_pseudo=r["n_pseudo"], n_events=r["n_events"],
                       period=per, t0=t0, chi2_red=r["chi2_red"])
        out.append(rec)
    return out


def data():
    recs = rows()
    det = [r for r in recs if r.get("z") is not None and r["z"] >= P.THR]
    res = {"stars": recs, "n": len(recs), "n_detected": len(det), "frac_natural_detected": len(det) / max(len(recs), 1)}
    (P.LANE / "results").mkdir(exist_ok=True)
    (P.LANE / "results" / "posctl.json").write_text(json.dumps(res, indent=1, default=float))
    return {"posctl": res}
