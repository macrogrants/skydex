import albireo as ab
from common import *
import time


def run(label, mask, hot, lc=0.4, vel=k1, sel=None, ix=None, reg=600.0, inj=None):
    a = time.time()
    F, W = data(mask)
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
    grid = ab.LogGrid.covering(ds, dv_kms=10.0, v_margin_kms=160, lsf_sigma_kms=11.0)
    prior = ab.SmoothnessPrior(np.array([reg, hot]), np.array([18.0, 80.0]))
    orb = dict(period=P, t_conj=2457000 + t0, secosw=0.0, sesinw=0.0)
    ks = np.r_[0.01, np.arange(2.0, 66, 2)]

    r = ab.k2_scan(
        grid,
        ds,
        orbit=orb,
        k1=vel,
        k2_grid=ks,
        light_fractions=np.array([lc, 1 - lc]),
        lsf_sigma_v={"default": 11.0},
        prior=prior,
        v_rel_max_kms=151.0,
        sweep_batch=1,
    )
    print(
        label,
        "peak",
        r.k2_peak,
        "D",
        r.detection_peak,
        "gain",
        round(r.detection_peak - r.detection[0], 3),
        time.time() - a,
        flush=True,
    )
    np.savez(
        label + ".npz",
        wave=grid.wave / 10,
        k=ks,
        D=r.detection,
        p=r.primary,
        h=r.companion,
        ep=r.primary_std,
        eh=r.companion_std,
        lc=lc,
    )


if __name__ == "__main__":
    run("masked", 1.15, 20000.0)
    run("all", -1, 20000.0)
    run("flex", 1.15, 1000.0)
    run("mHi", 1.15, 20000.0, vel=78.0)
    run("mCool", 1.15, 20000.0, lc=0.55)
