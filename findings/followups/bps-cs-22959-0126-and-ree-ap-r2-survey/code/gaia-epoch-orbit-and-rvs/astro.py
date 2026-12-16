import csv, numpy as np
from scipy.optimize import least_squares, minimize_scalar
from scipy.signal import find_peaks

ref = 2739.375


def data(mask="default", floor=0.02624):
    z = []
    for r in csv.DictReader(open("EPOCH_ASTROMETRY.csv")):

        def arr(k):
            return np.fromstring(r[k].strip("()"), sep=",")

        u = np.array(
            [i.strip() == "true" for i in r["used_by_agis_al"].strip("()").split(",")]
        )
        y, e = arr("centroid_pos_al"), arr("centroid_pos_error_al")
        if mask == "strict":
            u &= (arr("ccd_proc_flags").astype(int) & 528) == 0
        if sum(u) < 5:
            continue
        wt = e[u] ** -2

        def avg(v):
            return np.average(v[u], weights=wt)

        t = avg(arr("obs_time_tcb")) / 8.64e13 - ref
        th = avg(arr("scan_pos_angle")) * np.pi / 180
        z.append(
            [
                t + float(r["obs_time_bary_corr"]) / 8.64e13,
                t,
                th,
                float(r["parallax_factor_al"]),
                avg(y) if mask != "median" else np.median(y[u]),
                np.hypot(wt.sum() ** -0.5, floor),
                sum(u),
                1 + ((int(r["transit_id"]) >> 15) & 3),
            ]
        )
    return np.array(sorted(z)).T


def design(D, harm=False):
    t, d, h, p, y, e, n, F = D
    s, c = np.sin(h), np.cos(h)
    X = np.c_[s, c, s * d / 365.25, c * d / 365.25, p]
    if harm:
        X = np.c_[X, np.sin(3 * h), np.cos(3 * h), np.sin(5 * h), np.cos(5 * h)]
    return X


def linear(D, P=None, harm=False):
    X = design(D, harm)
    t, d, h, p, y, e, n, F = D
    if P is not None:
        q = t * 2 * np.pi / P
        s, c = np.sin(h), np.cos(h)
        X = np.c_[X, c * np.cos(q), s * np.cos(q), c * np.sin(q), s * np.sin(q)]
    M = X / e[:, None]
    b = np.linalg.lstsq(M, y / e, rcond=None)[0]
    r = y - X @ b
    return np.sum((r / e) ** 2), b, r


def elements(b):
    A, B, F, G = b[-4:]
    p, m = np.hypot(A + G, B - F), np.hypot(A - G, B + F)
    a = (p + m) / 2
    inc = np.arccos((p - m) / (p + m))
    node = ((np.arctan2(B - F, A + G) + np.arctan2(B + F, A - G)) / 2) % np.pi
    phi = np.arctan2(
        -F * np.cos(node) - G * np.sin(node), A * np.cos(node) + B * np.sin(node)
    )
    return a, np.degrees(inc), np.degrees(node), np.degrees(phi)


def fit(D, lo, hi, harm=False):
    p = minimize_scalar(
        lambda x: linear(D, x, harm)[0],
        bounds=(lo, hi),
        method="bounded",
        options={"xatol": 1e-8},
    ).x
    chi, b, r = linear(D, p, harm)
    chi0 = linear(D, None, harm)[0]
    return np.r_[p, elements(b), b[4], chi0, chi, np.std(r)]


def scan(D, save=True):
    f = np.arange(0.001, 0.5, 1 / (12 * np.ptp(D[0])))
    z = np.array([linear(D, 1 / q)[0] for q in f])
    gains = linear(D)[0] - z
    if save:
        np.savetxt(
            "scan.csv", np.c_[1 / f, gains], delimiter=",", header="period,improvement"
        )
    ix = find_peaks(gains, distance=9)[0]
    best = ix[np.argsort(-gains[ix])[:6]]
    print("scan", np.c_[1 / f[best], gains[best]].round(3))
    return 1 / f[best[0]]


if __name__ == "__main__":
    D = data()
    print(
        "shape",
        D.shape,
        D[6].sum(),
        np.unique(D[-1], return_counts=True),
        np.percentile(D[5], [0, 50, 100]),
        D[0, [0, -1]],
    )
    P = scan(D)
    for X in [
        D,
        data("strict"),
        data("median"),
        data(floor=0),
        data(floor=0.1),
        D[:, D[0] < 0],
        D[:, D[0] > 0],
        D[:, D[7] == 1],
        D[:, D[7] == 2],
    ]:
        if X.shape[1] > 10:
            print(X.shape[1], fit(X, P - 1.5, P + 1.5).round(5))
    print("harm", fit(D, P - 1.5, P + 1.5, True))
    print(linear(D, P)[1])
