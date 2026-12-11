"""Skydex page assets for moving-object candidate CT1 (COSMOS, Roman program 1049), from products already on disk.
Inputs : work/transients/cosmos1049/forced_CT1/cut_CT1.npz (61x61 px L2 cutouts from 06_forced.py),
         work/transients/cosmos1049/exposures_labeled.csv, work/transients/wcs/1049/*_wcs.asdf,
         work/transients/cosmos1049/dossier_CT1_rows.csv (pipeline catalogue rows near the position)
         work/transients/cosmos1049/forced_CT1E2/cut_CT1E2b.npz (same, at the 2026-11-12 position)
         work/transients/followup/CT1_astrometry.csv (the twelve detections with Roman barycentric positions)
Outputs: skydex/ct1/e1_f158.webp, e2_f158.webp, e3_f062.webp, e3_f158.webp  (12-08 position: epoch medians, north up, east left, 6.6 arcsec)
         skydex/ct1/nov12_f062.webp, nov12_f158.webp, nov12pos_dec08_f158.webp (11-12 position: detection, and the same sky on 12-08)
         skydex/ct1/astrometry.csv   (the twelve detections)
         skydex/ct1/plot_series.json (east and north offsets in arcsec versus minutes, with errors)
usage: 40_skydex_ct1_assets.py   (run from the project root)"""
import json, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import asdf
from astropy.time import Time
from PIL import Image
from scipy.ndimage import map_coordinates
RA, DEC = 150.221353, 2.372778            # mean of the eight detections
out = "work/transients/cosmos1049"; dst = "skydex/ct1"
ex = pd.read_csv(out + "/exposures_labeled.csv", dtype={"prog": str}).set_index("exp")
z = np.load(out + "/forced_CT1/cut_CT1.npz", allow_pickle=True)
names = sorted({k.split("|")[0] for k in z.files})
H = 30; PS = 0.11 / 3600
gy, gx = np.mgrid[-H:H + 1, -H:H + 1]
ras = RA - gx * PS / np.cos(np.radians(DEC)); decs = DEC + gy * PS
stack = {}
for n in names:
    exp = n.split("_wfi")[0]; filt = n.split("_")[-1]
    w = asdf.open("work/transients/wcs/1049/%s_wcs.asdf" % n)["roman"]["wcs_l2"]
    px, py = w.invert(ras.ravel(), decs.ravel())
    x0, y0 = np.round(z[n + "|xy"]).astype(int)
    img = z[n + "|data"].astype(float); img[~np.isfinite(img)] = np.nanmedian(img)
    res = map_coordinates(img, [np.asarray(py) - (y0 - H), np.asarray(px) - (x0 - H)], order=1, cval=np.nan).reshape(gx.shape)
    stack.setdefault((ex.loc[exp, "epoch"], filt), []).append(res - np.nanmedian(res))
for (e, f), tag in ((("E1", "f158"), "e1_f158"), (("E2", "f158"), "e2_f158"), (("E3", "f062"), "e3_f062"), (("E3", "f158"), "e3_f158")):
    sig = np.nanmedian([1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r))) for k in stack if k[1] == f for r in stack[k]]) / 2
    m = np.nanmedian(stack[(e, f)], axis=0)                      # median of 4 removes single-exposure cosmic rays
    g = np.flipud(np.nan_to_num(np.clip((m + 2 * sig) / (14 * sig), 0, 1)))
    Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB").save("%s/%s.webp" % (dst, tag), "WEBP", quality=82, method=6)
    print(tag, len(stack[(e, f)]), "exposures")
# second epoch (2026-11-12): cutouts centred on the track position at exposure 1002_0004
RA2, DEC2 = 150.1924311, 2.5562825
z2 = np.load(out + "/forced_CT1E2/cut_CT1E2b.npz", allow_pickle=True)
ras2 = RA2 - gx * PS / np.cos(np.radians(DEC2)); decs2 = DEC2 + gy * PS; st2 = {}
for n in sorted({k.split("|")[0] for k in z2.files}):
    exp = n.split("_wfi")[0]; filt = n.split("_")[-1]
    w = asdf.open("work/transients/wcs/1049/%s_wcs.asdf" % n)["roman"]["wcs_l2"]
    px, py = w.invert(ras2.ravel(), decs2.ravel()); x0, y0 = np.round(z2[n + "|xy"]).astype(int)
    img = z2[n + "|data"].astype(float); img[~np.isfinite(img)] = np.nanmedian(img)
    res = map_coordinates(img, [np.asarray(py) - (y0 - H), np.asarray(px) - (x0 - H)], order=1, cval=np.nan).reshape(gx.shape)
    st2.setdefault((ex.loc[exp, "epoch"], filt), []).append(res - np.nanmedian(res))
for (e, f), tag in ((("E2", "f062"), "nov12_f062"), (("E2", "f158"), "nov12_f158"), (("E3", "f158"), "nov12pos_dec08_f158")):
    sig = np.nanmedian([1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r))) for k in st2 if k[1] == f for r in st2[k]]) / (2 if e == "E3" else 1.4)
    m = np.nanmean(st2[(e, f)], axis=0) if len(st2[(e, f)]) < 3 else np.nanmedian(st2[(e, f)], axis=0)
    g = np.flipud(np.nan_to_num(np.clip((m + 2 * sig) / (14 * sig), 0, 1)))
    Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB").save("%s/%s.webp" % (dst, tag), "WEBP", quality=82, method=6)
    print(tag, len(st2[(e, f)]), "exposures")
A = pd.read_csv("work/transients/followup/CT1_astrometry.csv")
A["utc_mid"] = Time(A.mjd_utc.values, format="mjd", scale="utc").isot
A["ab"] = 31.4 - 2.5 * np.log10(A.flux); A["ab_err"] = 1.0857 * A.flux_err / A.flux
A = A.rename(columns={"ra": "ra_deg", "dec": "dec_deg", "ra_err": "ra_err_arcsec", "dec_err": "dec_err_arcsec", "flux": "psf_flux_nJy", "flux_err": "psf_flux_err_nJy"})
A["date"] = A.epoch.map({"E2": "2026-11-12", "E3": "2026-12-08"})
A[["date", "exp", "filt", "det", "utc_mid", "mjd_utc", "mjd_tdb", "ra_deg", "dec_deg", "ra_err_arcsec", "dec_err_arcsec", "psf_flux_nJy", "psf_flux_err_nJy", "ab", "ab_err", "image_flags",
   "roman_bary_x_au", "roman_bary_y_au", "roman_bary_z_au"]].to_csv(dst + "/astrometry.csv", index=False, float_format="%.9f")
d = pd.read_csv(out + "/dossier_CT1_rows.csv"); s = d[(d.sep < 0.6) & (d.epoch == "E3")].sort_values("mjd").copy()
t = (s.mjd.values - s.mjd.values[0]) * 1440
dE = (s.ra_psf.values - RA) * np.cos(np.radians(DEC)) * 3600; dN = (s.dec_psf.values - DEC) * 3600
eE = np.hypot(s.ra_psf_err.values, 0.008); eN = np.hypot(s.dec_psf_err.values, 0.008)   # 0.008 arcsec floor, as in the rate fit
series = [{"label": "East offset", "color": "#2563eb", "style": "points", "points": [[round(x, 2), round(y, 4), round(e, 4)] for x, y, e in zip(t, dE, eE)]},
          {"label": "North offset", "color": "#d97706", "style": "points", "points": [[round(x, 2), round(y, 4), round(e, 4)] for x, y, e in zip(t, dN, eN)]}]
json.dump(series, open(dst + "/plot_series.json", "w"), indent=1)
print(A[["date", "exp", "filt", "utc_mid", "ra_deg", "dec_deg", "ab"]].to_string(index=False))
print("span %.2f min; dE %.3f -> %.3f, dN %.3f -> %.3f arcsec" % (t[-1], dE[0], dE[-1], dN[0], dN[-1]))
