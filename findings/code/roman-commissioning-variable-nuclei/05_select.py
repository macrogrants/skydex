"""Apply the frozen selection rules (work/tde/RULES_*.json) to the pair table of a field; real and control comparisons alike.
usage: 05_select.py <field> <rules.json> [--tag name]
Per (object, filter, epoch pair) row the cuts are, in order:
  S0 not inside the bright-star mask of 01b_gaia.py
  S1 |z| >= zmin                      significance of the 0.3-arcsec nuclear flux change (noise model of 04_diff.py)
  S2 |frac| >= fracmin                change relative to the fainter state (stays above the flat-field / PSF floor)
  S3 gap >= gapmin                    every measurement of one epoch on the same side of every measurement of the other
  S4 rng_a, rng_b <= rngmax           each epoch internally consistent (no single discrepant exposure)
  S5 qlo <= D02/D04 <= qhi and D06/D04 <= q6hi   the change is concentrated like a point source at the object's position
  S6 if either epoch has all its measurements on one pixel set: every measurement free of suspect pixels
  S7 no change of |z| >= zdisp and of at least fdisp x the nuclear change in either aperture displaced by 0.6 arcsec (real comparisons only;
     the scramble and split controls have no displaced measurement and pass S7 by construction)
Object level (same epoch pair):
  tier 1: S1-S7 in two filters with the same sign
  tier 2: S1-S7 in one filter with |z| >= z2min, and the other filter (if measured with n >= 2 at both epochs) not changing the other way at |z| >= 3
Output: work/tde/<field>/cand[_tag].csv (one row per object and epoch pair that reaches tier 1 or 2, kind = real/scramble/split),
        cutflow[_tag].csv (counts after each cut for each kind), rows[_tag].parquet (every row with |z| >= 3 or passing, with its cut quantities)."""
import sys, argparse, tdelib as L
from tdelib import np, pd, os, json
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("rules"); ap.add_argument("--tag", default=""); a = ap.parse_args()
OUT = L.field_dir(a.field); sfx = "_" + a.tag if a.tag else ""; C = json.load(open(a.rules))
R = pd.read_parquet(OUT + "/pairs%s.parquet" % sfx)
if "masked" not in R.columns: R["masked"] = False
# displaced-aperture measurements of the same object, filter and epoch pair (kinds disp_d1, disp_d2) become columns of the real rows
key4 = ["oid", "filt", "ea", "eb"]
for t in ("d1", "d2"):
    d = R[R.kind == "disp_" + t][key4 + ["z", "D03"]].rename(columns={"z": "z_" + t, "D03": "D03_" + t}); d["kind"] = "real"
    R = R.merge(d, on=key4 + ["kind"], how="left") if len(d) else R.assign(**{"z_" + t: np.nan, "D03_" + t: np.nan})
R = R[~R.kind.str.startswith("disp_")].reset_index(drop=True)
R["dispveto"] = False
for t in ("d1", "d2"): R["dispveto"] |= (R["z_" + t].abs() >= C["zdisp"]) & (R["D03_" + t].abs() >= C["fdisp"] * R.D03.abs())
R["q24"] = R.D02 / R.D04; R["q64"] = R.D06 / R.D04
R["onepix"] = (R.npixset_a == 1) | (R.npixset_b == 1); R["allclean"] = (R.ncl_a == R.n_a) & (R.ncl_b == R.n_b)
cuts = [("S0 not star-masked", ~R.masked.fillna(False).astype(bool)), ("S1", R.z.abs() >= C["zmin"]), ("S2", R.frac.abs() >= C["fracmin"]), ("S3", R.gap >= C["gapmin"]), ("S4", (R.rng_a <= C["rngmax"]) & (R.rng_b <= C["rngmax"])),
        ("S5", (R.q24 >= C["qlo"]) & (R.q24 <= C["qhi"]) & (R.q64 <= C["q6hi"])), ("S6", ~R.onepix | R.allclean), ("S7", ~R.dispveto)]
ok = np.ones(len(R), bool); flow = [R.groupby("kind").size().rename("all")]
for nm, m in cuts: ok &= m.values; flow.append(R[ok].groupby("kind").size().rename(nm))
R["passed"] = ok; R["sgn"] = np.sign(R.D03)
R[R["passed"] | (R.z.abs() >= 3)][["kind", "oid", "filt", "ea", "eb", "z", "D03", "sD", "frac", "gap", "rng_a", "rng_b", "q24", "q64", "z_d1", "z_d2", "D03_d1", "D03_d2", "dispveto", "passed", "m03_a", "m03_b", "masked", "ext", "m04"]].to_parquet(OUT + "/rows%s.parquet" % sfx, index=False)
key = ["kind", "oid", "ea", "eb"]
g = R.groupby(key)
# other-filter information for every row
rows = []
for k, q in R[R["passed"]].groupby(key):
    allf = g.get_group(k); best = q.loc[q.z.abs().idxmax()]
    same = q[q.sgn == best.sgn]; others = allf[allf.filt != best.filt]
    opp = bool(((others.sgn == -best.sgn) & (others.z.abs() >= 3)).any())
    tier = 1 if same.filt.nunique() >= 2 else (2 if (abs(best.z) >= C["z2min"] and not opp) else 3)
    d = dict(zip(key, k)); d.update(tier=tier, sign=int(best.sgn), nfilt_pass=int(same.filt.nunique()), best_filt=best.filt, opp=opp, ext=best.ext, m04=best.m04, conc=best.conc)
    for r in allf.itertuples():
        d.update({"z_" + r.filt: r.z, "D03_" + r.filt: r.D03, "frac_" + r.filt: r.frac, "gap_" + r.filt: r.gap, "q24_" + r.filt: r.q24, "q64_" + r.filt: r.q64, "n_" + r.filt: "%d/%d" % (r.n_a, r.n_b),
                  "Fa_" + r.filt: r.m03_a, "Fb_" + r.filt: r.m03_b, "sD_" + r.filt: r.sD, "zd1_" + r.filt: r.z_d1, "zd2_" + r.filt: r.z_d2, "pass_" + r.filt: bool(r.passed)})
    rows.append(d)
Cn = pd.DataFrame(rows)
if len(Cn):
    S = pd.read_parquet(OUT + "/sample.parquet").set_index("oid"); Cn["ra"] = S.ra.reindex(Cn.oid).values; Cn["dec"] = S.dec.reindex(Cn.oid).values; Cn["fwhm"] = S.fwhm.reindex(Cn.oid).values
    Cn["galaxy"] = Cn.ext > 0.5
    for t in (1, 2, 3): flow.append(Cn[Cn.tier == t].groupby("kind").size().rename("objects tier %d" % t))
    for t in (1, 2): flow.append(Cn[(Cn.tier == t) & Cn.galaxy].groupby("kind").size().rename("objects tier %d, extended" % t))
    for t in (1, 2):
        for sg in (1, -1): flow.append(Cn[(Cn.tier == t) & Cn.galaxy & (Cn.sign == sg)].groupby("kind").size().rename("objects tier %d, extended, %s" % (t, "brightening" if sg > 0 else "fading")))
Fl = pd.concat(flow, axis=1).T.fillna(0).astype(int); Fl.to_csv(OUT + "/cutflow%s.csv" % sfx)
Cn[Cn.tier <= 2].to_csv(OUT + "/cand%s.csv" % sfx, index=False) if len(Cn) else open(OUT + "/cand%s.csv" % sfx, "w").write("")
print(a.field, a.tag); print(Fl.to_string())
