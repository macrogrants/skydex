"""NGC 4395, HSC 23257348. ICRS 186.43972638, +33.58254693 degrees.
Keep the four CSVs alongside this script. Runs on Python 3.8+ without packages.
Checks arithmetic on reduced photometry, without repeating image reductions.
uJy means microjanskys. The proposed nova classification remains provisional.
"""
import csv
from math import log10
from pathlib import Path
from statistics import median


def read(name):
    with Path(__file__).resolve().with_name(name + ".csv").open(newline="") as f:
        return list(csv.DictReader(f))


def check(result, expected):
    if result != expected:
        raise ValueError(f"Got {result}, expected {expected}")


# HST WFC3/UVIS, 27 March 2014. EE is the encircled fraction at 0.13
# arcsec. The loss term estimates light removed by annular sky subtraction.
# Filters were observed sequentially over almost five hours.
h = read("hubble")
check(len(h), 15)
for band, expected in zip(["F275W", "F336W", "F438W", "F555W", "F814W"],
                          [2.97, 5.42, 4.72, 5.05, 8.10]):
    rows = [r for r in h if r["filter"] == band]
    check(len(rows), 3)
    flux = median(float(r["aperture_uJy"]) / (float(r["EE"]) - float(r["loss"])) for r in rows)
    check(round(flux, 2), expected)
    print(band, round(flux, 2), "uJy, AB", round(23.9 - 2.5 * log10(flux), 2))

# Spitzer IRAC relative to 15 later visits in 2015-19. Each column assumes
# one variable source, at the optical position or 0.257 arcsec north.
# These are competing fits to the same data. Do not sum the columns.
s = read("irac")
check([round(float(r["optical_fit_uJy"]), 2) for r in s],
      [-0.28, -1.13, 6.08, 5.37, 2.14, 2.98])
check(int(s[4]["MJD_day"]) - int(s[2]["MJD_day"]), 129)
for r in s:
    print("IRAC", r["UTC"], r["band_um"], "um, optical or north in uJy",
          round(float(r["optical_fit_uJy"]), 2), round(float(r["north_fit_uJy"]), 2))

# XMM-Newton EPIC-pn 0.2-0.5 keV. Registered 10 arcsec aperture.
# December dates are in 2014. The other row pools all remaining visits.
# Net counts neither localize the emitter to a single star nor test identity.
x = read("xmm")
check([(r["window"], int(r["counts"]), round(float(r["background"]), 1)) for r in x],
      [("Dec28", 42, 8.9), ("Dec30", 6, 2.9), ("other", 74, 83.7)])
for r in x:
    rate = (int(r["counts"]) - float(r["background"])) / float(r["exposure_ks"])
    print("EPIC-pn", r["window"], "net counts per ks", round(rate, 3))

# HST M87 nova analogues (arXiv 2308.15599). Nearest two-band match
# within 0.35 mag in both filters, one epoch per nova. Positive F606W
# changes mean fading. Limit rows supply lower bounds, rows labeled "none" lack coverage.
# Nominal changes ignore errors. This forecast does not measure NGC 4395.
a = read("m87")
covered = [r for r in a if r["kind"] != "none"]
check(all(abs(float(r["days"]) - 31) <= 3.5 for r in covered), True)
detected = [float(r["decline_mag"]) for r in covered if r["kind"] == "meas"]
over = sum(float(r["decline_mag"]) > 0.5 for r in covered)
check((len(set(r["nova"] for r in a)), len(covered), len(detected), over, median(detected)),
      (20, 17, 15, 14, 0.93))
print(f"M87 analogues above 0.5 mag including limits: {over}/{len(covered)}")
print("Median decline among detections:", median(detected), "mag")

# Replay the additional reduced measurements without network requests.
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().with_name('update.py')),run_name='__main__')
