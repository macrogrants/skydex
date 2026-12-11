"""Stages S3 (VVV baseline) and S4 (pixel confirmation) of cuts.json.
 s3: survivors.csv + s3_virac.csv -> select/s3_table.csv (all survivors with the S3 verdict) and select/s4_targets.csv;
     also writes known_targets.csv (known events with predicted change > 0.1 mag, and S00200) for the pixel stage.
 s4: forced/<id>_epoch.csv -> select/s4_table.csv and final.csv (survivors of S4).
     Pixel change of a date pair = -2.5 log10 of the ratio of epoch fluxes; 0.2" aperture for pairs among E2, E3, E5
     (least dilution by neighbours), 0.4" for pairs with the smeared E1."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
BRIGHT = os.environ.get("BULGE2_CHANNEL", "") == "bright"      # amendment 3 channel (not blind)
SEL = os.path.join(WORK, "select_bright" if BRIGHT else "select"); FOR = os.path.join(WORK, "forced")


def s3():
    S = pd.read_csv(os.path.join(SEL, "survivors.csv")); V = pd.read_csv(os.path.join(SEL, "s3_virac.csv"))
    T = S.merge(V, on=["tile", "idx"], how="left")
    ex = T[["exc_E2", "exc_E3", "exc_E5"]].values
    with np.errstate(all="ignore"):
        T["exc_min"] = np.nanmin(ex, 1); T["exc_max"] = np.nanmax(ex, 1)
    thr = np.maximum(0.20, 3 * T.sigma_cal)
    T["quiet"] = T.quiet_ratio <= 2.0
    # the smeared 09-15/16 date counts for the brightening test only beyond 0.45 mag (3 x its ~0.15 mag single-measurement
    # scatter) and is not used for the 'never fainter' test
    T["bright_exc"] = (T.exc_min <= -thr) | (T.exc_E1 <= -np.maximum(thr, 0.45))
    T["not_faint"] = T.exc_max <= 3 * T.sigma_cal
    m = T.virac == "match"
    T["S3"] = np.where(T.known_var, "known variable",
               np.where(m & T.cal_off.isna(), "VVV match, no calibration",
               np.where(m & T.quiet & T.bright_exc & T.not_faint, "pass",
               np.where(m & ~T.quiet, "VVV variable",
               np.where(m & ~T.bright_exc, "not above VVV baseline",
               np.where(m, "fainter than VVV baseline at a Roman date",
               np.where(T.virac == "FAILED", "VVV query failed", np.where(T.tier == "T1", "no baseline (T1 kept)", "no baseline (T2 dropped)"))))))))
    T.to_csv(os.path.join(SEL, "s3_table.csv"), index=False)
    print(pd.crosstab([T.cls, T.tier], T.S3).to_string())
    keep = T[T.S3.isin(["pass", "no baseline (T1 kept)", "VVV match, no calibration", "VVV query failed"])]
    keep[["id", "ra", "dec", "tile", "idx", "cls", "tier", "S3"]].to_csv(os.path.join(SEL, "s4_targets.csv"), index=False)
    print("to pixel stage:", len(keep))
    K = pd.read_csv(os.path.join(WORK, "known_events.csv")); K = K[np.abs(K.pred_dm_max) > 0.1].drop_duplicates("group")
    kt = pd.DataFrame(dict(id=K.name.str.replace("-2026-BLG-", "26_"), ra=K.ra, dec=K.dec))
    kt = pd.concat([kt, pd.DataFrame([dict(id="S00200", ra=266.753121, dec=-28.903165)])], ignore_index=True)
    if not BRIGHT:
        kt.to_csv(os.path.join(WORK, "known_targets.csv"), index=False); print("known-event pixel targets:", len(kt))


def pixdm(E, filt, e1, e2):
    ap = "04" if "E1" in (e1, e2) else "02"
    a = E[(E.filt == filt) & (E.ep == e1)]; b = E[(E.filt == filt) & (E.ep == e2)]
    if not len(a) or not len(b):
        return np.nan, np.nan
    fa, fb, ea, eb = a["f" + ap].iloc[0], b["f" + ap].iloc[0], a["e" + ap].iloc[0], b["e" + ap].iloc[0]
    if not (np.isfinite(fa) and np.isfinite(fb)) or fa <= 0 or fb <= 0:
        return np.nan, np.nan
    return -2.5 * np.log10(fb / fa), 1.0857 * np.hypot(ea / fa, eb / fb)


def s4():
    T = pd.read_csv(os.path.join(SEL, "s3_table.csv")); G = pd.read_csv(os.path.join(SEL, "s4_targets.csv"))
    T = T[T.id.isin(G.id)].copy(); rows = []
    for t in T.itertuples():
        p = os.path.join(FOR, f"{t.id}_epoch.csv"); r = dict(id=t.id)
        if not os.path.exists(p):
            r["S4"] = "no pixel data"; rows.append(r); continue
        E = pd.read_csv(p); ok = []
        if "A" in t.cls:
            d, e = pixdm(E, "F213", "E3", "E5"); d2, e2 = pixdm(E, "F184", "E3", "E5")
            r.update(pix_F213_E3E5=d, pix_F213_E3E5_err=e, pix_F184_E3E5=d2, pix_F184_E3E5_err=e2, cat_F213_E3E5=t.D213, cat_F184_E3E5=t.D184)
            ok.append(np.sign(d) == np.sign(t.D213) and abs(d) >= 0.5 * abs(t.D213) and np.sign(d2) == np.sign(t.D184) and abs(d2) >= 0.5 * abs(t.D184))
        if "B" in t.cls:
            da, ea = pixdm(E, "F213", "E2", "E3"); db, eb = pixdm(E, "F213", "E2", "E5")
            ca = t.r_F213_E3 - t.r_F213_E2; cb = t.r_F213_E5 - t.r_F213_E2
            r.update(pix_F213_E2E3=da, pix_F213_E2E3_err=ea, pix_F213_E2E5=db, pix_F213_E2E5_err=eb, cat_F213_E2E3=ca, cat_F213_E2E5=cb)
            ok.append(np.sign(da) == np.sign(ca) and abs(da) >= 0.5 * abs(ca) and np.sign(db) == np.sign(cb) and abs(db) >= 0.5 * abs(cb))
        if "C" in t.cls:
            d, e = pixdm(E, "F146", "E1", "E2"); d2, e2 = pixdm(E, "F213", "E1", "E2")
            r.update(pix_F146_E1E2=d, pix_F146_E1E2_err=e, pix_F213_E1E2=d2, pix_F213_E1E2_err=e2, cat_F146_E1E2=t.D146)
            ok.append(np.sign(d) == np.sign(t.D146) and abs(d) >= 0.5 * abs(t.D146))
        r["S4"] = "pass" if any(ok) else "fail"
        rows.append(r)
    R = T.merge(pd.DataFrame(rows), on="id", how="left"); R.to_csv(os.path.join(SEL, "s4_table.csv"), index=False)
    print(pd.crosstab([R.cls, R.tier], R.S4).to_string())
    F = R[R.S4 == "pass"]; F.to_csv(os.path.join(WORK, "final_bright.csv" if BRIGHT else "final.csv"), index=False); print("final list:", len(F))


if __name__ == "__main__":
    {"s3": s3, "s4": s4}[sys.argv[1]]()
