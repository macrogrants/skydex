from pathlib import Path

import pandas as pd


def variants():
    base = Path(__file__).parent
    df = pd.read_csv(base / "direct.csv")
    seeds = pd.read_csv(base / "stress.csv")
    best = seeds.loc[seeds.groupby(["cap", "penalty"]).objective.idxmin()].copy()
    out = []
    for group in ["original", "stress", "refit"]:
        if group == "original":
            out.append(df.assign(test=group))
            continue
        part = best[best.penalty == int(group == "stress")]
        data = df[(df.aperture == 2) & (df.jitter == 5)].sort_values("cap").copy()
        for a, b in [
            ("period_years", "period_yr"),
            ("e", "e"),
            ("M0_rad", "M0"),
            ("omega_rad", "omega"),
            ("slope_min_yr", "slope"),
            ("q_or_massfunction", "mass_func"),
            ("score", "historical_score"),
            ("modern_chi2", "modern"),
            ("historical_delta", "old"),
        ]:
            data.loc[data.cap > 0, a] = part.sort_values("cap")[b].values
        out.append(data.assign(test=group))
    return pd.concat(out, ignore_index=True)
