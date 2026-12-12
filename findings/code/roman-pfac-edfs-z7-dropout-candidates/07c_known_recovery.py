"""Known high-redshift objects in the Roman footprints: what the pixel photometry shows at their positions.
Input: work/highz/known/known_positions.csv and the stacks of tag 'known' (06_forced.py, 06b_stack.py).  Fluxes: r = 0.2 arcsec,
corrected with the point-source encircled-energy fraction.  COSMOS (program 1049) has F062 and F158 only, so this is not a test of the
full selection: it tests that a published z > 5.9 object that is bright enough is seen in F158 and is absent or weak in F062.
output: work/highz/known/known_recovery.csv and a summary by redshift flag."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, numpy as np, pandas as pd
EE = json.load(open("work/highz/ee_fractions.json")); K = pd.read_csv("work/highz/known/known_positions.csv", dtype={"prog": str})
S = pd.read_parquet("work/highz/phot/known_stack.parquet"); rows = []
for k in K.itertuples():
    r = dict(cid=k.cid, prog=k.prog, name=k.name, ra=k.ra, dec=k.dec, z=k.z, zflag=k.zflag, type=k.type, ref=k.ref)
    for suffix, cid in (("", k.cid), ("_blank", k.cid + "~b")):
        for s in S[S.cid == cid].itertuples():
            r["f_%s%s" % (s.filt, suffix)] = round(s.f2 / EE[s.filt][1], 1); r["e_%s%s" % (s.filt, suffix)] = round(s.e2 / EE[s.filt][1], 1)
    rows.append(r)
T = pd.DataFrame(rows)
for f in ("f062", "f158"):
    if "f_" + f in T: T["sn_" + f] = (T["f_" + f] / T["e_" + f]).round(2)
T["mag_f158"] = np.where(T.f_f158 > 0, 31.4 - 2.5 * np.log10(T.f_f158.clip(lower=1e-9)), np.nan).round(2)
with np.errstate(invalid="ignore", divide="ignore"):
    T["break_f062_f158"] = np.where(T.sn_f158 >= 5, -2.5 * np.log10(np.maximum(T.f_f062, 2 * T.e_f062) / T.f_f158), np.nan).round(2)
T.to_csv("work/highz/known/known_recovery.csv", index=False)
c = T[T.prog == "1049"]; m = c.sn_f158.notna()
print("COSMOS: positions", len(c), "| with F158 pixels", int(m.sum()), "| median 5-sigma F158 depth (EE-corrected) %.2f mag" % (31.4 - 2.5 * np.log10(5 * c.e_f158.median())))
print("blank companions: F158 S/N >= 5 in %d of %d" % (int(((c.f_f158_blank / c.e_f158_blank) >= 5).sum()), int(c.f_f158_blank.notna().sum())))
for nm, k in (("spectroscopic (flag S*)", c.zflag.astype(str).str.startswith("S")), ("photometric", ~c.zflag.astype(str).str.startswith("S"))):
    d = c[k & m]; det = d[d.sn_f158 >= 5]
    print(" ", nm, ": measured", len(d), "| F158 S/N >= 5:", len(det), "| of these F062 S/N < 2:", int((det.sn_f062 < 2).sum()), "| break >= 2.0 mag:", int((det.break_f062_f158 >= 2).sum()), "| break >= 1.0:", int((det.break_f062_f158 >= 1).sum()))
pd.set_option("display.width", 250)
print(T[(T.sn_f158 >= 5) | (T.prog != "1049")][["name", "prog", "z", "zflag", "type", "f_f062", "e_f062", "f_f158", "e_f158", "sn_f158", "mag_f158", "break_f062_f158"]].sort_values("sn_f158", ascending=False).head(45).to_string(index=False))
