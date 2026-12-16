from pathlib import Path
from urllib.request import urlretrieve
from albireo.library import _bosz_url, _bosz_wave_url, _BOSZ_FIXED, _read_bosz_shard
from albireo.grids import air_to_vacuum
import numpy as np


def get(url):
    p = Path(url.split("/")[-1])
    if not p.exists():
        urlretrieve(url, p)
    return p


w = np.loadtxt(get(_bosz_wave_url(20000)))
i = (w > 8440) & (w < 8720)

for name, te, g, m in [
    ("-0.25", 6750, 4, -0.25),
    ("-0.75", 6750, 4, -0.75),
    ("hot", 7000, 4, -0.25),
    ("dwarf-0.25", 5000, 4.5, -0.25),
]:
    p = get(_bosz_url(te, g, m, **_BOSZ_FIXED))
    f, _ = _read_bosz_shard(p, i)
    v = np.array(air_to_vacuum(w[i]))
    np.savetxt("t" + name + ".csv", np.c_[v,f], delimiter=",", header="vacuum_A,normalized_flux")
