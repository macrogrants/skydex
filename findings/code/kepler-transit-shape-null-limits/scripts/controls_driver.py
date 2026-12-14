#!/usr/bin/env python3
"""Stand-alone driver for the null and injection controls, replicating the (private) lane runner's seeds and rules from lane/pipeline.py.

    python3 scripts/controls_driver.py null  N [seed]            -> results/null_driver.json (statistic of N null copies; seed + i per copy)
    python3 scripts/controls_driver.py inject N_PER_AMP [seed]   -> results/injection_driver.json (recovery per injected amplitude)
Amplitudes, seeds and the threshold come from lane.toml and PREREG.md. Needs the lane's data (see README.md). Run from the code directory."""
import json, sys, tomllib
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT)]
from lane import pipeline as P  # noqa: E402

cfg = tomllib.loads((ROOT / "lane.toml").read_text())
thr = float(P.TH["stat_threshold"])
mode, n = sys.argv[1], int(sys.argv[2])
data = P.load_data()
out = ROOT / "results"
out.mkdir(exist_ok=True)
if mode == "null":
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else int(cfg["controls"]["seed"])
    stats = [float(P.statistic(P.null_transform(data, np.random.default_rng(seed + i)))) for i in range(n)]
    k = sum(s >= thr for s in stats)
    (out / "null_driver.json").write_text(json.dumps({"n_null": n, "seed": seed, "threshold": thr, "k_above": k, "fap": k / n, "null_stats": stats}))
    print(f"{k}/{n} above {thr}")
else:
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else int(cfg["controls"]["seed"]) + 7
    amps = [float(a) for a in cfg["controls"]["injection_amps"]]
    table = []
    for ai, a in enumerate(amps):
        k = 0
        for j in range(n):
            rng = np.random.default_rng(seed + 1_000_003 * (1 + ai) + j)
            d, truth = P.inject(data, a, rng)
            ok = float(P.statistic(d)) >= thr and bool(P.recovered(P.search(d), truth))
            k += ok
        table.append({"amp": a, "n": n, "k": k, "eff": k / n})
        print(a, k, n, flush=True)
    (out / "injection_driver.json").write_text(json.dumps({"seed": seed, "threshold": thr, "efficiency": table}))
