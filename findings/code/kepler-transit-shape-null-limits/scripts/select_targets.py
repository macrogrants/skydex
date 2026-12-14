#!/usr/bin/env python3
"""Sample selection (PREREG): one KOI per star, TCE SNR >= snr_min, duration >= dur_min_h, period in range, Kepler mag <= kepmag_max,
top n_targets by SNR. Reads only the prime-signals catalogue tables (koi.csv, tce.csv, stellar.csv). Writes data/targets.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT)]
from lane import pipeline as P  # noqa: E402
K = P.KEP
koi = pd.read_csv(K / "koi.csv"); tce = pd.read_csv(K / "tce.csv"); st = pd.read_csv(K / "stellar.csv")
koi = koi.rename(columns={"koi_period": "period", "koi_time0bk": "t0", "koi_duration": "dur_h", "koi_depth": "depth_ppm", "kepoi_name": "koi", "koi_disposition": "disposition"})
rows = []
for _, r in koi.iterrows():
    c = tce[(tce.kepid == r.kepid) & (np.abs(tce.tce_period / r.period - 1) < 0.01)]
    if len(c) == 0:
        continue
    rows.append({**r.to_dict(), "snr": float(c.tce_model_snr.max())})
d = pd.DataFrame(rows).merge(st, on="kepid", how="left")
th = P.TH
d = d[(d.snr >= float(th["snr_min"])) & (d.dur_h >= float(th["dur_min_h"])) & (d.period >= float(th["period_min_d"])) & (d.period <= float(th["period_max_d"])) & (d.kepmag <= float(th["kepmag_max"])) & (d.depth_ppm * 1e-6 <= float(th["depth_max"]))]
d = d.sort_values("snr", ascending=False).drop_duplicates("kepid").head(int(th["n_targets"]))
out = pd.DataFrame({"kepid": d.kepid.astype(int), "koi": d.koi, "disposition": d.disposition, "period": d.period, "t0": d.t0, "duration_d": d.dur_h / 24.0,
                    "depth": d.depth_ppm * 1e-6, "snr": d.snr, "teff": d.teff, "kepmag": d.kepmag, "ra": np.nan, "dec": np.nan})
(ROOT / "data").mkdir(exist_ok=True)
out.to_csv(ROOT / "data" / "targets.csv", index=False)
print(len(out), "targets;", out.disposition.value_counts().to_dict(), "snr range", out.snr.min().round(0), out.snr.max().round(0))
