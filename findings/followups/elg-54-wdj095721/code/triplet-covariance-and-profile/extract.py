"""Read public DESI DR1 cframes. Set cache to a directory with local files to reuse."""

from pathlib import Path
import numpy as np, requests, io
from astropy.io import fits

root = Path(__file__).resolve().parent


def frame(night, exp, cam, cache):
    name = f"cframe-{cam}-{exp:08d}.fits.gz"
    url = f"https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/exposures/{night}/{exp:08d}/{name}"
    if cache is not None:
        return fits.open(Path(cache) / name)
    import gzip

    r = requests.get(url, timeout=240)
    r.raise_for_status()
    return fits.open(io.BytesIO(gzip.decompress(r.content)))


def main(cache=None):
    data = []
    for night, exp in [(20211107, 107867), (20211119, 109541)]:
        for band, lo, hi in [("z", 8320, 8810), ("b", 5100, 5240), ("r", 6490, 6640)]:
            with frame(night, exp, band + "8", cache) as h:
                m = h["FIBERMAP"].data
                i = np.flatnonzero(m["TARGETID"] == 39633126514756589)[0]
                assert m["FIBER"][i] == 4394
                w = h["WAVELENGTH"].data
                x = (w >= lo) & (w <= hi)
                y = h[0].data[:, x]
                v = h["IVAR"].data[:, x]
                v[h["MASK"].data[:, x] != 0] = 0
                sky = (m["OBJTYPE"] == "SKY") & (m["FIBERSTATUS"] == 0)
                print(night, band, sky.sum())
                for j in [i, i - 1, i + 1]:
                    data.extend(
                        zip([exp] * sum(x), [m["FIBER"][j]] * sum(x), w[x], y[j], v[j])
                    )
                if band == "z":
                    np.savetxt(
                        root / f"sky{exp}.csv",
                        np.c_[w[x], y[sky].T, v[sky].T],
                        fmt="%.5g",
                        delimiter=",",
                        header="wavelength then sky fluxes then inverse variances",
                    )
    np.savetxt(
        root / "lines.csv",
        data,
        fmt="%.8g",
        delimiter=",",
        header="exposure,fiber,vacuum_A,flux,ivar",
    )


if __name__ == "__main__":
    main()
