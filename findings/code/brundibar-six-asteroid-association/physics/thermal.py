#!/usr/bin/env python3
"""Forward-time drift in au/Myr. Run python thermal.py [path/to/six.csv] > thermal.csv.

Vokrouhlický et al. (2015), arXiv:1502.01249 §2.1, Eqs. 1–3, large sphere.
The thermal and spin inputs below are scenarios, not measurements or priors.
"""
import csv
from math import pi, sqrt
from pathlib import Path
import sys

AU = 149597870700.0
MYR = 365.25 * 86400 * 1e6
MU, C, SIGMA = 1.3271244e20, 299792458.0, 5.670374419e-8
EMISSIVITY, PHASE_INTEGRAL = 0.90, 0.3926
TARGETS = {"533837": -0.00010, "824553": 0.00007}
# Geometric albedo, bulk density (kg/m³), thermal inertia (SI), period (h)
CASES = {
    "reference": (0.15, 2500., 200., 6.),
    "dark": (0.05, 2500., 200., 6.),
    "bright": (0.25, 2500., 200., 6.),
    "dense": (0.15, 3300., 200., 6.),
    "low_inertia": (0.15, 2500., 50., 6.),
    "fast": (0.15, 2500., 200., 3.),
    "seasonal_test": (0.25, 2500., 1000., 6.),
    "weak_test": (0.05, 3300., 1200., 6.),
}


def model(H, a, pV, rho, gamma, period):
    D = 1329e3 * 10**(-H/5) / sqrt(pV)  # diameter in m
    alpha = 1 - PHASE_INTEGRAL * pV
    flux = 1361 / a**2
    n = sqrt(MU / (a*AU)**3)
    omega = 2*pi / (period*3600)
    T = (alpha * flux / (EMISSIVITY * SIGMA))**0.25
    scale = gamma / (EMISSIVITY * SIGMA * T**3)
    phi = 3 * flux / (2 * D * rho * C)
    factor = alpha * phi / n * MYR / AU

    def response(theta):
        return 0.5 * theta / (1 + theta + 0.5*theta**2)  # positive -W

    tw, tn = scale * sqrt(omega), scale * sqrt(n)
    d, s = (8/9) * factor * response(tw), (4/9) * factor * response(tn)
    # Net drift = d*x - s*(1-x²), x = cos(obliquity) in [-1, 1].
    # The minimum is at the vertex clamped to that interval, the maximum at +1.
    x_min = max(-1., -d/(2*s))
    least = d*x_min - s*(1 - x_min*x_min)
    return dict(D_km=D/1000, T_subsolar_K=T, theta_spin=tw, theta_orbit=tn,
                diurnal_amp=d, seasonal_amp=s, min_rate=least, max_rate=d)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]/"materials"/"six.csv"
    with path.open(newline="") as stream:
        data = {row["number"]: row for row in csv.DictReader(stream)}
    writer = None
    for number, rate in TARGETS.items():
        row = data[number]
        H, a, e = (float(row[key]) for key in ("H_JPL", "a_osc_au", "ecc_osc"))
        for case, (pV, rho, gamma, period) in CASES.items():
            m = model(H, a, pV, rho, gamma, period)
            # For prograde rotation 0 < x <= 1 the range is (-s, d].
            record = dict(number=number, trial_rate=rate, H=H, a_au=a, ecc=e, case=case,
                          pV=pV, rho_kg_m3=rho, inertia_SI=gamma, period_h=period, **m,
                          reachable=m["min_rate"] <= rate <= m["max_rate"],
                          reachable_cos_positive=-m["seasonal_amp"] < rate <= m["max_rate"])
            if writer is None:
                writer = csv.DictWriter(sys.stdout, fieldnames=record.keys(), lineterminator="\n")
                writer.writeheader()
            writer.writerow({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in record.items()})


if __name__ == "__main__":
    main()
