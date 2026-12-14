#!/usr/bin/env python3
"""Robustness of the positive-control detection of KOI-13 (KIC 9941662): z against the baseline half-window (in transit durations) and the pseudo-null seed.
The frozen run used win = 2.0 durations, poly-2 baseline per event, seed = kepid, n_pseudo = 20. Writes results/koi13_robustness.json."""
import json, sys, os
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), os.environ.get("LANEKIT_HOME", "")]
from lane import pipeline as P, transit as T  # noqa: E402
import pandas as pd  # noqa: E402

kid = 9941662
t, f, q = T.fetch_star(kid)
k = pd.read_csv(P.KEP / "koi.csv").set_index("kepoi_name").loc["K00013.01"]
per, t0, dur, depth = float(k.koi_period), float(k.koi_time0bk), float(k.koi_duration) / 24.0, float(k.koi_depth) * 1e-6
rows = []
for win in (2.0, 3.0, 4.0):
    T.events.__defaults__ = (win, 6)
    for seed in (kid, 1, 2):
        r = P.star_z(t, f, per, t0, dur, depth, seed=seed)
        rows.append({"win": win, "seed": seed, "z": r["z"], "template": r["template"], "scores": r["scores"], "sigma": r["sigma"], "chi2_red": r["chi2_red"]})
        print(rows[-1]["win"], seed, round(r["z"], 2), r["template"], {a: round(b, 3) for a, b in r["scores"].items()}, {a: round(b, 3) for a, b in r["sigma"].items()}, flush=True)
(ROOT / "results" / "koi13_robustness.json").write_text(json.dumps(rows, indent=1, default=float))
