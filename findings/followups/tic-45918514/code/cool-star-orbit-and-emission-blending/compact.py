"""Convert the archive products to small analysis tables. See README for inputs."""

import numpy as np, pandas as pd
from astropy.io import fits
from astropy.time import Time
from pathlib import Path

sectors = [36, 62, 63, 89, 90, 99]


def compact(out):
    a = pd.read_csv("SPECTRUM_RVS.csv").sort_values("obs_time_rv")
    assert not a.is_contaminated.any()
    y = np.array([np.fromstring(x.strip("()"), sep=",") for x in a.flux])
    v = np.nan_to_num(np.rint(1e4 * (y - 1)), nan=-99999)
    np.savetxt(
        out / "spectra.csv",
        np.c_[a.obs_time_rv, v],
        delimiter=",",
        fmt=["%.10f"] + ["%d"] * 961,
        header="obs_time_rv TCB days from 2455197.5, 961 flux residuals in units of 1e-4 (-99999 missing)",
    )
    summary = []
    for s in sectors:
        d = fits.getdata(f"q{s}.fits")
        d = d[(d["QUALITY"] == 0) & np.isfinite(d["TIME"] + d["SAP_FLUX"])]
        t = d["TIME"]
        f = d["SAP_FLUX"]
        z = d["KSPSAP_FLUX" if s == 36 else "DET_FLUX"]
        for j in np.unique(np.floor(t * 6)):
            k = np.floor(t * 6) == j
            summary.append(
                [s, k.sum(), np.median(t[k]), np.median(f[k]), np.nanmedian(z[k])]
            )
    np.savetxt(
        out / "qlp.csv",
        summary,
        fmt=["%d", "%d", "%.8f", "%.8f", "%.8f"],
        delimiter=",",
        header="sector,n,BTJD,SAP,detrended",
    )
    templates = []
    for T in (4000, 4500, 5000, 5500, 6500, 16000):
        x, f = np.loadtxt(f"{T}.csv", delimiter=",").T
        templates.append(f)
    np.savetxt(
        out / "models.csv",
        np.c_[x, np.array(templates).T],
        fmt="%.9f",
        delimiter=",",
        header="BOSZ 2024 vacuum nm,4000/2,4500/2,5000/2,5500/2.5,6500/3,16000/4",
    )


if __name__ == "__main__":
    compact(Path("."))
