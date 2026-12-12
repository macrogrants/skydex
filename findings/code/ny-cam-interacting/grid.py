"""Derive conservative mass pairs for each age, allowing either rotation grid."""

import pandas as pd
import requests


def build(path):
    a = pd.read_csv(path, sep="\t", comment="#").iloc[2:].copy()
    for col in a:
        if col != "Rot":
            a[col] = a[col].astype(float)
    assert len(a) == 35311
    a["Teff"] = 10**a.logTe
    a["R"] = 10 ** (0.5 * a.logL) * (5772 / a.Teff) ** 2
    out = []
    for lo, hi, t1, t2 in [
        (54, 108, 3750, 5000),
        (45, 140, 3500, 5550),
        (45, 140, 3500, 7000),
    ]:
        g = a[a.R.between(lo, hi) & a.Teff.between(t1, t2)]
        z = (
            g.groupby("logAge")
            .Mass.agg(["size", "min"])
            .rename(columns={"size": "n", "min": "m1"})
        )
        z["m2"] = a.groupby("logAge").Mass.max()
        z["box"] = f"{lo}-{hi}R_{t1}-{t2}K"
        out.append(z)
    return pd.concat(out).reset_index()


if __name__ == "__main__":
    from io import BytesIO

    r = requests.get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
        params={
            "-source": "J/A+A/537/A146/iso",
            "-out.max": "unlimited",
            "-out": "logAge,Rot,Mini,Mass,logL,logTe,logg",
        },
        timeout=90,
    )
    r.raise_for_status()
    pd.testing.assert_frame_equal(build(BytesIO(r.content)), pd.read_csv("age.csv"))
    print("Age grid verified")
