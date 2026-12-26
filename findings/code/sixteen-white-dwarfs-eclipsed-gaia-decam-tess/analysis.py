"""Recomputes the numbers of the note from the tables beside this file.  python3 analysis.py
Needs numpy and pandas. Takes about a minute. Prints one line per star; with --write it also renews orbit_test.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent


def minutes(t, P, T0):
    """Minutes from the nearest predicted mid-eclipse."""
    return ((t - T0 + P / 2) % P - P / 2) * 1440


def hidden(ph, exposure_s, length_min):
    """Share of each exposure that lies inside an eclipse of this length (box, half light to half light)."""
    h, e = length_min / 2, exposure_s / 120
    return np.clip(np.minimum(ph + e, h) - np.maximum(ph - e, -h), 0, None) / (2 * e)


def eclipse(ph, y, w, exposure_s, L):
    """Light lost in the eclipse, its error (both in the units of y), from points up to 15 minutes beside the eclipse."""
    m = np.abs(ph) < L / 2 + 15 + exposure_s / 120
    f, y, w = hidden(ph[m], exposure_s[m], L), y[m], w[m]
    a = np.array([[w.sum(), (w * f).sum()], [(w * f).sum(), (w * f * f).sum()]]); b = np.array([(w * y).sum(), (w * f * y).sum()])
    c = np.linalg.solve(a, b); e = np.sqrt(np.linalg.inv(a)[1, 1]); chi = np.sqrt((w * (y - c[0] - c[1] * f) ** 2).sum() / max(len(y) - 2, 1))
    return -c[1], e * max(chi, 1)


def strongest(t, y, w, P, L):
    """Strength of the deepest box of length L minutes anywhere on an orbit of P days (steps of a sixth of the length)."""
    nb = max(24, int(np.ceil(P * 1440 / (L / 6)))); k = np.floor(((t / P) % 1) * nb).astype(int)
    W, S = np.bincount(k, w, nb), np.bincount(k, w * y, nb)
    cw = np.convolve(np.r_[W, W[:5]], np.ones(6), "valid")[:nb]; cs = np.convolve(np.r_[S, S[:5]], np.ones(6), "valid")[:nb]
    return np.nanmax(((S.sum() - cs) / (W.sum() - cw) - cs / cw) / np.sqrt(1 / cw + 1 / (W.sum() - cw)))


def main():
    st, gaia, pic = (pd.read_csv(HERE / f) for f in ("stars.csv", "gaia_dr4_epochs.csv", "pictures.csv")); tess = pd.read_csv(HERE / "tess_light_curves.csv.gz")
    rng = np.random.default_rng(16); out = []
    print("no  orbit(min)  TESS light lost (e/s)  strength  share of the star's light  even/odd eclipses (e/s)  half an orbit later  Gaia visits inside, share left  DECam inside  true orbit / best of 400 wrong")
    for s in st.itertuples():
        P, T0, L = s.period_days, s.mid_eclipse_mjd_tdb, s.eclipse_length_min; q = tess[tess.no == s.no]
        t, y, w, e = q.mjd_tdb.values, q.light_change_e_s.values, 1 / q.err_e_s.values ** 2, q.exposure_s.values.astype(float)
        ph = minutes(t, P, T0); d, de = eclipse(ph, y, w, e, L); n = np.round((t - T0) / P).astype(int); eo = [eclipse(ph[n % 2 == k], y[n % 2 == k], w[n % 2 == k], e[n % 2 == k], L) for k in (0, 1)]
        half = eclipse(minutes(t, P, T0 + P / 2), y, w, e, L)
        g = gaia[gaia.no == s.no]; gi = g[minutes(g.mjd_tdb, P, T0).abs() < L / 2 + .3]; gm = pd.concat([gi, g[(g.g_light_share + 4 * g.g_err < .8)]]).drop_duplicates()
        p = pic[pic.no == s.no]; pi = p[(minutes(p.mjd_tdb_mid, P, T0).abs() < L / 2 + p.exposure_s / 120) & (p.light_left + 3 * p.light_left_err < 1)]
        m = e <= max(L * 96, 650); true = strongest(t[m], y[m], w[m], P, L); wrong = [strongest(t[m], y[m], w[m], x, L) for x in P * np.exp(rng.uniform(np.log(.7), np.log(1.4), 400))]
        out += [dict(no=s.no, gaia_dr4_id=s.gaia_dr4_id, orbit="true", strength=round(true, 2))] + [dict(no=s.no, gaia_dr4_id=s.gaia_dr4_id, orbit="wrong", strength=round(x, 2)) for x in wrong]
        print(f"{s.no:2d}  {P * 1440:8.3f}  {d:6.2f} +- {de:.2f}  {d / de:6.1f}  {100 * d / s.tess_light_expected_e_s:4.0f}%   {eo[0][0]:.2f}+-{eo[0][1]:.2f} / {eo[1][0]:.2f}+-{eo[1][1]:.2f}   {half[0]:+.2f}+-{half[1]:.2f}   "
              f"{list(zip(gm.mjd_tdb.round(3), gm.g_light_share.round(2)))}   {list(zip(pi.band, pi.light_left.round(2)))}   {true:.1f} / {max(wrong):.1f}", flush=True)
    # Gaia visits that should fall inside the predicted eclipses, and what Gaia saw there
    due = sum(len(gaia[gaia.no == s.no]) * s.eclipse_length_min / 1440 / s.period_days for s in st.itertuples()); inside = [minutes(gaia[gaia.no == s.no].mjd_tdb, s.period_days, s.mid_eclipse_mjd_tdb).abs() < s.eclipse_length_min / 2 for s in st.itertuples()]
    g = pd.concat([gaia[gaia.no == s.no][i] for s, i in zip(st.itertuples(), inside)])
    print(f"\nGaia visits in the table: {len(gaia)}. By chance {due:.0f} of them would fall inside the eclipses; {len(g)} do, the brightest of them with {100 * g.g_light_share.max():.0f}% of the normal light")
    n27 = [(s.no, np.hypot(s.mid_eclipse_err_s, (61406 - s.mid_eclipse_mjd_tdb) / s.period_days * s.period_err_days * 86400)) for s in st.itertuples()]
    print("Error of the predicted eclipse time on 1 January 2027 (s):", ", ".join(f"{a}: {b:.0f}" for a, b in n27))
    if "--write" in sys.argv:
        pd.DataFrame(out).to_csv(HERE / "orbit_test.csv", index=False)
    # How long would the light of a hot subdwarf (0.15 solar radii, 0.47 solar masses, partner 0.3) need to vanish on these orbits?
    print("\nTime for the light to fall, in minutes: measured, and expected for a hot subdwarf")
    for s in st.itertuples():
        if s.ingress_min == s.ingress_min:
            a = ((.47 + .3) * (s.period_days / 365.25) ** 2) ** (1 / 3) * 215.03; v = 2 * np.pi * a / (s.period_days * 1440); print(f"{s.no:2d}  {s.ingress_min:5.2f}   {2 * .15 / v:5.1f}")


if __name__ == "__main__":
    main()
