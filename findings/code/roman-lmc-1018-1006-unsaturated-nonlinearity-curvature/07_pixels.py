import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, "code/muse_lmcnonlin")
"""Pixel-level second way. Frozen RULES: seeded subset, 1018 F146 E2, <=2/detector,
mag_unit<17.5 headline units. L2 _cal via copied calio.py (provenance in file)."""
import json
import numpy as np, pandas as pd
import calio

W = "work/muse_lmcnonlin"
U = pd.read_parquet(f"{W}/units_fit.parquet")
# Amendment A3 (2026-12-14, counts only, before any pixel read): the frozen
# mag_unit<17.5 threshold yields ZERO headline units because the brightest
# unsaturated 1018 F146 units sit at mag_unit ~17.6 (saturation boundary);
# threshold raised to <19.0 to select the brightest unsaturated units.
cand = U[U["meas"] & (U["prog"] == "1018") & (U["filt"] == "F146") & (U["epoch"] == "E2") & (U["mag_unit"] < 19.0)].copy()
rng = np.random.default_rng(20261214)
cand["r"] = rng.random(len(cand))
cand = cand.sort_values("r")
sel = []
for det, g in cand.groupby("det"): sel.append(g.head(2))
S = pd.concat(sel).sort_values(["det", "mag_unit"]) if sel else cand.iloc[0:0]
print("pixel subset units:", len(S), "dets:", sorted(S["det"].unique().tolist()), flush=True)
rows = []
for _, u in S.iterrows():
    det = int(u["det"]); exp = str(u["best_exp"])
    key = f"roman/public/1018/L2/{exp}_wfi{det:02d}_f146_cal.asdf"
    rec = {"src": int(u["src"]), "det": det, "exp": exp, "mag_unit": float(u["mag_unit"]),
           "mag_pred": float(u["mag_pred"]), "logR": float(u["logR"]),
           "sat_frac_cat": float(u["sat_frac"]), "nonlin_frac_cat": float(u["nonlin_frac"]),
           "best_x": float(u["best_x"]), "best_y": float(u["best_y"]), "best_mag": float(u["best_mag"]),
           "key": key, "err": ""}
    try:
        arr, meta = calio.read_cal(key, names=("data", "dq"))
        data = arr["data"].astype(float) * meta["njy_per_pix"]
        dq = arr["dq"]
        sky = float(np.nanmedian(data[::4, ::4][np.isfinite(data[::4, ::4])]))
        cx = int(round(u["best_x"])); cy = int(round(u["best_y"]))
        H, Wd = data.shape
        y0, y1 = max(0, cy - 2), min(H, cy + 3); x0, x1 = max(0, cx - 2), min(Wd, cx + 3)
        stamp = data[y0:y1, x0:x1] - sky
        dstamp = dq[y0:y1, x0:x1]
        peak = float(np.nanmax(stamp)) if np.isfinite(stamp).any() else np.nan
        yy, xx = np.mgrid[max(0, cy - 8):min(H, cy + 9), max(0, cx - 8):min(Wd, cx + 9)]
        sub = data[yy.min():yy.max() + 1, xx.min():xx.max() + 1] - sky
        rr = np.sqrt((xx - float(u["best_x"])) ** 2 + (yy - float(u["best_y"])) ** 2)
        aper8 = float(np.nansum(np.where(np.isfinite(sub) & (rr <= 8.0), sub, 0.0)))
        Fcat = 10.0 ** ((31.4 - float(u["best_mag"])) / 2.5)
        rec.update({"sky_njy_pix": sky, "peak_njy_pix": peak,
                    "sat_dq_5x5": bool(((dstamp & 2) != 0).any()),
                    "nonlin_dq_5x5": bool(((dstamp & 65536) != 0).any()),
                    "aper8_njy": aper8, "aper8_over_psf": aper8 / Fcat if Fcat > 0 else np.nan})
        rec["pixel_pass"] = bool(np.isfinite(peak) and not rec["sat_dq_5x5"]
                                 and 0.7 <= rec["aper8_over_psf"] <= 1.4)
    except Exception as e:
        rec.update({"pixel_pass": False, "err": f"{type(e).__name__}: {e}"})
    rows.append(rec)
    print(rec.get("det"), round(rec.get("mag_unit", np.nan), 2), "peak", rec.get("peak_njy_pix"),
          "satdq", rec.get("sat_dq_5x5"), "pass", rec.get("pixel_pass"), rec.get("err", ""), flush=True)
P = pd.DataFrame(rows)
P.to_csv(f"{W}/pixel_subset.csv", index=False)
summ = {"n": int(len(P)), "n_pixel_pass": int(P["pixel_pass"].sum()) if len(P) else 0,
        "n_sat_dq": int(P["sat_dq_5x5"].sum()) if len(P) else 0,
        "n_nonlin_dq": int(P["nonlin_dq_5x5"].sum()) if len(P) else 0,
        "n_errors": int((P["err"] != "").sum()) if len(P) else 0}
with open(f"{W}/pixel_summary.json", "w") as fh: json.dump(summ, fh, indent=1)
print(summ); print("DONE 07_pixels")
