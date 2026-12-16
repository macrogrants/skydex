from response import *


def block(u, e, n, W, y):
    X = W @ vsh(u, e, n, 2, E)
    xx = X.reshape(-1, 16)
    inv = np.linalg.inv(xx.T @ xx)
    q = inv @ xx.T @ y.ravel()
    return q, (X @ inv)


def side(u, e, n, W, y):
    X = W @ vsh(u, e, n, 1)
    a = (u @ G[0] > 0)[:, None, None]
    Z = np.concatenate([X * a, X * (~a)], axis=2)
    xx = Z.reshape(-1, 12)
    inv = np.linalg.inv(xx.T @ xx)
    return Z @ (inv[:, 0] - inv[:, 6])


def result(u, e, n, W, y):
    b = abs(u @ E[2])
    belt = b < 0.5
    h = np.zeros((len(u), 2, 14))
    for reg, i in [(belt, 0), (~belt, 5)]:
        a = [q[reg] for q in (u, e, n, W, y)]
        q, k = block(*a)
        h[reg, :, i : i + 5] = k[:, :, 11:]
    for reg, i in [(belt, 10), (b >= np.sqrt(0.5), 11)]:
        h[reg, :, i] = side(*[q[reg] for q in (u, e, n, W, y)])
    p, k = block(u, e, n, W, y)
    h[:, :, 12] = k[:, :, 14]
    h[:, :, 13] = k[:, :, 0]
    coef = np.einsum("ijk,ij->k", h, y)
    s = np.einsum("ijk,ij->ik", h, y)
    V = s.T @ s
    r, Z = aggregate(u, np.swapaxes(W, 1, 2) @ h, 40)
    C = V + cov_at(r, Z)
    J = np.eye(14)
    for tag, d in [
        ("s22belt", J[3]),
        ("s22outside", J[8]),
        ("diff", J[3] - J[8]),
        ("GC-AC belt", J[10]),
        ("GC-AC caps", J[11]),
        ("belt-caps", J[10] - J[11]),
        ("s22full", J[12]),
        ("gX", J[13]),
    ]:
        print(tag, np.round([d @ coef, np.sqrt(d @ V @ d), np.sqrt(d @ C @ d)], 4))
    for d in [J[:5], J[5:10], J[:5] - J[5:10]]:
        v = d @ coef
        print(
            "S norm, white p,corr p",
            np.linalg.norm(v),
            *[chi2.sf(v @ np.linalg.solve(d @ a @ d.T, v), 5) for a in [V, C]],
        )
    return coef, V, C


if __name__ == "__main__":
    a = dict(np.load("stars.npz"))
    m = a["mag"]
    for label, reg in [
        ("bright", m <= 19.1),
        ("medium", (m > 19.1) & (m <= 19.65)),
        ("faint", m > 19.65),
        ("all", m <= 20.5),
    ]:
        use = reg & a["use"]
        print(label, reg.sum(), use.sum(), flush=True)
        q, V, C = result(*[a[k][use] for k in ["u", "e", "n", "W", "y"]])
        np.savez(label + "_split.npz", coef=q, V=V, C=C)
