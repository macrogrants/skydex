"""Field B (Euclid Q1 to Roman): third-epoch test of every clean S >= 5 object with the Legacy Surveys DR10 catalogue
(DECam, 2013-2019; served by the Legacy Surveys viewer, one small box per object). An object passes if the DR10 position,
taken at the mean of mjd_min and mjd_max, lies nearer to the position predicted from the Euclid-Roman motion than to the
Euclid position, and within max(0.10 arcsec, 0.35 x expected displacement) of the prediction; the test is informative only
if the expected displacement is >= 0.15 arcsec. Positive control: the S >= 5 stars with Gaia motions. Negative control:
the S >= 5 compact galaxies of the galaxy control.
usage: 22_euclid_third_epoch.py <name> [tag]   Output: work/pm/<name>/third_epoch<tag>.csv, third_epoch<tag>.txt
With a tag, the objects are read from work/pm/<name>/sel<tag>.csv (columns fid, grp; written by 34_euclid_null_control.py)
instead of being selected here; everything else is identical."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
from astropy.table import Table
name = sys.argv[1]; O = W + "/" + name; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
T = pd.read_parquet(O + "/pm_all.parquet")
sel = T[(T.clean_star | T.clean_gal) & (T.S >= 5)].copy()
sel["grp"] = np.where(sel.clean_gal & ~sel.clean_star, "galaxy control", np.where(np.isfinite(sel.g_pmra), "Gaia star", "star, no Gaia motion"))
if TAG:
    L = pd.read_csv(O + "/sel%s.csv" % TAG); sel = T.drop_duplicates("fid").set_index("fid").loc[L.fid.values].reset_index(); sel["grp"] = L.grp.values
URL = "https://www.legacysurvey.org/viewer/ls-dr10/cat.fits"; rows = []
for _, r in sel.iterrows():
    cd = np.cos(np.radians(r.e_dec)); b = 4.0 / 3600; t0 = time.time(); row = dict(fid=r.fid, grp=r.grp, ra=r.r_ra, dec=r.r_dec, e_ra=r.e_ra, e_dec=r.e_dec, m1=r.mag, f158=r.r_mag_f158, pmx=r.pmx, pmy=r.pmy, pm=r.pm, S=r.S,
                                                                               g_pmra=r.g_pmra, g_pmdec=r.g_pmdec, g_G=r.g_phot_g_mean_mag, c1_158=r.c1_158)
    try:
        q = requests.get(URL, params=dict(ralo="%.6f" % (r.e_ra - b / cd), rahi="%.6f" % (r.e_ra + b / cd), declo="%.6f" % (r.e_dec - b), dechi="%.6f" % (r.e_dec + b)), headers=UA, timeout=90)
        log_query("ls_dr10_cat", URL, "box %.6f %.6f" % (r.e_ra, r.e_dec), q.status_code, len(q.content), time.time() - t0)
        t = Table.read(io.BytesIO(q.content)).to_pandas() if q.status_code == 200 and len(q.content) > 2880 else pd.DataFrame()
    except Exception as e:
        log_query("ls_dr10_cat", URL, "box %.6f %.6f FAILED %s" % (r.e_ra, r.e_dec, e), -1, 0, time.time() - t0); row["ls"] = "query failed"; rows.append(row); continue
    if len(t) == 0: row["ls"] = "no DR10 source in the box"; rows.append(row); continue
    t["x"] = (t.ra - r.e_ra) * cd * 3600; t["y"] = (t.dec - r.e_dec) * 3600        # arcsec from the Euclid position
    tl = decyear(0.5 * (t.mjd_min + t.mjd_max)); dt = decyear(r.mjd) - tl          # yr between the DR10 mean epoch and Euclid
    px = -r.pmx * dt / 1e3; py = -r.pmy * dt / 1e3                                 # predicted DR10 offset
    t["dpred"] = np.hypot(t.x - px, t.y - py); t["dstat"] = np.hypot(t.x, t.y); t["exp"] = np.hypot(px, py)
    j = t.dpred.idxmin() if t.dpred.min() < t.dstat.min() else t.dstat.idxmin(); s = t.loc[j]
    row.update(ls="ok", ls_n=len(t), ls_type=s.type.decode() if isinstance(s.type, bytes) else str(s.type), ls_x=s.x, ls_y=s.y, ls_epoch=float(decyear(0.5 * (s.mjd_min + s.mjd_max))), ls_span_yr=(s.mjd_max - s.mjd_min) / 365.25,
               expected=s.exp, dpred=s.dpred, dstat=s.dstat, ls_r=22.5 - 2.5 * np.log10(max(s.flux_r, 1e-3)), ls_z=22.5 - 2.5 * np.log10(max(s.flux_z, 1e-3)),
               ls_pm_x=-1e3 * s.x / (decyear(r.mjd) - decyear(0.5 * (s.mjd_min + s.mjd_max))), ls_pm_y=-1e3 * s.y / (decyear(r.mjd) - decyear(0.5 * (s.mjd_min + s.mjd_max))))
    rows.append(row)
R = pd.DataFrame(rows)
R["informative"] = (R.ls == "ok") & (R.expected >= 0.15)
R["on_track"] = R.informative & (R.dpred < R.dstat) & (R.dpred < np.maximum(0.10, 0.35 * R.expected))
R["static"] = R.informative & ~R.on_track & (R.dstat < 0.10)
R.to_csv(O + "/third_epoch%s.csv" % TAG, index=False)
out = []
for g, d in R.groupby("grp"):
    out.append("%-22s n %3d | DR10 source found %3d | informative (expected shift >= 0.15\") %3d | on track %3d | at the Euclid position (static) %3d | neither %3d" % (
        g, len(d), (d.ls == "ok").sum(), d.informative.sum(), d.on_track.sum(), d.static.sum(), (d.informative & ~d.on_track & ~d.static).sum()))
open(O + "/third_epoch%s.txt" % TAG, "w").write("\n".join(out) + "\n"); print("\n".join(out))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
if not TAG: print(R[R.grp == "star, no Gaia motion"][["ra", "dec", "m1", "f158", "c1_158", "pmx", "pmy", "pm", "S", "ls", "ls_type", "ls_epoch", "expected", "dpred", "dstat", "ls_pm_x", "ls_pm_y", "on_track", "static"]].round(3).to_string())
