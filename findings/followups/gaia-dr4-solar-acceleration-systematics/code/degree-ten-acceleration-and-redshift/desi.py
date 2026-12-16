from response import *
from astropy.io import fits
from scipy.spatial import cKDTree


def match():
    d = fits.getdata("desi.fits", 1)
    t = tri(d["TARGET_RA"].astype(float), d["TARGET_DEC"].astype(float))[0]
    a = dict(np.load("stars.npz"))
    dis, j = cKDTree(t).query(
        a["u"], distance_upper_bound=np.radians(1 / 3600), workers=4
    )
    i = np.flatnonzero(np.isfinite(dis) & a["use"])
    j = j[i]
    order = np.argsort(dis[i])
    keep = order[np.unique(j[order], return_index=True)[1]]
    i = i[keep]
    j = j[keep]
    z = d["Z"][j].astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        col = -2.5 * np.log10(
            d["FLUX_G"][j]
            / d["FLUX_R"][j]
            * d["MW_TRANSMISSION_R"][j]
            / d["MW_TRANSMISSION_G"][j]
        )
    sel = (z > 0.05) & (z < 4.5) & np.isfinite(col) & (abs(col) < 2.5)
    print(
        "matched",
        len(i),
        "distinct DESI rows",
        len(np.unique(j)),
        "med arcsec",
        np.median(np.degrees(dis[i]) * 3600),
    )
    np.savez(
        "match",
        **{k: a[k][i[sel]] for k in a},
        z=z[sel],
        color=col[sel],
        good=d["ZWARN"][j][sel] == 0,
    )


def trend(d, m, local):
    u, e, n, W, y, g, z, c = [
        d[k][m] for k in ["u", "e", "n", "W", "y", "mag", "z", "color"]
    ]
    # nuisance: rotation and glide slopes versus magnitude and optical colour
    X = W @ vsh(u, e, n, 2)
    B = X[:, :, :6]
    J = np.concatenate(
        [
            B * (z[:, None, None] - 1.5),
            B * (g[:, None, None] - 19),
            B * c[:, None, None],
        ],
        axis=2,
    )
    if not local:
        J = np.concatenate([J, X], axis=2)
    Z = np.concatenate([J, y[:, :, None]], axis=2)
    if local:
        pix = tile(u, 30)
        Q = W @ np.stack((e, n), axis=1)
        A = np.swapaxes(Q, 1, 2) @ Q
        A = reduce_by(A.reshape(len(u), 9), pix).reshape(-1, 3, 3)
        rhs = np.swapaxes(Q, 1, 2) @ Z
        rhs = reduce_by(rhs.reshape(len(u), -1), pix).reshape(len(A), 3, -1)
        # allow a constant local shift in both tangent components
        r = reduce_by(u, pix)
        r /= np.maximum(1e-12, np.linalg.norm(r, axis=1)[:, None])
        P = np.eye(3) - r[:, :, None] * r[:, None, :]
        C = P @ np.linalg.pinv(P @ A @ P, rcond=1e-8) @ P @ rhs
        Z -= Q @ C[pix]
    Z = Z.reshape(2 * len(u), -1)
    x = Z[:, :-1]
    y = Z[:, -1]
    V = np.linalg.inv(x.T @ x)
    p = V @ (x.T @ y)
    scores = ((x @ V[:, :3]) * (y - x @ p)[:, None]).reshape(len(u), 2, 3).sum(1)
    r = reduce_by(scores, tile(u, 10))
    S = r.T @ r
    print(
        "N,local",
        len(u),
        local,
        p[:3],
        np.sqrt(S.diagonal()),
        "norm, joint p",
        np.linalg.norm(p[:3]),
        chi2.sf(p[:3] @ np.linalg.solve(S, p[:3]), 3),
    )


if __name__ == "__main__":
    match()
    d = dict(np.load("match.npz"))
    for sel in [d["mag"] <= 19.65, d["mag"] <= 20.5, d["good"]]:
        for l in [False, True]:
            trend(d, sel, l)
