"""Emission lines of J0750-0828 in public Keck LRIS blue-arm spectra (Keck Observatory Archive), five nights.
Run:  uv run --with numpy python measure_emission.py
keck_spectra.csv has one row per night and detector pixel (binned 2 x 2 at the telescope, not binned further): wavelength
as observed, in air, not corrected for the Earth's motion; the stacked star spectrum; blank sky 8 arcsec away in the same
slit; the single exposures in time order: all 10 of the first night, then the first 12 of 16, 25, 20 and 20 in the archive.
All are detector counts per pixel after subtraction of the neighbouring sky, NOT flux-calibrated: the slope of the spectrum
means nothing, equivalent widths do not need it. The wavelength scale comes from arc lamps (mostly of other nights), its zero
point from the 5577 A airglow line: good to about 0.5 A (1.5 A on 2025-01-29); the star's place in the 1-arcsec slit can
shift lines by some 0.5 A more, so do not read velocities from this table.
Programmes and first to last frame used: C415 LB.20231008.52861.29 to 55552.50; C411 LB.20231107.44827.49 to 46249.37;
C392 LB.20250129.36688.40 to 38084.78; C405 LB.20250304.31765.99 to 33164.92 and LB.20250520.21542.44 to 22939.35.
Equivalent width here = line area divided by the local continuum, in Angstrom, positive for emission.
Errors: 500 random redraws of the exposures of a night, so they hold noise and real changes between exposures."""
import numpy as np

LINES = {'H-beta': (4861.3, 32), 'He II 4686': (4685.7, 24), 'H-gamma': (4340.5, 32), 'He I 4471': (4471.5, 20)}  # centre, half window
OTHERS = [(4101.7, 30), (4388, 14), (4541.6, 14), (4640, 14), (4713, 12), (4922, 14), (5016, 14), (5199, 6), (5411.5, 16)]  # kept out of the continuum
BLANKS = [4260, 4430, 4505, 4590, 4775, 5110, 5240, 5290, 5340, 5480]  # away from the usual lines; half window 20

night = np.loadtxt('keck_spectra.csv', delimiter=',', skiprows=1, usecols=0, dtype=str)
values = np.genfromtxt('keck_spectra.csv', delimiter=',', skip_header=1, usecols=range(1, 16))
rng = np.random.default_rng(1)

def stack(frames, wave):  # bring every exposure to the same level, then take the median (removes cosmic rays)
    level = np.median(frames[:, (wave > 4000) & (wave < 5300)], axis=1)
    return np.median(frames / level[:, None], axis=0) * np.median(level)

def width(wave, spec, centre, half, sky=None):  # equivalent width; with sky: what the leftover sky alone would give
    side = (abs(wave - centre) > half + 4) & (abs(wave - centre) < half + 49)
    for c, h in list(LINES.values()) + OTHERS:
        side &= abs(wave - c) > h
    inside = abs(wave - centre) <= half
    continuum = np.polyval(np.polyfit(wave[side] - centre, spec[side], 1), wave[inside] - centre)
    return np.sum((spec[inside] / continuum - 1 if sky is None else sky[inside] / continuum) * np.gradient(wave)[inside])

for n in np.unique(night):
    wave, star, sky = values[night == n, :3].T
    frames = values[night == n, 3:].T
    frames = frames[~np.isnan(frames[:, 0])]  # the first night has 10 exposures here, the others 12
    draws = [stack(frames[rng.integers(0, len(frames), len(frames))], wave) for _ in range(500)]
    print(f'{n}, {len(frames)} exposures')
    for name, (c, h) in LINES.items():
        error = np.std([width(wave, d, c, h) for d in draws])
        print(f'   {name:11s}{width(wave, star, c, h):5.1f} +- {error:4.1f} A    blank sky, same window: {width(wave, star, c, h, sky):+.1f} A')
    blank = np.array([width(wave, star, c, 20) for c in BLANKS])
    print(f'   ten line-free windows: mean {blank.mean():+.1f}, scatter {blank.std(ddof=1):.1f}, largest {blank[abs(blank).argmax()]:+.1f} A')
