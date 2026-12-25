"""Dust emission model for NGC 253 and NGC 3621. Run shared.py to compare fits.
Calendar years, wavelengths in microns, flux density in microjanskys, power in solar units.
"""

import csv
import json
from datetime import date
from pathlib import Path
import numpy as np

base = Path(__file__).resolve().parent
_terms = json.loads((base / "thermal-terms.json").read_text())
with (base / "thermal-bands.csv").open() as f:
    rows = csv.reader(f)
    fields = next(rows)
    _response = dict(zip(fields, np.array(list(rows), dtype=float).T))
logT = _response.pop("log_kelvin")


def dataset(g):
    return _terms[str(g)]


def band(b):
    return _response[b]


def year(t):
    if isinstance(t, str):
        d = date.fromisoformat(t)
        return d.year + (d - date(d.year, 1, 1)).days / 365.25
    return t


def design(g, terms, event, law, scale, n=32, tau=None):
    tt0 = year("2009-10-22") if g == 253 else year("2013-01-02")
    a0 = tt0 - event
    init, rate = np.meshgrid(np.geomspace(100, 1800, n), np.linspace(0, 1, 7))
    init, rate = init.ravel(), rate.ravel()

    def history(u):
        if law in ["radial", "screen"]:
            return 1.0, -np.expm1(-scale / (1 + rate * (u - a0) / a0) ** 2) / (-np.expm1(-scale))
        if law == "cover":
            return 1.0, -np.expm1(-scale * (a0 / u) ** 2) / (-np.expm1(-scale))
        alpha = {"steady": 0, "contract": 2 / 3, "prompt": 5 / 3, "delayed": 5 / 3}[law]
        cov = (
            1.0
            if tau is None
            else -np.expm1(-tau / (1 + rate * (u - a0) / a0) ** 2) / (-np.expm1(-tau))
        )
        return ((u + scale) / (a0 + scale)) ** (-alpha), cov

    def flux(yr, b):
        power, cover = history(yr - event)
        radius = 1 + rate * (yr - tt0) / a0
        T = init * power**0.25 / radius**0.5
        return (
            power
            * cover
            * np.interp(np.log(T), logT, band(b), left=0)
            / (3.5 if g == 253 else 6.64) ** 2
        )

    A = np.array([sum(k * flux(t, b) for k, t, b in items) for name, y, sd, items in terms])
    return A, init, rate, history(2024.45 - event)
