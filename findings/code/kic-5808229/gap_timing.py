import json
import sys
from pathlib import Path

import numpy as np
from astropy.io import fits

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs


def main():
    out = inputs.run_dir()
    fit = json.loads((out / f"{inputs.SID}-heartbeat-fit.json").read_text())["parameters"]
    P, T0 = fit[4], fit[3]
    d = fits.getdata(inputs.fetch("kbonus", out), "LIGHTCURVE_STITCHED")
    t, f, e, q = d["TIME"], d["FLUX"], d["FLUX_ERR"], d["SAP_QUALITY"]
    good = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (e > 0) & (q == 0)
    t = np.sort(t[good])
    dt = np.diff(t)
    gap_end = t[1:][dt > 0.5]
    n = np.arange(np.ceil((t[0] - T0) / P), np.floor((t[-1] - T0) / P) + 1)
    pulses = T0 + n * P
    since = np.array([p - gap_end[gap_end <= p].max() for p in pulses if (gap_end <= p).any()])
    result = {
        "cadences": int(t.size),
        "baseline_days": round(float(t[-1] - t[0]), 2),
        "gaps_over_0p5_d": int(gap_end.size),
        "pulses_in_baseline": int(pulses.size),
        "pulses_after_a_gap": int(since.size),
        "days_since_gap_end_min": round(float(since.min()), 2),
        "days_since_gap_end_max": round(float(since.max()), 2),
        "days_since_gap_end_quartiles": [round(float(x), 2) for x in np.percentile(since, [25, 50, 75])],
    }
    print(json.dumps(result, indent=1))
    (out / f"{inputs.SID}-gap-timing.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
