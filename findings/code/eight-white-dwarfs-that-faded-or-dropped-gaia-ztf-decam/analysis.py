"""Recomputes the numbers of the note from the tables beside this file.  python3 analysis.py
Needs numpy and pandas. Shares: 1 = normal light. Magnitudes: positive = fainter."""
from pathlib import Path
import datetime
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent


def date(mjd):
    return (datetime.date(1858, 11, 17) + datetime.timedelta(days=int(mjd))).isoformat()


def level(y, e, floor):
    """Weighted mean without points more than 4 sigma off; error scaled by the scatter: (mean, error, points)."""
    y, e = np.asarray(y, float), np.hypot(np.asarray(e, float), floor); k = np.isfinite(y) & np.isfinite(e)
    for _ in range(6):
        w = 1 / e[k] ** 2; m = (y[k] * w).sum() / w.sum(); s = max(1, np.sqrt((((y[k] - m) / e[k]) ** 2).sum() / max(1, k.sum() - 1)))
        k2 = np.isfinite(y) & np.isfinite(e) & (np.abs(y - m) < 4 * s * e)
        if (k2 == k).all():
            break
        k = k2
    return m, s / np.sqrt(w.sum()), int(k.sum())


def inside(t, spans):
    return np.any([(t >= a) & (t <= b) for a, b in spans], axis=0)


def change(t, y, e, before, after, floor=.008):
    """Mean of the nights in `after` minus mean of the nights in `before`, with its error."""
    a, b = inside(t, before), inside(t, after)
    if a.sum() < 3 or b.sum() < 3:
        return None
    p, q = level(y[a], np.hypot(e[a], .006), floor), level(y[b], np.hypot(e[b], .006), floor)
    return q[0] - p[0], np.hypot(p[1], q[1]), q[2], p[2]


def together(parts):
    """Weighted mean of the changes in several filters."""
    p = np.array([x[:2] for x in parts if x is not None])
    if not len(p):
        return None
    w = 1 / p[:, 1] ** 2; return (p[:, 0] * w).sum() / w.sum(), 1 / np.sqrt(w.sum())


def scan(curves, span=60, step=4, need=4, gap=25):
    """For every date: mean light of the `span` days after minus the `span` days before, all filters together."""
    T = np.arange(58180, 60980, step); out = np.full((len(T), 2), np.nan)
    for i, t0 in enumerate(T):
        d = []
        for t, y, e in curves:
            a, b = (t >= t0 - span) & (t < t0), (t >= t0) & (t < t0 + span)
            if a.sum() < need or b.sum() < need or t[b].min() - t[a].max() > gap:
                continue
            p, q = level(y[a], np.hypot(e[a], .006), .008), level(y[b], np.hypot(e[b], .006), .008); d.append((q[0] - p[0], np.hypot(p[1], q[1])))
        r = together(d)
        if r:
            out[i] = r
    return T, out


def peaks(T, o, sign, least=4.5):
    z = np.where(np.isfinite(o[:, 0]), sign * o[:, 0] / o[:, 1], -9.); found = []
    while z.max() > least:
        i = int(z.argmax()); found.append((int(T[i]), o[i, 0], o[i, 1], z[i])); z[np.abs(T - T[i]) < 90] = -9
    return sorted(found)


def fall(sets, centre, half=80, longest=60, extra=.012):
    """Straight line, linear fall of length w from t0 on, straight line. Every filter has its own level and depth."""
    sets = [(b, *(np.asarray(v)[np.abs(np.asarray(t) - centre) < half] for v in (t, y, e))) for b, t, y, e in sets]; sets = [s for s in sets if len(s[1]) > 3]
    B = sorted({s[0] for s in sets}); t, y, e = (np.concatenate([s[j] for s in sets]) for j in (1, 2, 3)); e = np.hypot(e, extra)
    ib, js = np.concatenate([[B.index(s[0])] * len(s[1]) for s in sets]), np.concatenate([[i] * len(s[1]) for i, s in enumerate(sets)])

    def solve(t0, w):
        ramp = np.clip((t - t0) / max(w, .5), 0, 1); X = np.array([(js == i) * 1. for i in range(len(sets))] + [(ib == j) * ramp for j in range(len(B))] + [np.minimum(t - t0, 0) / 100, np.maximum(t - t0 - w, 0) / 100]).T
        A = X / e[:, None]; N = A.T @ A + np.diag([1e-9] * (len(sets) + len(B)) + [1 / .15 ** 2] * 2); b = np.linalg.solve(N, A.T @ (y / e))
        return (np.clip((y - X @ b) / e, -4, 4) ** 2).sum(), b, np.linalg.inv(N)
    G = np.array([(solve(t0, w)[0], t0, w) for w in (0, 1, 2, 4, 6, 8, 10, 14, 18, 22, 26, 30, 35, 40, 50, 60) if w <= longest for t0 in np.arange(centre - 45, centre + 45, 1.)])
    c, t0, w = G[G[:, 0].argmin()]; _, b, V = solve(t0, w); s = max(1, c / (len(t) - len(b))); ok = G[G[:, 0] < c + 4 * s]; mid = ok[:, 1] + ok[:, 2] / 2; n = len(sets)
    return dict(middle=t0 + w / 2, middle_range=(mid.min(), mid.max()), days=w, days_range=(ok[:, 2].min(), ok[:, 2].max()), t0=t0, t1=t0 + w,
                depth={B[j]: (b[n + j], np.sqrt(V[n + j, n + j] * s)) for j in range(len(B))})


def colour(z, days=20, rounds=400):
    """Slope of the red loss against the green loss, from bins of 20 days with at least 3 nights in both filters; error from resampled bins."""
    M = {}
    for b in "gr":
        q = z[z.band == b]
        for u, v in q.groupby(np.floor(q.mjd_utc / days)):
            if len(v) >= 3:
                M.setdefault(u, {})[b] = level(v.mag.values, v.e.values, .008)[:2]
    P = np.array([(*m["g"], *m["r"]) for m in M.values() if len(m) == 2]); rng = np.random.default_rng(1); grid = np.linspace(-.5, 3, 701)

    def slope(p):
        x, ex, y, ey = p.T; w = 1 / (ey ** 2 + (grid[:, None] * ex) ** 2); b = ((y - grid[:, None] * x) * w).sum(1) / w.sum(1)
        return grid[((y - grid[:, None] * x - b[:, None]) ** 2 * w).sum(1).argmin()]  # errors of both filters count, so noise does not flatten the slope
    return slope(P), np.std([slope(P[rng.integers(0, len(P), len(P))]) for _ in range(rounds)]), len(P)


SHAPES = {"triangle": lambda x, m, d, u: np.clip(np.where(x < m, 1 - (m - x) / d, 1 - (x - m) / u), 0, 1),
          "even fall, slowing return": lambda x, m, d, u: np.where(x < m, np.clip(1 - (m - x) / d, 0, 1), np.exp(-np.maximum(x - m, 0) / u)),
          "bell": lambda x, m, d, u: np.exp(-.5 * ((x - m) / np.where(x < m, d, u)) ** 2)}


def falls_colour(pairs):
    """Loss in red divided by loss in green, from the changes of several falls (magnitudes, errors of both filters in the weight).
    Returns the best value, the range where chi2 grows by less than 1, and the growth of chi2 at 0.7 (dust between the stars) and at 1."""
    g, eg, r, er = np.array(pairs, float).T; grid = np.linspace(-.5, 4, 4501); chi2 = ((r - grid[:, None] * g) ** 2 / (er ** 2 + (grid[:, None] * eg) ** 2)).sum(1)
    ok = grid[chi2 < chi2.min() + 1]; at = lambda x: np.interp(x, grid, chi2) - chi2.min()
    return grid[chi2.argmin()], ok.min(), ok.max(), at(.7), at(1.)


def fade(t, y, e, middles, downs, ups, floor=.008, form="triangle"):
    """One fade as a triangle: the light sinks evenly for `down` days, turns at `middle` and comes back evenly in `up` days. Every combination is tried.
    Two other forms can be chosen (SHAPES). Returns the best fit, 68% ranges (where chi2 grows by less than its value per point) and a function that gives the loss on any day."""
    w = 1 / (e ** 2 + floor ** 2); best, out = None, []
    shape = SHAPES[form]
    for m in middles:
        for d in downs:
            for u in ups:
                q = shape(t, m, d, u); a, b, c = w.sum(), (w * q).sum(), (w * q * q).sum(); det = a * c - b * b
                if det <= 1e-6 * a * c:
                    continue
                f, g = (w * y).sum(), (w * q * y).sum(); level_, k = (c * f - b * g) / det, (a * g - b * f) / det
                chi2 = (w * (y - level_ - k * q) ** 2).sum(); out.append((chi2, m, d, u, -k / level_)); best = min(best, out[-1]) if best else out[-1]
    o = np.array(out); near = o[o[:, 0] <= best[0] + max(1, best[0] / (len(t) - 5))]
    return best, near[:, 1:].min(0), near[:, 1:].max(0), lambda x: best[4] * shape(np.asarray(x, float), *best[1:4])


def main():
    st, ga, zt = pd.read_csv(HERE / "stars.csv"), pd.read_csv(HERE / "gaia_dr4_epochs.csv"), pd.read_csv(HERE / "ztf_nights.csv")
    cs, ev, nb = pd.read_csv(HERE / "ztf_comparison_stars.csv.gz"), pd.read_csv(HERE / "events.csv"), pd.read_csv(HERE / "neighbours_test_gaia.csv")
    zt["mag"], zt["e"] = -2.5 * np.log10(zt.light_share), 1.086 * zt.err / zt.light_share
    spans = lambda s: [tuple(map(float, x.split("-"))) for x in s.split(";")]
    share = lambda m: 100 * (10 ** (-.4 * m) - 1); res = {(v.no, v.event): dict(no=v.no, event=v.event, kind=v.kind) for v in ev.itertuples()}
    print("1. Gaia: light in the faint weeks against the normal weeks")
    for v in ev[ev.survey == "Gaia"].itertuples():
        g = ga[(ga.no == v.no) & (ga.used == 1)]; t = g.mjd_tdb.values; r = []
        for y, e in ((g.g_light_share, g.g_err), (g.bp_rp_light_share, g.bp_rp_err)):
            k = np.isfinite(y.values) & (e.values < 1); a, b = inside(t, spans(v.before)) & k, inside(t, spans(v.after)) & k
            p, q = level(y.values[a], e.values[a], .008), level(y.values[b], e.values[b], .008); r.append((q[0] / p[0] - 1, np.hypot(p[1], q[1]), q[2], p[2]))
        o = nb[(nb.no == v.no) & (nb.event == v.event) & (nb.which != "the star")]; z = o.change_of_light / o.err
        print(f"   star {v.no}, {v.event}: G {100 * r[0][0]:+.1f} +- {100 * r[0][1]:.1f}% ({r[0][2]} visits against {r[0][3]}), BP+RP {100 * r[1][0]:+.1f} +- {100 * r[1][1]:.1f}%; {len(o)} other white dwarfs: median {100 * o.change_of_light.median():+.2f}%,"
              f" 68% within {50 * (o.change_of_light.quantile(.84) - o.change_of_light.quantile(.16)):.2f}%, strongest loss {z.min():.1f} sigma (the star {r[0][0] / r[0][1]:.1f}), as strong as the star: {int((z <= r[0][0] / r[0][1]).sum())}")
        res[v.no, v.event].update(gaia_change_percent=100 * r[0][0], gaia_err=100 * r[0][1], gaia_visits_faint=r[0][2], gaia_visits_normal=r[0][3], other_white_dwarfs=len(o), others_as_strong=int((z <= r[0][0] / r[0][1]).sum()))
        if v.kind == "drop":
            i, j = np.flatnonzero(inside(t, spans(v.before)))[t[inside(t, spans(v.before))].argmax()], np.flatnonzero(inside(t, spans(v.after)))[t[inside(t, spans(v.after))].argmin()]
            res[v.no, v.event].update(last_gaia_visit_before=date(t[i]), first_gaia_visit_after=date(t[j]), days_between=t[j] - t[i])
            print(f"      last visit before {date(t[i])} ({100 * g.g_light_share.values[i]:.1f} +- {100 * g.g_err.values[i]:.1f}% of normal light), first visit after {date(t[j])} ({100 * g.g_light_share.values[j]:.1f} +- {100 * g.g_err.values[j]:.1f}%): {t[j] - t[i]:.0f} days")
    print("2. ZTF: change between two windows, the star and the comparison stars in the same pictures")
    rows, filters = [], {}
    for v in ev[ev.survey == "ZTF"].itertuples():
        B, A = spans(v.before), spans(v.after); z = zt[zt.no == v.no]
        one = {b: change(q.mjd_utc.values, q.mag.values, q.e.values, B, A) for b, q in z.groupby("band")}; s = together(one.values()); comp = []; filters[v.no, v.event] = one
        for i, q in cs[cs.no == v.no].groupby("gaia_dr4_id"):
            r = together([change(p.mjd_utc.values, p.fainter_by_mag.values, p.err.values, B, A) for _, p in q.groupby("band")])
            if r:
                comp.append(r); rows.append((v.no, v.event, "comparison star", i, *r))
        rows.append((v.no, v.event, "the star", st.gaia_dr4_id[st.no == v.no].iloc[0], *s))
        res[v.no, v.event].update(ztf_change_percent=share(s[0]), ztf_err=92.1 * s[1] * 10 ** (-.4 * s[0]), comparison_stars=len(comp), comparison_largest_change_percent=max((abs(share(x[0])) for x in comp), default=np.nan))
        say = f"{len(comp)} comparison stars: median {np.median([x[0] for x in comp]):+.3f}, largest change {max(abs(x[0]) for x in comp):.3f}, strongest fall {max(x[0] / x[1] for x in comp):.1f} sigma" if comp else "comparison stars not in this record"
        print(f"   star {v.no}, {v.event}: " + ", ".join(f"{b} {x[0]:+.3f} +- {x[1]:.3f}" for b, x in one.items() if x) + f"; together {s[0]:+.3f} +- {s[1]:.3f} mag ({s[0] / s[1]:.1f} sigma); {say}")
    pd.DataFrame(rows, columns=["no", "event", "which", "gaia_dr4_id", "fainter_by_mag", "err"]).round(4).to_csv(HERE / "neighbours_test_ztf.csv", index=False)
    print("3. DECam: single pictures in the faint weeks against the pictures outside them")
    dc = pd.read_csv(HERE / "decam_pictures.csv")
    for v in ev[ev.survey == "DECam"].itertuples():
        d = dc[dc.no == v.no]; out, z = [], []
        for b, q in d.groupby("band"):
            a, f_ = inside(q.mjd_utc.values, spans(v.before)), inside(q.mjd_utc.values, spans(v.after)); m, e, k = level(q.light_share.values[a], q.err.values[a], .003)
            z += list((q.light_share.values[a] / m - 1) / np.hypot(q.err.values[a], e) * m)
            out += [(b, t, y / m - 1, np.hypot(s_, e) / m, k) for t, y, s_ in zip(q.mjd_utc.values[f_], q.light_share.values[f_], q.err.values[f_])]
        for b, t, y, e, k in sorted(out, key=lambda x: x[1]):
            print(f"   star {v.no}, {date(t)}, filter {b}: {100 * y:+.1f} +- {100 * e:.1f}% ({y / e:.1f} sigma) against {k} normal pictures")
        w = np.array([1 / x[3] ** 2 for x in out]); y = np.array([x[2] for x in out]); m = (y * w).sum() / w.sum()
        print(f"   together {100 * m:+.1f} +- {100 / np.sqrt(w.sum()):.1f}%; the {len(z)} normal pictures scatter by {np.std(z):.1f} sigma, the lowest of them lies at {min(z):.1f} sigma")
        res[v.no, v.event].update(decam_change_percent=100 * m, decam_err=100 / np.sqrt(w.sum()), decam_pictures_faint=len(out), decam_pictures_normal=len(z))
    print("4. The same search for sudden changes in all stars in ZTF (60 days before against 60 days after, above 4.5 sigma)"); tot = [0, 0, 0]
    for n in (3, 4, 5, 6, 7, 8):
        T, o = scan([(q.mjd_utc.values, q.mag.values, q.e.values) for _, q in zt[zt.no == n].groupby("band")]); f = lambda L: ", ".join(f"{date(a)} {b:+.3f} +- {c:.3f}" for a, b, c, _ in L) or "none"
        print(f"   star {n}: falls {f(peaks(T, o, 1))}; rises {f(peaks(T, o, -1))}")
        for i, q in cs[cs.no == n].groupby("gaia_dr4_id"):
            T, o = scan([(p.mjd_utc.values, p.fainter_by_mag.values, p.err.values) for _, p in q.groupby("band")]); tot[0] += 1; tot[1] += len(peaks(T, o, 1)); tot[2] += len(peaks(T, o, -1))
    print(f"   {tot[0]} comparison stars together: {tot[1]} falls, {tot[2]} rises")
    print("5. Date, length and depth of the sudden drops, fitted to Gaia and ZTF together")
    for v in ev[ev.centre.notna()].itertuples():
        S = [(b, q.mjd_utc.values, q.mag.values, q.e.values) for b, q in zt[zt.no == v.no].groupby("band")]; g = ga[(ga.no == v.no) & (ga.used == 1)]
        S.append(("G", g.mjd_tdb.values, -2.5 * np.log10(g.g_light_share.values), np.hypot(1.086 * g.g_err.values / g.g_light_share.values, .008)))
        r = fall(S, v.centre)
        res[v.no, v.event].update(fall_middle=date(r["middle"]), fall_middle_from=date(r["middle_range"][0]), fall_middle_to=date(r["middle_range"][1]), fall_days=r["days"], fall_days_from=r["days_range"][0], fall_days_to=r["days_range"][1], **{f"depth_{b}_percent": share(x[0]) for b, x in r["depth"].items()}, **{f"depth_{b}_err": 92.1 * x[1] * 10 ** (-.4 * x[0]) for b, x in r["depth"].items()})
        print(f"   star {v.no}, {v.event}: middle {date(r['middle'])} (95%: {date(r['middle_range'][0])} to {date(r['middle_range'][1])}), length {r['days']:.0f} days (95%: {r['days_range'][0]:.0f} to {r['days_range'][1]:.0f}), depth "
                                     + ", ".join(f"{b} {x[0]:.3f} +- {x[1]:.3f}" for b, x in r["depth"].items()) + " mag")
    print("6. Colour in ZTF: loss in red divided by loss in green (1 = the same in both; interstellar dust 0.7)")
    for n in (6, 7, 8, 5, 3):
        b, e, k = colour(zt[zt.no == n]); print(f"   star {n}: {b:.2f} +- {e:.2f} ({k} pairs of 20-day means)")
    print("   The same in the falls themselves (weeks of events.csv, only falls that the note counts):")
    for n in (3, 5, 7, 6, 8):
        P = [(*o["g"][:2], *o["r"][:2]) for (m, name), o in filters.items() if m == n and o.get("g") and o.get("r") and ev[(ev.no == m) & (ev.event == name)].counted.iloc[0] == "yes"]
        b = falls_colour(P); print(f"   star {n}: {b[0]:.2f} ({b[1]:.2f} to {b[2]:.2f}), {len(P)} fall{'s' * (len(P) > 1)}; chi2 grows by {b[3]:.1f} at 0.7 and by {b[4]:.1f} at 1")
    a, b = (st[st.no == n].iloc[0] for n in (8, 5))
    print(f"   Does the bright neighbour of star 8 leak into its ZTF light? ZTF minus Gaia G, in magnitudes: star 8 g {a.ZTF_g - a.G:+.2f}, r {a.ZTF_r - a.G:+.2f}; star 5, which stands alone and has the same colour, g {b.ZTF_g - b.G:+.2f}, r {b.ZTF_r - b.G:+.2f}")
    print("7. The fades of stars 1 and 2 in Gaia as triangles, and DECam against Gaia on the same days")
    for n, middles, downs, ups in ((1, np.arange(57376, 57420, 1.), np.arange(20, 121, 4.), np.arange(80, 401, 10.)), (2, np.arange(57914, 57960, 1.), np.arange(4, 81, 4.), np.arange(40, 401, 10.))):
        g = ga[(ga.no == n) & (ga.used == 1)]; b, lo, hi, loss = fade(g.mjd_tdb.values, g.g_light_share.values, g.g_err.values, middles, downs, ups)
        print(f"   star {n}: turning point {date(b[1])} (68%: {date(lo[0])} to {date(hi[0])}), sinks {b[2]:.0f} days ({lo[1]:.0f} to {hi[1]:.0f}), returns {b[3]:.0f} days ({lo[2]:.0f} to {hi[2]:.0f}), loss at the turning point {100 * b[4]:.1f}% ({100 * lo[3]:.1f} to {100 * hi[3]:.1f}), chi2 {b[0]:.0f} for {len(g) - 5}")
        for form in list(SHAPES)[1:]:
            w = np.arange(middles[0] - 25, middles[-1] + 40, 2.); q = fade(g.mjd_tdb.values, g.g_light_share.values, g.g_err.values, w, downs, ups, form=form)
            print(f"      form \"{form}\": turning point {date(q[0][1])} ({date(q[1][0])} to {date(q[2][0])}), loss there {100 * q[0][4]:.1f}%, chi2 {q[0][0]:.0f}")
        for v in ev[(ev.survey == "DECam") & (ev.no == n)].itertuples():
            d = dc[dc.no == n]
            for band_, q in d.groupby("band"):
                a, f_ = inside(q.mjd_utc.values, spans(v.before)), inside(q.mjd_utc.values, spans(v.after)); m, e, k = level(q.light_share.values[a], q.err.values[a], .003)
                for t, y, s_ in zip(q.mjd_utc.values[f_], q.light_share.values[f_], q.err.values[f_]):
                    x = float(loss(t)); print(f"      DECam {band_}, {date(t)}: loses {(1 - y / m) / x:.2f} +- {np.hypot(np.hypot(s_, e) / m / x, (1 - y / m) / x * (hi[3] - lo[3]) / 2 / b[4]):.2f} times as much as this Gaia curve ({100 * x:.1f}%)")
    g = ga[(ga.no == 2) & (ga.used == 1)]; r = change(g.mjd_tdb.values, g.g_light_share.values, g.g_err.values, [(56900, 57720), (58440, 59000)], [(58190, 58380)], floor=.002)
    print(f"   star 2 in Gaia from March to September 2018, in the weeks of the ZTF tail: {100 * r[0]:+.1f} +- {100 * r[1]:.1f}% ({r[2]} visits against {r[3]})")
    for b_, q in zt[zt.no == 2].groupby("band"):
        if b_ == "i":
            continue
        t, y, e = q.mjd_utc.values, q.light_share.values, q.err.values; m = level(y[(t > 58484) & (t < 60676)], e[(t > 58484) & (t < 60676)], .002)
        years = [100 * (level(y[k], e[k], .002)[0] / m[0] - 1) for k in ((t > 58484 + 365.25 * i) & (t < 58484 + 365.25 * (i + 1)) for i in range(6))]; k = (t > 60735) & (t < 60888); r = level(y[k], e[k], .002)
        print(f"   star 2 in ZTF {b_}: yearly means 2019 to 2024 " + " ".join(f"{x:+.1f}" for x in years) + f"% (scatter {np.std(years):.1f}%); March to July 2025 {100 * (r[0] / m[0] - 1):+.1f} +- {100 * np.hypot(r[1], m[1]):.1f}% ({r[2]} nights)")
    print("8. Single checks")
    gaia = lambda n, a, b: (lambda q: level(q.g_light_share.values, q.g_err.values, .008))(ga[(ga.no == n) & (ga.used == 1) & ga.mjd_tdb.between(a, b)])
    ztf = lambda n, b_, a, b: (lambda q: level(q.light_share.values, q.err.values, .008))(zt[(zt.no == n) & (zt.band == b_) & zt.mjd_utc.between(a, b)])
    low = gaia(5, 57825, 57890)
    for a, b, name in ((57640, 57720, "the visits just before (September to November 2016)"), (57388, 57754, "all of 2016"), (56800, 57754, "all earlier visits")):
        r = gaia(5, a, b); d, e = low[0] / r[0] - 1, np.hypot(low[1], r[1]); print(f"   star 5, March to May 2017 against {name}: {100 * d:+.1f} +- {100 * e:.1f}% ({-d / e:.1f} sigma, {low[2]} visits against {r[2]})")
    for a, b, name in ((57023, 57054, "January 2015"), (57479, 57509, "April 2016")):
        r = gaia(4, a, b); print(f"   star 4 in Gaia in {name}: {100 * r[0]:.0f} +- {100 * r[1]:.0f}% of normal light ({r[2]} visits)")
    d = dc[(dc.no == 1)]; z = []
    for b_, q in d.groupby("band"):
        a, f_ = inside(q.mjd_utc.values, [(56800, 57300), (57600, 59000)]), inside(q.mjd_utc.values, [(57304, 57347)]); m = level(q.light_share.values[a], q.err.values[a], .003)
        z += [(y / m[0] - 1, np.hypot(s_, m[1]) / m[0]) for y, s_ in zip(q.light_share.values[f_], q.err.values[f_])]
    r = together(z); print(f"   star 1 in {len(z)} DECam pictures of October and November 2015: {100 * r[0]:+.1f} +- {100 * r[1]:.1f}%")
    for name, a, b in (("before the rise of August 2019", 58650, 58712), ("in the bright weeks", 58714, 58767), ("after them", 58776, 58840)):
        print(f"   star 7 {name} ({date(a)} to {date(b)}): " + ", ".join(f"{k} {100 * r[0]:.1f} +- {100 * r[1]:.1f}%" for k, r in (("Gaia", gaia(7, a, b)), ("ZTF g", ztf(7, "g", a, b)), ("ZTF r", ztf(7, "r", a, b)))))
    pd.DataFrame(res.values()).round(2).to_csv(HERE / "event_results.csv", index=False)


if __name__ == "__main__":
    main()
