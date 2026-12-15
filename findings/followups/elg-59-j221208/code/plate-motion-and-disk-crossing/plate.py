"""Re-extract 1950 POSS-I O plate A3KE and match brighter field stars."""

from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
import numpy as np, io, requests

root = Path(__file__).resolve().parent


def measure(data, stars):
    h = fits.open(io.BytesIO(data))[0]
    w = WCS(h.header)
    y, x = np.indices(h.data.shape)
    raw = np.loadtxt(root / "star.csv", delimiter=",")
    rows = []
    for ra, dec, ma, md, G in [list(raw[[0, 1, 5, 6]]) + [19.666], *stars]:
        dx = ma * (1950.54 - 2017.5) / 3.6e6 / np.cos(np.radians(dec))
        dy = md * (1950.54 - 2017.5) / 3.6e6
        i, j = w.world_to_pixel_values(ra + dx, dec + dy)
        if not (10 < i < 228 and 10 < j < 228):
            continue
        r = np.hypot(x - i, y - j)
        bg = np.median(h.data[(r > 6) & (r < 10)])
        weight = np.maximum(h.data - bg - 600, 0) * (r < 4)
        if weight.max() < 2000:
            continue
        a, b = w.pixel_to_world_values(
            np.average(x, weights=weight), np.average(y, weights=weight)
        )
        rows.append(
            [
                G,
                i,
                j,
                (a - ra - dx) * 3600 * np.cos(np.radians(dec)),
                (b - dec - dy) * 3600,
            ]
        )
    np.savetxt(
        root / "plate.csv",
        rows,
        delimiter=",",
        fmt="%.7g",
        header="G,predicted_x,predicted_y,residual_E_arcsec,residual_N_arcsec",
    )


if __name__ == "__main__":
    f = requests.get(
        "https://archive.stsci.edu/cgi-bin/dss_search?v=poss1_blue&r=333.034654&d=18.501573&e=J2000&h=4&w=4&f=fits&c=none",
        timeout=90,
    )
    r = requests.post(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        data=dict(
            REQUEST="doQuery",
            LANG="ADQL",
            FORMAT="csv",
            QUERY="select ra,dec,pmra,pmdec,phot_g_mean_mag from gaiadr4.gaia_source where phot_g_mean_mag<19.3 and pmra is not null and 1=contains(point(ra,dec),circle(333.034654,18.501573,0.05))",
        ),
        timeout=150,
    )
    measure(f.content, np.loadtxt(io.StringIO(r.text), skiprows=1, delimiter=","))
