"""Euclid DR1 deep-survey MER catalogue (IRSA TAP, table euclid_dr1_mer_catalogue_deep_survey) at the positions of the vetted EDFS sources:
is there optical (VIS) flux, and is the source confirmed in the NISP bands at an earlier epoch?  Cone of 1 arcsec per source; a control cone
at a bright catalogue source is run first.  Fluxes in microjansky as served; S/N = flux / error.
usage: 20_euclid_dr1.py  -> work/highz/sel/cand_euclid_dr1.csv, cand_euclid_dr1_log.txt"""
import io, datetime, numpy as np, pandas as pd, requests
S = requests.Session(); S.headers["User-Agent"] = "python-requests"; U = "https://irsa.ipac.caltech.edu/TAP/sync"
B = ["vis", "y", "j", "h"]
cols = "object_id, ra, dec, vis_det, spurious_flag, point_like_prob, flux_vis_psf, fluxerr_vis_psf, " + ", ".join("flux_%s_%s_aper, fluxerr_%s_%s_aper" % (b, a, b, a) for b in B for a in ("1fwhm", "2fwhm")) + ", " + ", ".join("flux_%s_templfit, fluxerr_%s_templfit" % (b, b) for b in B[1:])
def cone(ra, dec, r):
    q = "SELECT %s FROM euclid_dr1_mer_catalogue_deep_survey WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (cols, ra, dec, r / 3600)
    for k in range(3):
        try:
            r_ = S.post(U, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=180)
            if r_.status_code == 200 and not r_.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r_.text))
            err = r_.text[:200]
        except Exception as e: err = str(e)
    print("query failed:", err); return None
now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"); log = ["Euclid DR1 deep-survey MER catalogue via IRSA TAP, UTC " + now]
c = cone(58.13324634, -49.18301101, 1.0); ok = c is not None and len(c) > 0
log.append("control (catalogue source at 58.13325 -49.18301): " + ("%d row(s), object_id %s" % (len(c), c.object_id.iloc[0]) if ok else "FAILED -> NOT CHECKED"))
V = pd.read_csv("work/highz/sel/vet_l2.csv", dtype={"prog": str}); V = V[(V.prog == "1062") & (V.visual != "artefact")]; rows = []
for t in V.itertuples():
    if not ok: rows.append(dict(cid=t.cid, status="NOT CHECKED")); continue
    d = cone(t.ra, t.dec, 1.0)
    if d is None: rows.append(dict(cid=t.cid, status="NOT CHECKED (query failed)")); continue
    if not len(d): rows.append(dict(cid=t.cid, status="checked", n_within_1arcsec=0)); continue
    d["sep"] = 3600 * np.hypot((d.ra - t.ra) * np.cos(np.radians(t.dec)), d.dec - t.dec); e = d.sort_values("sep").iloc[0]
    r = dict(cid=t.cid, status="checked", n_within_1arcsec=len(d), sep_arcsec=round(e.sep, 2), object_id=e.object_id, vis_det=e.vis_det, spurious_flag=e.spurious_flag, point_like_prob=e.point_like_prob,
             vis_psf_sn=round(e.flux_vis_psf / e.fluxerr_vis_psf, 1) if e.fluxerr_vis_psf > 0 else np.nan)
    for b in B:
        for a in ("1fwhm", "2fwhm"):
            f, s = e["flux_%s_%s_aper" % (b, a)], e["fluxerr_%s_%s_aper" % (b, a)]; r["%s_%s_uJy" % (b, a)] = round(f, 4); r["%s_%s_sn" % (b, a)] = round(f / s, 1) if s > 0 else np.nan
    for b in B[1:]:
        f, s = e["flux_%s_templfit" % b], e["fluxerr_%s_templfit" % b]; r["%s_templfit_uJy" % b] = round(f, 4); r["%s_templfit_sn" % b] = round(f / s, 1) if s > 0 else np.nan
    rows.append(r)
R = pd.DataFrame(rows); R.to_csv("work/highz/sel/cand_euclid_dr1.csv", index=False); open("work/highz/sel/cand_euclid_dr1_log.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log)); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); print(R.assign(cid=R.cid.str[-18:]).drop(columns=[c for c in R.columns if c.endswith("_uJy") or c in ("object_id", "status")]).to_string(index=False))
