from joint import *
import dynesty


def sample(mode, sign):
    obs, (sn, se), n, m, I, W, g, wg, s, c, X, y, err = prepare(mode)
    pf = X[:, 4]
    A = np.delete(X, 4, axis=1) / err[:, None]
    pinv = np.linalg.pinv(A)
    y = (y - pf * (1 / DS - 0.03859)) / err
    Y = I * W
    J = g * wg

    def prior(a):
        return np.array(
            [
                120 * a[0] - 60,
                10 ** (1.3 + 1.15 * a[1]),
                sign * 10 ** (-1 + 1.48 * a[2]),
                2 * np.pi * a[3],
                10 ** (-1 + 2 * a[4]),
                10 ** (-2.5 + 2.5 * a[5]),
            ]
        )

    def logl(x):
        dt, te, u, phi, th, pe = x
        q, h = np.sin(phi), np.cos(phi)
        tau = (obs - dt) / te + pe * (sn * h + se * q)
        beta = u + pe * (sn * q - se * h)
        r = tau * tau + beta * beta
        amp = (r + 2) / np.sqrt(r * (r + 4))
        x1 = W * amp[:n]
        x2 = wg * amp[n : n + m]
        f = Y - x1 * ((x1 @ Y) / (x1 @ x1))
        b = J - x2 * ((x2 @ J) / (x2 @ x2))
        l = n + m
        v = (
            th
            / (r[l:] + 2)
            * ((-q * tau[l:] + h * beta[l:]) * s + (-h * tau[l:] - q * beta[l:]) * c)
        )
        R = y - v / err
        z = R - A @ (pinv @ R)
        return -0.5 * (f @ f + b @ b + z @ z)

    sampler = dynesty.NestedSampler(
        logl,
        prior,
        6,
        nlive=350,
        rstate=np.random.default_rng(615 + sign),
        sample="rwalk",
    )
    sampler.run_nested(dlogz=0.12, print_progress=False)
    r = sampler.results
    print(mode, sign, r.logz[-1], r.logzerr[-1], r.logl.max(), flush=True)
    np.savez_compressed(
        root / f"{mode}{sign}.npz", x=r.samples, lw=r.logwt, logl=r.logl
    )


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as ex:
        list(ex.map(sample, ["parent", "parent", "fresh", "fresh"], [-1, 1, -1, 1]))
