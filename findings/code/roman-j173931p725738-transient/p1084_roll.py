"""Is the brightening of a program-1084 candidate tied to the telescope roll angle (diffraction spike or scattered light of a bright
star rotating over the position) rather than to time?
(1) Gaia DR3 stars brighter than G = 16 within 150 arcsec: separation, position angle (east of north) of the candidate seen from
    the star, and for every date the roll angle and that direction in the telescope frame (position angle minus roll).
(2) Dates that share roll, detector and pixel position: the flux on each (a roll-dependent artefact cannot change between them).
(3) Ring test: the same forced measurement (0.2 arcsec aperture, same calibration) at 12 positions on a circle of radius
    1.5 arcsec around the candidate, reference dates (before 2026-10-29) against later dates.  A spike or scattered-light gradient
    crossing the position would raise the ring positions along it; a point source would not.
usage: p1084_roll.py <id>  -> work/transients2/p1084_t/<id>/roll.txt, roll_ring.csv   (no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cls_measure as cm
CID = sys.argv[1]; RA, DEC = {"P1084_T57": (265.096375, 73.050169), "P1084_T60": (264.882793, 72.960745)}[CID]
W = "work/transients2/p1084_t/%s/" % CID; TAG = "work/transients2/cls/p1084_t/"; T0 = 61342.0; L = []; P = lambda s: (L.append(s), print(s))
f = pd.read_csv(TAG + "forced.csv", low_memory=False); f = f[f.id == CID].sort_values("mjd").reset_index(drop=True); f["date"] = f.start.str[:10]; f["ref"] = f.mjd < T0
G = pd.read_csv("work/transients2/pfac1084/gaia.csv"); cd = np.cos(np.radians(DEC))
dE = (RA - G.ra) * cd * 3600; dN = (DEC - G.dec) * 3600; G["sep"] = np.hypot(dE, dN); G["pa"] = np.degrees(np.arctan2(dE, dN)) % 360
S = G[(G.gmag < 16) & (G.sep < 150)].sort_values("sep")
P("%s: Gaia DR3 stars with G < 16 within 150 arcsec: %d" % (CID, len(S)))
for s in S.itertuples(): P("  G %.1f at %.1f arcsec; the candidate lies at position angle %.1f deg (east of north) from the star" % (s.gmag, s.sep, s.pa))
B = G[G.gmag < 12].sort_values("sep").head(3)
P("nearest stars with G < 12 at any distance: " + "; ".join("G %.1f at %.0f arcsec, PA %.1f" % (s.gmag, s.sep, s.pa) for s in B.itertuples()))
st = pd.concat([S, B]).drop_duplicates("source_id").sort_values("sep").head(3)
P(""); P("per date: roll angle (deg), detectors, pixel positions, flux in F158 and F184 (nJy), and for the stars above the direction star->candidate in the telescope frame (PA - roll, deg)")
for date, g in f.groupby("date"):
    fl = "; ".join("%s %.0f+-%.0f" % (k.upper(), (h.F_ap02 / h.E_ap02 ** 2).sum() / (1 / h.E_ap02 ** 2).sum(), (1 / h.E_ap02 ** 2).sum() ** -0.5) for k, h in g.groupby("filt") if k in ("f158", "f184"))
    P("  %s roll %.1f..%.1f  %s  [%s]  %s" % (date, g.roll.min(), g.roll.max(), fl, " ".join(sorted(set("WFI%02d(%d,%d)" % (d, round(x, -1), round(y, -1)) for d, x, y in zip(g.det, g.x, g.y)))),
                                              "; ".join("G%.1f: %.0f" % (s.gmag, (s.pa - g.roll.mean()) % 360) for s in st.itertuples())))
# (2) same roll, detector and pixel position on a reference date and a later date
f["pk"] = ["%s WFI%02d x%.0f y%.0f roll%.0f" % (a, d, round(x / 3) * 3, round(y / 3) * 3, r) for a, d, x, y, r in zip(f.filt, f.det, f.x, f.y, f.roll)]
P(""); P("identical pointings (same filter, detector, pixel position within 3 px, roll within 1 deg) used on a reference date and on a later date:")
n = 0
for pk, g in f.groupby("pk"):
    if g.ref.any() and (~g.ref).any():
        n += 1; P("  %s: %s" % (pk, "; ".join("%s %.0f+-%.0f" % (a, b, c) for a, b, c in zip(g.date, g.F_ap02, g.E_ap02))))
        a = g[g.ref]; b = g[~g.ref]; d = b.F_ap02.mean() - a.F_ap02.mean(); e = np.hypot(b.E_ap02.mean() / np.sqrt(len(b)), a.E_ap02.mean() / np.sqrt(len(a))); P("      later minus reference: %.0f +- %.0f nJy (%.1f sigma)" % (d, e, d / e))
P("  %d such pointings" % n)
# (3) ring test
rows = []
for r in f[f.filt.isin(["f158", "f184", "f129"])].itertuples():
    p = "%scut/%s/%s.npz" % (TAG, CID, r.name)
    if not os.path.exists(p): continue
    z = np.load(p, allow_pickle=True); Ji = np.linalg.inv(z["J"])
    for az in [None] + list(range(0, 360, 30)):
        if az is None: dx = dy = 0.0
        else: dx, dy = Ji @ np.array([1.5 * np.sin(np.radians(az)), 1.5 * np.cos(np.radians(az))])     # az = position angle east of north, as seen from the candidate
        o = cm.measure_cut(z, dx, dy)
        if o is None or o["nbad_ap02"] > 0: continue
        rows.append(dict(name=r.name, date=r.date, ref=r.ref, filt=r.filt, az=-1 if az is None else az, F=(o["f_ap02"] - o["sky_ap02"]) * r.apc02 * r.zp_used, E=r.E_ap02))
t = pd.DataFrame(rows)
def wmean(q): w = 1 / q.E ** 2; return pd.Series(dict(flux=(q.F * w).sum() / w.sum(), err=w.sum() ** -0.5, n=len(q)))
g = t.groupby(["filt", "az", "ref"]).apply(wmean).reset_index(); a = g[g.ref].set_index(["filt", "az"]); b = g[~g.ref].set_index(["filt", "az"])
o = b.join(a, lsuffix="_later", rsuffix="_ref", how="inner"); o["gain"] = o.flux_later - o.flux_ref; o["gain_err"] = np.hypot(o.err_later, o.err_ref); o["gain_sigma"] = o.gain / o.gain_err
o = o.reset_index(); o.to_csv(W + "roll_ring.csv", index=False, float_format="%.3f")
P(""); P("ring test, radius 1.5 arcsec (az = position angle of the ring point seen from the candidate; az -1 = the candidate itself); flux gained after 2026-10-29, nJy:")
pd.set_option("display.width", 250)
for filt, q in o.groupby("filt"):
    c = q[q.az == -1].iloc[0]; rr = q[q.az >= 0]
    P("  %s: candidate %+.0f +- %.0f (%.1f sigma); ring points: %s ; ring mean %+.1f, rms %.1f, largest |gain| %.1f sigma" % (filt.upper(), c.gain, c.gain_err, c.gain_sigma, " ".join("%+.0f" % v for v in rr.gain), rr.gain.mean(), rr.gain.std(), rr.gain_sigma.abs().max()))
open(W + "roll.txt", "w").write("\n".join(L) + "\n")
