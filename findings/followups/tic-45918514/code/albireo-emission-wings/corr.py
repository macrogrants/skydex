import albireo as ab
from common import *
from albireo.likelihood import spectra_std
import time


def run(
    label, mask, hot, lc=0.4, vel=k1, sel=None, ix=None, reg=600.0, inj=None, noise=1.0
):
    a = time.time()
    F, W = data(mask)
    W /= noise**2
    if sel is not None:
        W[:, ~sel] = 0
    if ix is not None:
        W[~ix, :] = 0.0
    if inj is not None:
        F = F + inj
    ds = ab.Dataset(
        [
            ab.EpochData(
                wave=lam * 10 / (1 + gamma / C),
                flux=1 + u,
                ivar=w,
                bjd=ti + 2457000,
                medium="vacuum",
            )
            for u, w, ti in zip(F, W, t)
            if np.any(w > 0)
        ],
        frame="barycentric",
    )
    grid = ab.LogGrid.covering(ds, dv_kms=10.0, v_margin_kms=160, lsf_sigma_kms=11.6)
    prior = ab.SmoothnessPrior(np.array([reg, hot]), np.array([18.0, 80.0]))
    orb = dict(period=P, t_conj=2457000 + t0, secosw=0.0, sesinw=0.0)
    ks = np.r_[0.01, np.arange(2.0, 66, 2)]

    mod = ab.MarginalOrbitModel(
        grid,
        ds,
        light_fractions=np.array([lc, 1 - lc]),
        lsf_sigma_v={"default": 11.6},
        prior=prior,
        v_rel_max_kms=151.0,
        ar1=True,
    )
    orb["ar1_phi"] = 0.24
    ll = np.asarray(
        mod.log_likelihood_sweep(
            orb, {"k": np.c_[np.full_like(ks, vel), ks]}, batch_size=1
        )
    )
    D = 2 * (ll - ll[0])
    print(label, ks[D.argmax()], D.max(), D[5], D[13], flush=True)
    res = mod.marginal({**orb, "k": np.array([vel, ks[D.argmax()]])})
    np.savez(
        label + ".npz",
        k=ks,
        D=D,
        wave=grid.wave / 10,
        p=res.d_hat[0],
        h=res.d_hat[1],
        lc=lc,
        std=spectra_std(res),
    )


if __name__ == "__main__":
    run("arAll", -1, 20000.0)
    run("arMask", 1.15, 20000.0)
    run("arFlex", 1.15, 1000.0)
    run("arStrong", 1.15, 200000.0)
    for i in range(2):
        ix = (t < np.median(t)) if i == 0 else (t > np.median(t))
        run("arGas%d" % i, -1, 20000.0, ix=ix)
        run("arMetal%d" % i, 1.15, 20000.0, ix=ix)

    run("ar85", 1.15, 20000.0, noise=0.85)
    run("ar85all", -1, 20000.0, noise=0.85)
    run("arMore", 1.45, 20000.0)
    run("arFast", 1.15, 20000.0, vel=77.6)
    run("arHot", 1.15, 20000.0, lc=0.55)
    run(
        "arNoP",
        1.15,
        20000.0,
        sel=(abs(lam - 860.08) > 0.95) & (abs(lam - 846.97) > 0.85),
    )
    for i, center in enumerate(ca):
        run("arCa%d" % i, -1, 20000.0, sel=abs(lam - center) < 1.1)
