"""Two-position confusion checks on the final MIRI mosaics."""

import webb as w
from register import *
from scipy.ndimage import spline_filter

rng = np.random.default_rng(44261340)
late = w.late_reference()
nearby = pd.read_csv("local_field.csv")
pts = grid(25, 0.78).reshape(-1, 2)
pts = pts[(radius(pts) > 2.5) & (radius(pts) < 17)]
pts = pts + rng.uniform(-0.32, 0.32, pts.shape)
pts = np.vstack([[0.0, 0.0], pts, nearby[["x", "y"]].values])
res = pd.DataFrame(pts, columns=["east", "north"])
res["group"] = (
    ["target"] + ["sky"] * (len(pts) - len(nearby) - 1) + ["control"] * len(nearby)
)
for band, level in [(770, 8.6), (2100, 25.0)]:
    d, W, o, loc, tot = w.prepare(band, late)
    profile0 = w.shape
    # Alternative width to represent a more compact source than the 21 micron field stack.
    scale = 1.12 if band == 2100 else 1.04
    alt = w.profile(grid(60, w.sg / 3) * scale)
    rr = np.array(
        [4.22, 8.92, 14.64, 1.442] if band == 770 else [7.91, 11.9, 16.07, 1.492]
    )
    alt /= w.phot(alt, [[60, 60]], *list(rr[:3] * 0.11 / w.sg * 3))[0] * rr[3] / 9
    print("Alternative template", band, alt.max())
    rows = []
    for p in pts:
        g, z = w.cutstamp(d, W, o, w.offs, pt=p)
        # Draw even for rejected patches so every other injection stays unchanged.
        jitter = rng.normal(0, 0.03 if band == 770 else 0.045, 2)
        expected = np.pi * (1.65 * w.fw / w.sg) ** 2
        centers = [
            np.any(radius(g - origin) <= 0.75 * w.sg)
            for origin in [np.zeros(2), w.neigh]
        ]
        if len(z) < 0.80 * expected or not all(centers):
            rows.append(np.full(15, np.nan))
            continue
        xy = w.design(g)
        ga = w.profile(g)
        gb = w.profile(g - w.neigh)
        mat = np.column_stack([ga, gb, xy])
        s = np.linalg.pinv(mat)[:2, :]
        a = np.linalg.pinv(mat[:, [0, 2, 3, 4]])[0]
        b = np.linalg.pinv(mat[:, [1, 2, 3, 4]])[0]
        ra = np.linalg.norm(a)
        rb = np.linalg.norm(b)
        fit = np.stack([a, b, *s])
        matrix = [z]
        for sh in [profile0, spline_filter(alt)]:
            w.shape = sh
            for off in [jitter, jitter + w.neigh]:
                matrix.append(z + level * w.profile(g - off))
        w.shape = profile0
        f = fit @ np.array(matrix).T
        rows.append(np.r_[f[:, 0], f[0, 1:], f[0] / ra - f[1] / rb, ra, rb])
    rows = np.array(rows)
    for i, key in enumerate(
        [
            "target",
            "neighbor",
            "joint_t",
            "joint_n",
            "in_t",
            "in_n",
            "alt_in_t",
            "alt_in_n",
            "score",
            "score_t",
            "score_n",
            "alt_score_t",
            "alt_score_n",
            "norm_t",
            "norm_n",
        ]
    ):
        res[str(band) + "_" + key] = rows[:, i]
    sky = rows[(res.group == "sky") & np.isfinite(rows).all(axis=1)]
    print(
        "sky N",
        len(sky),
        "target fit",
        rows[0, :4],
        "median",
        np.median(sky[:, :4], axis=0),
        "mad",
        mad(sky[:, :4], 0),
    )
    print(
        "target-only fit high",
        sum(sky[:, 0] >= rows[0, 0]),
        "target vs neighbor score",
        rows[0, 8],
    )
    print(
        "injected target,neighbor and narrower, fraction favors target",
        (sky[:, 9:13] > 0).mean(axis=0),
        "at least as much",
        (sky[:, 9:13] >= rows[0, 8]).mean(axis=0),
    )
    for k in [4, 6]:
        print("recovered at target 16/50/84", np.percentile(sky[:, k], [16, 50, 84]))
    for kind in ["red", "all"]:
        sub = (nearby.rel > 0.4) & (np.hypot(nearby.x, nearby.y) > 0.01)
        if kind == "red":
            sub &= (nearby.rel < 2.5) & (nearby.vi > 0) & (nearby.vi < 0.13)
        s = rows[res.group == "control", 0][sub]
        s = s[np.isfinite(s)]
        print(
            kind,
            "N, exceed,median,max",
            len(s),
            sum(s >= rows[0, 0]),
            np.median(s),
            np.max(s),
        )
    w.shape = spline_filter(alt)
    g, z = w.cutstamp(d, W, o, w.offs)
    print("alternative PSF fit", w.fit(g, z)[:7])
res.to_csv("injected.csv", index=False)
both_valid = res[["770_target", "2100_target"]].notna().all(axis=1)
print("usable in both", sum(both_valid & (res.group == "sky")))
dual = (res["770_target"] >= res["770_target"][0]) & (
    res["2100_target"] >= res["2100_target"][0]
)
print(
    "dual sky",
    sum(dual & (res.group == "sky")),
    "dual controls (includes target)",
    sum(dual & (res.group == "control")),
)
print(res[dual].iloc[:12, [0, 1, 2, 3, 18]])

cols = ["east", "north", "group"] + [
    str(b) + "_" + k
    for b in (770, 2100)
    for k in ["target", "score", "score_t", "score_n", "alt_score_t", "alt_score_n"]
]
res[cols].to_csv("injections.csv", index=False, float_format="%.7g")
for band in ("770", "2100"):
    sample_rows = res[res.group == "sky"].dropna(
        subset=[band + "_score_n", band + "_score_t"]
    )
    print(
        "Target wins, target and neighbor injections",
        band,
        len(sample_rows),
        sum(sample_rows[band + "_score_t"] > 0),
        sum(sample_rows[band + "_score_n"] > 0),
    )
