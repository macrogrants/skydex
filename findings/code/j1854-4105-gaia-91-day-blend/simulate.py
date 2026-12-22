"""Re-run the J1854-only injection tests. No other targets or network needed."""

import numpy as np
import pandas as pd
from scipy.special import expit
from analyze import scene
from search import arrays, diagnostics, fit, score, pick, scancurve, extra


def replay():
    v, x, y, z, flux, _, _ = scene()
    t, a, real, w, M = arrays(v)
    A = M[0]
    H = scancurve(a)
    tr = ~v.test.to_numpy()
    train, later = v[tr], v[~tr]
    wt, wh = arrays(train)[3], arrays(later)[3]
    _, day, n = np.unique(np.floor(t[~tr]), return_inverse=True, return_counts=True)
    original = diagnostics(train)
    base = A @ original["coeff"][0]

    def test(Y):
        early = train.assign(y=Y[tr])
        b = diagnostics(early)
        b["gm"] = early.g.median()
        gate = (
            len(early) >= 32
            and b["days"] >= 18
            and b["span"] > 500
            and b["gain"] >= 45
            and b["delta"] >= 20
            and b["alias"] >= 9
            and b["cv_adv"] > 0
            and 2 * b["wins"] > b["folds"]
        )
        gain, margin, win = score(b, later.assign(y=Y[~tr]))
        passed = bool(gate and gain > 9 and margin > 0 and win)
        r = fit(A[tr], Y[tr], wt)[1]
        weights = wt * np.minimum(1, 4.5 * b["scale"] / np.maximum(abs(r), 1.0e-6))
        k = pick(A[tr], H[tr], Y[tr], weights)
        B = np.c_[A, H[:, k]]
        C = np.c_[A, extra(t, a, [b["P"], 0, 0])]

        def objective(X):
            coef, _, chi = fit(X[tr], Y[tr], weights)
            error = (Y[~tr] - X[~tr] @ coef) * wh
            return chi, np.sum(np.minimum(error**2, 100) / n[day])

        sc, sl = objective(B)
        oc, ol = objective(C)
        assert np.isclose(oc, b["chi"][5])
        held = passed and sl > ol
        both = held and (sc - oc) / max(1, b["rchi"]) >= 20
        return [int(passed), int(held), int(both)]

    assert test(real) == [1, 0, 0]

    def center(g):
        return g - A @ fit(A[tr], g[tr], wt)[0]

    motion = extra(t, a, [original["P"], 0.0, 0.0]) @ np.array(original["coeff"][5][5:])
    angular = H[:, pick(A[tr], H[tr], motion[tr], wt)]
    U, V = center(motion), center(angular)
    u, vv = U[tr] * wt, V[tr] * wt
    V *= np.copysign(np.linalg.norm(u) / np.linalg.norm(vv), u @ vv)
    d = x * np.sin(a) + y * np.cos(a) + z
    signals = {"circular": U, "angular": V}
    for width in [45, 55]:
        signals[f"physical{width}"] = center(
            flux * d * np.exp(-0.25 * (d / width) ** 2)
        )
    # Frozen Phase 3 solution for the signed-residual noise generator only.
    orbit = np.c_[
        A, extra(t, a, [91.30621283905656, 64.35338958786997, 0.39741239582149185])
    ]
    residual = real - orbit @ fit(orbit, real, w)[0]
    rng = np.random.default_rng(2103701133641227264 + 89)
    sigma = v.sigma.to_numpy()
    days, idx = np.unique(np.floor(t), return_inverse=True)
    blocks, j = np.unique(np.floor(t / 10), return_inverse=True)

    def noise(rng):
        return sigma * rng.normal(size=len(t)) + 0.15 * rng.normal(size=len(days))[idx]

    for style in ["normal", "blocks"]:
        for i in range(256):
            error = (
                noise(rng)
                if style == "normal"
                else residual * rng.choice([-1.0, 1.0], len(blocks))[j]
            )
            for name, g in signals.items():
                yield (style, name, i, *test(base + g + error))

    # Nonlinear least-squares centroid of two equal-width profiles.
    def offset(phi):
        d = x * np.sin(a - phi) + y * np.cos(a - phi) + z
        c = d * flux * np.exp(-0.25 * (d / 55) ** 2)
        for _ in range(30):
            f = flux * np.exp(-d * (d - 2 * c) / (4 * 55**2))
            c = d * f / (1 + f)
        assert (
            np.max(
                abs(
                    c * np.exp(-(c**2) / (4 * 55**2))
                    + flux * (c - d) * np.exp(-((c - d) ** 2) / (4 * 55**2))
                )
            )
            < 1e-9
        )
        return c, expit((abs(d) - 175) / 18)

    c0, p0 = offset(0)
    c1, p1 = offset(np.radians(18) * (t - t.mean()) / np.ptp(t))
    for i in range(256):
        rng = np.random.default_rng(85001 + i)
        node, phase = rng.uniform(0, 2 * np.pi, 2)
        inc = rng.uniform(-1, 1)
        ph = 2 * np.pi * t / (365.25 / 4) + phase
        small = 0.5 * (
            np.cos(a - node) * np.cos(ph) + np.sin(a - node) * np.sin(ph) * inc
        )
        err = noise(rng)
        draw = rng.uniform(size=len(t))
        pair, rot = c0 * (draw > p0), c1 * (draw > p1)
        for name, g in [
            ("orbit", small),
            ("pair", pair),
            ("pair_orbit", pair + small),
            ("moving", rot),
            ("moving_orbit", rot + small),
        ]:
            yield ("hard", name, i, *test(base + g + err))


if __name__ == "__main__":
    df = pd.DataFrame(
        replay(), columns=["noise", "signal", "draw", "original", "held", "both"]
    )
    print(df.groupby(["noise", "signal"])[["original", "held", "both"]].sum())
    q = df[df.noise == "hard"].pivot(index="draw", columns="signal", values="original")
    print("Passes shared by blend and blend + small orbit", int(q.pair @ q.pair_orbit))
    assert len(df) == 3328 and q.pair @ q.pair_orbit == 94
