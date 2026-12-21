from pathlib import Path
from urllib.request import urlretrieve
from albireo.library import _bosz_url, _bosz_wave_url, _BOSZ_FIXED, _read_bosz_shard
from albireo.grids import air_to_vacuum
import numpy as np


def get(url):
    print(url)
    p = Path(url.split("/")[-1])
    if not p.exists():
        urlretrieve(url, p)
    return p


w = np.loadtxt(get(_bosz_wave_url(20000)))
k = (w > 8440) & (w < 8720)
p = get(_bosz_url(5000, 4.5, -0.25, **_BOSZ_FIXED))
f, _ = _read_bosz_shard(p, k)
v = np.array(air_to_vacuum(w[k]))
print(np.percentile(f, [0, 50, 99]), v[f.argmin()])
np.savetxt("template.csv", np.c_[v / 10, f], delimiter=",", header="vacuum_nm,flux")
