"""Three-epoch test with COSMOS2020 Classic (detection image izYJHKs: HSC 2014-2019 + UltraVISTA 2009-2019, an intermediate
epoch of ill-defined date between the ACS and Roman epochs) for every significant star of the default channel and every
wide-channel pairing. For a real mover the COSMOS2020 position lies ON the ACS->Roman track, at a fraction f of the way
that corresponds to a date between about 2009 and 2019 (f = 0.2-0.65). A chance pairing of a static Roman object with an
unrelated ACS star gives f ~ 1 (COSMOS2020 sees the object at the Roman position).
Also attaches COSMOS2020 photometry. Output: work/pm/cosmos/verify_default.parquet, verify_wide.csv, verify_summary.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
O = W + "/cosmos"
T = pd.read_parquet(O + "/pm_all.parquet"); C = pd.read_parquet(W + "/ext/cosmos2020c.parquet")
M = pd.read_parquet(O + "/roman_master.parquet", columns=["ra0", "dec0"]); ra0, dec0 = M.ra0[0], M.dec0[0]
cx, cy = tan_project(C.ra.values, C.dec.values, ra0, dec0)
ct = cKDTree(np.c_[cx, cy])
# tie COSMOS2020 to the Roman frame with galaxies (ACS galaxy class, matched to Roman within 0.3")
g = T[T.gal & (T.sep <= 0.3) & (T.mag < 24.5) & T.used]
d, j = ct.query(np.c_[g.rx.values, g.ry.values], distance_upper_bound=0.3)
ok = np.isfinite(d)
gx = g.rx.values[ok]; gy = g.ry.values[ok]; ox = gx - cx[j[ok]]; oy = gy - cy[j[ok]]
print("COSMOS2020 tie galaxies: %d; median offset Roman - C20 (mas): %.1f %.1f; per-axis MAD %.1f %.1f" % (ok.sum(), 1e3 * np.median(ox), 1e3 * np.median(oy), 1e3 * mad_sigma(ox), 1e3 * mad_sigma(oy)))
gt = cKDTree(np.c_[gx, gy])


def local_off(x, y, k=80):
    dd, jj = gt.query(np.c_[x, y], k=k)
    return np.median(ox[jj], 1), np.median(oy[jj], 1)


PH = ["id", "flag_combined", "hsc_g_mag_aper2", "hsc_r_mag_aper2", "hsc_i_mag_aper2", "hsc_z_mag_aper2", "hsc_y_mag_aper2", "uvista_y_mag_aper2", "uvista_j_mag_aper2", "uvista_h_mag_aper2",
      "uvista_ks_mag_aper2", "uvista_j_magerr_aper2", "uvista_ks_magerr_aper2", "irac_ch1_mag", "irac_ch1_magerr", "irac_ch2_mag", "irac_ch2_magerr", "lp_type", "lp_zbest", "lp_chi2_best", "lp_chis", "ez_star_teff", "acs_f814w_mag"]


def track_test(ax, ay, rx, ry):
    """ax, ay: first-epoch position in the Roman frame (galaxy-tied); rx, ry: Roman position. Returns for the COSMOS2020
    source nearest to the track segment: fraction f along the track, perpendicular offset, distance to the segment, row index"""
    n = len(ax); f = np.full(n, np.nan); perp = np.full(n, np.nan); dseg = np.full(n, np.nan); idx = np.full(n, -1)
    nC = np.zeros(n, int)
    L = np.hypot(rx - ax, ry - ay)
    mx = 0.5 * (ax + rx); my = 0.5 * (ay + ry)
    lox, loy = local_off(mx, my)
    nb = ct.query_ball_point(np.c_[mx - lox, my - loy], 0.5 * L + 0.8)
    for k, l in enumerate(nb):
        if not l: continue
        l = np.array(l)
        px = cx[l] + lox[k] - ax[k]; py = cy[l] + loy[k] - ay[k]
        ux = (rx[k] - ax[k]) / max(L[k], 1e-9); uy = (ry[k] - ay[k]) / max(L[k], 1e-9)
        t = px * ux + py * uy; pp = -px * uy + py * ux
        tc = np.clip(t, 0, L[k]); ds = np.hypot(t - tc, pp)
        b = np.argmin(ds)
        f[k] = t[b] / max(L[k], 1e-9); perp[k] = pp[b]; dseg[k] = ds[b]; idx[k] = l[b]; nC[k] = len(l)
    return f, perp, dseg, idx, nC, L


out = []
# ---------- default channel ----------
k = T.star & T.pointlike & T.used & ~T.notie & ~T.E & ~T.R1 & ~T.R2a & ~T.R3 & ~T.R4 & ~T.R6 & ~T.R7 & (T.S >= 5)
D = T[k].copy()
ax = (D.rx - D.ddx).values; ay = (D.ry - D.ddy).values          # ACS position carried into the Roman frame by the galaxy tie
f, perp, dseg, idx, nC, L = track_test(ax, ay, D.rx.values, D.ry.values)
D["c20_f"] = f; D["c20_perp"] = perp; D["c20_dseg"] = dseg; D["c20_n"] = nC; D["L"] = L
for c in PH: D["c20_" + c] = np.where(idx >= 0, C[c].values[np.maximum(idx, 0)], np.nan)
D["c20_ra"] = np.where(idx >= 0, C.ra.values[np.maximum(idx, 0)], np.nan); D["c20_dec"] = np.where(idx >= 0, C.dec.values[np.maximum(idx, 0)], np.nan)
D.to_parquet(O + "/verify_default.parquet")
big = D.L >= 0.3
out.append("DEFAULT CHANNEL: %d clean significant stars; COSMOS2020 source within 0.8\" of the track: %d" % (len(D), (D.c20_n > 0).sum()))
out.append("  displacement >= 0.3\" (%d stars; the test is informative): f percentiles 5/25/50/75/95 = %s ; |perp| median %.3f\" 95th pct %.3f\"" % (
    big.sum(), np.round(np.nanpercentile(D.c20_f[big], [5, 25, 50, 75, 95]), 2), np.nanmedian(np.abs(D.c20_perp[big])), np.nanpercentile(np.abs(D.c20_perp[big]), 95)))
on = big & (D.c20_f >= 0.15) & (D.c20_f <= 0.75) & (np.abs(D.c20_perp) <= 0.2)
at_r = big & (D.c20_f > 0.85)
out.append("  on track (0.15 <= f <= 0.75, |perp| <= 0.2\"): %d ; at the Roman position (f > 0.85: chance pairing or mismatch): %d ; no COSMOS2020 source: %d ; other: %d" % (
    on.sum(), at_r.sum(), (big & (D.c20_n == 0)).sum(), (big & ~on & ~at_r & (D.c20_n > 0)).sum()))
D["c20_on_track"] = on; D["c20_at_roman"] = at_r; D["c20_informative"] = big
D.to_parquet(O + "/verify_default.parquet")
# ---------- wide channel ----------
P = pd.read_csv(O + "/wide_pairs.csv")
prx, pry = tan_project(P.ra.values, P.dec.values, ra0, dec0)
cut = open(O + "/cutflow.txt").readline(); gox, goy = [float(v) / 1e3 for v in cut.split("(mas)")[1].split()]
pax, pay = tan_project(P.a_ra.values, P.a_dec.values, ra0, dec0); pax += gox; pay += goy
f, perp, dseg, idx, nC, L = track_test(pax, pay, prx, pry)
P["c20_f"] = f; P["c20_perp"] = perp; P["c20_n"] = nC
for c in PH: P["c20_" + c] = np.where(idx >= 0, C[c].values[np.maximum(idx, 0)], np.nan)
# is there ALSO a COSMOS2020 source at the Roman position and one at the ACS position (two static objects)?
lox, loy = local_off(prx, pry)
dR, _ = ct.query(np.c_[prx - lox, pry - loy]); dA, _ = ct.query(np.c_[pax - lox, pay - loy])
P["c20_d_at_roman"] = dR; P["c20_d_at_acs"] = dA
P["on_track"] = (P.c20_f >= 0.15) & (P.c20_f <= 0.75) & (np.abs(P.c20_perp) <= 0.25) & (P.c20_d_at_roman > 0.4) & (P.c20_d_at_acs > 0.4)
P["in_gaia"] = P.gaia_sep < 0.6
P.to_csv(O + "/verify_wide.csv", index=False)
out.append("WIDE CHANNEL: %d pairings; on track in COSMOS2020: %d (Gaia stars among them: %d); Gaia stars in total: %d, of which on track: %d" % (
    len(P), P.on_track.sum(), (P.on_track & P.in_gaia).sum(), P.in_gaia.sum(), (P.on_track & P.in_gaia).sum()))
for lo, hi in [(1, 2), (2, 4), (4, 8)]:
    m = (P.sep >= lo) & (P.sep < hi)
    out.append("  separation %d-%d\": %d pairings, %d on track, %d not" % (lo, hi, m.sum(), (m & P.on_track).sum(), (m & ~P.on_track).sum()))
open(O + "/verify_summary.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
pd.set_option("display.width", 250)
print(P[["ra", "dec", "sep", "pm", "F814W", "mag_f062", "mag_f158", "in_gaia", "c20_f", "c20_perp", "c20_d_at_roman", "c20_d_at_acs", "on_track", "c20_lp_type", "c20_uvista_j_mag_aper2", "c20_uvista_ks_mag_aper2"]].sort_values("sep").round(3).to_string())
