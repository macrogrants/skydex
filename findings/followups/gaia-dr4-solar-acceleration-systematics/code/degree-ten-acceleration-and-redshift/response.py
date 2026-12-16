from basis import *
from scipy.optimize import brentq
from scipy.spatial.distance import cdist
import csv


def metrics(x, C):
    g = x[:3]
    r = g / np.linalg.norm(g)
    s = np.sqrt(r @ C[:3, :3] @ r)
    y = x[6:16]
    v = C[6:16, 6:16]
    z = y @ np.linalg.solve(v, y)
    eig = np.linalg.eigvalsh(v[5:, 5:])[-1]
    root = np.linalg.norm(y[5:]) + 1.644853627 * np.sqrt(eig)

    def fun(u):
        return y @ np.linalg.solve(v + u * np.eye(10), y) - chi2.ppf(0.05, 10)

    ut = brentq(fun, 0, 20) if fun(0) > 0 else 0
    return [s, z, chi2.sf(z, 10), root**2 * 0.000437944, ut * 0.00437944, root / 19.122]


def tile(u, N):
    # approximately square cells of uniform latitude height
    b = np.arcsin(u[:, 2])
    j = np.minimum(((b / np.pi + 0.5) * N).astype(int), N - 1)
    count = np.rint(2 * N * np.sin(np.pi * (np.arange(N) + 0.5) / N)).astype(int)
    l = (np.arctan2(u[:, 1], u[:, 0]) / (2 * np.pi)) % 1
    return np.r_[0, count.cumsum()][j] + (l * count[j]).astype(int)


def reduce_by(x, i):
    return np.stack([np.bincount(i, w) for w in x.T], axis=1)


def aggregate(u, H, N):
    i = tile(u, N)
    keep = np.bincount(i) > 0
    r = reduce_by(u, i)[keep]
    r /= np.linalg.norm(r, axis=1)[:, None]
    Z = np.zeros((len(r), 3, H.shape[-1]))
    for j in range(0, len(u), 40000):
        k = slice(j, j + 40000)
        l = np.arctan2(u[k, 1], u[k, 0])
        e = np.c_[-np.sin(l), np.cos(l), l * 0]
        n = np.cross(u[k], e)
        V = np.stack([e, n], axis=2) @ H[k]
        # pack full grid only for bins represented in this chunk
        ids, inv = np.unique(i[k], return_inverse=True)
        Z[(keep.cumsum() - 1)[ids]] += reduce_by(V.reshape(len(l), -1), inv).reshape(
            -1, 3, H.shape[-1]
        )
    return r, Z


def cov_at(u, H, amp=3.705, scale=9.84, ratio=1):
    F = np.where(abs(u @ E[2]) < 0.5, np.sqrt(ratio), 1)
    h = (H * F[:, None, None]).reshape(len(u), -1)
    p = h.shape[1] // 3
    v = np.zeros((p, p))
    for j in range(0, len(h), 400):
        ix = slice(j, j + 400)
        d = cdist(u[ix], u, "sqeuclidean")
        K = amp * np.exp(-np.degrees(np.arccos(np.clip(1 - d * 0.5, -1, 1))) / scale)
        v += h[ix].reshape(-1, p).T @ (K @ h).reshape(-1, p)
    return v


def compact(N):
    if Path("response.npz").exists():
        d = np.load("response.npz")
        return aggregate(d["u"], d["H"], N)
    d = np.load("map%d.npz" % N)
    return d["r"], d["Z"]


if __name__ == "__main__":
    if Path("response.npz").exists() or Path("map25.npz").exists():
        f = np.load("full.npz")
        np.savetxt("seed.csv", np.vstack([f["p"][:16], f["V"]]), delimiter=",",
                   header="Degree 10: first 16 estimates then source sandwich")
        M = []
        for N in [25, 50, 90]:
            r, Z = compact(N)
            M.append(cov_at(r, Z))
            if N == 25:
                h = Z.reshape(-1, 16)
                extra = 0.735 * h.T @ h
            if N == 50:
                alt = [cov_at(r,Z,*args) for args in [
                    (3.705,5,1), (3.705,15,1), (2.7762,16.5476,2.417), (4.5195,16.1423,1)]]
        np.savetxt("projected.csv", np.vstack(M + alt + [extra]), delimiter=",",
                   header="16 rows per model: 25 50 90 5deg 15deg beltREML constantREML nugget25")
    seed = np.loadtxt("seed.csv", delimiter=",")
    x, V = seed[0], seed[1:]
    print(x[:3], np.linalg.norm(x[:3]))
    M = np.loadtxt("projected.csv", delimiter=",").reshape(-1,16,16)
    rows = [["source sandwich", *metrics(x,V)]]
    for key, v in zip(["25","50","90","5deg","15deg","belt REML","constant REML"], M[:-1]):
        rows.append([key, *metrics(x, V + v)])
    print(rows)
    with open("transfer.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "sigma_g", "Q10", "p", "gw", "sgwb", "shear"])
        w.writerows(rows)
