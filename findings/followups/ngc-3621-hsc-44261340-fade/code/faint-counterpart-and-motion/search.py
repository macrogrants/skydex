"""Search all grid positions rather than relying on peak detection."""

from motion import *

g = grid(120, 0.025).reshape(-1, 2)
g = g[radius(g) <= 3.000001]
late_grid = np.array(
    [np.concatenate([phot(frame, s) for s in np.array_split(g, 12)]) for frame in late]
)
nn = np.sum(np.isfinite(late_grid), axis=0)
print(
    "Grid points by number of usable exposures (0 to 4)", np.bincount(nn, minlength=5)
)
late_median = np.nanmedian(late_grid, axis=0)
late_median[nn < 3] = np.nan
print(
    "Number with 3+ exposures at least half as bright as target in 2003",
    (late_median >= 0.5 * denom).sum(),
)
for r in [0.1, 0.5, 1, 1.5, 3]:
    k = np.nanargmax(np.where(radius(g) <= r, late_median, np.nan))
    old = np.nanmedian([phot(frame, [g[k]])[0] for frame in early])
    print(
        "Within",
        r,
        "arcsec, max at",
        g[k],
        "2003 & 2023 % of original",
        np.round(100 * np.array([old, late_median[k]]) / denom, 2),
        "individual 2023 fluxes",
        late_grid[:, k].round(3),
    )
np.savez_compressed("grid.npz", xy=g, flux=late_grid)
