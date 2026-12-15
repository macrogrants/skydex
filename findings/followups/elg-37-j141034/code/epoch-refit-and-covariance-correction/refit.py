from epoch import *
from scipy.optimize._numdiff import approx_derivative


def work(ax, bx):
    D = get("A")
    fit, opt, design = solve(D)
    v, (beta, res) = opt(v0)
    print("best", params(beta, v), res @ res)

    def fun(z):
        return design(z[5:8]) @ np.r_[z[:5], TI(*z[8:])] / D[:, 5]

    J = approx_derivative(fun, np.r_[beta[:5], v0, i, w, node, axis])
    C = np.linalg.inv(J.T @ J)
    sd = np.sqrt(C.diagonal())
    print("Fisher sigma", sd, "corr", (C / np.outer(sd, sd))[5:, 5:].round(2))
    for k in "AB":
        F = solve(get(k))[0]
        print(k, "chi", *[np.sum(F(xx)[1] ** 2) for xx in [None, v0]])
    z, (bt, r) = solve(D, True)[1](v0)
    print("color", params(bt, z), bt[5], r @ r)
    t, dt, ang, par, y, se, cf, j = D.T
    groups = np.r_[0, np.cumsum(np.diff(t) > 4)]
    g = np.unique(groups)
    jack = []
    cv = np.zeros((2, len(D)))
    for h in g:
        keep = groups != h
        vh, (bh, rh) = opt(v, keep)
        jack.append(params(bh, vh))
        for l, (mat, b0) in enumerate(
            [(design(None), fit(None, keep)[0]), (design(vh), bh)]
        ):
            cv[l, ~keep] = (mat @ b0 - y)[~keep]
    print(
        "groups",
        len(g),
        "min max",
        np.min(jack, axis=0),
        np.max(jack, axis=0),
        "cv rms",
        np.mean(cv**2, axis=1) ** 0.5,
    )
    print(
        "groups improved",
        sum(
            np.sum(cv[0, groups == h] ** 2) > np.sum(cv[1, groups == h] ** 2) for h in g
        ),
    )
    periods = np.geomspace(150, 6000, 500)
    for k in "AB":
        F = solve(get(k))[0]
        profile = np.array([np.sum(F([p, 0, 0])[1] ** 2) for p in periods])
        print("grid", k, periods[profile.argmin()], profile.min())
        if k == "A":
            ax.semilogx(
                periods,
                np.sum(F()[1] ** 2) - profile,
                label="Circular fit",
                color="#186283",
            )
            ax.scatter(
                v[0],
                np.sum(F()[1] ** 2) - res @ res,
                marker="*",
                s=120,
                color="#c34323",
                label="Free eccentricity",
                zorder=4,
            )
            ax.set(
                title="A   Host period search",
                xlabel="Period (days)",
                ylabel="Improvement in χ² vs linear",
            )
            ax.legend(fontsize=8)
    for dr, mask in [(3, t < 365.25 * (2017.405 - 2017.5)), (4, t < 10000)]:
        pred = fit(None, mask, design(v0)[:, -4:] @ TI(i, w, node, axis))[0]
        real = fit(None, mask)[0]
        old, quiet = read(
            "gaiadr3.gaia_source" if dr == 3 else "gaiadr4.all_source_astrometry"
        )
        print(
            "DR",
            dr,
            "pred",
            pred,
            "real",
            real,
            "vs catalogue",
            vals(old, pm + " parallax"),
        )
        for ref in [quiet, b, a]:
            m = vals(old, pm) - vals(ref, pm)
            p = pred[2:4]
            print(
                "delta",
                m,
                "angle",
                np.degrees(np.arccos(m @ p / np.linalg.norm(m) / np.linalg.norm(p))),
            )
    rng = np.random.default_rng(1637)
    M = []
    for j in range(600):
        counts = rng.multinomial(len(g), np.ones(len(g)) / len(g))
        vv, (bb, rr) = opt(v, np.sqrt(counts[groups]))
        M.append(params(bb, vv))
    M = np.array(M)
    print(
        "group bootstrap",
        np.percentile(M, [16, 50, 84], axis=0),
        "above",
        np.mean(M[:, -1] > 1.38),
    )
    bx.scatter(M[:, 5], M[:, -1], s=7, alpha=0.35, color="#186283")
    bx.axhline(1.38, ls="--", color="#c34323", label="1.38 solar masses")
    bx.set(
        title="B   Resampling observing groups",
        xlabel="Period (days)",
        ylabel="Dark mass (solar masses)",
        ylim=(0, 5),
    )
    bx.legend(fontsize=8)
    np.savetxt(
        root / "bootstrap.csv",
        M,
        delimiter=",",
        header="x,y,pmra,pmdec,parallax,P,T,e,a0,i,m2",
    )


if __name__ == "__main__":
    work(*plt.subplots(1, 2)[1])
