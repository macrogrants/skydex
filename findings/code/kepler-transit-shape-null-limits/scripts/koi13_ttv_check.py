#!/usr/bin/env python3
"""KOI-13 ie_asym score with and without the per-event timing shifts (the draft's default is with). Writes results/koi13_ttv_check.json."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), os.environ.get("LANEKIT_HOME", "")]
from lane import pipeline as P, transit as T  # noqa: E402
kid = 9941662
t, f, q = T.fetch_star(kid)
k = pd.read_csv(P.KEP / "koi.csv").set_index("kepoi_name").loc["K00013.01"]
per, t0, dur, depth = float(k.koi_period), float(k.koi_time0bk), float(k.koi_duration) / 24.0, float(k.koi_depth) * 1e-6
rows = []
orig = T.analyse
for ttv in (True, False):
    T.analyse = lambda *a, _t=ttv, **kw: orig(*a, ttv=_t, **{x: y for x, y in kw.items() if x != "ttv"})
    r = P.star_z(t, f, per, t0, dur, depth, seed=kid)
    rows.append({"ttv": ttv, "z": r["z"], "template": r["template"], "scores": r["scores"], "sigma": r["sigma"], "theta": r["theta"]})
    print(rows[-1], flush=True)
(ROOT / "results" / "koi13_ttv_check.json").write_text(json.dumps(rows, indent=1, default=float))
