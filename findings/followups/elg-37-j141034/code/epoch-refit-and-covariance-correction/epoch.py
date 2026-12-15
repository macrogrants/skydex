from audit import *


def get(k):
    data = []
    for j, r in enumerate(read(k)):

        def arr(key):
            return np.fromstring(r[key].strip("()"), sep=",")

        ok = np.array(
            [v.strip() == "true" for v in r["used_by_agis_al"].strip("()").split(",")]
        )
        for l in np.flatnonzero(ok):
            data.append(
                [
                    arr("obs_time_tcb")[l] / 8.64e13 - 2739.375,
                    float(r["obs_time_bary_corr"]) / 8.64e13,
                    arr("scan_pos_angle")[l],
                    float(r["parallax_factor_al"]),
                    arr("centroid_pos_al")[l],
                    arr("centroid_pos_error_al")[l],
                    arr("colour_factor_al")[l],
                    j,
                ]
            )
    return np.array(sorted(data))


def TI(i, w, node, axis):
    I, W, N = np.radians([i, w, node])
    rot = lambda x: np.array([[np.cos(x), -np.sin(x)], [np.sin(x), np.cos(x)]])
    return (axis * rot(N) @ np.diag([1, np.cos(I)]) @ rot(W)).T.flatten()


def orbit(t, s, c, v):
    p, tp, ec = v
    M = 2 * np.pi * (t - tp) / p
    E = M.copy()
    for _ in range(11):
        E -= (E - ec * np.sin(E) - M) / (1 - ec * np.cos(E))
    u = np.cos(E) - ec
    z = np.sqrt(1 - ec * ec) * np.sin(E)
    return np.c_[c * u, s * u, c * z, s * z]


def params(bet, v):
    U, S = np.linalg.svd(bet[-4:].reshape(2, 2), compute_uv=False)
    return np.r_[
        bet[:5],
        v,
        U,
        np.degrees(np.arccos(np.clip(S / U, 0, 1))),
        mass(
            (U / (bet[4] - float(a["tentative_parallax_bias"]))) ** 3
            / (v[0] / 365.25) ** 2
        ),
    ]


def solve(data, color=False):
    t, dt, ang, par, y, se, cf, j = data.T
    s, c = np.sin(np.radians(ang)), np.cos(np.radians(ang))
    X = np.c_[s, c, s * t / 365.25, c * t / 365.25, par]
    if color:
        X = np.c_[X, cf]

    def design(v):
        return np.c_[X, orbit(t + dt, s, c, v)] if v is not None else X

    def fit(v=None, keep=None, Y=y):
        m = design(v)
        W = 1 / se if keep is None else keep / se
        beta = np.linalg.lstsq(m * W[:, None], Y * W, rcond=None)[0]
        return beta, (m @ beta - Y) * W

    def opt(v, keep=None):
        q = least_squares(
            lambda u: fit(u, keep)[1],
            v,
            bounds=([150, -5000, 0], [8000, 5000, 0.95]),
            max_nfev=100,
        )
        return q.x, fit(q.x, keep)

    return fit, opt, design


v0 = [P, T, e]
if __name__ == "__main__":
    for k in "AB":
        data = get(k)
        print(
            k,
            data.shape,
            len(np.unique(data[:, -1])),
            np.percentile(data[:, 0], [0, 100]),
            np.percentile(data[:, 5], [0, 50, 100]),
        )
        fit, opt, design = solve(data)
        for v in [None, v0]:
            bet, res = fit(v)
            print(bet, np.percentile(abs(res), [50, 95, 99, 100]), res @ res)
        print("expected", TI(i, w, node, axis))
        v, (bet, res) = opt(v0)
        print("free", params(bet, v), res @ res)
        print("zeros", np.sum(np.isnan(data), axis=0))
