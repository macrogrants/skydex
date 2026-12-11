"""Vetting of the two-epoch selection (cuts E1-E3 of 11_twoepoch_select.py).
POST-HOC steps, defined after looking at the selected sources (they are NOT part of the pre-registered cuts):
  V1  night-2 photometric stability: rms of the star's 35 night-2 magnitudes < 3 x the median rms at its magnitude, and
      the two halves of night 2 agree to better than 0.3 |dm|.  (Reason: the median night-2 rms of the E3-selected
      sources was ~10 x that of the whole sample, i.e. most of them are stars with unstable aperture photometry.)
  V2  other-band test with the F087 and F213 catalogs of the same two dates (local differential photometry,
      12_multiband.py): 'confirmed' if the change has the same sign and at least half the F146 size in >= 1 other band and
      is not contradicted (opposite sign beyond 3 sigma of the control-star scatter) in the other.
Cross-match (0.5") with the locally stored VSX and VIVACE tables and (2") with the OGLE-EWS / KMTNet 2026 alert lists.
Output: work/bulge/twoepoch/vetted.csv (all E3-selected sources with vetting columns) and a printed summary."""
import os, sys, glob, importlib, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
K = importlib.import_module("09_known")
X = importlib.import_module("14_xmatch")
OUT = os.path.join(WORK, "twoepoch")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50)
C = pd.read_csv(os.path.join(OUT, "candidates.csv"))
A = pd.read_parquet(os.path.join(OUT, "selected_all.parquet"), columns=["m2_aper04", "rms2", "ra", "dec"])
T = pd.read_csv(os.path.join(OUT, "multiband_targets.csv"))
C = C.merge(T[T.kind == "selected"][["id", "field", "det2", "i2"]], on=["field", "det2", "i2"], how="left")
A["mb2"] = np.floor(A.m2_aper04 / 0.5) * 0.5
med = A.groupby("mb2").rms2.median()
C["rms2_med"] = (np.floor(C.m2_aper04 / 0.5) * 0.5).map(med)
C["d2"] = (C.m2a - C.m2b).abs(); C["adm"] = C.dm_aper04.abs()
C["V1"] = (C.rms2 < 3 * C.rms2_med) & (C.d2 < 0.3 * C.adm)
print("fraction of ALL two-epoch sample stars passing the rms part of V1: %.3f" % (A.rms2 < 3 * A.mb2.map(med)).mean())


def counts(m, lab):
    print(f"{lab}: {int(m.sum())}  (brighter on night 2: {int((m & (C.dm_aper04 > 0)).sum())}, fainter: {int((m & (C.dm_aper04 < 0)).sum())})")


counts(np.ones(len(C), bool), "E3 selected")
counts(C.V1, "V1 night-2 stable (post hoc)")

# ---- known variables / alerts
V = K.vsx(); VV = K.vivace(); AL = X.alerts()
for name, Tb, col in (("vsx", V, "Type"), ("vivace", VV, "Class")):
    m, j = K.match(C.ra.values, C.dec.values, Tb.ra.values, Tb.dec.values, r=0.5 / 3600)
    jj = np.minimum(j, len(Tb) - 1)
    C[name] = np.where(m, (Tb.Name if name == "vsx" else "VIVACE " + Tb.VIVACE.astype(str)).values[jj] + " [" + Tb[col].values[jj] + "] P=" + Tb.Period.round(4).astype(str).values[jj], "")
    ma, _ = K.match(A.ra.values, A.dec.values, Tb.ra.values, Tb.dec.values, r=0.5 / 3600)
    print(f"{name}: catalogued fraction among E3 selected {m.mean():.3f}, among V1 {m[C.V1].mean():.3f}, among all sample stars {ma.mean():.4f}")
m, j = K.match(C.ra.values, C.dec.values, AL.ra.values, AL.dec.values, r=2.0 / 3600)
C["alert2026"] = np.where(m, AL.name.values[np.minimum(j, len(AL) - 1)], "")
C["known"] = (C.vsx != "") | (C.vivace != "") | (C.alert2026 != "")
print("E3-selected sources within 2\" of a 2026 OGLE/KMTNet alert:", C.alert2026[C.alert2026 != ""].tolist())

# ---- other bands
T1, T2 = 61305.0, 61320.0
sumrows = {}
for filt in ("F087", "F213"):
    p = os.path.join(OUT, f"multiband_{filt}.csv")
    if not os.path.exists(p):
        print(filt, "multiband file missing: other-band test NOT done for this filter"); continue
    D = pd.read_csv(p)
    D = D[D.matched & np.isfinite(D.mag) & (D.ncomp >= 8) & (D.zp_scatter < 0.15)]
    D["ep"] = np.where(D.mjd < T1, "n1", np.where(D.mjd < T2, "n2", np.where(D.mjd < 61325, "oct08", "oct19")))
    g = D.groupby(["id", "ep"]).mag.agg(["median", "size"]).unstack()
    res = pd.DataFrame(index=g.index)
    for ep in ("n1", "n2", "oct08", "oct19"):
        if ("median", ep) in g:
            res["m_" + ep] = g[("median", ep)]; res["n_" + ep] = g[("size", ep)].fillna(0)
    res[f"dm_{filt}"] = res.m_n1 - res.m_n2          # > 0 = brighter on night 2, same convention as F146
    if "m_oct08" in res:
        res[f"dm_{filt}_oct08"] = res.m_n2 - res.m_oct08     # > 0 = brighter on Oct 8 than on night 2
        res[f"dm_{filt}_oct19"] = res.m_n2 - res.m_oct19
    ctl = res[res.index.str.startswith("C")][f"dm_{filt}"].dropna()
    s = 1.4826 * np.median(np.abs(ctl - np.median(ctl)))
    print(f"{filt}: control stars with both dates measured: {len(ctl)}; robust sigma of their dm = {s:.3f} mag, 95th pct |dm| = {np.percentile(np.abs(ctl), 95):.3f}")
    sumrows[filt] = s
    keep = [c for c in res.columns if c.startswith("dm_")]
    C = C.merge(res[keep], left_on="id", right_index=True, how="left")
    # control for the confirmation rate: correlation of F146 dm with other-band dm for selected, and the same test on controls
    tc = T[T.kind != "selected"].merge(res[[f"dm_{filt}"]], left_on="id", right_index=True, how="left")
    sumrows[filt + "_ctl_big"] = float((tc[f"dm_{filt}"].abs() >= 0.125).mean())
conf = np.zeros(len(C), bool); contra = np.zeros(len(C), bool); nband = np.zeros(len(C), int)
for filt in ("F087", "F213"):
    c = f"dm_{filt}"
    if c in C:
        ok = np.isfinite(C[c]); nband += ok
        conf |= ok & (np.sign(C[c]) == np.sign(C.dm_aper04)) & (C[c].abs() >= 0.5 * C.adm)
        contra |= ok & (np.sign(C[c]) != np.sign(C.dm_aper04)) & (C[c].abs() > 3 * sumrows[filt])
C["nband"] = nband; C["V2_confirm"] = conf & ~contra; C["V2_contra"] = contra
counts(C.V1 & (C.nband > 0), "V1 and measured on both dates in >= 1 other band")
counts(C.V1 & C.V2_confirm, "V1 + V2 (same-sign change >= half the F146 size in another band)")
counts(~C.V1 & (C.nband > 0), "for comparison, NOT V1 but measured in another band")
counts(~C.V1 & C.V2_confirm, "for comparison, NOT V1 and V2-confirmed")
for filt in ("F087", "F213"):
    if filt + "_ctl_big" in sumrows:
        print(f"{filt}: fraction of control stars with |dm_{filt}| >= 0.125 (half of the smallest selected F146 change): {sumrows[filt + '_ctl_big']:.3f}")
F = C.V1 & C.V2_confirm
counts(F & ~C.known, "V1 + V2, not in VSX / VIVACE / 2026 alert lists")
for thr in (0.25, 0.5, 0.75, 1.0):
    counts(F & (C.adm >= thr), f"V1 + V2 with |dm| >= {thr}")
C["tier"] = np.where(F, "A: stable + other-band confirmed", np.where(C.V1 & (C.nband == 0), "B: stable, no other-band measurement", np.where(C.V1, "C: stable, not confirmed in other band", "D: night-2 unstable")))
C = C.sort_values(["tier", "adm"], ascending=[True, False])
C.to_csv(os.path.join(OUT, "vetted.csv"), index=False)
cols = ["id", "field", "det2", "i2", "ra", "dec", "m2_aper04", "dm_aper04", "sig_dm", "z", "n1exp", "nok_aper04", "rms2", "R1d"] + [c for c in C.columns if c.startswith("dm_F")] + ["vsx", "vivace", "alert2026"]
print("\nTier A (sorted by |dm|), first 60:")
C = C.reset_index(drop=True); F = C.V1 & C.V2_confirm
print(C[F][cols].head(60).round(3).to_string(index=False))
print("\ntier counts:", C.tier.value_counts().to_dict())

# follow-up lists: all Tier A (October bands); Tier A, uncatalogued, |dm| >= 0.4 (pixel check and catalogue cross-match)
C[F][["id", "ra", "dec"]].to_csv(os.path.join(OUT, "tierA_targets.csv"), index=False)
top = C[F & ~C.known & (C.adm >= 0.4)]
top[["id", "field", "det1", "i1", "det2", "i2", "dm_aper04"]].to_csv(os.path.join(OUT, "pixel2_in.csv"), index=False)
os.makedirs(os.path.join(WORK, "xmatch"), exist_ok=True)
top[["id", "ra", "dec"]].to_csv(os.path.join(WORK, "xmatch", "twoepoch_in.csv"), index=False)
print("follow-up lists: Tier A", int(F.sum()), "; uncatalogued with |dm| >= 0.4:", len(top))
