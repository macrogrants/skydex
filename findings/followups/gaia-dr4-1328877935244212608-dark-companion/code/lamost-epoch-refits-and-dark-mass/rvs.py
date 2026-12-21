from orbit import wave
import numpy as np
from scipy.interpolate import CubicSpline


def run(j=None):
    x, solar, poor = np.loadtxt("highres.csv", delimiter=",").T
    model = CubicSpline(x, solar if j is None else poor)
    lam = 846 + np.arange(961) * 0.025
    rng = np.random.default_rng(1328)
    data = np.loadtxt("rvs_flux.csv", delimiter=",")
    t, err, y = data[:, 0], data[:, 1], data[:, 2:]
    print("eff sig per bin", sum(err**-2) ** -0.5, "N", len(t))
    good = np.isfinite(y) & (abs(y - 1) < 6 * err[:, None])
    h = wave(t, 904.70655, 0.638673, 2739.375 - 329.92285, np.radians(325.25754))
    vel = np.arange(-450, 451)
    g = np.arange(-400, 401, 2)
    ks = np.array([-18.2, 0, 18.2])
    ix = (
        np.rint(g[None, None, :] + ks[:, None, None] * h[None, :, None]).astype(int)
        - vel[0]
    )
    temp = model(lam / (1 + vel[:, None] / 299792.458))
    a = (lam - 858) / 12
    X = np.c_[np.ones_like(a), a, a * a]
    # continuum removal with missing pixels, common absorption depth
    b = []
    H = []
    resp = []
    nums = []
    norms = []
    for i in range(len(t)):
        mask = good[i]
        m = X[mask]
        U = temp[:, mask]
        B = U - (U @ m) @ np.linalg.pinv(m)
        nums.append(B @ y[i, mask] / err[i] ** 2)
        norms.append((B * B).sum(axis=1) / err[i] ** 2)
        b.append(nums[-1][ix[:, i]])
        H.append(((B * B).sum(axis=1) / err[i] ** 2)[ix[:, i]])
        resp.append(B[:, ::1] @ U[ix[2, i, 200]] / err[i] ** 2)
    b = np.array(b)
    H = np.array(H)
    resp = np.array(resp)
    denom = H.sum(axis=0) ** 0.5
    z = b.sum(axis=0) / denom
    print(
        "g,peak,depth,zero-g injection expected z",
        [
            (g[j], z[i, j], z[i, j] / denom[i, j], denom[i, 200])
            for i, j in enumerate(z.argmax(axis=1))
        ],
    )
    # random signs per 1.5-day visit group, empirical residuals incl correlated pixels
    idx = np.argsort(t)
    groups = np.cumsum(np.r_[0, np.diff(t[idx]) > 1.5])[idx.argsort()]
    signs = rng.choice([-1.0, 1.0], (5000, groups.max() + 1))[:, groups]
    sims = (signs @ b.reshape(len(b), -1)).reshape(-1, 3, len(g)) / denom
    null = sims.max(axis=(1, 2))
    obs = z.max()
    print(
        "groups",
        groups.max() + 1,
        "p global",
        (1 + (null >= obs).sum()) / 5001,
        "95% peak",
        np.percentile(null, 95),
    )
    injection = np.array([r[ix[:, i]] for i, r in enumerate(resp)]).sum(axis=0) / denom
    for fac in [1, 2]:
        inj = sims + fac * injection
        print(
            "injection",
            fac,
            "global detection rate",
            np.mean(inj.max(axis=(1, 2)) > np.percentile(null, 95)),
            "correct branch and gamma within 15",
            np.mean(
                (inj.max(axis=2).argmax(axis=1) == 2)
                & (abs(g[inj[:, 2].argmax(axis=1)]) < 15)
            ),
        )
    # LAMOST-motivated window. Sensitivity check only.
    mask = (g >= -80) & (g <= -50)
    print(
        "window peaks",
        z[:, mask].max(axis=1),
        "sign flip p",
        np.mean(sims[:, :, mask].max(axis=(1, 2)) >= z[:, mask].max()),
    )
    # Shuffle orbital phase between whole visits, retaining the observed common spectrum.
    ph = np.array([h[groups == k].mean() for k in np.unique(groups)])
    nums, norms = np.array(nums), np.array(norms)

    def strength(hh):
        p = (
            np.rint(
                g[mask][None, None, :] + ks[:, None, None] * hh[None, :, None]
            ).astype(int)
            - vel[0]
        )
        inds = (np.arange(len(h))[None, :, None], p)
        return (nums[inds].sum(axis=1) / np.sqrt(norms[inds].sum(axis=1))).max(axis=1)

    trial = strength(ph[groups])
    perm = np.array([strength(rng.permutation(ph)[groups]) for _ in range(5000)])
    print(
        "shuffled phases, p velocity swing",
        (1 + sum(perm[:, [0, 2]].max(axis=1) >= trial[[0, 2]].max())) / 5001,
    )
    if j is None:
        np.savez("rvs.npz", g=g, z=z, null=null, ks=ks)


if __name__ == "__main__":
    run()
    run("metal-poor")
