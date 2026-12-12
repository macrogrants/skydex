#!/usr/bin/env python3
"""Reconstruct the tabulated orbit of TYC 7630-2173-1 using Python 3.

The period, eccentricity, amplitude and systemic velocity are inputs from
the joint solution. The table gives a periastron date but no time of day.
Use the J2017.5 reference hour (09:00) for that date. Estimate omega from
the four rounded model velocities, separately from the measured velocities.
This checks the tabulation and propagates the orbit. It does not repeat the
astrometric fit or independently test the ground predictions.
"""
from datetime import datetime, timedelta
import json
import math
from pathlib import Path

EPOCH = datetime(2010, 1, 1)
PERI = datetime(2024, 5, 20, 9)
P, ECC, K, GAMMA = 2611, 0.584, 17.17, 43.19


def days(date):
    return (date - EPOCH).total_seconds() / 86400


def rv(t, omega):
    """Keplerian radial velocity in km/s for days since J2010.0."""
    mean = math.tau * ((t - days(PERI)) % P) / P
    anomaly = mean
    for _ in range(20):
        step = (anomaly - ECC * math.sin(anomaly) - mean) / (1 - ECC * math.cos(anomaly))
        anomaly -= step
        if abs(step) < 1e-13:
            break
    else:
        raise ArithmeticError("Kepler equation failed to converge")
    true = math.atan2(math.sqrt(1 - ECC**2) * math.sin(anomaly), math.cos(anomaly) - ECC)
    w = math.radians(omega)
    return GAMMA + K * (math.cos(true + w) + ECC * math.cos(w))


def calculate(data):
    ground = data["ground"]
    gaia = data["gaia"]
    if len(gaia) != 36 or len(ground) != 4:
        raise ValueError("Expected 36 Gaia and four ground epochs")

    def loss(w):
        return sum((rv(row["day"], w) - row["table_kms"])**2 for row in ground)

    coarse = min(range(360), key=loss)
    omega = min(range(100 * coarse - 100, 100 * coarse + 101),
                key=lambda i: loss(i / 100)) / 100
    predictions = {}
    for row in ground:
        v = rv(row["day"], omega)
        if round(v, 1) != row["table_kms"]:
            raise ValueError("Ground prediction differs on " + row["date"])
        predictions[row["date"]] = round(v, 6)
    residuals = [v - rv(t, omega) for t, v, error in gaia]
    forecast = {datetime(y, m, 1) for y in range(2026, 2032) for m in range(1, 13)}
    forecast.add(datetime(2026, 12, 12))
    forecast.add(PERI + timedelta(days=P))
    return {
        "period_days": P, "eccentricity": ECC, "K_kms": K, "gamma_kms": GAMMA,
        "reconstructed_omega_deg": omega, "periastron": PERI.isoformat(),
        "next_periastron": (PERI + timedelta(days=P)).isoformat(),
        "ground_predictions_kms": predictions,
        "gaia_residual_rms_kms": round(math.sqrt(sum(r*r for r in residuals) / len(gaia)), 6),
        "gaia_residuals_kms": [round(r, 6) for r in residuals],
        "ephemeris_kms": {d.isoformat(): round(rv(days(d), omega), 6) for d in sorted(forecast)}
    }


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    result = calculate(data)
    if result != data["reference"]:
        raise SystemExit("Mismatch against reference calculations")
    print(json.dumps(result, indent=2))
    print("PASS | 36 Gaia epochs, four ground predictions, 74 forecast epochs | zero drift")
