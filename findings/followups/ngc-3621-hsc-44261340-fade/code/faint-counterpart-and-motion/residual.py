"""Test whether a compact F814W peak repeats at the original location in two HST visits."""

from register import *

ref = np.load("ref.npz")["loc"]


def align(f):
    d, o, w, loc, h = hstdat(f)
    A, n, rms = fit_map(ref, loc, lim=1.0, blur=0.05, minrad=0.038)
    pos = topix(w, [A[2]])[0] - o
    # Local mapping includes distortion. Cubic sampling for diagnostics only.
    g = grid(560, 0.02)
    pix = (
        np.concatenate(
            [topix(w, q @ A[:2] + A[2]) for q in np.array_split(g.reshape(-1, 2), 60)]
        ).reshape(g.shape)
        - o
    )
    b = np.nanmedian(d)
    z = sample(np.nan_to_num(d, nan=b), pix) - b
    valid = sample(np.isfinite(d).astype(float), pix, order=1)
    return z, valid, fits.getheader(f)["EXPTIME"]


def run():
    data = [align(f) for f in folder("jez*flc.fits")]
    z, v, wt = map(np.array, zip(*data))
    g = grid(560, 0.02)
    r = radius(g)
    rows = []
    for sm in [0.026, 0.04, 0.052]:
        a = gf(z, (0, sm / 0.02, sm / 0.02)) - gf(
            z, (0, 2.6 * sm / 0.02, 2.6 * sm / 0.02)
        )
        ok = gf(v, (0, 2.0, 2.0)) > 0.80
        for subset, sel in [("long", [1, 3]), ("all", [0, 1, 2, 3])]:
            stack = np.average(a[sel], axis=0, weights=wt[sel])
            groups = np.array(
                [
                    np.average(a[j], axis=0, weights=wt[j])
                    for j in np.split(np.array(sel), 2)
                ]
            )
            keep = ok[sel].all(axis=0)
            peaks = stack == maximum_filter(stack, 7)
            p0 = stack[560, 560]
            peak = (r < 0.07) & (stack == np.max(stack[r < 0.07]))
            peakxy = g[peak][0]
            gt = groups[:, 560, 560]
            same = (groups >= gt[:, None, None]).all(axis=0)
            print(
                subset,
                sm,
                "at center",
                np.round(a[:, 560, 560], 4),
                "visits",
                np.round(gt, 4),
                "peak",
                peakxy.round(3),
                "valid",
                v[:, 560, 560].round(2),
            )
            for lim in [4.0, 10.0]:
                field = (r > 1) & (r < lim) & keep
                number = field.sum()
                strong = peaks & (stack >= p0) & (groups.min(axis=0) >= 0.5 * min(gt))
                count = (strong & field).sum()
                # fraction of eligible comparison positions close to any such peak
                near = (
                    maximum_filter(
                        strong.astype(int), footprint=radius(grid(2, 0.02)) <= 0.04001
                    )
                    > 0
                )
                rate = (near & field).sum() / number
                rows.append(
                    [
                        subset,
                        sm,
                        lim,
                        *gt,
                        *peakxy,
                        count,
                        number,
                        (same & field).sum() / number,
                        rate,
                        mad(stack[field]),
                        p0,
                    ]
                )
            if sm == 0.04:
                np.savez(
                    "central_" + subset + ".npz",
                    group=groups[:, 525:596, 525:596],
                    stack=stack[525:596, 525:596],
                    raw=z[:, 525:596, 525:596],
                )
    out = pd.DataFrame(
        rows,
        columns="subset width radius xl xp offset_e offset_n peaks ngrid same_or_higher within_004 scatter value".split(),
    )
    print(out.round(5).to_string(index=False))
    out.to_csv("residual.csv", index=False)


if __name__ == "__main__":
    run()
