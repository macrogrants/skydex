# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "pandas==3.1.2", "astropy==8.0.3", "requests==2.34.2", "pyarrow==26.0.1", "matplotlib==3.11.2", "pillow==13.0.0"]
# ///
"""Check the included measurements, or regenerate them from three public missions."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import pixels

HERE = Path(__file__).resolve().parent


def fit(events):
    n = events.cycle.to_numpy()
    t = events.btjd.to_numpy()
    design = np.column_stack([np.ones(len(n)), n, n % 2])
    seasons = np.searchsorted([20, 50, 75], events.sector)
    b = np.linalg.lstsq(design, t, rcond=None)[0]
    np.testing.assert_allclose(b, pixels.COEF, rtol=0, atol=1e-8)
    residual = 1440 * (t - design @ b)
    cv = np.zeros(len(events))
    periods = []
    for i in range(4):
        use = seasons != i
        c = np.linalg.lstsq(design[use], t[use], rcond=None)[0]
        cv[~use] = 1440 * (t[~use] - design[~use] @ c)
        periods.append(2 * c[1])
    print("BTJD epoch, full period [d], odd offset [d]", b[0], 2 * b[1], b[2])
    print("Season omissions, period range [d]", min(periods), max(periods))
    print(
        "Timing fit / held-out RMS [min]",
        np.mean(residual**2) ** 0.5,
        np.mean(cv**2) ** 0.5,
    )
    print("Events and median depth by parity")
    print(events.groupby(n % 2).depth.agg(["size", "median"]))
    depth = events.groupby(["sector", n % 2]).depth.median().unstack()
    print(
        "Median even minus odd depth by sector",
        (depth[0] - depth[1]).round(6).to_dict(),
    )
    assert (depth[0] > depth[1]).all()
    return b


def phase(t, b):
    n = np.rint((t - b[0]) / b[1])
    return (t - b[0] - n * b[1] - b[2] * (n % 2)) * 1440


def localization(events, windows, trials, stacks):
    key = ["sector", "cycle", "lag_d"]
    ok = windows[windows.usable]
    real = trials[trials.source == "real"]
    blanks = trials[trials.source == "blank"]
    injected = trials[trials.source.isin(["A", "B"])]

    def keys(d):
        return set(d[key].itertuples(index=False, name=None))

    assert not windows.duplicated(key).any()
    assert not trials.duplicated(key + ["source", "offset_px"]).any()
    assert keys(real) == keys(ok[ok.lag_d == 0]) == keys(events.assign(lag_d=0))
    assert keys(blanks) == keys(ok[ok.lag_d != 0])
    assert len(injected) == 2 * len(pixels.OFFSETS) * len(blanks)
    for label in "AB":
        for off in pixels.OFFSETS:
            assert keys(
                injected[(injected.source == label) & (injected.offset_px == off)]
            ) == keys(blanks)
    print("Windows by lag [d]")
    print(windows.groupby("lag_d").usable.agg(["size", "sum"]))
    print("FFIs total, used", stacks.nraw.sum(), stacks.nkept.sum())
    print("Max positive control-window loss (no injection)", blanks.depth.max())
    print("Real-event depth range", real.depth.min(), real.depth.max())
    print("Median projected shift by sector [pixels]")
    nom = trials[trials.offset_px == 0]
    print(nom.groupby(["sector", "source"]).shift115.median().unstack().round(4))
    print("Classifications A/B/undetermined per weight width")
    for (source, off), q in trials.groupby(["source", "offset_px"]):
        counts = []
        for col in ["shift090", "shift115", "shift140"]:
            x = q[col]
            a = int((x < 0).sum())
            b = int((x > 0).sum())
            counts.append((a, b, len(x) - a - b))
        print(source, off, counts)
    print(
        "Wider-weight nominal injection mistakes by sector",
        nom[(nom.source == "B") & (nom.shift140 < 0)]
        .groupby("sector")
        .size()
        .to_dict(),
    )
    print("Stack PRF distances from A and B (pixels)")
    print(
        stacks[["sector", "distance_A", "distance_B"]].round(4).to_string(index=False)
    )
    print("Separation range", stacks.separation.min(), stacks.separation.max())
    assert set(real.sector) == set(stacks.sector) == set(pixels.SECTORS)
    assert (stacks.distance_B < stacks.distance_A).all()
    assert (real[["shift090", "shift115", "shift140"]] > 0).all().all()
    assert (nom[nom.source == "A"].shift115 < 0).all() and (
        nom[nom.source == "B"].shift115 > 0
    ).all()
    assert blanks.depth.max() < 0.03 and blanks.shift115.isna().all()


def photometry(g, w, b):
    for d in (g, w):
        d["dt"] = phase(d.btjd, b)
    g["delta"] = g.g_mag - g.groupby("star").g_mag.transform("median")
    print("Gaia counts by star")
    print(g.groupby("star")[["g_mag", "bp_mag", "rp_mag"]].count())
    host = g[g.star == "B"]
    faint = host.nlargest(4, "g_mag")
    # Match actual observing visits, not just phases from unrelated orbits.
    a = g[g.star == "A"]
    simultaneous = (
        np.min(abs(a.btjd.to_numpy()[:, None] - faint.btjd.to_numpy()[None, :]), axis=1)
        < 5 / 86400
    )
    match = a[simultaneous]
    print(
        "Unpaired A visits within 30 min of predicted minima",
        a[~simultaneous & (abs(a.dt) < 30)].delta.to_list(),
    )
    assert set(faint.index) == set(host[abs(host.dt) < 30].index)
    print("Gaia minima and the companion in the same windows")
    print(
        pd.concat([faint, match])[
            ["star", "btjd", "dt", "delta", "rejected_ccds", "high_sample"]
        ]
        .round(6)
        .to_string(index=False)
    )
    assert len(match) == 4 and max(abs(faint.dt)) < 28
    assert np.max(abs(np.sort(match.btjd) - np.sort(faint.btjd))) * 86400 < 5
    assert all(
        set(faint.index) == set(host.nlargest(4, band).index)
        for band in ("bp_mag", "rp_mag")
    )
    clean = host[~host.high_sample]
    print(
        "Gaia high-sample filter leaves",
        len(clean),
        "visits, three faintest offsets [min]",
        clean.nlargest(3, "g_mag").dt.tolist(),
    )
    for label, d in w.groupby("star"):
        for band in ["W1", "W2"]:
            good = d.dropna(subset=[band])
            near = good[abs(good.dt) < 50]
            far = good[abs(good.dt) > 150]
            print(
                "Infrared star, band, near, far, seasons, median loss [mag]",
                label,
                band,
                len(near),
                len(far),
                near.season.nunique(),
                round(near[band].median() - far[band].median(), 5),
            )
    # Additional paired check, after seeing the single-star curves. Use only
    # one-to-one matches from the same infrared exposure to remove common drift.
    pairs = pd.merge_asof(
        w[w.star == "B"].sort_values("btjd"),
        w[w.star == "A"].sort_values("btjd").assign(time_a=lambda f: f.btjd),
        on="btjd",
        direction="nearest",
        tolerance=2 / 86400,
        suffixes=("_B", "_A"),
    ).dropna(subset=["time_a"])
    assert pairs.time_a.is_unique
    for band in ["W1", "W2"]:
        dif = pairs[band + "_B"] - pairs[band + "_A"]
        dif = dif - dif[abs(pairs.dt_B) > 150].median()
        near = dif[abs(pairs.dt_B) < 50].dropna()
        byseason = near.groupby(pairs.season_B).median()
        print(
            "Paired difference",
            band,
            len(near),
            "in eclipse, median [mag]",
            round(near.median(), 5),
            "seasons with positive median",
            int((byseason > 0).sum()),
            "of",
            len(byseason),
        )
    return g, w


def registration(reg, ctrl, trials):
    from register import RATIO

    print("Post-hoc registration from out-of-eclipse frames")
    assert len(reg) == 42 and (reg.distance_B < reg.distance_A).all()
    best = reg[(reg.radius == 1.9) & np.isclose(reg.flux_B_over_A, RATIO)]
    assert set(best.sector) == set(pixels.SECTORS)
    print(
        best[["sector", "dx", "dy", "distance_A", "distance_B"]]
        .round(5)
        .to_string(index=False)
    )
    key = ["sector", "cycle", "lag_d", "source"]
    compare = trials[(trials.offset_px == 0) & trials.source.isin(["A", "B"])]
    assert (
        len(ctrl.merge(compare, on=key, validate="one_to_one"))
        == len(ctrl)
        == len(compare)
    )
    for k in ["shift090", "shift115", "shift140"]:
        correct = np.where(ctrl.source == "A", ctrl[k] < 0, ctrl[k] > 0)
        print("Registered injections", k, correct.sum(), "of", len(ctrl), "correct")
        if k == "shift115":
            assert correct.all()
    for source in ["A", "B"]:
        real = trials[trials.source == "real"].groupby("sector").shift115.median()
        for label, table in [("Nominal", compare), ("Registered", ctrl)]:
            simulated = (
                table[table.source == source].groupby("sector").shift115.median()
            )
            mis = abs(real - simulated)
            print(
                label,
                source,
                "absolute sector median differences, median and max (pixels)",
                mis.median(),
                mis.max(),
            )


def analyze(folder, figure=None):
    def load(name):
        return pd.read_csv(folder / (name + ".csv"))

    events = load("events")
    trials = load("trials")
    stacks = load("stacks")
    catalog = load("catalogs")
    sources = catalog.pivot(index="product", columns="star", values="matches")
    assert sources.loc["VariEclipsingBinary"].eq(0).all()
    assert sources.loc["NssTwoBodyOrbit"].eq(1).all()
    flag = catalog[
        (catalog.star == "B") & (catalog["product"] == "VariClassifierResult")
    ]
    assert len(flag) == 1 and "class_name=ECL" in flag.iloc[0]["values"]
    print("Gaia DR4 catalog matches for the two identifiers")
    print(
        catalog[["product", "star", "matches", "values"]]
        .fillna("")
        .to_string(index=False)
    )
    b = fit(events)
    localization(events, load("windows"), trials, stacks)
    registration(load("registration"), load("registered_trials"), trials)
    g, w = photometry(load("gaia"), load("infrared"), b)
    if figure:
        from plot import draw

        draw(events, trials, g, w, figure)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--rebuild", type=Path, help="new output directory for public data replay"
    )
    ap.add_argument("--cache", type=Path, default=Path(".tic935-cache"))
    ap.add_argument(
        "--figure", type=Path, help="write the diagnostic plot (.pdf or .webp)"
    )
    args = ap.parse_args()
    if args.rebuild:
        import catalogs
        import photometry as archives
        import register

        if args.rebuild.resolve() == HERE:
            ap.error("choose a separate replay folder")
        pixels.run(args.cache, args.rebuild)
        register.run(args.cache, args.rebuild)
        archives.run(args.cache, args.rebuild)
        catalogs.run(args.cache, args.rebuild)
    analyze(args.rebuild or HERE, args.figure)
