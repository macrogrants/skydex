from ks import *


def test():
    recovery = []
    ctr = np.array([cen, cen])
    ref = img(folder("stack_2004*Ks*")[0])
    pts = stars(ref)
    ctrl = grid(10, 11).reshape(-1, 2)
    ctrl = ctrl[(radius(ctrl) > 15) & (radius(ctrl) < 111)] + cen
    print("Sample", len(ctrl), "grid positions")
    for f in folder("stack*Ks*10.0.npz") + folder("stack*2004*Ks*"):
        stack = np.load(f)["images"]
        d = np.nanmedian(stack, 0)
        rng = np.random.default_rng(314)
        p = stars(d)
        # Compare with aperture signal of the reference source using actual field stars.
        for r in [0.30]:
            refvals = ph(ref, pts, r)
            late = ph(d, pts, r)
            sel = (refvals > 45) & (late > 0) & np.isfinite(late)
            rat = (late / refvals)[sel]
            fac = np.median(rat)
            src = ph(ref, [ctr], r)[0]
            xn = ph(d, ctrl, r) / fac / src
            target = ph(d, [ctr], r)[0] / fac / src
            print(f, "fraction", round(target, 3), "field MAD", round(mad(xn), 3))
            # Inject empirical PSFs into the final stack. Use normalizations from reference objects.
            xy = p[:40]
            st = np.array([sample(np.nan_to_num(d), t + grid(8)) for t in xy])
            st -= np.median(st[:, radius(grid(8)) > 6], axis=1)[:, None, None]
            ps = np.median(st / st[:, 8:9, 8:9], axis=0)
            ps[radius(grid(8)) > 5] = 0
            ap = (
                CircularAperture([(8, 8)], r / s).do_photometry(ps)[0][0]
                * (0.12 / 0.1484) ** 2
            )
            # separated apertures at 11 px. Add a star to a fresh stamp at each point to avoid overlap.
            rec = []
            for x, y in ctrl:
                cropped, org = cut(d, [x, y], 11)
                cropped[3:20, 3:20] += ps / ap * rng.choice(rat) * src
                rec.append(ph(cropped, [[11, 11]], r)[0] / fac / src)
            if not np.isfinite(rec).all():
                raise ValueError(f"Invalid recovery sample in {f}")
            recovery.append(
                [
                    f,
                    len(rec),
                    target,
                    mad(xn),
                    *np.percentile(rec, [5, 50, 95]),
                    sum(np.array(rec) <= target),
                ]
            )
            print(
                "Injected fraction percentiles 1/5/50/95:",
                np.round(np.percentile(rec, [1, 5, 50, 95]), 3),
                "as faint as target",
                sum(np.array(rec) <= target),
            )
            for ii in [0, 1]:
                sub = np.nanmedian(stack[ii::2], axis=0)
                ratios = ph(sub, pts, r)[sel] / refvals[sel]
                sf = np.median(ratios)
                print(
                    "split",
                    ii,
                    len(stack[ii::2]),
                    "signal, field MAD",
                    np.round(
                        [
                            ph(sub, [ctr], r)[0] / src / sf,
                            mad(ph(sub, ctrl, r)) / src / sf,
                        ],
                        3,
                    ),
                )
    pd.DataFrame(
        recovery,
        columns=[
            "group",
            "n_injected",
            "target_fraction",
            "field_MAD",
            "inj_p05",
            "inj_median",
            "inj_p95",
            "n_at_or_below_target",
        ],
    ).to_csv("injections.csv", index=False)


if __name__ == "__main__":
    test()
