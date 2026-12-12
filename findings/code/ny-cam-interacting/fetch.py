"""Verify every center, flux, formal error and mask from versioned SPHEREx images."""

from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
import time
import requests, numpy as np, pandas as pd
from calibration import fetch, values
from measure import measure, objects


def verify():
    data = {d: pd.read_csv(f"d{d}.csv") for d in (5, 6)}
    for d, b in data.items():
        fetch(d)
        v = values(d, b.x, b.y)
        np.testing.assert_allclose(
            v, [b.wave, b.width], rtol=1e-9, atol=1e-8, equal_nan=True
        )
    sources = {n: (a, b) for n, a, b in objects}

    def one(r):
        ra, dec = sources[r["name"]]
        old = data[r.d].loc[r["index"]]
        assert old.obs == r.obs and old["name"] == r["name"] and old.obs in r.path
        for n in range(3):
            try:
                res = requests.get(
                    "https://irsacloud.ipac.caltech.edu/ibe/cutout",
                    params={"ra": ra, "dec": dec, "size": 0.045, "path": r.path},
                    timeout=85,
                )
                res.raise_for_status()
                new = measure(BytesIO(res.content), ra, dec)
                break
            except Exception:
                if n == 2:
                    raise
                time.sleep(2**n)
        np.testing.assert_allclose(
            [new[j] for j in (0, 3, 4, 6, 7, 10, 11, 12)],
            old[["mjd", "x", "y", "ap3", "ap5", "flags", "err3", "err5"]].to_numpy(
                float
            ),
            atol=1e-5,
            rtol=1e-8,
            equal_nan=True,
            err_msg=r.obs,
        )
        return r.obs

    key = pd.read_csv("manifest.csv")
    with ThreadPoolExecutor(4) as pool:
        for i, obs in enumerate(pool.map(one, [r for _, r in key.iterrows()]), 1):
            if i % 20 == 0 or i == len(key):
                print(i, obs, flush=True)


if __name__ == "__main__":
    verify()
