"""Predict ASAS-SN fluxes with solutions fit to Gaia astrometry plus historical and modern timings."""

import numpy as np
import pandas as pd
import predict
from astropy.time import Time
from predict import pred
from variants import variants


def main():
    df = variants()
    d = (
        df.query('aperture==2 and jitter==5 and test=="original"')
        .copy()
        .sort_values("cap")
    )
    joint = pd.read_csv("joint.csv")
    best = joint.loc[joint.groupby("cap").score.idxmin()].sort_values("cap")
    for a, b in [
        ("period_years", "period_yr"),
        ("e", "eccentricity"),
        ("M0_rad", "M0"),
        ("omega_rad", "w"),
        ("slope_min_yr", "rate"),
        ("q_or_massfunction", "mass_function"),
    ]:
        d.loc[d.cap > 0, a] = best[b].to_numpy()
    d["test"] = "joint"
    predict.src = d
    records = []
    for prod in ["aperture", "subtracted"]:
        records += predict.score(prod, "both", 4)
    df = pd.DataFrame(
        records,
        columns="test pipeline band harmonics historic_ap jitter cap delta_free delta_drift score_scale90".split(),
    )
    df.to_csv("holdout.csv", index=False, float_format="%.10g")
    print(df.round(3).to_string(index=False))
    t = np.r_[
        2026.8678838815997 - 2021.4,
        (Time(["2027-01-01", "2028-01-01", "2028-04-01"], scale="tdb").jd - 2459361.1)
        / 365.25,
    ]
    results = []
    for _, r in d.iterrows():
        v = pred(r, t)
        v -= v[0]
        h = 1e-5
        rv = (pred(r, t + h) - pred(r, t - h)) / (2 * h) * 299792.458 / (365.25 * 1440)
        rv -= rv[1]
        if r.cap == 0:
            rv[:] = 0
        results.append([r.cap, r.period_years, r.e, *v[1:], *rv[2:]])
    tab = pd.DataFrame(
        results, columns="cap P e jan27_m jan28_m apr28_m jan28_kms apr28_kms".split()
    )
    tab.to_csv("dates.csv", index=False, float_format="%.9g")
    print(tab.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
