"""Independent differential Doppler test. No weight from static features; positive K opposes donor."""

from templates import *
from scipy import sparse
from scipy.sparse.linalg import splu
from pathlib import Path

ks = np.arange(-60.0, 82.0, 2.0)


def project(sel, vel):
    # Arbitrary spectrum stationary on native grid, one interpolated in donor frame and a line per epoch.
    i, j = np.where(good & sel)
    w = 1 / sig[i]
    r = np.arange(len(i))
    frac = (lam[j] / (1 + vel[i] / C) - 845.6) / 0.025
    u = np.floor(frac).astype(int)
    v = frac - u
    m = sparse.coo_matrix(
        (
            np.array(
                [np.ones_like(v), 1 - v, v, np.ones_like(v), (lam[j] - 858) / 12]
            ).ravel(),
            (
                np.tile(r, 5),
                np.array([j, u + 961, u + 962, i + 1961, i + 2025]).ravel(),
            ),
        ),
        shape=(len(i), 2089),
    ).tocsr()
    m = m.multiply(w[:, None]).tocsr()
    ls = splu((m.T @ m + sparse.eye(2089) * 1.0e-5).tocsc())

    def orth(F):
        return F - m @ ls.solve(np.asarray(m.T @ F))

    return i, j, w, orth


def evaluate(label, sel, vel, rots=(30, 100, 150, 250), temp=16000):
    i, j, w, orth = project(sel, vel)
    resid = orth(y[i, j] * w)
    G = groups[i]
    sign = np.random.default_rng(285).choice([-1.0, 1.0], size=(5000, max(G) + 1))
    out = {}
    for rot in rots:
        f = build(temp, rot)
        # A known 60% input light contribution, fixed line pattern and broadening
        tt = f(lam[j, None] / (1 + (gamma + s[i, None] * ks[None, :]) / C))
        tt -= tt[:, ks == 0]
        Z = orth(0.6 * tt * w[:, None])
        cross = Z.T @ Z
        norm = cross.diagonal()
        dots = Z.T @ resid
        # Projected template times null residual, flipping whole visits
        grp = (
            sparse.csr_matrix(
                (resid, (G, np.arange(len(G)))), shape=(max(G) + 1, len(G))
            )
            @ Z
        )
        draws = 2 * (sign @ grp) - norm
        prof = 2 * dots - norm
        ind = ks >= 0
        det = prof[ind].max()
        threshold = np.quantile(draws[:, ind].max(1), 0.95)
        p = (1 + sum(draws[:, ind].max(1) >= det - 1.0e-8)) / (1 + len(draws))
        print(
            label,
            temp,
            rot,
            "best signed/positive, gain, p, threshold",
            ks[prof.argmax()],
            ks[ind][prof[ind].argmax()],
            np.round([det, p, threshold], 3),
        )
        rows = []
        for k in [0, 6, 10, 16, 20, 26, 34, 40, 50, 60]:
            injected = draws + 2 * cross[ks == k]
            fit = ks[ind][injected[:, ind].argmax(1)]
            detection = injected[:, ind].max(1) > threshold
            rows.append(
                [
                    k,
                    *np.percentile(fit, [16, 50, 84]),
                    np.mean(detection),
                    np.mean(detection & (abs(fit - k) <= 6)),
                ]
            )
        print(np.round(np.array(rows)[[0, 2, 5, 8]], 3), flush=True)
        out[str(rot)] = np.array(rows)
        out[str(rot) + "_profile"] = prof
    np.savez(label + ".npz", ks=ks, **out)


if __name__ == "__main__":
    evaluate("diff", d > 1.15, gamma - k1 * s)
    evaluate(
        "diffmet",
        (d > 1.15) & (abs(lam - 860.08) > 0.95) & (abs(lam - 846.97) > 0.85),
        gamma - k1 * s,
    )
    evaluate("diffobs", d > 1.15, rv)
    evaluate("diff10", d > 1.15, gamma - k1 * s, temp=10000)
