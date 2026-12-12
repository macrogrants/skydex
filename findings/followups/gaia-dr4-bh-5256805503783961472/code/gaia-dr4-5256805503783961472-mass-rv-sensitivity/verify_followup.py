"""Offline checks for Gaia DR4 5256805503783961472. Masses in solar units."""
import json
import math
from pathlib import Path

data = json.loads(Path(__file__).with_name("results.json").read_text())


def basis(day, orbit):
    e = orbit["eccentricity"]
    omega = orbit["omega_rad"]
    mean = orbit["M_J2017_5_rad"] + math.tau * (day - 2739.375) / orbit["period_d"]
    # E - e sin E is monotone. Bracket the root within mean +/- e.
    low, high = mean - e, mean + e
    for _ in range(56):
        E = (low + high) / 2
        if E - e * math.sin(E) < mean:
            low = E
        else:
            high = E
    nu = math.atan2(math.sqrt(1 - e**2) * math.sin(E), math.cos(E) - e)
    return math.cos(nu + omega) + e * math.cos(omega)


def fit(rows, orbit):
    points = [(basis(t, orbit), v, s**-2) for t, v, s in rows]
    total = sum(w for x, y, w in points)
    a, b = [sum(p[i] * p[2] for p in points) / total for i in (0, 1)]
    norm = sum(w * (x - a)**2 for x, y, w in points)
    k = sum(w * (x - a) * (y - b) for x, y, w in points) / norm
    improvement = sum(w * ((y-b)**2 - (y-b-k*(x-a))**2) for x, y, w in points)
    return [abs(k), norm**-0.5, improvement, b-k*a, k]


def companion(f, host):
    lo, hi = 0., 100.
    for _ in range(56):
        m = (lo + hi) / 2
        if m**3 < f * (host + m)**2:
            lo = m
        else:
            hi = m
    if abs(m**3 / (host + m)**2 - f) > 1e-12:
        raise ValueError("Mass function residual")
    return m


def summary(values):
    values.sort()
    result = []
    for p in (.16, .50, .84):
        index = (len(values)-1) * p
        i = int(index)
        result.append(values[i] + (index-i)*(values[i+1]-values[i]))
    return result + [sum(m > 2.2 for m in values)/len(values)]


def check(label, actual, expected):
    rounded = [round(x, 8) for x in actual]
    if rounded != expected:
        raise ValueError((label, rounded, expected))
    print(label, rounded)


def main():
    rows = data["rv"]
    subset = [r for r in rows if round(r[0], 3) != 2170.288]
    pairs = data["mass"]["pairs"]
    if (len(rows), len(subset), len(pairs)) != (13, 12, 25000):
        raise ValueError("Unexpected sample size")
    for name, orbit in data["orbits"].items():
        for key, sample in (("all", rows), ("omit", subset)):
            check(name+" "+key, fit(sample, orbit), orbit[key])
        # Kepler's third law in AU, Julian years and solar masses.
        axis = orbit["axis_mas"] / (orbit["parallax_mas"] + data["correction_mas"])
        f = axis**3 / (orbit["period_d"]/365.25)**2
        check(name+" f", [f], [orbit["f_solar"]])
    for key in ("uniform", "fixed"):
        masses = [companion(f/100000, h/100000 if key == "uniform" else 4.21732)
                  for f, h in pairs]
        check(key, summary(masses), data["mass"][key])
    print("Zero drift at eight decimal places.")


if __name__ == "__main__":
    main()
