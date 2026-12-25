"""Recalculates the brightness and dust numbers of the entry from light.csv and dust_series.csv. Python 3, nothing to install."""
import csv
import math
import pathlib

HERE = pathlib.Path(__file__).parent


def table(name):
    lines = [x for x in open(HERE / name, encoding="utf-8") if not x.startswith("#")]
    return list(csv.DictReader(lines))


light, dust = table("light.csv"), table("dust_series.csv")

print("1. Red light before the fading (plates)")
print("  ", ", ".join(f"{r['year']}: {r['magnitude']}" for r in light if r["color"] == "red" and float(r["year"]) < 2000))

print("2. Fall in deep red light, 1999 to August 2016")
AB_1999 = 14.0  # DENIS I = 13.62 (Vega) is about 14.0 on the AB scale (value of the study)
i2016 = next(float(r["magnitude"]) for r in light if r["band"] == "i (AB)")
print(f"   {AB_1999} -> {i2016}: {i2016 - AB_1999:.1f} magnitudes, 1/{10 ** (0.4 * (i2016 - AB_1999)):.0f} of the light")

print("3. Fall in the near infrared, 1999 to March 2017")
for band in "JH":
    v = [float(r["magnitude"]) for r in light if r["band"] == band]
    print(f"   {band}: {v[0]} -> {v[1]}: {v[1] - v[0]:.2f}")

late = [r for r in dust if float(r["year"]) > 2014]
t = [float(r["year"]) for r in late]
c = [float(r["color"]) for r in late]
n = len(t)
mt, mc = sum(t) / n, sum(c) / n
sxx = sum((x - mt) ** 2 for x in t)
slope = sum((x - mt) * (y - mc) for x, y in zip(t, c)) / sxx
rest = [y - mc - slope * (x - mt) for x, y in zip(t, c)]
err = math.sqrt(sum(q * q for q in rest) / (n - 2) / sxx)
print(f"4. Dust, color 3.4 minus 4.6 micrometers, {n} visits: redder by {slope:.3f} +- {err:.3f} magnitudes a year")


def median(v):
    v = sorted(v)
    return v[len(v) // 2] if len(v) % 2 else 0.5 * (v[len(v) // 2 - 1] + v[len(v) // 2])


last = [r for r in dust if float(r["year"]) > 2022]
t0, t1 = float(dust[0]["T_no_dust"]), median([float(r["T_no_dust"]) for r in last])
print(f"5. One black body through both bands (rough): {t0:.0f} K in 2010, {t1:.0f} K in 2022 to 2024 (middle of {len(last)} visits)")


def planck(um, kelvin):
    return um ** -5 / (math.exp(14387.77 / (um * kelvin)) - 1)


w2 = median([float(r["w2"]) for r in last])
area = 10 ** (-0.4 * (w2 - float(dust[0]["w2"]))) * planck(4.6, t0) / planck(4.6, t1)
print(f"   light of the dust, late against 2010, by the same sum: {area * (t1 / t0) ** 4:.2f}")
print(f"   at 4.6 micrometers the last visit is {float(dust[-1]['w2']) - float(dust[0]['w2']):.2f} magnitudes fainter than 2010")
