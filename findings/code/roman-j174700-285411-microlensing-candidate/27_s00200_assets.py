"""Page assets for S00200, written to the project root/skydex/s00200/ (no entry text):
  cutouts   512x512 WebP, north up, east left, 20.48 arcsec on a side (0.04 arcsec per output pixel, resampled bilinearly
            from the 0.11 arcsec L2 pixels of one exposure), local sky subtracted, scaled to the photometric zero point
            of the filter's reference exposure, one linear grey stretch per filter shared by all its epochs.
            Orientation and scale come from the affine fit sky -> pixel of 24_forced_phot.py (Roman catalogue positions).
  lightcurve.csv          one row per epoch and filter (pixel-level forced photometry, 25_s00200_lightcurve.py), plus the
                          2010-2019 VVV baseline rows
  lightcurve_f146_visits.csv  the ten F146 visits of 2026-09-29/30
  plot_series.json        one series per filter, rows [x, y, yerr]: x = days since MJD 61298.0,
                          y = magnitude difference relative to the 2026-09-29/30 level in that filter (negative = brighter)
  cutouts.json            what each image shows (filter, date, exposure, detector, stretch)
Usage: 27_s00200_assets.py"""
import os, sys, json, numpy as np, pandas as pd
from PIL import Image
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = os.path.join(WORK, "s00200"); DST = os.path.join(ROOT, "skydex", "s00200"); os.makedirs(DST, exist_ok=True)
TID = "S00200"; RA0, DEC0 = 266.753121, -28.903165; T0 = 61298.0
N = 512; PS = 0.04; FOV = N * PS; HALF = 150
Z = np.load(os.path.join(OUT, f"forced_{TID}.npz"), allow_pickle=True); S = list(np.load(os.path.join(OUT, f"stamps_{TID}.npz"), allow_pickle=True)["S"])
O = pd.read_csv(os.path.join(OUT, f"forced_{TID}.csv")); E = pd.read_csv(os.path.join(OUT, f"epochs_{TID}.csv"))
M = Z["M"]; inner = Z["inner"]; XY = Z["XY"]; it = int(Z["it"]); kt = int(np.nonzero(inner == it)[0][0])
# the stamp list is in the order of the coverage rows as sorted by 24_forced_phot.py
idx = {(e, d, f): n for n, (e, d, f) in enumerate(zip(Z["exp"], Z["det"], Z["filt"]))}
jj, ii = np.mgrid[0:N, 0:N]
xi = ((N - 1) / 2 - ii) * PS + M[it][0]; eta = ((N - 1) / 2 - jj) * PS + M[it][1]      # east to the left, north up, centred on the target


def render(r):
    n = idx[(r.exp, r.det, r.filt)]
    A = np.c_[np.ones(len(inner)), M[inner]]
    cx = np.linalg.lstsq(A, XY[n][:, 0], rcond=None)[0]; cy = np.linalg.lstsq(A, XY[n][:, 1], rcond=None)[0]
    px = cx[0] + cx[1] * xi + cx[2] * eta; py = cy[0] + cy[1] * xi + cy[2] * eta
    img = S[n]["data"].astype(float); sky = np.nanpercentile(img, 20); img = np.where(np.isfinite(img), img, sky)
    res = map_coordinates(img - sky, [py, px], order=1, cval=0.0) * 10 ** (0.4 * r.zp)
    rot = np.degrees(np.arctan2(cx[2], cy[2]))                       # position angle of the detector +y axis, east of north
    return res, float(rot)


PICK = [("F213", 61299, "f213_2026-09-16"), ("F213", 61313, "f213_2026-09-30"), ("F213", 61321, "f213_2026-10-08"), ("F213", 61333, "f213_2026-10-19"),
        ("F184", 61321, "f184_2026-10-07"), ("F184", 61333, "f184_2026-10-20"), ("F146", 61299, "f146_2026-09-15"), ("F146", 61313, "f146_2026-09-29")]
O["night"] = np.floor(O.mjd + 0.3).astype(int)
meta = []; imgs = {}
for filt, night, name in PICK:
    g = O[(O.filt == filt) & (O.night == night) & (O.zp < 0.75)].sort_values("mjd")
    if not len(g):
        continue
    r = g.iloc[0]
    imgs[name] = (filt, r, *render(r))
for filt in sorted({v[0] for v in imgs.values()}):
    names = [k for k, v in imgs.items() if v[0] == filt]
    c = slice(N // 2 - 8, N // 2 + 9)
    peak = max(np.max(imgs[k][2][c, c]) for k in names)             # brightest target pixel over the epochs of this filter
    vmin, vmax = -0.02 * peak, 0.45 * peak
    for k in names:
        _, r, res, rot = imgs[k]
        u8 = (np.clip((res - vmin) / (vmax - vmin), 0, 1) * 255).astype(np.uint8)
        p = os.path.join(DST, k + ".webp"); Image.fromarray(u8, "L").save(p, "WEBP", quality=88, method=6)
        from astropy.time import Time
        meta.append(dict(file=k + ".webp", filter=filt, utc_mid=Time(r.mjd, format="mjd").strftime("%Y-%m-%d %H:%M"), mjd=round(float(r.mjd), 4), exposure=r.exp, detector=r.det, program=1054,
                         size_px=N, fov_arcsec=FOV, arcsec_per_px=PS, orientation="north up, east left", centre_ra_deg=RA0, centre_dec_deg=DEC0, native_pixel_arcsec=0.11,
                         detector_y_axis_pa_deg=round(rot, 1), stretch="linear, shared by all epochs of this filter", stretch_min=float(vmin), stretch_max=float(vmax),
                         units="DN/s scaled to the zero point of the filter's reference exposure, local sky (20th percentile of the stamp) subtracted", bytes=os.path.getsize(p)))
json.dump(dict(target=TID, ra_deg=RA0, dec_deg=DEC0, note="single L2 exposures; the target is at the centre; no markers drawn", cutouts=meta), open(os.path.join(DST, "cutouts.json"), "w"), indent=1)
print(pd.DataFrame(meta)[["file", "filter", "utc_mid", "exposure", "detector", "fov_arcsec", "detector_y_axis_pa_deg", "bytes"]].to_string(index=False))

# ---------------------------------------------------------------- light-curve tables
method = "forced r=0.4 arcsec aperture photometry on L2 cal pixels at the fixed sky position, differential against {n} comparison stars in the same 33 arcsec stamp; error = empirical epoch scatter of comparison stars of similar flux"
rows = []
for r in E.itertuples():
    det = bool(r.detected)
    rows.append(dict(utc=r.utc, mjd=round(r.mjd, 4), filter=r.filt, mag_ab_aper04=round(r.mag_ab_aper04, 3) if det else "", dmag_vs_ref=round(r.dmag_vs_ref, 4) if det else "", err_mag=round(r.err, 4) if det and np.isfinite(r.err) else "",
                     reference=f"{r.ref_epoch.split()[0]} epoch of night MJD {r.ref_epoch.split()[1]}" if det else "", flux_ratio_to_ref=round(10 ** (-0.4 * r.dmag_vs_ref), 4) if det else "",
                     limit_3sigma_ab=round(r.maglim3_ab, 2) if not det else "", n_exposures=int(r.n_exp), detectors=r.detectors, detected=det,
                     method=method.format(n=int(O[O.filt == r.filt].ncomp.iloc[0])) if det else "forced aperture at the position; source not detected (flux at the level of neighbour wings); formal 3-sigma limit from the error array"))
VB = json.load(open(os.path.join(OUT, "virac_baseline.json"))); FIT = json.load(open(os.path.join(OUT, f"fits_{TID}.json")))
rows.append(dict(utc="2010-08 to 2019-03", mjd="55423-58550", filter="VVV Ks (Vega)", mag_ab_aper04="", dmag_vs_ref="", err_mag=round(VB["target"]["std"], 3), reference="", flux_ratio_to_ref="", limit_3sigma_ab="",
                 n_exposures=int(VB["target"]["n"]), detectors="VIRCAM", detected=True, method=f"VIRAC2 source {VB['virac2_sourceid']} PSF photometry (ESO catalogue TAP); median Ks = {VB['target']['median']:.3f} Vega, rms {VB['target']['std']:.3f}; err_mag column = rms of single detections"))
for f, b in FIT.get("baselines", {}).items():
    rows.append(dict(utc="2010-08 to 2019-03", mjd="55423-58550", filter=f + " (baseline transferred from VVV " + b["virac"] + ")", mag_ab_aper04=round(b["mag"], 3), dmag_vs_ref="", err_mag=round(b["err"], 3), reference="", flux_ratio_to_ref="",
                     limit_3sigma_ab="", n_exposures="", detectors="", detected=True, method=f"pre-event level in the Roman 0.4 arcsec aperture AB system: mean of the estimates from VIRAC2 {b['virac']} (direct, with colour term; relative to the 1.26 arcsec neighbour) and, for F213, UKIDSS GPS K relative to that neighbour; err = spread of the estimates, single-star scatter of the Roman-VIRAC2 relation and error of the survey mean in quadrature"))
pd.DataFrame(rows).to_csv(os.path.join(DST, "lightcurve.csv"), index=False)
SL = FIT["slope"]
pd.DataFrame([dict(hours_since_first_exposure=v[0], mjd=round(float(O[(O.filt == "F146") & (O.night == 61313)].mjd.min() + v[0] / 24), 4), filter="F146", dmag_vs_first_exposure=v[1], n_exposures=v[2], sd_within_visit=v[3]) for v in SL["visits"]]).to_csv(
    os.path.join(DST, "lightcurve_f146_visits.csv"), index=False)
# ---------------------------------------------------------------- plot series
series = []
ref213 = E[(E.filt == "F213") & E.detected].set_index("epoch")
for filt in ("F146", "F213", "F184", "F158", "F129"):
    g = E[(E.filt == filt) & E.detected].sort_values("mjd")
    if not len(g):
        continue
    has_ref = bool(((g.mjd > 61312) & (g.mjd < 61314)).any())
    if has_ref:
        series.append(dict(name=filt, filter=filt, reference="measured 2026-09-29/30 level of this filter", tied=False,
                           rows=[[round(r.days, 4), round(r.dmag_vs_ref, 4), round(r.err, 4) if np.isfinite(r.err) else None] for r in g.itertuples()]))
    elif filt == "F184":
        # no F184 exposure on 09-29/30: tie the 10-07/08 F184 point to the F213 value measured 2.5 h later (assumes no colour change between 09-30 and 10-08)
        off = float(E[(E.filt == "F213") & (E.mjd > 61320) & (E.mjd < 61322)].dmag_vs_ref.iloc[0])
        series.append(dict(name="F184 (tied)", filter=filt, reference="no F184 exposure on 2026-09-29/30; series shifted so that its 2026-10-07 point equals the F213 value of 2026-10-08", tied=True, shift_mag=round(off, 4),
                           rows=[[round(r.days, 4), round(r.dmag_vs_ref + off, 4), round(r.err, 4) if np.isfinite(r.err) else None] for r in g.itertuples()]))
m = FIT.get("RV", FIT["R"])["models"]["pspl"]; kind = "RV" if "RV" in FIT else "R"
tt = np.linspace(-2, 40, 211); u = np.sqrt(m["u0"] ** 2 + ((tt - m["p"][0]) / m["tE_d"]) ** 2); A = (u * u + 2) / (u * np.sqrt(u * u + 4))
fs, fb = m["linear"]["F213"]
curve = [[round(float(a), 2), round(float(-2.5 * np.log10(fs * b + fb)), 4)] for a, b in zip(tt, A)]
json.dump(dict(target=TID, x="days since MJD 61298.0 (2026-09-15 00:00 UTC)", y="magnitude difference relative to the 2026-09-29/30 level in that filter (negative = brighter)", yerr="1-sigma, mag",
               series=series, model_curve=dict(name="illustrative unblended point-lens fit (F213 normalisation)", data_set=kind, t0_mjd=m["t0_mjd"], tE_days=m["tE_d"], u0=m["u0"], chi2=m["chi2"], dof=m["dof"], rows=curve),
               not_plotted="F158 and F129 have a single epoch (2026-10-12) and no 09-29/30 level; F062, F087 and F106 are non-detections; see lightcurve.csv"), open(os.path.join(DST, "plot_series.json"), "w"), indent=1)
print(json.dumps(series)[:1500]); print(os.listdir(DST))

# ---------------------------------------------------------------- update the multi-epoch candidate table (S00200 rows -> pixel level, all filters)
CMF = os.path.join(WORK, "twoepoch", "candidates_multiepoch.csv")
old = pd.read_csv(CMF); old = old[old.id != TID].copy()
if "method" not in old.columns:
    old["method"] = "catalogue 0.4 arcsec aperture, differential (19_candidate_lc.py)"
new = []
for r in E.itertuples():
    det = bool(r.detected); is0930 = "61313" in r.ref_epoch
    new.append(dict(id=TID, filt=r.filt, epoch=r.utc[5:10], mjd=r.mjd, mag=r.mag_ab_aper04 if det else np.nan, err=r.err if det else np.nan, n=int(r.n_exp), dmag_vs_0930=r.dmag_vs_ref if (det and is0930) else np.nan,
                    method="pixel-level forced 0.4 arcsec aperture, differential (24_forced_phot.py, 25_s00200_lightcurve.py)", detected=det, dmag_vs_ref=r.dmag_vs_ref if det else np.nan, ref_epoch=r.ref_epoch,
                    maglim3_ab=np.nan if det else r.maglim3_ab, detectors=r.detectors))
pd.concat([pd.DataFrame(new), old], ignore_index=True).to_csv(CMF, index=False)
print("updated", CMF, "with", len(new), "pixel-level rows for", TID)
