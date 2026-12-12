"""Latent-image (persistence) test of the kept candidates (machine rule of 2026-12-12 04:30 UTC; after the reference
code/transients2/21_latent_check.py of the transient search, read only).
A star that saturates a detector pixel leaves a latent image at that pixel in the following exposures (about 1.2e-4 of
its flux in the next one, 0.19 of that again in each later one). With equal dither steps the latents of one star fall on
one sky position at two pixel positions in every filter of a visit, so detector-position and multi-filter tests do not
exclude them. Test, for every exposure and detector in which a kept candidate was measured by 20_forced.py:
  * the 1 to 4 exposures taken before it on the telescope (release-wide exposure list in time order, any program, filter
    or target; read-only table work/qsopair/exposures_all.csv of this project), if they started less than 120 min earlier;
  * in each, the L4 catalogue of the SAME detector (local merged copy if present, else the single-detector file of the
    public bucket). Catalogue sources get a pixel position from x_psf, y_psf, or, where those are NaN (saturated stars),
    from a quadratic fit (ra, dec) -> (x, y) over that detector; Gaia DR3 stars with G < 18.5 (one cone per field, moved
    to 2026.8 with their proper motions) are placed on the detector with the same fit;
  * the brightest source within 8 px of the candidate's pixel: AB from the largest of the Kron, 0.8 arcsec aperture and
    PSF fluxes (saturated cores make the PSF flux too small), and for a Gaia star G - 2 (a red star is brighter in the
    near-infrared than in G), whichever is brighter;
  * predicted latent magnitude = that AB + 9.8 + 1.8 x (exposures back - 1). A pair is FLAGGED if the predicted latent is
    brighter than the candidate's own F129 magnitude + 2.5 (it could contribute a tenth of the flux or more).
A spectroscopic predecessor (grism or prism) has no catalogue: for it only the Gaia stars are placed, with the fit of the
candidate's own exposure shifted by nothing (same pointing assumed only if the reference position agrees within 2 arcsec;
otherwise the pair is counted as not checkable).
Per candidate: detections (forced S/N >= 3) per filter, pairs checked, pairs flagged, pairs not checkable, and whether rule
B2 (two single-exposure detections at different detector cells in two filters) still holds using only detections none of
whose predecessors is flagged or uncheckable.
usage: 37_latent.py <tag> <field> [<field> ...]      Output: work/ucd/<field>/latent_<tag>.csv (pairs), latent_<tag>_summary.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import glob, io
import pyarrow.parquet as pq
tag = sys.argv[1]; fields = sys.argv[2:]; BKT = "https://stpubdata.s3.amazonaws.com/"; RAD = 8.0
G = pd.read_csv(ROOT + "/work/qsopair/exposures_all.csv", low_memory=False); G["t"] = pd.to_datetime(G.start); G = G.sort_values("t").reset_index(drop=True); G["k"] = np.arange(len(G)); kof = dict(zip(G.exp, G.k))
LOC = {}
for f in glob.glob(W + "/lists/*.txt"):
    for l in open(f):
        l = l.strip()
        if l.endswith(".parquet"): LOC[os.path.basename(l).rsplit("_", 1)[0]] = l if l.startswith("/") else ROOT + "/" + l
V = pd.read_csv(W + "/visual_%s.csv" % tag); cache = {}


def poly(xi, eta): return np.c_[np.ones_like(xi), xi, eta, xi * xi, xi * eta, eta * eta]


def detcat(k, det):
    """catalogue of detector det in exposure k of the global list with pixel positions for every row, and the fit"""
    key = (k, det)
    if key in cache: return cache[key]
    e = G.iloc[k]; c = None; src = ""
    if e.etype != "WFI_IMAGE": cache[key] = (None, None, "spectroscopic exposure"); return cache[key]
    try:
        if e.exp in LOC and os.path.exists(LOC[e.exp]): c = pq.read_table(LOC[e.exp], filters=[("det", "=", det)]).to_pandas(); src = "local"
        else:
            b = http_get(BKT + "roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (e.prog, e.exp, det, e.filt.lower()), ctx="latent_L4", timeout=300, tries=3); c = pq.read_table(io.BytesIO(b)).to_pandas(); src = "bucket"
    except Exception as ex:
        cache[key] = (None, None, "catalogue not read: " + repr(ex)[:60]); return cache[key]
    if len(cache) > 400: cache.clear()
    ok = np.isfinite(c.x_psf.values) & np.isfinite(c.ra_psf.values)
    if ok.sum() < 30: cache[key] = (None, None, "fewer than 30 catalogue sources with a PSF position"); return cache[key]
    ra0, dec0 = float(np.median(c.ra_psf.values[ok])), float(np.median(c.dec_psf.values[ok]))
    xi, eta = tan_project(c.ra_psf.values[ok], c.dec_psf.values[ok], ra0, dec0); A = poly(xi, eta)
    cx = np.linalg.lstsq(A, c.x_psf.values[ok], rcond=None)[0]; cy = np.linalg.lstsq(A, c.y_psf.values[ok], rcond=None)[0]
    for _ in range(2):                                   # two clipping rounds
        r = np.hypot(A @ cx - c.x_psf.values[ok], A @ cy - c.y_psf.values[ok]); g = r < max(3 * np.median(r), 0.5)
        cx = np.linalg.lstsq(A[g], c.x_psf.values[ok][g], rcond=None)[0]; cy = np.linalg.lstsq(A[g], c.y_psf.values[ok][g], rcond=None)[0]
    xi2, eta2 = tan_project(c.ra.values, c.dec.values, ra0, dec0); A2 = poly(xi2, eta2)
    x = np.where(np.isfinite(c.x_psf.values), c.x_psf.values, A2 @ cx); y = np.where(np.isfinite(c.y_psf.values), c.y_psf.values, A2 @ cy)
    fl = np.nanmax(np.c_[c.kron_flux.values, c.aper08_flux.values, c.psf_flux.values, np.full(len(c), 1e-3)], axis=1)
    cache[key] = (pd.DataFrame(dict(x=x, y=y, ab=31.4 - 2.5 * np.log10(np.maximum(fl, 1e-3)), nopsf=~np.isfinite(c.x_psf.values))), (ra0, dec0, cx, cy, float(np.median(r))), src); return cache[key]


def gaia_field(field, fd):
    f = W + "/ext/gaia_bright_%s.csv" % field
    if not os.path.exists(f):
        d = tap_sync(GAIA, "SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.5f, %.5f, %.3f)) AND phot_g_mean_mag < 18.5"
                     % (fd.ra, fd.dec, fd.radius_deg + 0.35), ctx="gaia_bright", timeout=600, tries=3); d.to_csv(f, index=False)
    d = pd.read_csv(f); dt = 10.8; cd = np.cos(np.radians(d.dec.values))
    d["ra_now"] = d.ra + np.nan_to_num(d.pmra.values) * dt / 3.6e6 / cd; d["dec_now"] = d.dec + np.nan_to_num(d.pmdec.values) * dt / 3.6e6; return d


def check_pair(kp, det, x, y, back, mcand, GA):
    """what sat within RAD px of pixel (x, y) of detector det in exposure kp of the global list"""
    c, fit, src = detcat(kp, det)
    if c is None: return dict(status="not checkable: " + src)
    d = np.hypot(c.x.values - x, c.y.values - y); n = d < RAD; ab = float(c.ab.values[n].min()) if n.any() else np.nan; sep = float(d[n][np.argmin(c.ab.values[n])]) if n.any() else np.nan
    n40 = d < 40; rec = dict(status="checked (%s catalogue)" % src, n_cat_8px=int(n.sum()), cat_ab_8px=round(ab, 2) if n.any() else np.nan, cat_sep_px=round(sep, 1) if n.any() else np.nan, cat_ab_40px=round(float(c.ab.values[n40].min()), 2) if n40.any() else np.nan, fit_rms_px=round(fit[4], 2))
    gab = np.nan
    if GA is not None:
        gg = GA[(np.abs(GA.dec_now.values - fit[1]) < 0.2)]
        if len(gg):
            xi, eta = tan_project(gg.ra_now.values, gg.dec_now.values, fit[0], fit[1]); A = poly(xi, eta); dg = np.hypot(A @ fit[2] - x, A @ fit[3] - y); m = dg < RAD
            if m.any(): gab = float(gg.phot_g_mean_mag.values[m].min()); rec.update(gaia_g_8px=round(gab, 2), gaia_sep_px=round(float(dg[m].min()), 1))
    star = np.nanmin([ab, gab - 2.0]) if np.isfinite(ab) or np.isfinite(gab) else np.nan
    if np.isfinite(star):
        lat = star + 9.8 + 1.8 * (back - 1); rec.update(star_ab=round(float(star), 2), latent_ab=round(float(lat), 2), flagged=bool(lat < mcand + 2.5))
    else: rec.update(flagged=False)
    return rec


Fd = pd.read_csv(W + "/fields.csv").set_index("field")
for field in fields:
    D = W + "/" + field; S = pd.read_csv(D + "/stageB_%s.csv" % tag).merge(V, on="name", how="left"); S = S[S.pass_B & ~S.verdict.astype(str).str.startswith("reject")]
    F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "/forced_%s_*.parquet" % tag))], ignore_index=True); F = F[(F.kind == "cand") & F.name.isin(S.name)].drop_duplicates(["name", "ie", "det"])
    # 2026-12-12 (resume): process measurements in telescope time order and by detector, so that the catalogue cache
    # (cleared at 400 entries) serves every candidate on the same exposure-detector; results do not depend on the order
    F = F.assign(_k=F.exp.map(kof)).sort_values(["_k", "det", "name"], na_position="last").drop(columns="_k").reset_index(drop=True)
    try: GA = gaia_field(field, Fd.loc[field]); gnote = "%d Gaia DR3 stars with G < 18.5" % len(GA)
    except Exception as ex: GA = None; gnote = "Gaia NOT CHECKED: " + repr(ex)[:80]
    print(field, len(S), "candidates,", len(F), "exposure-detector measurements;", gnote, flush=True); rows = []
    mA = dict(zip(S.name, [31.4 - 2.5 * np.log10(v) if v > 0 else np.nan for v in S.f_f129]))
    for r in F.itertuples():
        if r.exp not in kof or not np.isfinite(r.x): continue
        k = kof[r.exp]; sn = r.f02 / r.e02 if r.e02 > 0 else np.nan
        for back in (1, 2, 3, 4):
            if k - back < 0: continue
            p = G.iloc[k - back]; dtm = (G.t[k] - p.t).total_seconds() / 60.0
            if dtm > 120: continue
            rec = dict(name=r.name, exp=r.exp, filt=r.filt, det=int(r.det), x=round(float(r.x), 1), y=round(float(r.y), 1), sn=round(float(sn), 1), back=back, prev=p.exp, prev_prog=p.prog, prev_filt=p.filt, prev_type=p.etype, min_before=round(dtm, 1))
            rec.update(check_pair(k - back, int(r.det), float(r.x), float(r.y), back, mA.get(r.name, np.nan), GA)); rows.append(rec)
    # positive control: Gaia stars with G < 13 placed on the detectors of the exposure before each of the first exposures of
    # the field; a fake candidate of F129 = 24 at the same pixel one exposure later must be flagged
    ctl = []; ks = sorted(set(kof[e] for e in F.exp if e in kof))[:6]
    for k in ks:
        if k < 1 or GA is None: continue
        for det in sorted(set(F.det.astype(int)))[:6]:
            c, fit, src = detcat(k - 1, det)
            if c is None: continue
            gg = GA[(GA.phot_g_mean_mag < 13) & (np.abs(GA.dec_now.values - fit[1]) < 0.2)]
            if not len(gg): continue
            xi, eta = tan_project(gg.ra_now.values, gg.dec_now.values, fit[0], fit[1]); A = poly(xi, eta); gx, gy = A @ fit[2], A @ fit[3]
            for x_, y_, g_ in zip(gx, gy, gg.phot_g_mean_mag.values):
                if 20 < x_ < 4068 and 20 < y_ < 4068:
                    q = check_pair(k - 1, det, float(x_), float(y_), 1, 24.0, GA); q.update(exp_before=G.exp[k - 1], det=det, gaia_g=round(float(g_), 2)); ctl.append(q)
    CT = pd.DataFrame(ctl)
    if len(CT):
        CT.to_csv(D + "/latent_%s_control.csv" % tag, index=False)
        print("  control: %d Gaia stars with G < 13 on a detector one exposure earlier: %d flagged; found by the L4 catalogue within 8 px: %d (median catalogue AB %.1f against median G %.1f)"
              % (len(CT), int((CT.flagged == True).sum()), int(CT.cat_ab_8px.notna().sum()) if "cat_ab_8px" in CT else 0, CT.cat_ab_8px.median() if "cat_ab_8px" in CT else np.nan, CT.gaia_g.median()), flush=True)
    else: print("  control: no Gaia star with G < 13 fell on the detectors tested", flush=True)
    P = pd.DataFrame(rows); P.to_csv(D + "/latent_%s.csv" % tag, index=False); out = []
    for name, g in P.groupby("name"):
        bad = g[(g.flagged == True) | g.status.str.startswith("not checkable")]; badexp = set(zip(bad.exp, bad.det)); det = g[g.sn >= 3].drop_duplicates(["exp", "det"])
        clean = det[[(e, d_) not in badexp for e, d_ in zip(det.exp, det.det)]]; cells = clean.assign(cell=clean.det.astype(str) + "_" + (clean.x // 16).astype(int).astype(str) + "_" + (clean.y // 16).astype(int).astype(str))
        nf = int((cells.groupby("filt").cell.nunique() >= 1).sum()); ncell = cells.cell.nunique(); fl = g[g.flagged == True]
        out.append(dict(name=name, field=field, m_f129=round(mA.get(name, np.nan), 2), n_meas=g.drop_duplicates(["exp", "det"]).shape[0], n_det3=len(det), n_pairs=len(g), n_pairs_checked=int(g.status.str.startswith("checked").sum()),
                        n_pairs_not_checkable=int(g.status.str.startswith("not checkable").sum()), n_pairs_flagged=len(fl), n_det3_clean=len(clean), n_filters_clean=nf, n_cells_clean=int(ncell),
                        brightest_star_ab=float(g.star_ab.min()) if "star_ab" in g and g.star_ab.notna().any() else np.nan, brightest_latent_ab=float(g.latent_ab.min()) if "latent_ab" in g and g.latent_ab.notna().any() else np.nan,
                        B2_from_clean_detections=bool(len(clean) >= 2 and ncell >= 2 and nf >= 2), flagged_pairs="; ".join("%s %s wfi%02d: star AB %.1f at %.1f px, %d back (%s %s), latent AB %.1f" % (a.exp, a.filt, a.det, a.star_ab, np.nanmin([a.get("cat_sep_px", np.nan), a.get("gaia_sep_px", np.nan)]), a.back, a.prev, a.prev_filt, a.latent_ab) for _, a in fl.head(6).iterrows())))
    O = pd.DataFrame(out); O.to_csv(D + "/latent_%s_summary.csv" % tag, index=False)
    print("  %s: %d candidates; pairs %d, checked %d, not checkable %d, flagged %d; candidates with any flagged pair %d; candidates whose clean detections alone satisfy B2: %d" % (field, len(O), len(P), int(P.status.str.startswith("checked").sum()),
          int(P.status.str.startswith("not checkable").sum()), int((P.flagged == True).sum()), int((O.n_pairs_flagged > 0).sum()), int(O.B2_from_clean_detections.sum())), flush=True)
    print("  not checkable reasons:", P[P.status.str.startswith("not checkable")].status.value_counts().to_dict(), flush=True)
print("done")
