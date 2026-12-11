"""Skydex cutouts and plot series for candidate T03 (program 1062) from products already on disk.
Inputs : work/transients/hltds1062/forced_T03/cut_T03.npz (61x61 px L2 cutouts saved by 06_forced.py),
         work/transients/hltds1062/exposures_labeled.csv, work/transients/wcs/1062/*_wcs.asdf,
         work/transients/hltds1062/forced_T03/summary_by_visit.csv
Outputs: skydex/t03/<filter>_<before|after_wfi01|after_wfi10>.webp (means of 2 or 4 exposures, north up, east left, 6.7 arcsec, 512x512,
         one linear stretch per filter), skydex/t03/plot_series.json (forced flux in nJy against wavelength, one series per visit),
         skydex/t03/photometry.csv
usage: 50_skydex_t03_assets.py   (run from the project root)"""
import json, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import asdf
from PIL import Image
from scipy.ndimage import map_coordinates
RA, DEC = 58.66332, -49.38262
out = "work/transients/hltds1062"; dst = "skydex/t03"
ex = pd.read_csv(out + "/exposures_labeled.csv", dtype={"prog": str}).set_index("exp")
z = np.load(out + "/forced_T03/cut_T03.npz", allow_pickle=True)
H = 30; PS = 0.11 / 3600
gy, gx = np.mgrid[-H:H + 1, -H:H + 1]
ras = RA - gx * PS / np.cos(np.radians(DEC)); decs = DEC + gy * PS; st = {}
for n in sorted({k.split("|")[0] for k in z.files}):
    exp = n.split("_wfi")[0]; filt = n.split("_")[-1]; det = n.split("_")[-2]
    w = asdf.open("work/transients/wcs/1062/%s_wcs.asdf" % n)["roman"]["wcs_l2"]
    px, py = w.invert(ras.ravel(), decs.ravel()); x0, y0 = np.round(z[n + "|xy"]).astype(int)
    img = z[n + "|data"].astype(float); img[~np.isfinite(img)] = np.nanmedian(img)
    res = map_coordinates(img, [np.asarray(py) - (y0 - H), np.asarray(px) - (x0 - H)], order=1, cval=np.nan).reshape(gx.shape)
    tag = "before" if ex.loc[exp, "epoch"] == "E1" else "after_" + det
    st.setdefault((filt, tag), []).append(res - np.nanmedian(res))
for f in ("f087", "f106", "f129", "f158"):
    sig = np.nanmedian([1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r))) for k in st if k[0] == f for r in st[k]]) / 1.6
    for (ff, tag), L in sorted(st.items()):
        if ff != f: continue
        m = np.nanmean(L, axis=0); g = np.flipud(np.nan_to_num(np.clip((m + 2 * sig) / (22 * sig), 0, 1)))
        Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB").save("%s/%s_%s.webp" % (dst, f, tag), "WEBP", quality=82, method=6)
        print(f, tag, len(L), "exposures")
v = pd.read_csv(out + "/forced_T03/summary_by_visit.csv")
lam = {"f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293, "f158": 1.577, "f184": 1.842}
v["wavelength_um"] = v.filt.map(lam); v["utc_mid"] = pd.to_datetime(v.mjd + 2400000.5, unit="D", origin="julian").dt.strftime("%Y-%m-%d %H:%M")
v["visit"] = v.epoch.map({"E1": "2026-09-29", "E2": "2026-10-11"}) + " visit " + v.half + " (WFI" + v.det.astype(str).str.zfill(2) + ")"
v = v.rename(columns={"flux": "flux_nJy", "err": "err_nJy", "n": "n_exposures"})
v[["visit", "utc_mid", "mjd", "filt", "wavelength_um", "det", "n_exposures", "n_touching_bad_pixel", "flux_nJy", "err_nJy", "ab", "ab_err"]].to_csv(dst + "/photometry.csv", index=False, float_format="%.4f")
col = {"2026-09-29 visit a (WFI01)": "#94a3b8", "2026-09-29 visit b (WFI01)": "#64748b", "2026-10-11 visit a (WFI01)": "#dc2626", "2026-10-11 visit b (WFI10)": "#ea580c"}
series = [{"label": k, "color": col[k], "style": "points", "points": [[r.wavelength_um, round(r.flux_nJy, 1), round(r.err_nJy, 1)] for r in g.sort_values("wavelength_um").itertuples()]} for k, g in v.groupby("visit")]
json.dump(series, open(dst + "/plot_series.json", "w"), indent=1); print([(s["label"], len(s["points"])) for s in series])
