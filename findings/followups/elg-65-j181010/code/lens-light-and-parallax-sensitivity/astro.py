from model import *
from scipy.stats import chi2


def test(d, H="35", floor=0, fs=0.643, te=81.62, u=0.6566):
    t, a, pf, y, e = d[:, :5].T
    a = np.radians(a)
    q = (t - t0) / te
    X = base(t, a, pf, H)
    g = group(t)
    C = np.diag((1.346 * e) ** 2) + (floor**2) * (g[:, None] == g)
    W = np.linalg.inv(np.linalg.cholesky(C))

    def score(z):
        h = np.c_[X, z]
        v = np.linalg.lstsq(W @ h, W @ y, rcond=None)[0]
        r = W @ (y - h @ v)
        return r @ r, v

    c = score(np.zeros(len(t)))[0]
    s, l = np.sin(a), np.cos(a)
    r = q * q + u * u
    f = fs * A(r) / (1 + fs * (A(r) - 1))
    D = f / (r + 2)
    v = (f - fs)[:, None] * X[:, :4]
    step = (t > t0)[:, None] * X[:, :2]
    gr = [D[:, None] * np.c_[q * s - u * j * l, q * l + u * j * s] for j in [1, -1]]

    def best(n):
        return min((score(np.c_[n, x]) for x in gr), key=lambda z: z[0])

    b, h = best(s * 0)
    cm, hm = score(v)
    cs = score(step)[0]
    cv = score(v[:, :2])[0]
    return np.array(
        [
            c,
            c - b,
            cs - b,
            cv - b,
            cm - b,
            cm - best(v)[0],
            cs - best(step)[0],
            np.linalg.norm(h[-2:]),
            np.linalg.norm(hm[-4:-2]),
            np.linalg.norm(hm[-2:]),
            chi2.sf(c - b, 2),
        ]
    )


def reference(records, i):
    return np.array(
        [
            [float(r[c]) for c in ["t", "psi", "pf", "y", "e"]]
            for r in records
            if r["source_id"] == i
        ]
    )


if __name__ == "__main__":
    d = raw("paper")
    d = d[abs(d[:, 0] - 2669.521) > 0.02]
    print(
        "null gain vsStep vsStatic vsMoving gainAfterMoving gainAfterStep theta offset motion p2"
    )
    for h in ["5", "35", "all", "27"]:
        for f in [0, 0.10, 0.20]:
            print(h, f, test(d, h, f).round(4))
    if Path("reference.csv").exists():
        records = rows("reference")
        info = []
        for i in sorted(set(r["source_id"] for r in records)):
            z = reference(records, i)
            if len(z) < 30:
                continue
            ot = abs(z[:, 0] - t0) > 180
            if sum(ot) < 11:
                continue
            t, a, pf, y, e = z[:, :5].T
            X = base(t, np.radians(a), pf, "35") / e[:, None]
            b = np.linalg.lstsq(X[ot], (y / e)[ot], rcond=None)[0]
            sc = np.sqrt(((y / e - X @ b)[ot] ** 2).sum() / (ot.sum() - 9))
            z[:, 4] *= max(sc, 1) / 1.346
            info.append([i, len(z), sc, test(z)[1]])
        print("controls", info)
