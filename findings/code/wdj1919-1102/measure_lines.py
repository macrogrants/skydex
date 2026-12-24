"""WDJ1919-1102: how strong the broad sodium, magnesium and calcium absorption is in its public SDSS spectrum.

Run in this folder:  uv run --with numpy python measure_lines.py

spectrum.csv: SDSS DR20, field 100534, MJD 60083 (2023-05-19), catalogue id 27021598688515825, one 900 s exposure.
Every pixel is kept (no binning). Wavelengths are vacuum, as in the archive file, not shifted to the star's rest frame.
Pixels the archive marks as unusable have an empty error and are skipped. The sky column is the night-sky light it subtracted.
Equivalent width (EW, in angstroms, A) = area of the dip below a smooth continuum, divided by that continuum. The continuum
is a line or a parabola fitted on both sides of the box, in five versions. All pixels count equally in the fit: weights
from the archive errors pull the continuum 3 to 4% low, because those errors grow with the flux (last table).
Control: the same boxes at places without these lines, away from strong air bands and the 5577 A line of the night sky.
The second calcium line, 8664 A, should be weaker than 8544 A; it is listed for completeness and is not detected by itself.
"""
import numpy as np
wave, flux, err, sky = np.genfromtxt('spectrum.csv', delimiter=',', skip_header=1, unpack=True)
step = np.gradient(wave)
CONTINUA = ((90, 1), (140, 1), (200, 1), (200, 2), (260, 2))    # reach beyond the box edge (A), polynomial degree
# name, centre, half-width, gap between box and continuum (A)
LINES = (('Na D 5895', 5894.6, 75, 10), ('Mg 4990-5190', 5090, 100, 10), ('Ca II 8544', 8544.4, 25, 45), ('Ca II 8664', 8664.5, 25, 12))
STAR, AIR = ((3500, 5230), (5790, 6000), (8460, 8720)), ((5560, 5595), (6860, 6950), (7150, 7340), (7580, 7720), (8930, 10400))
inside = lambda ranges: np.any([(wave > a) & (wave < b) for a, b in ranges], axis=0)
good = np.isfinite(err) & ~inside(AIR[:1])
def width(centre, half, gap, reach, degree, ok=good, weight=np.ones(len(wave))):
    """EW and its error (pixel noise and continuum fit together)"""
    x = wave - centre
    side, box = ok & (abs(x) > half + gap) & (abs(x) < half + reach), ok & (abs(x) < half)
    if min((side & (x < 0)).sum(), (side & (x > 0)).sum()) < 10: return np.nan, np.nan
    powers = np.vander(x / 100, degree + 1); fit = np.linalg.pinv(powers[side] * weight[side, None]) * weight[side]
    cont = powers[box] @ fit @ flux[side]
    from_fit = (flux[box] * step[box] / cont ** 2) @ powers[box] @ fit * err[side]
    return np.sum((1 - flux[box] / cont) * step[box]), np.hypot(np.linalg.norm(step[box] * err[box] / cont), np.linalg.norm(from_fit))
def table(line, **options): return np.array([width(*line[1:], *c, **options) for c in CONTINUA])
def show(name, t): print(f'{name:13s}', '  '.join(f'{v:4.1f} +- {e:.1f}' for v, e in t), f'  range {t[:, 0].min():.1f} to {t[:, 0].max():.1f}')
print('EW in A for five continua (reach in A, degree):', *CONTINUA)
for line in LINES: show(line[0], table(line))
print('Sodium with the pixels under the night-sky sodium line (within 9 A) left out, counted as no absorption: a lower limit')
show('Na D 5895', table(LINES[0], ok=good & ~(abs(wave - 5894.6) < 9)))
x = abs(wave - 5894.6); near, wings = good & (x > 85) & (x < 215), good & (x > 9) & (x < 75)
missing, glow = flux[near].mean() - flux[wings].mean(), sky[wings].mean() - sky[near].mean()
print(f'Broad glow of the sky, 9 to 75 A from sodium, in the flux unit of the file: star {missing:.2f} below its surroundings, sky {glow:.2f} above its own;',
      f'to fake the dip, the subtracted sky would have to be {100 * missing / glow:.0f}% too high')
for title, weight in (('equal weights', np.ones(len(wave))), ('archive-error weights', 1 / np.where(good, err, 1))):
    print(f'\nControl, {title}: the same boxes at blank places every 10 A (they overlap)')
    for line in LINES:
        t, half = table(line, weight=weight), line[2]
        places = [x for x in np.arange(5250, 8930, 10.) if not any(x + half > a and x - half < b for a, b in STAR + AIR)]
        b = np.array([[width(x, *line[2:], *c, good & ~inside(STAR), weight) for x in places] for c in CONTINUA]); s = b[..., 0] / b[..., 1]
        sd = np.nanstd(s, axis=1); sigma = t[:, 0] / t[:, 1] / np.maximum(sd, 1)
        print(f'{line[0]:13s} {len(places)} places, about {len(places) * 5 / half:.0f} independent: mean {np.nanmean(b[..., 0]):+.1f} A,',
              f'sd {np.nanstd(b[..., 0]):.1f} A, largest {np.nanmax(b[..., 0]):.1f} A; sd / error {sd.min():.2f} to {sd.max():.2f};',
              f'line {t[:, 0].min():.0f} to {t[:, 0].max():.0f} A, {sigma.min():.1f} to {sigma.max():.1f} sigma')
