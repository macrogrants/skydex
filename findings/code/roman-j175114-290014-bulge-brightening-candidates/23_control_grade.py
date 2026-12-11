"""Pixel stage (S4) for the control stars and for catalogued variables that pass the baseline stage (22_controls.py),
with the rule of 15_s3s4.py adapted to what each control asks of the catalogue:
  real pairing (catalogued variables)   as 15_s3s4.py
  class A inverted                      F213 change 10-08 -> 10-19 confirmed (same sign, >= 50%), and the F184 pixel
                                        change confirmed with the OPPOSITE sign (the control asked for opposite changes)
  class A split-date                    change between the even and odd exposures of 10-07/08 (time order among the
                                        exposures that cover the star) confirmed in F213 and F184
  class C inverted                      F146 change 09-15 -> 09-29/30 confirmed (as for the real class C)
Forced photometry in work/bulge2/forced_ctrl (FORCED_FAST=1, as the real list).  Output: control/ctrl_s4.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
CT = os.path.join(WORK, "control"); FOR = os.path.join(WORK, "forced_ctrl")
S34 = importlib.import_module("15_s3s4")


def halves(X, filt):
    g = X[(X.filt == filt) & (X.ep == "E3")].sort_values("mjd")
    if len(g) < 2:
        return np.nan
    rk = np.unique(g.mjd.values, return_inverse=True)[1]; a = g.f02.values[rk % 2 == 0]; b = g.f02.values[rk % 2 == 1]
    if not len(a) or not len(b) or np.nanmean(a) <= 0 or np.nanmean(b) <= 0:
        return np.nan
    return -2.5 * np.log10(np.nanmean(b) / np.nanmean(a))


def conf(d, D):
    return bool(np.isfinite(d) and np.isfinite(D) and np.sign(d) == np.sign(D) and abs(d) >= 0.5 * abs(D))


if __name__ == "__main__":
    C = pd.read_csv(os.path.join(CT, "ctrl_s3.csv"), low_memory=False); T = pd.read_csv(os.path.join(CT, "ctrl_s4_targets.csv"))
    C = C[C.id.isin(T.id)].drop_duplicates("id"); R = pd.read_csv(os.path.join(CT, "real_s3_recomputed.csv"), low_memory=False)
    K = R[R.id.isin(pd.read_csv(os.path.join(CT, "knownvar_targets.csv")).id)].assign(mode="known variable")
    rows = []
    for t in pd.concat([C, K], ignore_index=True).itertuples():
        pe = os.path.join(FOR, f"{t.id}_epoch.csv"); r = dict(id=t.id, mode=t.mode, cls=t.cls, tier=t.tier, channel=t.channel, S3=t.S3, S3_ignoring_catalogue=t.S3_ignoring_catalogue)
        if not os.path.exists(pe):
            r["S4"] = "no pixel data"; rows.append(r); continue
        E = pd.read_csv(pe); X = pd.read_csv(os.path.join(FOR, f"{t.id}_exp.csv")); ok = []
        if t.mode == "split":
            d, d2 = halves(X, "F213"), halves(X, "F184"); r.update(pix_F213=d, pix_F184=d2, cat_F213=t.D213, cat_F184=t.D184); ok.append(conf(d, t.D213) and conf(d2, t.D184))
        elif t.mode == "inv" and t.cls == "A":
            d, _ = S34.pixdm(E, "F213", "E3", "E5"); d2, _ = S34.pixdm(E, "F184", "E3", "E5")
            r.update(pix_F213=d, pix_F184=d2, cat_F213=t.D213, cat_F184_real_sign=-t.D184); ok.append(conf(d, t.D213) and conf(-d2, t.D184))
        elif t.cls == "C":
            d, _ = S34.pixdm(E, "F146", "E1", "E2"); r.update(pix_F146=d, cat_F146=t.D146); ok.append(conf(d, t.D146))
        else:                                               # catalogued variables: the real rule
            if "A" in t.cls:
                d, _ = S34.pixdm(E, "F213", "E3", "E5"); d2, _ = S34.pixdm(E, "F184", "E3", "E5"); r.update(pix_F213=d, pix_F184=d2, cat_F213=t.D213, cat_F184=t.D184); ok.append(conf(d, t.D213) and conf(d2, t.D184))
            if "B" in t.cls:
                da, _ = S34.pixdm(E, "F213", "E2", "E3"); db, _ = S34.pixdm(E, "F213", "E2", "E5"); ca = t.r_F213_E3 - t.r_F213_E2; cb = t.r_F213_E5 - t.r_F213_E2
                r.update(pix_F213_E2E3=da, pix_F213_E2E5=db, cat_F213_E2E3=ca, cat_F213_E2E5=cb); ok.append(conf(da, ca) and conf(db, cb))
        r["S4"] = "pass" if any(ok) else "fail"
        with np.errstate(all="ignore"):
            r["peak_excess"] = -np.nanmin([t.exc_E2, t.exc_E3, t.exc_E5]); r["sigma_cal"] = t.sigma_cal
        r["amp_large"] = bool(r["peak_excess"] >= 0.4 and r["peak_excess"] >= 4 * t.sigma_cal) if np.isfinite(r["peak_excess"]) else False
        r["sourceid"] = t.sourceid; r["ra"] = t.ra; r["dec"] = t.dec; r["tile"] = t.tile; r["idx"] = t.idx; r["known_var"] = t.known_var
        rows.append(r)
    O = pd.DataFrame(rows); O.to_csv(os.path.join(CT, "ctrl_s4.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(O.drop(columns=["sourceid", "ra", "dec", "tile", "idx"]).round(3).to_string(index=False))
    print(pd.crosstab([O["mode"], O.cls, O.S3], O.S4).to_string())
