from fit import *
from astropy.io import fits
import zipfile, io
from scipy.interpolate import CubicSpline

ra, dec = np.radians([284.705745, -64.762096])
n = np.array([np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)])
A = np.load("qlp.npy")
B = np.load("phot.npy")
for j, s in enumerate([66, 67, 93, 94, 101, 103, 104]):
    with zipfile.ZipFile(str(s) + ".zip") as z:
        h = fits.open(io.BytesIO(z.read(z.namelist()[0])))
    d = h[1].data
    q = fits.getdata(f"q{s}.fits")
    mask = q["QUALITY"] == 0
    assert len(q) == len(d)
    r = d["TIME"] - d["TIMECORR"].astype(float)
    i = min(j // 2, 2)
    rows = (
        open(f"eph{i}.txt")
        .read()
        .split("$$SOE")[1]
        .split("$$EOE")[0]
        .strip()
        .splitlines()
    )
    u = np.array([[line.split(",")[k] for k in [0, 2, 3, 4]] for line in rows], float)
    bc = CubicSpline(u[:, 0] - 2457000, u[:, 1:] @ n)(r) / 299792.458
    t = r + bc / 86400
    A[A[:, 3] == j, 1] = t[mask]
    A[A[:, 3] == j, 2] = r[mask]
    corr = (q["TIME"] - r) * 86400
    print(
        s,
        "QLP correction",
        np.round(np.percentile(corr, [0, 100]), 3),
        "target",
        np.round(bc[[0, -1]], 2),
        "diff",
        np.round((corr - bc)[[0, -1]], 2),
    )
    z, y, k = np.intersect1d(t[mask], B[:, 0], return_indices=True)
    a = A[A[:, 3] == j, 4][y]
    b = B[k, 4]
    print(
        "ccf",
        len(z),
        np.round(
            [
                np.corrcoef(a.clip(-0.02, 0.02), np.roll(b.clip(-15, 15), i))[0, 1]
                for i in range(-2, 3)
            ],
            3,
        ),
    )
np.save("correct", A)
np.set_printoptions(suppress=True, linewidth=180)
for src, clock in [("correct", 0), ("correct", 1), ("phot", 0)]:
    d = make(clock=clock, src=src)
    print(src, clock)
    for kw in [{}, {"free": True}, {"drift": True}, {"mode": 7}, {"mode": 1}]:
        v, C = fit(d, **kw)
        print(
            kw,
            v.round(3),
            "gain",
            round(fit(d, null=True, **kw)[0][0] - v[0], 2),
            np.diag(C).clip(0) ** 0.5,
        )
