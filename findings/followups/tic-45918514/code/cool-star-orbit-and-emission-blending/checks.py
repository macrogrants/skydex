from orbit import *
from scipy.optimize import brentq
from phot import gaia, s, qt, qy, info, basis, regress

z = np.load("rv.npz")
b = z["b"]
rv = z["rv"]


def run():
    print("rotation sensitivity", [(w, fit(xcorr(1, w)[0])) for w in (10, 19, 40)])
    print(
        "spectroscopic solution, catalogue assumptions",
        pd.read_csv("ap_xp.csv")[
            ["teff_gspphot", "mass_gspphot", "radius_gspphot"]
        ].values,
    )
    # Reference ephemeris only sets the printed phase origin, peak search is independent.
    theta = 2 * np.pi * (t - b[3]) / b[2]
    r = pd.read_csv("PARAMETERS_RVS_SINGLE.csv").sort_values("obs_time_rv")
    print(
        "valid,emission,bit3",
        r.rv_validity_flag.sum(),
        r.emission_lines.sum(),
        ((r.rv_invalid_reason & 8) > 0).sum(),
    )
    for k in [r.emission_lines.to_numpy(), ~r.emission_lines.to_numpy()]:
        print("emission split", sum(k), fit(rv, k))
    bc = r.rad_vel_bary_corr.values
    print("barycentric correlation of residual", np.corrcoef(rv - model(b), bc)[0, 1])
    # Restrict cross-correlation to regions away from the triplet and the two strongest isolated Paschen lines.
    mask = (dist > 1.2) & (abs(lam - 859.84) > 0.8) & (abs(lam - 846.96) > 0.8)
    print("more stringent mask", mask.sum(), fit(xcorr(mask=mask)[0]))
    # Conditional second harmonic diagnostic
    H = np.stack(
        [
            np.ones(len(t)),
            np.sin(theta),
            np.cos(theta),
            np.sin(2 * theta),
            np.cos(2 * theta),
        ],
        axis=1,
    )

    def linear(ix):
        c = np.linalg.lstsq(H[ix], rv[ix], rcond=None)[0]
        return np.linalg.norm(c[3:]) / np.linalg.norm(c[1:3])

    rng = np.random.default_rng(954)
    ix = [np.where(groups == j)[0] for j in np.unique(groups)]
    sim = np.array(
        [
            linear(np.concatenate([ix[j] for j in rng.integers(len(ix), size=len(ix))]))
            for _ in range(3000)
        ]
    )
    print(
        "e proxy and 95pct bootstrap", linear(np.arange(len(t))), np.percentile(sim, 95)
    )
    # Fit a shift on each half, freeze that orbit and score opposite epochs
    for k in [t < np.median(t), t >= np.median(t)]:
        h = fit(rv, k)
        print("holdout rms", np.sqrt(np.mean((rv[~k] - model(h)[~k]) ** 2)))
    # Compute variance reduction from a moving vs static template at fixed donor velocities.
    D = hp(Y)[:, mask]
    for j in range(6):
        for w in [19, 120] if j == 5 else [19]:
            a = hp(tpl(j, w)(lam / (1 + model(b)[:, None] / C)))[:, mask]
            a *= np.isfinite(Y[:, mask])
            f = (D * a).sum() / (a * a).sum()
            print(
                "model,rotation,profile scale,corr",
                j,
                w,
                f,
                (D * a).sum() / np.linalg.norm(a) / np.linalg.norm(D),
            )
    # Group Gaia BP/RP resampling with shared transits
    G = (
        pd.read_csv("PHOTOMETRY.csv")
        .dropna(subset=["bp_flux", "rp_flux"])
        .sort_values("g_obs_time")
    )
    T = bt(G.g_obs_time)
    A = np.c_[np.ones_like(T), basis(T, p0)]
    U = G[["bp_flux", "rp_flux"]].values
    U = (U / np.median(U, axis=0) - 1) * 100
    grp = np.cumsum(np.r_[0, np.diff(T) > 1.5])
    ix = [np.where(grp == j)[0] for j in np.unique(grp)]

    def ratio(k):
        p = np.linalg.norm(np.linalg.lstsq(A[k], U[k], rcond=None)[0][1:3], axis=0)
        return np.r_[p, p[1] / p[0]]

    sim = np.array(
        [
            ratio(np.concatenate([ix[j] for j in rng.integers(len(ix), size=len(ix))]))
            for _ in range(2000)
        ]
    )
    print(
        "simultaneous BP/RP",
        len(G),
        len(ix),
        ratio(np.arange(len(T))),
        np.percentile(sim, [16, 50, 84], axis=0),
    )
    for band in ["bp", "g", "rp", "tess"]:
        u = gaia(band) if band != "tess" else (qt, qy, s)
        h = regress(*u, b[2])[0]
        a = t0 + np.arange(10001) / 10000 * b[2] - 0.25 * b[2]
        curve = basis(a, b[2]) @ h
        print(
            "closest model min to conjunction",
            band,
            a[:5000][curve[:5000].argmin()] - b[3],
        )


if __name__ == "__main__":
    run()
