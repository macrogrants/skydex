"""Sign test of the ~116 km offset between Roman's observer position from the exposure metadata and JPL Horizons (-211).
usage: 17_observer_offset.py -> work/movers/observer_offset/*.csv, printed report (redirect to work/movers/observer_offset_test.log)

A. The 29 main-belt asteroids of work/transients/followup/l2_control_same_exposures_CT1.csv (another session's control, read
   only) in the eight program-1049 exposures of 2026-12-08 in which CT1 was measured (skydex/ct1/astrometry.csv):
   - predicted position per exposure: JPL Horizons observer table, CENTER 500@-211 (Horizons' own Roman trajectory), astrometric
     RA/Dec (quantity 1, EXTRA_PREC) and range (quantity 20) at the mid-exposure UTC;
   - detected position: nearest row of the per-exposure L4 catalogue within 2.5 arcsec (same rule as the original control);
   - residual with the Horizons observer = detected - predicted; residual with the metadata observer = the same plus the
     parallax of the offset vector d = metadata - Horizons:  det - pred_meta = det - pred_Hor + d_perp / range.
   The second column is checked against the dE, dN of the original control (made with the metadata vector through sb_ident).
B. d itself: metadata barycentric position (roman.meta.ephemeris, propagated linearly from its time tag to the mid-exposure)
   minus Horizons -211 relative to the Solar System barycentre (500@0), on six dates from 2026-09-15 to 2026-12-08; its
   component along Roman's barycentric velocity (a time-tag error would lie along it and rotate with it).
C. Barycentre convention: Earth relative to the SSB in DE430-family and DE440-family kernels (if jplephem and the kernels are
   available under $EPHDIR), compared with d."""
import sys, os, re, json, time, glob, numpy as np, pandas as pd, requests
from astropy.time import Time
import astropy.units as u
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
OUT = mlib.W + "/observer_offset"; os.makedirs(OUT, exist_ok=True); UA = {"User-Agent": "python-requests"}; AU = 149597870.7
def hz(params, tag):
    f = "%s/horizons_%s.txt" % (OUT, tag)
    if os.path.exists(f): return open(f).read()
    for k in range(3):
        try:
            r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", OBJ_DATA="NO", MAKE_EPHEM="YES", CSV_FORMAT="YES", **params), headers=UA, timeout=120); r.raise_for_status()
            if "$$SOE" in r.text: open(f, "w").write(r.text); time.sleep(0.5); return r.text
        except Exception as e: err = repr(e)[:100]
        time.sleep(5)
    return None
def table(tx):
    hdr = [re.sub("_+", "_", h.strip()) for h in tx[:tx.index("$$SOE")].strip().splitlines()[-2].split(",")]
    return pd.DataFrame([[x.strip() for x in l.split(",")] for l in tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().splitlines()], columns=hdr[:len(tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().splitlines()[0].split(","))])
def vec(cmd, center, jd_tdb, tag):
    tx = hz(dict(COMMAND="'%s'" % cmd, EPHEM_TYPE="VECTORS", CENTER="'%s'" % center, TLIST="'%s'" % " ".join("%.9f" % j for j in jd_tdb), REF_PLANE="FRAME", REF_SYSTEM="ICRF", VEC_TABLE="2", OUT_UNITS="KM-S"), tag)
    if tx is None: return None
    a = np.array([[float(x) for x in l.split(",")[2:8]] for l in tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().splitlines()]); return a

# ---------------------------------------------------------------- B. the offset vector on six dates
print("== B. metadata (roman.meta.ephemeris) minus Horizons -211, barycentric ICRF, km")
IDX = pd.read_csv("work/transients/followup/third/roman_visit_index.csv"); IDX = IDX.dropna(subset=["rx", "eph_time"])
tcol = "mjd_mid" if "mjd_mid" in IDX else [c for c in IDX.columns if "mjd" in c][0]
IDX["day"] = np.floor(IDX[tcol]).astype(int); pick = IDX[IDX.prog.astype(str).isin(["1020", "1049"])].sort_values(tcol).groupby("day").nth([0, -1]).reset_index(drop=True)
te = Time(pick.eph_time.values, format="mjd", scale="utc"); H = vec("-211", "500@0", te.tdb.jd, "roman_bary_at_ephtime"); E = vec("399", "500@0", te.tdb.jd, "earth_bary_at_ephtime")
rows = []
for i, p in enumerate(pick.itertuples()):
    m = np.array([p.rx, p.ry, p.rz]); mv = np.array([p.vx, p.vy, p.vz]); d = m - H[i, :3]; vb = H[i, 3:]; vg = H[i, 3:] - E[i, 3:]
    rows.append(dict(exp=p.exp, eph_time_utc=te[i].isot, mid_minus_eph_s=round((getattr(p, tcol) - p.eph_time) * 86400, 1), dx=d[0], dy=d[1], dz=d[2], norm=np.linalg.norm(d), dvel_ms=np.linalg.norm(mv - vb) * 1e3,
                     along_bary_velocity_km=float(d @ vb / np.linalg.norm(vb)), bary_speed_kms=np.linalg.norm(vb), implied_dt_bary_s=float(d @ vb / (vb @ vb)),
                     along_geo_velocity_km=float(d @ vg / np.linalg.norm(vg)), geo_speed_kms=np.linalg.norm(vg), angle_d_to_bary_velocity_deg=float(np.degrees(np.arccos(d @ vb / np.linalg.norm(d) / np.linalg.norm(vb)))),
                     angle_d_to_geo_velocity_deg=float(np.degrees(np.arccos(d @ vg / np.linalg.norm(d) / np.linalg.norm(vg))))))
B = pd.DataFrame(rows); B.to_csv(OUT + "/offset_vector_by_date.csv", index=False); pd.set_option("display.width", 320)
print(B.round(2).to_string(index=False)); D = B[["dx", "dy", "dz"]].mean().values
print("mean offset vector d = metadata - Horizons = (%+.1f, %+.1f, %+.1f) km, |d| = %.1f km; scatter over the dates (max deviation of any component) %.2f km" % (*D, np.linalg.norm(D), np.abs(B[["dx", "dy", "dz"]].values - D).max()))
print("metadata velocity minus Horizons velocity: max %.2f m/s" % B.dvel_ms.max())

# ---------------------------------------------------------------- C. barycentre convention
print("== C. barycentre convention")
try:
    from jplephem.spk import SPK
    ed = os.environ.get("EPHDIR", ""); res = {}
    for kf in sorted(glob.glob(ed + "/*.bsp")):
        k = SPK.open(kf); jd = te.tdb.jd; e = k[0, 3].compute(jd) + k[3, 399].compute(jd); s = k[0, 10].compute(jd); res[os.path.basename(kf)] = (e.T, s.T); k.close()
    eps = np.radians(84381.448 / 3600)
    for kf, (e, s) in res.items():
        print("  %s: Earth(kernel, SSB) - Earth(Horizons DE441, SSB), km:" % kf, np.round((e - E[:, :3]).mean(0), 1), " scatter", np.round(np.abs((e - E[:, :3]) - (e - E[:, :3]).mean(0)).max(), 2),
              "; metadata - kernel Earth - (Horizons Roman - Horizons Earth):", np.round((B[["dx", "dy", "dz"]].values - (e - E[:, :3])).mean(0), 1), "km, norm %.1f" % np.linalg.norm((B[["dx", "dy", "dz"]].values - (e - E[:, :3])).mean(0)))
    json.dump({k: dict(earth_minus_horizons_km=(v[0] - E[:, :3]).mean(0).tolist()) for k, v in res.items()}, open(OUT + "/kernel_comparison.json", "w"))
    if not res: print("  no kernels under $EPHDIR: not checked")
except Exception as ex: print("  kernel comparison not done:", repr(ex)[:200])

# ---------------------------------------------------------------- A. the 29-asteroid control, both observer vectors
print("== A. 29-asteroid control (program 1049, 2026-12-08, the eight exposures of CT1)")
C0 = pd.read_csv("work/transients/followup/l2_control_same_exposures_CT1.csv"); A = pd.read_csv("skydex/ct1/astrometry.csv"); A = A[A.date == "2026-12-08"].reset_index(drop=True)
tm = Time(A.mjd_utc.values, format="mjd", scale="utc"); cats = [pd.read_parquet("work/transients/cat/1049/%s_%s.parquet" % (e, f), columns=["ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "image_flags"]) for e, f in zip(A.exp, A.filt)]
# offset vector at these exposures: metadata state from the visit index (per exposure), else the mean vector of part B
ix = IDX.drop_duplicates(["exp", "filt"]).set_index(["exp", "filt"]); Hm = vec("-211", "500@0", tm.tdb.jd, "roman_bary_at_ct1_mid"); dv = []
for i, (e, f) in enumerate(zip(A.exp, A.filt)):
    if (e, f) in ix.index: p = ix.loc[(e, f)]; dv.append(np.array([p.rx, p.ry, p.rz]) + np.array([p.vx, p.vy, p.vz]) * (A.mjd_utc[i] - p.eph_time) * 86400 - Hm[i, :3])
    else: dv.append(D)
dv = np.array(dv); print("  offset vector at the eight mid-exposures (metadata propagated to mid-exposure minus Horizons): mean (%+.1f, %+.1f, %+.1f) km" % tuple(dv.mean(0)))
rows = []; per = []
for o in C0.itertuples():
    m = re.match(r"^(\d+) \(", o.name.strip()); cmd = "%s;" % m.group(1) if m else "DES=%s;" % re.sub(r"[()]", "", o.name).strip()
    tx = hz(dict(COMMAND="'%s'" % cmd, EPHEM_TYPE="OBSERVER", CENTER="'500@-211'", TLIST="'%s'" % " ".join("%.8f" % j for j in tm.utc.jd), QUANTITIES="'1,20'", ANG_FORMAT="DEG", EXTRA_PREC="YES"), "ast_" + re.sub(r"\W+", "_", o.name))
    if tx is None: print("  Horizons FAILED for", o.name); continue
    T = table(tx); ra = T["R.A._(ICRF)"].astype(float).values; de = T["DEC_(ICRF)"].astype(float).values; delta = T["delta"].astype(float).values; h = []
    for i in range(len(A)):
        c = cats[i]; dx = (c.ra_psf.values - ra[i]) * np.cos(np.radians(de[i])) * 3600; dy = (c.dec_psf.values - de[i]) * 3600; q = np.hypot(dx, dy); j = np.nanargmin(q)
        if q[j] < 2.5:
            a_, d_ = np.radians(ra[i]), np.radians(de[i]); east = np.array([-np.sin(a_), np.cos(a_), 0.0]); north = np.array([-np.sin(d_) * np.cos(a_), -np.sin(d_) * np.sin(a_), np.cos(d_)])
            sE = dv[i] @ east / (delta[i] * AU) * 206264.806; sN = dv[i] @ north / (delta[i] * AU) * 206264.806
            h.append((dx[j], dy[j], sE, sN, delta[i], c.psf_flux.values[j] / c.psf_flux_err.values[j], int(c.image_flags.values[j]))); per.append(dict(name=o.name, exp=A.exp[i], filt=A.filt[i], dE_hor=dx[j], dN_hor=dy[j], shiftE=sE, shiftN=sN, delta_au=delta[i], sn=h[-1][5], image_flags=h[-1][6]))
    if len(h) < 3: print("  %s: only %d exposures matched: dropped" % (o.name, len(h))); continue
    h = np.array(h); med = np.median(h[:, :2], 0); ok = np.hypot(h[:, 0] - med[0], h[:, 1] - med[1]) < 0.35; h = h[ok]
    rows.append(dict(name=o.name, n_exp=len(h), delta_au=h[:, 4].mean(), dE_hor=h[:, 0].mean(), dN_hor=h[:, 1].mean(), scatter=float(h[:, :2].std(0).max()), shiftE=h[:, 2].mean(), shiftN=h[:, 3].mean(),
                     dE_meta=h[:, 0].mean() + h[:, 2].mean(), dN_meta=h[:, 1].mean() + h[:, 3].mean(), dE_original=o.dE, dN_original=o.dN, n_exp_original=o.n_exp))
R = pd.DataFrame(rows); R.to_csv(OUT + "/asteroid_control_both_vectors.csv", index=False); pd.DataFrame(per).to_csv(OUT + "/asteroid_control_per_exposure.csv", index=False)
print(R.round(3).to_string(index=False))
def st(x): x = np.asarray(x); return "median %+.3f (+-%.3f, 1.25*sigma/sqrt(n) with sigma from the MAD), mean %+.3f, negative %d of %d" % (np.median(x), 1.2533 * 1.4826 * np.median(np.abs(x - np.median(x))) / np.sqrt(len(x)), x.mean(), (x < 0).sum(), len(x))
print("  n = %d asteroids; range %.2f-%.2f au (median %.2f)" % (len(R), R.delta_au.min(), R.delta_au.max(), R.delta_au.median()))
print("  metadata observer (reconstructed):  dE %s\n                                      dN %s" % (st(R.dE_meta), st(R.dN_meta)))
print("  Horizons observer:                  dE %s\n                                      dN %s" % (st(R.dE_hor), st(R.dN_hor)))
print("  original control (sb_ident, metadata observer): dE %s ; dN %s" % (st(R.dE_original), st(R.dN_original)))
print("  reconstructed minus original: dE median %+.3f rms %.3f ; dN median %+.3f rms %.3f  (sb_ident positions are quoted to 0.01 s of time / 0.1 arcsec and propagated linearly)" % (
    np.median(R.dE_meta - R.dE_original), np.sqrt(np.mean((R.dE_meta - R.dE_original) ** 2)), np.median(R.dN_meta - R.dN_original), np.sqrt(np.mean((R.dN_meta - R.dN_original) ** 2))))
print("  parallax of the offset at these asteroids: shiftE median %+.3f, shiftN median %+.3f arcsec" % (R.shiftE.median(), R.shiftN.median()))
g = R[R.scatter < 0.05]; print("  restricted to %d asteroids with exposure-to-exposure scatter < 0.05 arcsec: metadata dE %s ; Horizons dE %s" % (len(g), st(g.dE_meta), st(g.dE_hor)))
print("                                                                              metadata dN %s ; Horizons dN %s" % (st(g.dN_meta), st(g.dN_hor)))

# ---------------------------------------------------------------- D. what is left with the Horizons observer: time-tag test
# a time-tag error dt moves every asteroid by rate * dt along its own motion: regress the residual (Horizons observer) on the rate
print("== D. remaining residual with the Horizons observer against the asteroids' own motion")
rt = {}
for o in C0.itertuples():
    f = "%s/horizons_ast_%s.txt" % (OUT, re.sub(r"\W+", "_", o.name))
    if os.path.exists(f):
        T = table(open(f).read()); ra = T["R.A._(ICRF)"].astype(float).values; de = T["DEC_(ICRF)"].astype(float).values; dt_s = (tm.utc.jd[-1] - tm.utc.jd[0]) * 86400
        rt[o.name] = ((ra[-1] - ra[0]) * np.cos(np.radians(de[0])) * 3600 / dt_s, (de[-1] - de[0]) * 3600 / dt_s)
R["rateE_as_s"] = [rt[n][0] for n in R.name]; R["rateN_as_s"] = [rt[n][1] for n in R.name]; g = R[(R.scatter < 0.05) & (np.hypot(R.dE_hor, R.dN_hor) < 0.15)]
X = np.r_[np.c_[g.rateE_as_s, np.ones(len(g)), np.zeros(len(g))], np.c_[g.rateN_as_s, np.zeros(len(g)), np.ones(len(g))]]; y = np.r_[g.dE_hor, g.dN_hor]; c, res, rk, sv = np.linalg.lstsq(X, y, rcond=None)
cov = np.linalg.inv(X.T @ X) * ((y - X @ c) ** 2).sum() / (len(y) - 3); er = np.sqrt(np.diag(cov))
print("  %d asteroids (scatter < 0.05, |residual| < 0.15 arcsec); rates E %.4f..%.4f, N %.4f..%.4f arcsec/s" % (len(g), g.rateE_as_s.min(), g.rateE_as_s.max(), g.rateN_as_s.min(), g.rateN_as_s.max()))
print("  fit residual = dt * rate + constant:  dt = %+.1f +- %.1f s (detected position corresponds to a time later than the tabulated mid-exposure if positive); constant dE %+.3f +- %.3f, dN %+.3f +- %.3f arcsec" % (c[0], er[0], c[1], er[1], c[2], er[2]))
print("  without the time term: dE %+.3f, dN %+.3f (medians)" % (g.dE_hor.median(), g.dN_hor.median()))
R.to_csv(OUT + "/asteroid_control_both_vectors.csv", index=False)
