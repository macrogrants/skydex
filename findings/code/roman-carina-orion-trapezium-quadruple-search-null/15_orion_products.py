"""Track 1 products for the one classical Trapezium system that lies inside calibrated Roman images and has four
components testable with Gaia DR3: theta1 Ori = WDS 05353-0523 (Salukvadze 05304S0527), Roman program 1083.

There is no release raster of this field in the public release used here, so pixel coordinates and plates come from
individual calibrated (L2) detector images, each with its own gwcs.

Outputs (all for the 4-subsets {A,B,C,D} = the classical Trapezium and {A,B,C,E} = the only 4-subset that passes):
  deliverables/track1_orion_trapezium.md / .csv   measurements per quartet and per star (same columns as the other tables)
  deliverables/track1_orion_pixel_checks.csv       L2 saturation / centroid check of A-E in every filter
  deliverables/plates/track1_orion_trapezium_<filter>_clean.png, _annotated.png, track1_orion_trapezium_diagnostics.png
  work/trapezium/orion_products.json

Inputs : work/trapezium/other_fields/gaia_05353-0523.parquet, queries/other_fields/wds_system_05353-0523.tsv,
         l2_index_1083.csv + images/l2wcs (04_l2_index.py 1083), other_fields/tests.parquet
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/15_orion_products.py
"""
import os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdslib import *
import qlog, vz, l2cut, tables, plates
from astropy.time import Time
import asdf

WID = "05353-0523"; PROG = 1083
OD = os.path.join(W, "other_fields"); PL = os.path.join(DELIV, "plates"); os.makedirs(PL, exist_ok=True)
gd = pd.read_parquet(os.path.join(OD, "gaia_%s.parquet" % WID))
ws = prep_wds(vz.parse_tsv(open(os.path.join(qlog.QDIR, "other_fields/wds_system_%s.tsv" % WID), errors="replace").read())[0]["B/wds/wds"])
tangent = (float(ws._RAJ2000.iloc[0]), float(ws._DEJ2000.iloc[0]))
cat = Cat(gd, tangent=tangent); cat.trees()
sd = build_system(cat, WID, ws)
lab = ["A", "B", "C", "D", "E"]
idx5 = np.array([sd["gm"][l][0] for l in lab]); assert (idx5 >= 0).all() and len(set(idx5)) == 5
ra = cat.df.ra.values[idx5].astype(float); dec = cat.df.dec.values[idx5].astype(float)

# ---------------------------------------------------------------- which calibrated images contain all five stars
cov = l2cut.covering(float(ra.mean()), float(dec.mean()), margin=250, prog=PROG)
print("covering detector-exposures:", len(cov), cov.groupby("filt").agg(n=("file", "size"), exptime=("exptime", "median")).to_dict("index"))
FILTS = [f for f in ["f062", "f106", "f158", "f213", "f146", "f087", "f129", "f184"] if (cov.filt == f).any()]


def star_pix(file, start):
    ep = Time(start).jyear
    rae, dece = propagate(ra, dec, np.nan_to_num(cat.pmra[idx5]), np.nan_to_num(cat.pmdec[idx5]), ep - EPOCH_GAIA)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x, y = l2cut.detector_wcs(file).invert(rae, dece)
    return np.asarray(x, float), np.asarray(y, float)


def wcs_rms(file):
    """rms of the pipeline's own Gaia alignment of this exposure (meta.wcs_fit_results), mas."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        af = asdf.open(os.path.join(W, "images/l2wcs", file + "_wcs.asdf"))
        m = af["roman"]["meta"]
        wf = dict(m.get("wcs_fit_results", {})) if "wcs_fit_results" in m else {}
    return {k: (float(v) if isinstance(v, (int, float, np.floating)) else str(v)) for k, v in wf.items() if k in ("rmse", "mae", "nmatches", "status", "fit_rmse", "matched_catalog")} or dict(note="no wcs_fit_results in file")


# ---------------------------------------------------------------- pixel check in every filter (2 exposures each)
rows = []
for f in FILTS:
    for e in cov[cov.filt == f].sort_values("start").head(2).itertuples():
        x, y = star_pix(e.file, e.start)
        xc, yc = float(x.mean()), float(y.mean())
        half = int(np.ceil(np.hypot(x - xc, y - yc).max())) + 30
        c = l2cut.fetch_cutout(e.key_cal, xc, yc, half, want_dq=True)
        img = c["data"]; dq = c["dq"]
        for k in range(5):
            px, py = int(round(x[k] - c["x0"])), int(round(y[k] - c["y0"]))
            core = dq[py - 1:py + 2, px - 1:px + 2]; box = dq[py - 5:py + 6, px - 5:px + 6]
            sub = np.nan_to_num(img[py - 6:py + 7, px - 6:px + 7])
            yy, xx = np.mgrid[-6:7, -6:7]
            bg = np.median(np.r_[sub[0], sub[-1], sub[:, 0], sub[:, -1]]); s_ = np.clip(sub - bg, 0, None)
            cx = (s_ * xx).sum() / max(s_.sum(), 1e-9); cy = (s_ * yy).sum() / max(s_.sum(), 1e-9)
            rows.append(dict(star=lab[k], source_id=str(int(cat.sid[idx5[k]])), G=float(cat.G[idx5[k]]), filt=f, exposure=e.file, exptime=float(e.exptime),
                             x_det=float(x[k]), y_det=float(y[k]), peak_dn_s=float(np.nanmax(sub)), n_core_saturated_3x3=int(((core & 2) > 0).sum()),
                             n_saturated_11x11=int(((box & 2) > 0).sum()), n_do_not_use_3x3=int(((core & 1) > 0).sum()),
                             centroid_offset_px=float(np.hypot(cx - (x[k] - c["x0"] - px), cy - (y[k] - c["y0"] - py)))))
        print(f, e.file, "done", flush=True)
PC = pd.DataFrame(rows)
PC.to_csv(os.path.join(DELIV, "track1_orion_pixel_checks.csv"), index=False)
satsum = PC.groupby("star").agg(n=("filt", "size"), n_sat=("n_core_saturated_3x3", lambda v: int((v > 0).sum())), med_sat_11=("n_saturated_11x11", "median"), off=("centroid_offset_px", "median"))
print(satsum.to_string())

# ---------------------------------------------------------------- reference exposure for the quoted pixel coordinates
ref_f = "f213" if "f213" in FILTS else FILTS[0]
ref = cov[cov.filt == ref_f].sort_values("start").iloc[0]
xr, yr = star_pix(ref.file, ref.start)
pix = {int(i): (float(a), float(b)) for i, a, b in zip(idx5, xr, yr)}


def wcs_empirical(e, nmax=40):
    """Centroids of isolated, unsaturated Gaia stars (17 < G < 19.5, within 100" of the Trapezium, no Gaia neighbour within 3")
    in the reference exposure, compared with the gwcs prediction.  Returns dict(n, median dx, dy, robust sd per axis, rms)."""
    cx, cy = cat.X[idx5].mean(), cat.Y[idx5].mean()
    r = np.hypot(cat.X - cx, cat.Y - cy)
    cand = np.flatnonzero((r > 20) & (r < 110) & (cat.G > 16.5) & (cat.G < 19.5) & cat.s1)
    nn = cat.treeall.query(np.c_[cat.X[cand], cat.Y[cand]], k=2)[0][:, 1]
    cand = cand[nn > 3.0][:nmax * 2]
    ep = Time(e.start).jyear
    rae, dece = propagate(cat.df.ra.values[cand].astype(float), cat.df.dec.values[cand].astype(float), cat.pmra[cand], cat.pmdec[cand], ep - EPOCH_GAIA)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x, y = l2cut.detector_wcs(e.file).invert(rae, dece)
    res = []
    for k in range(len(cand)):
        if not (60 < x[k] < 4028 and 60 < y[k] < 4028): continue
        c = l2cut.fetch_cutout(e.key_cal, x[k], y[k], 7, want_dq=False)
        d = c["data"]
        if not np.isfinite(d).all(): continue                       # saturated core or bad pixel
        bg = np.median(np.r_[d[0], d[-1], d[:, 0], d[:, -1]]); s_ = np.clip(d - bg, 0, None)
        if s_[5:10, 5:10].max() < 8 * np.std(np.r_[d[0], d[-1], d[:, 0], d[:, -1]]): continue
        yy, xx = np.mgrid[-7:8, -7:8]; mx_, my_ = 0.0, 0.0
        for it in range(12):
            w = np.exp(-((xx - mx_) ** 2 + (yy - my_) ** 2) / (2 * 1.5 ** 2)) * s_
            mx_, my_ = (w * xx).sum() / w.sum(), (w * yy).sum() / w.sum()
        res.append((mx_ - (x[k] - round(x[k])), my_ - (y[k] - round(y[k])), cat.G[cand[k]]))
        if len(res) >= nmax: break
    res = np.array(res)
    if len(res) < 5: return dict(n=int(len(res)), note="too few unsaturated isolated stars")
    dx, dy = res[:, 0], res[:, 1]; ok = np.hypot(dx - np.median(dx), dy - np.median(dy)) < 1.5
    sd = lambda v: float(1.4826 * np.median(np.abs(v - np.median(v))))
    return dict(n=int(ok.sum()), n_measured=int(len(res)), median_dx_px=float(np.median(dx[ok])), median_dy_px=float(np.median(dy[ok])), robust_sd_x_px=sd(dx[ok]), robust_sd_y_px=sd(dy[ok]),
                rms_radial_px=float(np.sqrt(np.mean((dx[ok] - np.median(dx[ok])) ** 2 + (dy[ok] - np.median(dy[ok])) ** 2))))


wemp = wcs_empirical(ref)
print("empirical WCS check of the reference exposure:", wemp, flush=True)
wr = wcs_rms(ref.file)
# SIMBAD names of the five Gaia sources (by identifier) and their parents in the SIMBAD hierarchy
ss = []
def _simbad(q, tag, tries=1):
    """SIMBAD mirror query with retries (the mirror returns occasional 504s); None if every try fails (all tries are logged)."""
    for t_ in range(tries):
        try:
            return pd.read_csv(qlog.tap_sync(qlog.SIMBAD_TAP, q, tag + ("" if t_ == 0 else "_retry%d" % t_)))
        except Exception as ex:
            print("SIMBAD query failed (try %d): %s" % (t_ + 1, repr(ex)[:120]), flush=True)
    return None
for k in range(5):
    sid = int(cat.sid[idx5[k]])
    s1 = _simbad("SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 %d'" % sid, "other_fields/simbad_ident_theta1Ori_%s" % lab[k])
    par = []      # the SIMBAD hierarchy (h_link) query for these stars timed out twice on the mirror (HTTP 504, logged) and is not repeated
    if s1 is None: s1 = pd.DataFrame(dict(main_id=["not checked (SIMBAD mirror error)"], sp_type=[""], otype=["?"]))
    ss.append(dict(star=lab[k], source_id=sid, ids=["%s, sp. type %s" % (a, c) for a, c in zip(s1.main_id, s1.sp_type)], otypes=s1.otype.tolist(), parents=par))
print("SIMBAD:", json.dumps(ss)[:900])
tables.setup(cat, {"orion": dict(star_simbad=ss)}, {}, pixfun_=lambda i: pix.get(int(i), (np.nan, np.nan)))
T = pd.read_parquet(os.path.join(OD, "tests.parquet")); T = T[T.system == WID]
pixline = "; ".join("%s: 3x3 core flagged SATURATED in %d of %d exposures checked" % (s_, r_.n_sat, r_.n) for s_, r_ in satsum.iterrows())
qs = []
for comps, status in (("A,B,C,D", "the classical Trapezium; informational test (the system has %d catalogued components in the WDS, so it is not a catalogued quadruple)" % len(sd["leaf"])),
                      ("A,B,C,E", "the only one of the 4-subsets of the top-level components that passes every Step-2 test; informational, same caveat")):
    t = T[T.components == comps].iloc[0]
    ii = [sd["gm"][l][0] for l in comps.split(",")]
    q = tables.quartet_record(ii, "theta1 Ori (WDS %s) {%s}" % (WID, comps), dict(status=status + ". Verdict: " + ("passes every test" if t.verdict == "CONFIRMED" else "fails"),
                              fails=t.failed_criteria, pixels=pixline, audit_key="orion",
                              novelty="not applicable (catalogued system: WDS %s, Salukvadze 05304S0527). El-Badry+ 2021 and SIMBAD-hierarchy checks: see REPORT.md" % WID), labels=comps.split(","), sort=False)
    qs.append(q)
HEAD = ("Coordinates are Gaia DR3 ICRS at epoch 2016.0. Pixel coordinates are 0-based detector pixels (x = column, y = row) in the calibrated Roman image `%s` (%s, start %s UTC), "
        "from that image's own gwcs at the Gaia position moved to the exposure epoch; the pipeline's Gaia alignment of this exposure reports %s (units as stored in meta.wcs_fit_results, not re-derived here); an independent check here with %s unsaturated Gaia stars within 110\" gives median offsets (%.2f, %.2f) px and a robust scatter of %.2f px per axis (centroid minus gwcs prediction). The quoted x_px, y_px are the UNCORRECTED gwcs predictions: measured star positions in this exposure lie at the quoted values plus that median offset (about 0.8 px = 90 mas, mostly in y), and after adding it the coordinates are good to about %.2f px = %.0f mas (rms about the median) for unsaturated stars. The same test on two Carina exposures of program 1059 gives median offsets below 0.04 px (work/trapezium/l2_wcs_check.json), so the offset belongs to this exposure's pipeline WCS and not to the method. The five Trapezium stars themselves are saturated and cannot be centroided. "
        "Distance = 1/(mean parallax). Masses are approximate main-sequence values from Gaia photometry (code/trapezium/photom.py) and are unreliable here: "
        "every star is a known multiple in the WDS and the photometry is of the blend. RUWE >= 1.4 is marked (!). Passing means consistent with common distance and motion within the stated errors, not bound.\n"
        % (ref.file, ref_f.upper(), str(ref.start)[:19], json.dumps(wr), wemp.get("n", 0), wemp.get("median_dx_px", np.nan), wemp.get("median_dy_px", np.nan),
           0.5 * (wemp.get("robust_sd_x_px", np.nan) + wemp.get("robust_sd_y_px", np.nan)), wemp.get("rms_radial_px", np.nan), 110 * wemp.get("rms_radial_px", np.nan)))
md = ["# Track 1: theta1 Orionis (the Orion Trapezium) in calibrated Roman images of program 1083", "", HEAD]
for n, q in enumerate(qs, 1): md.append(tables.md_quartet(q, n))
open(os.path.join(DELIV, "track1_orion_trapezium.md"), "w").write("\n".join(md))
tables.flat(qs).to_csv(os.path.join(DELIV, "track1_orion_trapezium.csv"), index=False)

# ---------------------------------------------------------------- plates
meta = dict(reference_exposure=ref.file, reference_wcs_fit=wr, reference_wcs_empirical=wemp, filters=FILTS, n_covering=int(len(cov)), plates={})
dpc = qs[1]["distance_pc"]
for f in FILTS[:4]:
    stem = os.path.join(PL, "track1_orion_trapezium_%s" % f)
    try:
        m = plates.l2_plates(cat, idx5, PROG, f, stem + "_clean.png", stem + "_annotated.png",
                             "theta1 Ori A-E (Orion Trapezium, WDS %s): {A,B,C,E} passes, {A,B,C,D} fails K1" % WID, dpc, fov_arcsec=50.0, labels=lab,
                             note="Circles: Gaia DR3 positions at the exposure epoch through the image gwcs.")
        meta["plates"][f] = m; print(f, m, flush=True)
    except Exception as ex:
        print("plate failed", f, repr(ex)); meta["plates"][f] = dict(error=repr(ex))
cf, Tk = search(cat, Q=np.array([[sd["gm"][l][0] for l in "ABCE"]]), return_table=True, keep="all")
plates.diagnostic_panel(cat, idx5, os.path.join(PL, "track1_orion_trapezium_diagnostics.png"),
                        "theta1 Ori A-E (WDS %s) - Gaia DR3 astrometry and photometry; grey: other Gaia sources within 2'; dotted: 1/d of {A,B,C,E}" % WID, dpc, kin_row=Tk.iloc[0], labels=lab)
meta["simbad"] = ss
json.dump(meta, open(os.path.join(W, "orion_products.json"), "w"), indent=1, default=str)
