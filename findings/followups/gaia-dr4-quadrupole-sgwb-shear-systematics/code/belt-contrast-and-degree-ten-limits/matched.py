from response import *

t = np.genfromtxt(
    next(Path("findings").rglob("cells_514*.csv")), delimiter=",", names=True
)
u, e, n = tri(t["ra_deg"], t["dec_deg"])
X = vsh(u, e, n, 2, E)


def runs(mask, N):
    lab = np.unique(tile(u[mask], N), return_inverse=True)[1]
    k = lab.max() + 1
    rng = np.random.default_rng(516)
    cnt = rng.multinomial(k, np.full(k, 1 / k), size=4000)
    vals = []
    for j in "34":
        f = lambda key: np.stack([t[key + "ra" + j], t[key + "dec" + j]], 1)[mask]
        y = f("pm")
        s = f("epm")
        B = X[mask] / s[:, :, None]
        A = np.concatenate([B, (y / s)[:, :, None]], axis=2)
        V = np.swapaxes(B, 1, 2) @ A
        mat = reduce_by(V.reshape(len(lab), -1), lab)
        F = (np.vstack([np.ones(k), cnt]) @ mat).reshape(-1, 16, 17)
        p = np.linalg.solve(F[:, :, :16], F[:, :, 16:])[:, :, 0]
        vals.append(np.linalg.norm(p[:, 11:], axis=1))
    q = vals[0] / vals[1]
    print(
        N,
        len(lab),
        k,
        vals[0][0],
        vals[1][0],
        q[0],
        np.percentile(q[1:], [2.5, 16, 50, 84, 97.5]),
        np.mean(q[1:] <= 1),
    )


for N in [8, 14, 28]:
    for m in [abs(t["bet_ecl_deg"]) >= 30, abs(t["bet_ecl_deg"]) < 30]:
        runs(m, N)
