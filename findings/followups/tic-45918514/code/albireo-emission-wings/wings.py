from templates import *
from scipy.optimize import least_squares

F, W = data(-1)


def shift(D, off, i=1, ix=None):
    # Signed velocity that balances the mean red and blue wing flux at opposite quadratures.
    # Equivalent fit in expectation by regressing the difference on [1,sin,cos], no single-epoch root needed.
    u = (lam / ca[i] - 1) * C - gamma
    k = abs(u) < 345
    keep = good[:, k].all(1)
    if ix is not None:
        keep &= ix
    S = s[keep]
    co = np.cos(2 * np.pi * phase[keep])
    x0 = np.c_[np.ones_like(S), S, co]
    w = 1 / sig[keep] ** 2
    v = u[k]
    Z = D[keep][:, k]

    def mom(b):
        x = v - x0 @ b[:, None]
        val = (
            Z
            * (
                np.exp(-0.5 * ((x - off) / 32) ** 2)
                - np.exp(-0.5 * ((x + off) / 32) ** 2)
            )
        ).sum(1)
        return x0.T @ (val * w) / w.sum()

    sol = least_squares(mom, [0, 10, 0], bounds=(-50, 50))
    return sol.x if sol.cost < 1e-6 else np.full(3, np.nan)


def run():
    curves = []
    for f in [0, 0.25, 0.335, 0.40, 0.50]:
        cool = build(4500, 16, 0.6)(lam / (1 + (gamma - 76 * s[:, None]) / C))
        D = F - f * cool
        for off in [145, 165, 185, 205, 225, 245]:
            out = np.array([shift(D, off, j) for j in range(3)])
            curves.append([f, off, *out[:, 1], *out[:, 2]])
            print(f, off, "sin", out[:, 1].round(1), "cos", out[:, 2].round(1))
    for ix in [t < np.median(t), t > np.median(t)]:
        print(
            "half",
            np.array(
                [
                    [shift(F - 0.335 * cool, off, j, ix)[1] for j in range(3)]
                    for off in [165, 185, 205]
                ]
            ).round(1),
        )
    np.savetxt(
        "wings.csv",
        curves,
        delimiter=",",
        fmt="%.4f",
        header="scale,offset,sin850,sin854,sin866,cos850,cos854,cos866",
    )


if __name__ == "__main__":
    run()
