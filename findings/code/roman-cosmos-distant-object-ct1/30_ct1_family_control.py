"""Positive control of the orbit-family / propagation chain on known objects.
For each named object: JPL Horizons (observer 500@-211 = Roman) gives its true apparent position, rate, distance and range rate
at the 12-08 epoch and at the 11-12 and 10-24 program-1049 epochs.
 Test 1 (propagation): the 12-08 Horizons state (position, rate, distance, range rate) is propagated with l2lib (two-body,
         light-time, Roman state from exposure metadata) to the earlier epochs and compared with Horizons there.
 Test 2 (blind): only the 12-08 position and rate are used; the family (all bound orbits, Delta 2-100 au) is searched for the
         orbit that best reproduces the true earlier position; reported: residual in position and in rate, and the recovered Delta.
 Test 3 (coverage): is the true earlier position inside the program-1049 footprints (rule C)?  If yes, are there catalogue
         detections at the predicted positions?
 Test 4 (--chain, whole chain after detection, first object only): 28_ct1_family.py is run on the object's 12-08 position and a
         rate deliberately offset by (+1, -1) x 0.055 arcsec/h (the candidate's measurement error), then the rule-M orbit match
         of 29_ct1_search.py is applied to the object's true position and rate at the earlier epochs (--synthetic), together
         with the mirrored / rotated / rate-flipped controls.  Expected: orbit match = 1 for "real", 0 for the controls.
usage: 30_ct1_family_control.py [--chain] <name> [<name> ...]   e.g. "535021" "393433" "DES=2026 BB15"
-> work/transients/followup/family_control.csv"""
import sys, os, re, subprocess, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l2lib, tlib
from fields import FIELDS
from astropy.time import Time
from scipy.optimize import least_squares
cfg = FIELDS["cosmos1049"]; out = "work/transients/followup"
ex = pd.read_csv("work/transients/cosmos1049/exposures_labeled.csv", dtype={"prog": str}); fp = tlib.load_footprints(cfg["progs"], cfg["ra0"], cfg["dec0"]); pix = dict(zip(ex.exp, ex.pixset))
def epoch_ref(ep):
    e = ex[ex.epoch == ep].sort_values("mjd_mid"); mid = e.iloc[len(e) // 2]; t = Time(e.mjd_mid.mean(), format="mjd", scale="utc"); R, V = l2lib.roman_helio(mid.prog, mid.exp, mid.filt, t); return t, R, V
def horizons(cmd, t):
    r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", COMMAND="'%s;'" % cmd, OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="OBSERVER", CENTER="'500@-211'",
                     TLIST="'%.8f'" % t.utc.jd, QUANTITIES="'1,3,9,20'", ANG_FORMAT="DEG", CSV_FORMAT="YES", EXTRA_PREC="YES"), headers=l2lib.UA, timeout=120); r.raise_for_status()
    tx = r.text; line = [x.strip() for x in tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().split(",")]; hdr = [re.sub("_+", "_", h.strip()) for h in tx[:tx.index("$$SOE")].strip().splitlines()[-2].split(",")]
    h = dict(zip(hdr, line)); return dict(ra=float(h["R.A._(ICRF)"]), dec=float(h["DEC_(ICRF)"]), rE=float(h["dRA*cosD"]), rN=float(h["d(DEC)/dt"]), delta=float(h["delta"]), rdot=float(h["deldot"]) * 86400 / l2lib.AU, V=h.get("APmag", h.get("T-mag", "")))
def covered(ra, dec, ep):
    x, y = tlib.tan_project(np.array([ra]), np.array([dec]), cfg["ra0"], cfg["dec0"]); n = {}
    for f in ("f062", "f158"): n[f] = int(tlib.coverage(x, y, list(ex[(ex.epoch == ep) & (ex.filt == f)].exp), f, fp, pix, margin=1.5)[0][0])
    return n, (n["f062"] + n["f158"] >= 3 and n["f062"] >= 1 and n["f158"] >= 1)
chain = "--chain" in sys.argv; names = [a for a in sys.argv[1:] if a != "--chain"]; Hall = {}
T = {ep: epoch_ref(ep) for ep in ("E1", "E2", "E3")}; rows = []
for name in names:
    try: H = {ep: horizons(name, T[ep][0]) for ep in T}
    except Exception as e: print(name, "Horizons FAILED", repr(e)[:120]); rows.append(dict(name=name, status="Horizons FAILED")); continue
    h3 = H["E3"]; t3, R3, V3 = T["E3"]; Hall[name] = H
    for ep in ("E2", "E1"):
        t1, R1, V1 = T[ep]; h = H[ep]
        # test 1: full 12-08 state -> earlier epoch
        r, v = l2lib.state_from_obs(h3["ra"], h3["dec"], [h3["rE"]], [h3["rN"]], [h3["delta"]], [h3["rdot"]], R3, V3)
        ra, dec, rE, rN, dl, rd = l2lib.predict(r, v, np.array([t3.mjd - h3["delta"] / l2lib.CLIGHT]), t1.mjd, R1, V1)
        d1 = 3600 * np.hypot((ra[0] - h["ra"]) * np.cos(np.radians(h["dec"])), dec[0] - h["dec"])
        # test 2: blind, only 12-08 position and rate; solve (ln Delta, rdot) for the true earlier position
        def res(p):
            lo, hi = l2lib.bound_rdot_range(h3["ra"], h3["dec"], [h3["rE"]], [h3["rN"]], [np.exp(p[0])], R3, V3)
            rr, vv = l2lib.state_from_obs(h3["ra"], h3["dec"], [h3["rE"]], [h3["rN"]], [np.exp(p[0])], [p[1]], R3, V3)
            a, d, e_, n_, dd, _ = l2lib.predict(rr, vv, np.array([t3.mjd - np.exp(p[0]) / l2lib.CLIGHT]), t1.mjd, R1, V1)
            return [3600 * (a[0] - h["ra"]) * np.cos(np.radians(h["dec"])), 3600 * (d[0] - h["dec"])]
        best = None
        for d0 in (2.5, 4, 7, 12, 20, 35, 60):
            for f in (0.2, 0.5, 0.8):
                lo, hi = l2lib.bound_rdot_range(h3["ra"], h3["dec"], [h3["rE"]], [h3["rN"]], [d0], R3, V3)
                if not np.isfinite(lo[0]): continue
                s = least_squares(res, [np.log(d0), lo[0] + f * (hi[0] - lo[0])], x_scale=[0.05, 1e-3])
                if best is None or s.cost < best.cost: best = s
        dfit = np.exp(best.x[0]); rr, vv = l2lib.state_from_obs(h3["ra"], h3["dec"], [h3["rE"]], [h3["rN"]], [dfit], [best.x[1]], R3, V3)
        a, d, e_, n_, dd, _ = l2lib.predict(rr, vv, np.array([t3.mjd - dfit / l2lib.CLIGHT]), t1.mjd, R1, V1)
        ncov, cov = covered(h["ra"], h["dec"], ep)
        rows.append(dict(name=name, V=h3["V"], epoch=ep, true_ra=round(h["ra"], 5), true_dec=round(h["dec"], 5), true_delta=round(h["delta"], 3), true_rate="%.2f,%.2f" % (h["rE"], h["rN"]),
                         moved_from_1208_arcsec=round(3600 * np.hypot((h["ra"] - h3["ra"]) * np.cos(np.radians(h["dec"])), h["dec"] - h3["dec"])),
                         test1_twobody_err_arcsec=round(float(d1), 2), test2_pos_resid_arcsec=round(float(np.hypot(*best.fun)), 3), test2_delta_fit=round(float(dfit), 3),
                         test2_rate_err="%.3f,%.3f" % (e_[0] - h["rE"], n_[0] - h["rN"]), n_exp_f062=ncov["f062"], n_exp_f158=ncov["f158"], covered=cov, status="OK"))
o = pd.DataFrame(rows); o.to_csv(out + "/family_control.csv", index=False); pd.set_option("display.width", 280); print(o.to_string(index=False))
if chain and names[0] in Hall:
    H = Hall[names[0]]; h3 = H["E3"]; cid = "ctrl" + re.sub("[^0-9A-Za-z]", "", names[0]); py = sys.executable; here = os.path.dirname(os.path.abspath(__file__)); SIG = 0.055
    n3, c3 = covered(h3["ra"], h3["dec"], "E3"); print("\nTest 4 (chain) on %s: 12-08 true position %.5f %.5f, rate %.3f %.3f; inside 12-08 footprints: %s %s" % (names[0], h3["ra"], h3["dec"], h3["rE"], h3["rN"], c3, n3))
    cmd = [py, here + "/28_ct1_family.py", "cosmos1049", cid, "E3", "--obs"] + ["%.8f" % v for v in (h3["ra"], h3["dec"], T["E3"][0].mjd, h3["rE"] + SIG, h3["rN"] - SIG, SIG, SIG)]
    r = subprocess.run(cmd, capture_output=True, text=True); print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("epoch", cid, "grid"))))
    fam = pd.read_csv("%s/family_%s_by_distance.csv" % (out, cid)); res = []
    for ep in ("E2", "E1"):
        h = H[ep]; cmd = [py, here + "/29_ct1_search.py", "cosmos1049", cid, ep, "--synthetic"] + ["%.8f" % v for v in (h["ra"], h["dec"], T[ep][0].mjd, h["rE"], h["rN"])]
        r = subprocess.run(cmd, capture_output=True, text=True); S = pd.read_csv("%s/search_%s_%s_synthetic_summary.csv" % (out, cid, ep)); S = S[S.selection.str.startswith("all")].copy(); S["epoch"] = ep; S["object"] = names[0]
        K = pd.read_csv("%s/search_%s_%s_synthetic_tracklets.csv" % (out, cid, ep)); K = K[K.case == "real"]
        for c in ("dpos", "dE", "dN", "delta", "k12E", "k12N", "a", "e", "inc"): S[c] = K[c].iloc[0] if len(K) and c in K else np.nan
        S.loc[S.case != "real", ["dpos", "dE", "dN", "delta", "k12E", "k12N", "a", "e", "inc"]] = np.nan; S["true_delta"] = h["delta"]; S["true_position_covered"] = covered(h["ra"], h["dec"], ep)[1]; res.append(S)
        f = fam[(fam.epoch == ep) & (fam.delta_lo <= h["delta"]) & (fam.delta_hi > h["delta"])]
        if len(f): print("   %s: family at the true distance bin: covered fraction %.3f" % (ep, f.covered_frac.iloc[0]))
    Rz = pd.concat(res, ignore_index=True).drop(columns=["selection", "n_tracklets"]); Rz.to_csv(out + "/family_control_chain.csv", index=False); print(Rz.round(4).to_string(index=False))
