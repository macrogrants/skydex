from response import *
from scipy.spatial import cKDTree


def compact(a, mask):
    u, e, n, y, W = [a[k][mask] for k in ["u", "e", "n", "y", "W"]]
    i = tile(u, 34)
    num = np.bincount(i, minlength=2000)
    ok = num >= 15

    def add(x):
        return np.array([np.bincount(i, w, minlength=2000) for w in x.T]).T

    X = W @ np.stack((e, n), axis=1)
    D = X.reshape(-1, 3)
    X6 = W @ vsh(u, e, n, 1)
    p = np.linalg.lstsq(X6.reshape(-1, 6), y.ravel(), rcond=None)[0]
    z = y - (X6 @ p)
    A = add((np.swapaxes(X, 1, 2) @ X).reshape(-1, 9)).reshape(-1, 3, 3)
    b = add(np.einsum("nij,ni->nj", X, z))
    r = add(u)
    r /= np.maximum(1e-14, np.linalg.norm(r, axis=1)[:, None])
    P = np.eye(3) - r[:, :, None] * r[:, None, :]
    V = np.linalg.inv(P @ A @ P + r[:, :, None] * r[:, None, :] + np.eye(3) * 1e-10)
    vec = np.einsum("ijk,ik->ij", P @ V @ P, b)
    w = 1 / (np.trace(P @ V @ P, axis1=1, axis2=2) / 2 + 4.44)
    return ok, r, vec, w


if __name__ == "__main__":
    a = dict(np.load("stars.npz"))
    m = a["mag"]
    masks = [m <= 19.1, m > 19.1, m <= 20.5]
    maps = [compact(a, reg & a["use"]) for reg in masks]
    rows = []
    for name, l, h in [
        ("bright", 0, 0),
        ("fainter", 1, 1),
        ("cross", 0, 1),
        ("all", 2, 2),
    ]:
        ok, r, v, w = maps[l]
        ok2, r2, v2, w2 = maps[h]
        i, j = np.where(ok[:, None] & ok2[None, :])
        ang = np.degrees(np.arccos(np.clip((r[i] * r2[j]).sum(1), -1, 1)))
        b = abs(r @ E[2])
        b2 = abs(r2 @ E[2])
        for reg, sel in [
            ("belt", (b[i] < 0.5) & (b2[j] < 0.5)),
            ("caps", (b[i] >= 0.70710678) & (b2[j] >= 0.70710678)),
            ("all", b[i] >= 0),
        ]:
            values = []
            for lo, hi in [(0, 10), (10, 16), (16, 24), (24, 35), (35, 55)]:
                k = sel & (i != j) & (ang >= lo) & (ang < hi)
                x = np.average(
                    (v[i[k]] * v2[j[k]]).sum(1) * 0.5, weights=w[i[k]] * w2[j[k]]
                )
                rows.append([name, reg, lo, hi, x])
                values.append(x)
            print(name, reg, np.round(values, 3))
    with open("correlations.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["sample", "region", "low_deg", "high_deg", "C"])
        writer.writerows(rows)
