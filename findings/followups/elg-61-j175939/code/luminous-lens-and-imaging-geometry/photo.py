from joint import *


def phot():
    D = prepare("parent")
    obs, (sn, se), n, m, I, W, g, wg, *_ = D
    obs = obs[: n + m]
    sn = sn[: n + m]
    se = se[: n + m]

    def res(x, phi, frac):
        dt, te, u, pe = x
        q, h = np.sin(phi), np.cos(phi)
        tau = (obs - dt) / te + pe * (sn * h + se * q)
        beta = u + pe * (sn * q - se * h)
        r = tau * tau + beta * beta
        amp = (r + 2) / np.sqrt(r * (r + 4))
        a, fi = fitband(I, W, amp[:n], frac)
        b, fg = fitband(g, wg, amp[n:], frac)
        return np.r_[a, b]

    for frac in [1, None]:
        record = []
        for ang in range(0, 360, 5):
            phi = np.deg2rad(ang)
            s = []
            for sign in [1, -1]:
                for te, u in [(60, 1.5), (95, 0.75)]:
                    r = least_squares(
                        res,
                        [0, te, u * sign, 0.08],
                        bounds=(
                            [-60, 20, -3 if sign < 0 else 0.1, 0],
                            [60, 280, -0.1 if sign < 0 else 3, 1],
                        ),
                        args=(phi, frac),
                    )
                    s.append([r.cost * 2, r.x[-1], r.x[2]])
            record.append([ang, *min(s)])
        d = np.array(record)
        d[:, 1] -= d[:, 1].min()
        print(
            "photometry fs",
            frac,
            "best PA,piE,u0",
            d[d[:, 1].argmin()],
            "span",
            d[:, 1].max(),
            "at75",
            d[15],
        )
        np.savetxt(
            root / f"direction{frac}.csv", d, delimiter=",", header="PA,delta,piE,u0"
        )


def check():
    d = raw("strict")
    P = rows("PHOTOMETRY")
    G = gaia()
    for band in ["g", "bp", "rp"]:
        y = np.array(
            [
                [float(r["g_obs_time"]), float(r[band + "_mag"])]
                for r in P
                if r[band + "_mag"]
            ]
        )
        t, m = y.T
        event = abs(t - t0) < 3.5 * 61
        base = np.median(m[~event])
        print(
            "phot",
            band,
            "median",
            base,
            "mad",
            1.4826 * np.median(abs(m[~event] - base)),
            "event mean delta",
            np.median(m[event]) - base,
        )
        if band != "g":
            contaminated = t[abs(m - base) > 0.5]
            print(
                "anomalies >.5 mag",
                contaminated,
                "without those days",
                linear(drop=contaminated),
            )
    for h in [(3, 5), ()]:
        t, s, c, X, y, err, gr = ast(harm=h)
        tau = (t - t0) / 61
        den = tau**2 + 1.535**2 + 2
        G = sorted(
            [
                (
                    np.sum(
                        (
                            np.linalg.lstsq(
                                np.c_[X, Z] / err[:, None], y / err, rcond=None
                            )[1]
                        )
                    ),
                    Z,
                )
                for Z in [
                    np.c_[s * tau - sgn * 1.535 * c, c * tau + sgn * 1.535 * s]
                    / den[:, None]
                    for sgn in [-1, 1]
                ]
            ],
            key=lambda a: a[0],
        )[0][1]
        for Y in [X, np.c_[X, d[:, 7]], np.c_[X, d[:, 7], d[:, 7] * s, d[:, 7] * c]]:

            def ls(A):
                b = np.linalg.lstsq(A / err[:, None], y / err, rcond=None)[0]
                return np.sum(((A @ b - y) / err) ** 2), np.linalg.norm(b[-2:])

            print("harmonic", h, "params", Y.shape[1], ls(Y)[0], ls(np.c_[Y, G]))
    # wing consistency against fitted OGLE template
    t, f, er = gaia().T
    r = ((t - t0) / 61) ** 2 + 1.535**2
    A = (r + 2) / np.sqrt(r * (r + 4))
    good = abs(t - t0) < 3.5 * 61
    print(
        "7 in, worst mismatch",
        good.sum(),
        max(abs(2.5 * np.log10(f[good] / (np.median(f[~good]) * A[good])))),
    )
    for k in ["OGLE", "Gaia"]:
        if k == "OGLE":
            tt, y, dy = ogle(10).T
        else:
            tt, y, dy = t, -2.5 * np.log10(f), np.hypot(2.5 / np.log(10) * er / f, 0.01)

        def rphot(x):
            dt, te, u = x
            v = ((tt - t0 - dt) / te) ** 2 + u * u
            mu = 2.5 * np.log10((v + 2) / np.sqrt(v * (v + 4)))
            return (y + mu - np.average(y + mu, weights=dy**-2)) / dy

        opt = least_squares(
            rphot, [-1, 61, 1.53], bounds=([-100, 10, 0.1], [100, 400, 4])
        )
        print(
            k,
            "unblended deltaT,tE,u0, gain",
            opt.x,
            np.sum(((y - np.average(y, weights=dy**-2)) / dy) ** 2) - 2 * opt.cost,
        )


if __name__ == "__main__":
    check()
    phot()
