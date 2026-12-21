"""ASAS-3 check of long-term stability of V0739 Pup."""

from pathlib import Path

import numpy as np
import pandas as pd
import requests
from astropy.timeseries import LombScargle

from ground import fit, periods

fn = Path("pup.asas")
if not fn.exists():
    r = requests.get(
        "https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?075127-4136.2,asas3",
        timeout=80,
    )
    r.raise_for_status()
    fn.write_bytes(r.content)
rows = []
for line in fn.read_text().splitlines():
    if line.startswith("#dataset="):
        cam = line.split()[1]
    if (
        line.strip()
        and not line.startswith("#")
        and (s := line.split())[11] in ["A", "B"]
    ):
        rows.append([int(cam)] + list(map(float, s[:11])))
v = np.array(rows)
out = []
for idx in [1, 2, 3]:
    z = pd.DataFrame(
        dict(
            camera=v[:, 0].astype(str),
            field="ASAS",
            band="V",
            bjd=v[:, 1] + 2450000,
            flux=v[:, idx + 1],
            flux_err=v[:, idx + 6],
        )
    )
    z = z[(z.flux > 10) & (z.flux < 13) & (z.flux_err > 0)]
    e = z.bjd.mean()
    P = periods["pup"]
    freqs = 1 / P + np.linspace(-0.002, 0.002, 2001)
    best = (
        1
        / freqs[
            np.argmax(
                LombScargle(z.bjd, z.flux, nterms=2).power(freqs, method="fastchi2")
            )
        ]
    )
    init = (best / P - 1) * 365.25 * 1440
    for nh in [3, 5]:
        for flat in [False, True]:
            res, p, design, unc = fit(
                "pup", z, nh=nh, flat=flat, anchor=e, initial=[init, 0]
            )

            def local(a, nh=nh, flat=flat, e=e, init=init):
                return fit("pup", a, nh=nh, flat=flat, anchor=e, initial=[init, 0])[0][
                    2
                ]

            time = (z.bjd - e) / 365.25
            groups = np.floor((z.bjd - 2451544.5) / 365.25 + 0.5)
            jack = np.array([local(z[groups != g]) for g in groups.unique()])
            fac = P * 60 / 365.25
            out.append(
                [
                    idx,
                    nh,
                    flat,
                    len(z),
                    e,
                    best,
                    res[2] * fac,
                    fac * jack.std() * np.sqrt(len(jack) - 1),
                    res[6],
                    res[7],
                ]
            )
df = pd.DataFrame(
    out,
    columns="column harmonics flat N mean_hjd period_grid_d delta_period_s jack_s pdot_s_yr err30".split(),
)
df.to_csv("historical.csv", index=False, float_format="%.11g")
print(df.round(7).to_string(index=False))
