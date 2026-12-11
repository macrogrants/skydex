"""Joint orbit fit of the links found by 23_r141_mislink.py (rule (d), amendment R1): every link, real or false, whose
second-visit track is a survivor (its detections are stored) is fitted with 20_jointfit.py in a quick mode (heliocentric two-body,
Horizons observer positions, coarse grid plus one refinement, same error model and frame prior as the headline fit).
For a translated realisation the second-visit detections are moved by the realisation's vector; for the mirrored set they are
mirrored through the stare centre.
usage: 27_r141_mislink_fit.py -> work/movers/r141/mislink_joint_fits.csv, mislink_joint_fits.txt"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, glob, json, subprocess, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
OUT = mlib.W + "/r141"; FD = OUT + "/mislink_fits"; os.makedirs(FD, exist_ok=True); CFG = mlib.stares(); rows = []; L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
DETS = {s: pd.read_csv("%s/search/%s_S5_survivor_dets.csv" % (mlib.W, s)) for s in ("1020_1024_r141", "1020_1101_r141")}
def table(s1, sid1, s2, sid2, k, shE, shN):
    a = DETS[s1]; a = a[a.sid == sid1]; b = DETS[s2]; b = b[b.sid == sid2].copy(); c = CFG[s2]
    if k == -1: x, y = mlib.tan_project(b.ra_psf.values, b.dec_psf.values, c["ra0"], c["dec0"]); ra, dec = mlib.tan_deproject(-x, -y, c["ra0"], c["dec0"]); b["ra_psf"] = ra; b["dec_psf"] = dec
    elif k > 0: b["ra_psf"] = b.ra_psf + shE / 3600 / np.cos(np.radians(b.dec_psf)); b["dec_psf"] = b.dec_psf + shN / 3600
    d = pd.concat([a, b], ignore_index=True); return pd.DataFrame(dict(mjd_utc=d.mjd, ra=d.ra_psf, dec=d.dec_psf, sig_ra=d.sig, sig_dec=d.sig)).sort_values("mjd_utc")
files = sorted(glob.glob(OUT + "/mislink_1020_*_to_1020_*_n*.csv")); seen = set()
for f in files:
    s1, s2 = os.path.basename(f)[8:].split("_to_"); s2 = "_".join(s2.split("_")[:3]); K = pd.read_csv(f); K = K[K.sid2.notna() & (K.sid2 != "")]
    for r in K.itertuples():
        key = (r.sid1, r.sid2, int(r.realisation), os.path.basename(f).split("_n")[1][0])
        if (r.sid1, r.sid2, int(r.realisation)) in seen and int(r.realisation) == 0: continue
        seen.add((r.sid1, r.sid2, int(r.realisation))); tag = "ml_%s_%s_%d_%s" % (r.sid1[5:], r.sid2[5:], int(r.realisation), os.path.basename(f).split("_n")[1].split(".")[0].replace("_p0of1", ""))
        tf = "%s/%s.csv" % (FD, tag); table(s1, r.sid1, s2, r.sid2, int(r.realisation), r.shiftE, r.shiftN).to_csv(tf, index=False)
        if not os.path.exists("%s/fit_%s.json" % (FD, tag)):
            subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "20_jointfit.py"), tag, tf, "--obs", "horizons", "--frame-sys", "0.005", "--twobody", "--levels", "1", "--out", FD], stdout=subprocess.DEVNULL, check=False)
        if not os.path.exists("%s/fit_%s.json" % (FD, tag)): P("fit failed:", tag); continue
        j = json.load(open("%s/fit_%s.json" % (FD, tag))); vm = np.abs(np.array(j["visit_mean_resid"])).max()
        rows.append(dict(direction="%s->%s" % (s1[5:], s2[5:]), source=os.path.basename(f), realisation=int(r.realisation), sid1=r.sid1, sid2=r.sid2, n1=r.n1, n2=r.n2, link_chi2=round(r.chi2, 3), joint_chi2=round(j["chi2"], 2), dof=j["dof"], chi2_per_dof=round(j["chi2"] / j["dof"], 3),
                         max_visit_mean_resid_mas=round(vm * 1e3, 1), accepted_rule_c=bool(j["chi2"] <= 2 * j["dof"] and vm < 0.010), rho_au=round(j["best_bound_node"]["rho"], 2), inc=round(j["best_bound_node"]["inc"], 1)))
R = pd.DataFrame(rows); R.to_csv(OUT + "/mislink_joint_fits.csv", index=False); pd.set_option("display.width", 250)
P("joint fits (quick mode: two-body, coarse grid + 1 refinement) of every link whose second-visit track is a survivor"); P(R.to_string(index=False) if len(R) else "none")
if len(R):
    real = R[R.realisation == 0]; false = R[R.realisation != 0]
    P("real links: %d, accepted by rule (c) (chi2 <= 2 dof and visit means < 10 mas): %d" % (len(real), real.accepted_rule_c.sum()))
    P("false links (translated or mirrored) with a stored second-visit track: %d, accepted by rule (c): %d; smallest chi2/dof among them: %s" % (len(false), false.accepted_rule_c.sum(), "%.2f" % false.chi2_per_dof.min() if len(false) else "-"))
open(OUT + "/mislink_joint_fits.txt", "w").write("\n".join(L) + "\n")
# one summary file for the entry: the four control runs, then the joint fits
T = ["Mis-link control for the two-visit object in stare r141 (rule (d) with amendments R1 and R5). Second-date tracklets are translated by",
     "random vectors of 60 to 600 arcsec (seed 20261211) or mirrored through the stare centre, and the search's cross-visit link test",
     "(bound-orbit family of the first track; position within 1 arcsec and rate within 3 sigma) is applied to all pairs.", ""]
for f in sorted(glob.glob(OUT + "/mislink_1020_*_to_1020_*_n*.txt")): T += ["==== " + os.path.basename(f), open(f).read().rstrip(), ""]
T += ["==== joint fits"] + L
open(OUT + "/mislink_summary.txt", "w").write("\n".join(T) + "\n")
