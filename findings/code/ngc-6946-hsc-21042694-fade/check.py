"""Run python3 check.py with the CSVs alongside it.

Recalculate summary statistics for HSC 21042694, without downloading images.
Flux densities are in microjanskys. Hubble aperture values include nearby light.
The January comparison uses fitted peaks and a different filter. Only F814W
directly brackets the red decline. The simulations share sky backgrounds.
"""
from datetime import date
import csv
from math import hypot
from pathlib import Path
from statistics import median


def read(name):
    with Path(__file__).with_name(name + ".csv").open() as f:
        return list(csv.DictReader(f))


def values(rows, column):
    return [float(r[column]) for r in rows]


h = read("hubble")
bright, faint = [date.fromisoformat(r["start_date"]) for r in h[-2:]]
red = values(h[-2:], "F814W_aperture_uJy")
d, m = values(h[-2:], "Dec_Mar_matched_uJy")
print("F814W bracket in days", (faint-bright).days, "to Jan 25", (date(2019,1,25)-bright).days)
print("Oct 13 to Dec 10", (bright-date(2018,10,13)).days)
print(f"Red light lost {1-red[1]/red[0]:.1%}, after matching {1-m/d:.1%} (factor {d/m:.2f})")
assert (faint-bright).days == 106 and 5.2 < d/m < 5.4

# In hubble.csv the 2001 value is locally normalized. In early.csv
# 2001 and 2010 have matched profiles and a larger 0.20 arcsecond aperture.
early = read("early")
ratios = [float(r["normalized_2001_uJy"])/float(r["matched_2010_uJy"]) for r in early]
print("2001/2010 combined, four individual, median stack", [round(x, 3) for x in ratios])
assert 0.34 < ratios[0] < 0.35 and max(ratios[1:5]) < 0.52

stars = read("neighbors")
old = values(stars,"raw_2001_uJy")
ref = values(stars,"matched_2010_uJy")
scale = median(g/f for g,f in zip(old[1:],ref[1:]))
diff = [g/scale-f for g,f in zip(old,ref)]
assert abs(old[0]/scale/ref[0]-ratios[0]) < 1e-6
assert len(diff)==59 and min(diff[1:])>diff[0]
print("Larger deficits in 2001 among 58 local comparisons",sum(x<=diff[0] for x in diff[1:]))

target, *broad = read("colors")
close = [r for r in broad if r["close_control"]=="True"]
assert target["id"]=="0" and len(close)==18 and len(broad)==68
green = float(target["Jan_F547M_uJy"])
for controls in (close, broad):
    predicted = [float(r["Jan_F547M_uJy"])*float(target["Dec_F606W_uJy"]) /
                 float(r["Dec_F606W_uJy"]) for r in controls]
    print(f"F547M expected {median(predicted):.5f}, measured {green:.5f}, "
          f"as low {sum(x<=green for x in predicted)}/{len(predicted)}")
for r in read("injections"):
    if float(r["offset_arcsec"])==0.01:
        print(f"Added {float(r['added_uJy']):.5f}, as faint {r['as_faint_or_fainter']}/{r['trials']}")

for band in ("3.6","4.5"):
    rows = [r for r in read("october") if r["band_um"]==band]
    flux = sum(values(rows,"numerator"))/sum(values(rows,"weight"))
    print(f"October {band} um change {flux:+.3f}, positive {sum(x>0 for x in values(rows,'difference_uJy'))}/{len(rows)}")

# Fit scores order positions. Their scale is arbitrary. The uncertainty
# experiment uses a separate coarse grid, with 8.55 uJy injected.
fixed = [r for r in read("positions") if r["position"]!="free"]
free = next(r for r in read("positions") if r["position"]=="free")
rank = sorted(fixed, key=lambda r: -float(r["fit_score"]))
assert [r["position"] for r in rank[:2]]==["0","3"]
for r in (rank[0], rank[1], free):
    print("Position", r["position"], "offset in arcsec", round(hypot(float(r["east_arcsec"]),float(r["north_arcsec"])),3))
c = read("confusion")
print("Median grid error in arcsec", round(median(values(c,"grid_error_arcsec")),3))
wins = [sum(x>0 for x in values(c,"target_lead_if_"+src)) for src in ("target","neighbor")]
print("Target wins if target or neighbor brightened", wins, "out of", len(c))
assert wins==[86,28] and len(c)==109

# I-band changes are approximate Hubble-equivalent differences relative to March.
for r in read("recovery"):
    print(r["date"],r["calibration"],f"{float(r['change_uJy']):+.3f}",
          "full returns measured as faint", r["recoveries_as_faint_or_fainter"], "of", r["trials"])
rband = read("red")
print("R band nights and exposures", len(rband), sum(int(r["exposures"]) for r in rband))
for r in read("sensitivity"):
    if float(r["added_uJy"])==0.3:
        print(f"Median R band recovery at 0.30 uJy {float(r['median_fraction']):.1%}")

# Each reduction uses six colors on six dates at the same 100 nearby locations.
tests = read("thermal")
assert len(tests)==2 and all(int(r["controls"])==100 for r in tests)
for r in tests:
    assert abs(float(r["centered45_uJy"])) < float(r["scatter45_uJy"])
    print("Thermal comparison", r["reference"], r["any_day"], "of",r["controls"],"matched October on some date")

# Follow-up checks using the original detector responses.
core, *controls = read("cores")
assert len(controls) == 27
rat = float(core["actual"])/float(core["pred"])
radius = hypot(float(core["dE"]),float(core["dN"]))
assert .299 < rat < .301 and .018 < radius < .020
assert min(values(controls,"ratio")) > .66
print(f"Old camera response {rat:.1%} at {radius:.4f} arcsec, controls {median(values(controls,'ratio')):.1%}")
errors = read("exchange")
variants = sorted(set(r["variant"] for r in errors))
assert len(variants) == 5
for variant in variants:
    folds = [r for r in errors if r["variant"]==variant]
    cost = sum(values(folds,"change"))
    assert cost > 0
    print(variant, "additional held-out error", round(cost,2))
ground = read("ground")
assert [len(r["exposures"].split()) for r in ground[:3]] == [4,10,10]
# The paired result recenters the two-night mean on the same 141 controls.
joint = float(ground[-1]["contrast_uJy"])
assert .118 < joint < .120 and int(ground[-1]["controls"]) == 141
print("2023 mean increase",round(joint,3),"full returns as faint",ground[-1]["full_return_as_faint"],"/",ground[-1]["controls"])
for r in read("depth"):
    added = float(r["F"])*float(r["transfer"])-float(r["faint"])
    assert abs(added-float(r["plant"]))<1e-6
    if r["year"]=="2014":
        print(f"Added {added:.3f} uJy, recovered above threshold {float(r['detect']):.1%}")
for r in read("schedule"):
    inc = float(r["trial_uJy"])*float(r["transfer_min"])-float(r["March_uJy"])
    assert abs(inc-float(r["increase_uJy"]))<1e-6
    assert 0 <= float(r["bound_uJy"])-float(r["trial_uJy"]) < .001
    print("Adopted four-date floor",r["trial_uJy"],"minimum response",r["transfer_min"],"change",round(inc,3))
