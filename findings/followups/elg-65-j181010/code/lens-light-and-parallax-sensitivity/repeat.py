from paper import *
import dynesty


def sample(task):
    mode, sg = task
    time, (n, e), S, t, ang, X, y, err = original() if mode == "parent" else prep(mode)
    band = []
    for j, (i, Y, W) in enumerate(S):
        w = W.diagonal()
        v = w / np.linalg.norm(w)
        c = Y * w
        if j < 3:
            c = c - v * (v @ c)
        band.append((i, w, v, c))
    U = X / err[:, None]
    R = np.eye(len(t)) - U @ np.linalg.pinv(U)
    J = slice(-len(t), None)

    def prior(a):
        return np.array(
            [
                a[0] * 40 - 20,
                10 ** (1.45 + a[1]),
                sg * 10 ** (-1.35 + 1.6 * a[2]),
                a[3] * 2 * np.pi,
                10 ** (-1 + 2 * a[4]),
                10 ** (-2.5 + 2.5 * a[5]),
                a[6],
            ]
        )

    def ll(x):
        dt, te, u, phi, th, pp, fg = x
        sn, cs = np.sin(phi), np.cos(phi)
        tau = (time - dt) / te + pp * (n * cs + e * sn)
        beta = u + pp * (n * sn - e * cs)
        r = tau * tau + beta * beta
        z = A(r)
        tot = 0.0
        for j, (i, w, v, c) in enumerate(band):
            a = (z[i] - 1) * w
            if j < 3:
                a = a - v * (a @ v)
            else:
                a = w + fg * a
            b = c - a * ((a @ c) / (a @ a))
            tot += b @ b
        ff = fg * z[J] / (1 + fg * (z[J] - 1))
        L = ff / (r[J] + 2)
        al = -tau[J] * np.cos(ang - phi) + beta[J] * np.sin(ang - phi)
        rr = R @ ((y - th * L * al) / err)
        return -0.5 * (tot + rr @ rr)

    sam = dynesty.NestedSampler(
        ll, prior, 7, nlive=720, rstate=np.random.default_rng(679 + sg), sample="rwalk"
    )
    sam.run_nested(dlogz=0.16, print_progress=False)
    r = sam.results
    print(mode, sg, r.logz[-1], r.logzerr[-1], -2 * r.logl.max(), flush=True)
    np.savez_compressed(f"check{mode}{sg}.npz", x=r.samples, lw=r.logwt, logl=r.logl)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as ex:
        list(ex.map(sample, [(m, s) for m in ["parent", "pysis"] for s in [-1, 1]]))
