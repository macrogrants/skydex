from astropy.time import Time
from astropy.coordinates import get_body_barycentric
import numpy as np

ra, dec = np.radians([284.705745, -64.762096])
n = np.array([np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)])
A = np.load("correct.npy")
rows = []
for j, s in enumerate([66, 67, 93, 94, 101, 103, 104]):
    t, bt, r = A[A[:, 3] == j, :3].T
    v = slice(None, None, 30)
    earth = (
        get_body_barycentric("earth", Time(2457000 + r[v], format="jd", scale="tdb"))
        .xyz.to_value("km")
        .T
        @ n
        / 299792.458
    )
    print(s, abs((bt[v] - r[v]) * 86400 - earth).max())
    rows.extend(
        np.array(
            [
                np.full(len(earth), s),
                r[v],
                (t[v] - r[v]) * 86400,
                (bt[v] - r[v]) * 86400,
                earth,
            ]
        ).T
    )
np.savetxt(
    "clocks.csv",
    rows,
    delimiter=",",
    header="sector,spacecraft_TDB_minus_2457000,QLP_s,Horizons_s,Earth_s",
)
