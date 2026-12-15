from astro import *

MS_M, MS_MG, MS_MI, MS_MK = [
    np.array(B[k]) for k in ("MS_M", "MS_MG", "MS_MI", "MS_MK")
]
DS = 8.9518


def prepare(mode="parent", floor=0):
    parent = mode == "parent"
    if parent:
        O = np.array(B["ogle_10d"])
        O[:, 0] -= 5197.5
        gg = np.array(sorted(B["gaia_g"]))
        a = np.array(sorted(B["transits_strict"]))
        t, s, c, X, y, err, gr = ast()
        y, err = a[:, 3], a[:, 4]
        solar = np.vstack([O[:, 3:], gg[:, 3:], a[:, 7:]]).T
    else:
        O = ogle(10)
        gg = gaia()
        t, s, c, X, y, err, gr = ast("mad", floor=floor, daily=mode == "groups")
        gg = gg[np.min(abs(gg[:, 0, None] - t), axis=1) < 0.001]
        solar = sun(np.r_[O[:, 0], gg[:, 0], t])
    if mode == "groups":
        err = err / np.sqrt(1.232)
    err *= np.sqrt(1.232)
    obs = np.r_[O[:, 0], gg[:, 0], t] - t0
    n, m = len(O), len(gg)
    I = 10 ** (-0.4 * (O[:, 1] - 16.57))
    W = 1 / (I * 0.4 * np.log(10) * O[:, 2])
    g = gg[:, 1]
    wg = 1 / np.hypot(gg[:, 2], 0.01 * g)
    return obs, solar, n, m, I, W, g, wg, s, c, X, y, err


def fitband(Y, W, A, frac):
    if W.ndim == 2:
        y = W @ Y
        b = W @ np.ones(len(Y))
        d = W @ (A - 1)
        if frac is None:
            coeff = np.linalg.lstsq(np.c_[b, d], y, rcond=None)[0]
            frac = np.clip(coeff[1] / max(1e-10, coeff[0]), 0, 1)
        x = b + frac * d
        return y - x * ((x @ y) / (x @ x)), frac
    if frac is None:
        # unconstrained intercept and slope in excess flux, constrained at fs=1
        x = (A - 1) * W
        y = Y * W
        xx = x @ x
        xy = x @ y
        ww = W @ W
        wx = W @ x
        wy = W @ y
        slope = (xy * ww - wy * wx) / max(xx * ww - wx**2, 1e-18)
        base = (wy - wx * slope) / ww
        frac = min(1, max(0, slope / max(1.0e-10, base)))
    x = W * (1 + frac * (A - 1))
    y = Y * W
    return y - x * ((x @ y) / (x @ x)), frac


def fit(D, M, kind, full=False):
    obs, (sn, se), n, m, I, W, g, wg, s, c, X, y, err = D
    luminous = kind.startswith("MS")
    free = kind in ("free", "moving")
    if luminous:
        MG, MI, MK = [np.interp(M, MS_M, z) for z in [MS_MG, MS_MI, MS_MK]]
        base = np.array([MG - 17.8271, MI - 16.57, MK - 13.634])
        ext = np.array([2.85, 2.0, 0.35])
    if not free:
        pf = X[:, 4]
        X = np.delete(X, 4, axis=1)
    A = X / err[:, None]
    pinv = np.linalg.pinv(A)

    def res(x, report=False):
        dt, te, u, phi, th = x
        pe = 0 if M == 0 else th / (8.144 * M)
        dl = 1 / (1 / DS + th * pe)
        if luminous:
            z = 10 ** (
                -0.4
                * (
                    base
                    + 5 * np.log10(100 * dl)
                    + ext * (1 if kind == "MSdust" else min(1, dl / 4))
                )
            )
            fg, fi = 1 - min(0.9999, z[0]), 1 - min(0.9999, z[1])
        else:
            fg = fi = None if free else 1.0
        q, h = np.sin(phi), np.cos(phi)
        tau = (obs - dt) / te + pe * (sn * h + se * q)
        beta = u + pe * (sn * q - se * h)
        r = tau**2 + beta**2
        amp = (r + 2) / np.sqrt(r * (r + 4))
        ro, fi = fitband(I, W, amp[:n], fi)
        rg, fg = fitband(g, wg, amp[n : n + m], fg)
        cut = slice(n + m, None)
        F = fg * amp[cut] / (1 + fg * (amp[cut] - 1))
        d = F / (r[cut] + 2)
        if luminous:
            d += F - fg
        v = (
            th
            * d
            * (
                (-q * tau[cut] + h * beta[cut]) * s
                + (-h * tau[cut] - q * beta[cut]) * c
            )
        )
        if not free:
            v += pf * (1 / DS - 0.03859 + (1 - fg) * th * pe)
        R = (y - v) / err
        if kind == "moving":
            V = (1 - 1 / amp[cut]) / err
            U = np.c_[
                A, V * s, V * c, V * s * obs[cut] / 365.25, V * c * obs[cut] / 365.25
            ]
            b = np.linalg.lstsq(U, R, rcond=None)[0]
            ra = R - U @ b
        else:
            b = pinv @ R
            ra = R - A @ b
        penalty = 1000 * np.maximum(0, z - 1) if luminous else []
        if report:
            return [
                ro @ ro,
                rg @ rg,
                ra @ ra,
                dt,
                te,
                u,
                np.degrees(phi) % 360,
                th,
                pe,
                dl,
                fi,
                fg,
                th / te * 365.25,
                *(z if luminous else [0] * 3),
            ]
        return np.r_[ro, rg, ra, penalty]

    best = None
    for sign in [-1, 1]:
        for phi, th in [(1.1, 3.3), (0.55, 1.25), (2, 2.3), (-1.9, 1.5)] + (
            [(1, 6), (-0.3, 4)] if full else []
        ):
            if luminous:
                while th > 0.1 and max(res([0, 60, 1.5, phi, th])[-3:]) > 0:
                    th *= 0.8
            ans = least_squares(
                res,
                [0, 61, sign * 1.5, phi, th],
                bounds=(
                    [-65, 15, 0.07 if sign > 0 else -3, -9, 0.01],
                    [65, 300, 3 if sign > 0 else -0.07, 9, 18],
                ),
                max_nfev=200,
                ftol=2e-8,
            )
            if best is None or ans.cost < best.cost:
                best = ans
    return [best.cost * 2, *res(best.x, True)]


if __name__ == "__main__":
    with open(root / "profiles.csv", "w", newline="") as file:
        out = csv.writer(file)
        out.writerow(
            "mode,kind,mass,chi,I,G,AL,dt,te,u,phi,th,pe,dl,fi,fg,mu,lg,li,lk".split(
                ","
            )
        )
        for mode in ["parent", "fresh", "groups"]:
            D = prepare(mode)
            for kind in (
                ["free", "dark", "MS", "MSdust", "moving"]
                if mode != "groups"
                else ["free", "dark", "MS"]
            ):
                grid = (
                    [0.2, 0.35, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2]
                    if kind.startswith("MS")
                    else [0.5, 0.6, 0.7, 0.8, 1, 1.4, 2, 3, 5, 8, 15, 0]
                )
                for M in grid:
                    r = fit(D, M, kind)
                    out.writerow([mode, kind, M, *r])
                    file.flush()
                    print(mode, kind, M, np.round(r, 3), flush=True)
