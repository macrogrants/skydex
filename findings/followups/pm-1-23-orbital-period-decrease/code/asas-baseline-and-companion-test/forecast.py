"""Relative delays and systemic velocity changes conditional on the archived fits."""

import pandas as pd
from astropy.time import Time

from predict import pred
from variants import variants

src = variants()
rows = []
dates = pd.date_range("2026-11-01", "2030-04-01", freq="MS")
t = (Time(dates.to_numpy(), scale="tdb").jd - 2459361.1) / 365.25
t[0] = 2026.8678838815997 - 2021.4
for (test, ap, j), g in src.groupby(["test", "aperture", "jitter"]):
    for _, r in g.iterrows():
        v = pred(r, t)
        v -= v[0]
        h = 1e-5
        rv = (pred(r, t + h) - pred(r, t - h)) / (2 * h) * 299792.458 / (365.25 * 1440)
        rv -= rv[0]
        if r.cap == 0:
            base = v
            rv[:] = 0
        for day, a, b, c in zip(dates, v, v - base, rv, strict=True):
            rows.append(
                [
                    test,
                    ap,
                    j,
                    r.cap,
                    "S110" if day == dates[0] else day.date().isoformat(),
                    a,
                    b,
                    c,
                ]
            )
df = pd.DataFrame(
    rows,
    columns="test historic_ap jitter cap date delta_min minus_drift_min delta_gamma_kms".split(),
)
df.to_csv("forecast.csv", index=False, float_format="%.9g")
print(
    df[
        (df.test == "stress")
        & (
            df.date.isin(
                [
                    "2027-01-01",
                    "2027-04-01",
                    "2027-11-01",
                    "2028-01-01",
                    "2028-04-01",
                    "2029-01-01",
                ]
            )
        )
    ]
    .round(2)
    .to_string(index=False)
)
