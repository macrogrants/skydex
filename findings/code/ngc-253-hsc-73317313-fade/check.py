"""NGC 253, HSC 73317313. ICRS 11.95491828, -25.23591332 degrees.
Keep the four CSVs alongside this script. Runs on Python 3.8+ without packages.
Checks arithmetic on reduced photometry, without repeating image reductions.
uJy means microjanskys. Negative forced values retain background fluctuations.
"""
import csv
from math import hypot, log10
from pathlib import Path
from statistics import median


def read(name):
    with Path(__file__).resolve().with_name(name + ".csv").open(newline="") as f:
        return list(csv.DictReader(f))


def check(result, expected):
    if result != expected:
        raise ValueError(f"Got {result}, expected {expected}")


# Detector profiles on a 0.13 arcsec aperture scale. Each injection has
# 1.12 uJy. Sky locations and frames recur, so trials are correlated.
frames = read("hubble")
late = [r for r in frames if r["UTC"][:4] in {"2020", "2025"}]
check((len(frames), len(late)), (7, 5))
hits = sum(int(r["hits99"]) for r in late)
trials = sum(int(r["trials"]) for r in late)
check((hits, trials), (66851, 66888))
for r in late:
    check(float(r["F814W_profile_uJy"]) < float(r["cut99_uJy"]) < float(r["site_min_uJy"]), True)
print(f"HST F814W injections above the field cut in later frames: {hits}/{trials}")

# HST totals are aperture corrected. For the other rows subtract the
# second epoch from the first. The i-band calibration uses nearby stars.
# Colors can bias the transfer to F814W. Shared references correlate errors.
timeline = read("timeline")
check([round(float(r["flux_uJy"]), 2) for r in timeline],
      [1.55, -0.06, 0.02, 1.99, 2.01, 0.06, 22.20, 21.38])
print("HST 2006 total AB magnitude:", round(23.9 - 2.5 * log10(float(timeline[0]["flux_uJy"])), 2))
for r in timeline[3:]:
    print(r["epoch"], "minus", r["subtract_epoch"], r["band"],
          round(float(r["flux_uJy"]), 2), "uJy, local scatter", round(float(r["local_scatter_uJy"]), 2))

# Spitzer IRAC 2006-08-12 versus 2015-16. The deep and sparse 4.5 um
# subsets share later images. Free offsets use a separate fit relative
# to HST. Agreement in position allows contributions from unresolved stars.
for r in read("irac"):
    decline = float(r["fixed_early_uJy"]) - float(r["fixed_late_uJy"])
    check(round(decline, 6), round(float(r["fixed_decline_uJy"]), 6))
    if r["sample"] == "all":
        check(round(decline), {"3.6": 213, "4.5": 147}[r["band_um"]])
        offset = hypot(float(r["free_east_arcsec"]), float(r["free_north_arcsec"]))
        print("IRAC", r["band_um"], "um decline", round(decline, 2), "uJy, free offset", round(offset, 3), "arcsec")

# JWST MIRI detector fits. Site 0 is the target. Other locations sample
# the same field. The two visits have no filters in common.
w = read("webb")
check((len(w), w[0]["site"]), (345, "0"))
colors = [float(r["2026_F1130W_uJy"]) - float(r["2026_F1000W_uJy"]) for r in w]
center = median(colors[1:])
scatter = 1.4826 * median(abs(x - center) for x in colors[1:])
check((round(colors[0], 2), round(scatter, 2)), (6.69, 1.98))
print("MIRI F1130W minus F1000W", round(colors[0], 2), "uJy, local scatter", round(scatter, 2))

# Evaluate the published inequality only. Each component must cool or
# stay at fixed temperature (25-1800 K), retain power and emissivity
# min(1,2 um/lambda)**beta (0 <= beta <= 2), and have radius <= 1.60
# times its 2023 radius. No repeat observation enters this calculation.
a, b = float(w[0]["2023_F770W_uJy"]), float(w[0]["2023_F2100W_uJy"])
bounds = [round(0.78 * a * x - 0.15 * b * y, 2) for x, y in [(1, 1), (0.9, 1.1)]]
check(bounds, [18.96, 15.91])
print("Conditional repeat F770W floor in uJy, nominal and adverse 10% shifts:", bounds)

# Replay the additional reduced measurements without network requests.
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().with_name('update.py')),run_name='__main__')
