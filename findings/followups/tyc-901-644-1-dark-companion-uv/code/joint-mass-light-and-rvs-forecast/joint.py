from ultraviolet import *
from scipy.optimize import brentq


def curve(kind, target=uv):
    out = []
    for m in np.arange(0.95, 1.321, 0.005):
        if kind == "single":
            if m > 1.3:
                break
            T = brentq(lambda t: da([[m, t]])[0, 1] - target[1], 6000, 32000)
            N, F, mag = da([[m, T]])[0]
            beta = 10 ** (-0.4 * (mag - G))
            need = -2.5 * np.log10(
                10 ** (-0.4 * (16.4962387 - 11.415804)) - 10 ** (-0.4 * (N - G))
            ) + 2.5 * np.log10(1 - beta)
            out.append([m, beta, T, 0, need])
        else:
            m1 = m / 2 if kind == "pair" else 0.4
            chi, light, T1, T2 = pair(m1, m - m1, target)[0]
            out.append([m, light / 100, T1, T2, chi])
    return np.array(out)


def predict(table, P, e, i, a, pl, m1, K):
    a0 = a / pl
    m = masses(a0, P, m1)
    for it in range(8):
        b = np.interp(m, table[:, 0], table[:, 1])
        a1 = a0 / (1 - b * (1 + m1 / m))
        m = masses(a1, P, m1)
    pred = 2 * np.pi * 149597870.7 * a1 * np.sin(i) / (P * 86400 * np.sqrt(1 - e * e))
    print(
        "mass,beta%,K, K-fit minus K-required, outside grid",
        summarize(m),
        summarize(100 * b),
        summarize(pred),
        summarize(K - pred),
        np.mean((m < table[0, 0]) | (m > table[-1, 0])),
    )
    return np.median(m)


def uvcheck():
    rng = np.random.default_rng(644)
    N = 120000
    prim = rng.normal(0.628, 0.013, N)
    P, e, i, a, pl, K = parent(N, rng, prim, True)
    for mprimary in [prim, np.full(N, 0.74)]:
        for kind in ["pair", "unequal", "single"]:
            print(kind, np.mean(mprimary))
            table = curve(kind)
            np.savetxt(
                kind + ".csv",
                table,
                delimiter=",",
                header="mass,beta,T1,T2,chi2_or_NUVminusG",
            )
            mass = predict(table, P, e, i, a, pl, mprimary, K)
            print(
                "UV at median",
                np.array([np.interp(mass, table[:, 0], col) for col in table.T]),
            )
    for shift in [-1, 1]:
        print("NUV sensitivity", shift)
        predict(curve("pair", uv + [shift * 0.1, 0]), P, e, i, a, pl, prim, K)


if __name__ == "__main__":
    uvcheck()
