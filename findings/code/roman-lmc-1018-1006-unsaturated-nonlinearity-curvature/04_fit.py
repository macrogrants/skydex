import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Wide unsaturated Gaia->Roman transform per (prog,filt) + logR. Frozen RULES
2026-12-14 (kepnonlin Amendment A5 lesson: no faint-slice truncation)."""
import json
import numpy as np, pandas as pd

W = "work/muse_lmcnonlin"
U = pd.read_parquet(f"{W}/units.parquet")
calib = {}; rows = []
U["mag_pred"] = np.nan; U["colour_ok"] = False
for (prog, filt), idx in U.groupby(["prog", "filt"]).groups.items():
    sub = U.loc[idx]
    m = ((sub["sat_frac"] == 0) & sub["mag_unit"].between(14, 22) &
         sub["G"].between(13, 21) & np.isfinite(sub["bp_rp"])).to_numpy()
    d = sub.loc[m]
    X = np.column_stack([np.ones(len(d)), d["G"].to_numpy() - 17.0,
                         d["bp_rp"].to_numpy() - 1.0, (d["bp_rp"].to_numpy() - 1.0) ** 2])
    y = d["mag_unit"].to_numpy(float)
    keep = np.ones(len(d), bool); coef = None
    for _ in range(3):
        coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        r = y - X @ coef
        mad = np.median(np.abs(r[keep] - np.median(r[keep])))
        sig = 1.4826 * mad if mad > 0 else np.std(r)
        keep = np.abs(r - np.median(r[keep])) <= 3 * sig
    inl = d.loc[keep]
    mad_fin = float(np.median(np.abs((y - X @ coef)[keep] - np.median((y - X @ coef)[keep]))))
    clo, chi = np.percentile(inl["bp_rp"], [1, 99])
    key = f"{prog}_{filt}"
    calib[key] = {"a": float(coef[0]), "b": float(coef[1]), "c": float(coef[2]), "d": float(coef[3]),
                  "n_fit_pool": int(len(d)), "n_inlier": int(keep.sum()),
                  "mad_mag": float(1.4826 * mad_fin), "bp_lo": float(clo), "bp_hi": float(chi)}
    rows.append({"prog": prog, "filt": filt, **calib[key]})
    Xa = np.column_stack([np.ones(len(sub)), sub["G"].to_numpy(float) - 17.0,
                          sub["bp_rp"].to_numpy(float) - 1.0, (sub["bp_rp"].to_numpy(float) - 1.0) ** 2])
    U.loc[idx, "mag_pred"] = Xa @ coef
    U.loc[idx, "colour_ok"] = ((sub["bp_rp"] >= clo) & (sub["bp_rp"] <= chi)).to_numpy()
    print(key, calib[key], flush=True)
# logR = log10(F_roman/F_pred); log10F = (31.4-mag)/2.5, so logR = (mag_pred-mag_unit)/2.5
U["logR"] = (U["mag_pred"] - U["mag_unit"]) / 2.5
U["meas"] = ((U["sat_frac"] == 0) & U["colour_ok"] & U["mag_pred"].between(15, 22)).to_numpy()
U.to_parquet(f"{W}/units_fit.parquet", index=False)
pd.DataFrame(rows).to_csv(f"{W}/calibration.csv", index=False)
with open(f"{W}/calib.json", "w") as fh: json.dump(calib, fh, indent=1)
print("units:", len(U), "headline:", int(U["meas"].sum()))
print(U.groupby(["prog", "filt", "epoch"])["meas"].sum().to_string())
print("DONE 04_fit")
