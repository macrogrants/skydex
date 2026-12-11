# Stage 2: re-derive the CatWISE proper-motion zero point from bright sources within 0.12 deg of each cone centre
# (IRSA TAP), apply the final proper-motion cut, and apply the Gaia DR3 veto. Works on real and control lists alike.
# usage: PM_FLOOR=<mas/yr> 05_refine.py <stage1.csv> <out.csv>
import sys, os, numpy as np; sys.path.insert(0, "code")
from tap import tap_async, votable_bytes
from astropy.table import Table, vstack
B = "https://irsa.ipac.caltech.edu/TAP"
import os
FLOOR = float(os.environ.get("PM_FLOOR", "10.0"))   # mas/yr; final value set by 05b_calibrate.py (see THRESHOLDS.txt)
ZPQ = """SELECT u.cid, c.pmra, c.pmdec, c.w1mpro_pm FROM catwise_2020 c, TAP_UPLOAD.cen u
WHERE CONTAINS(POINT('ICRS',c.ra,c.dec), CIRCLE('ICRS',u.ra,u.dec,0.12))=1
AND c.sigpmra < 0.015 AND c.sigpmdec < 0.015 AND c.w1mpro_pm > 8 AND c.w1mpro_pm < 14.5"""
GQ = """SELECT u.cid, g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.phot_rp_mean_mag, g.parallax, g.parallax_error,
g.pmra, g.pmdec, g.astrometric_params_solved FROM gaia_dr3_source g, TAP_UPLOAD.cand u
WHERE CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',u.ra,u.dec,0.0014))=1"""
def clipmed(x, y):
    for _ in range(3):
        mx, my = np.median(x), np.median(y)
        sx = 1.4826 * np.median(np.abs(x - mx)) + 1e-6; sy = 1.4826 * np.median(np.abs(y - my)) + 1e-6
        k = (np.abs(x - mx) < 3 * sx) & (np.abs(y - my) < 3 * sy)
        if k.sum() < 8: break
        x, y = x[k], y[k]
    n = len(x)
    return np.median(x), np.median(y), 1.253 * np.std(x) / np.sqrt(n), 1.253 * np.std(y) / np.sqrt(n), n
def field_zp(ids, ra, dec, chunk=150):
    """ids, ra, dec of unique cone centres -> dict id -> (zx, zy, ex, ey, n) in mas/yr"""
    out = {}
    for i in range(0, len(ids), chunk):
        up = Table({"cid": np.arange(i, min(i + chunk, len(ids))), "ra": ra[i:i + chunk], "dec": dec[i:i + chunk]})
        r = tap_async(B, ZPQ, uploads={"cen": votable_bytes(up)}, fmt="csv", maxrec=5000000)
        cid = np.array(r["cid"]); px = np.array(r["pmra"], float) * 1000; py = np.array(r["pmdec"], float) * 1000
        for c in np.unique(cid):
            m = (cid == c) & (np.abs(px) < 300) & (np.abs(py) < 300)
            if m.sum() >= 8: out[ids[c]] = clipmed(px[m], py[m])
        print("zp chunk", i, len(r), flush=True)
    return out
def gaia_veto(ra, dec, chunk=2000):
    gmin = np.full(len(ra), np.nan); gid = np.zeros(len(ra), dtype="int64"); gsep = np.full(len(ra), np.nan)
    gplx = np.full(len(ra), np.nan); gpmra = np.full(len(ra), np.nan); gpmdec = np.full(len(ra), np.nan)
    for i in range(0, len(ra), chunk):
        up = Table({"cid": np.arange(i, min(i + chunk, len(ra))), "ra": ra[i:i + chunk], "dec": dec[i:i + chunk]})
        r = tap_async(B, GQ, uploads={"cand": votable_bytes(up)}, fmt="csv", maxrec=5000000)
        for row in r:
            c = int(row["cid"]); g = float(row["phot_g_mean_mag"]) if row["phot_g_mean_mag"] is not np.ma.masked else 99.0
            d = np.hypot((row["ra"] - ra[c]) * np.cos(np.radians(dec[c])), row["dec"] - dec[c]) * 3600
            if d > 3.5: continue
            if np.isnan(gmin[c]) or g < gmin[c]:
                gmin[c] = g; gid[c] = int(row["source_id"]); gsep[c] = d
                for arr, k in ((gplx, "parallax"), (gpmra, "pmra"), (gpmdec, "pmdec")):
                    arr[c] = float(row[k]) if row[k] is not np.ma.masked else np.nan
        print("gaia chunk", i, len(r), flush=True)
    return gmin, gid, gsep, gplx, gpmra, gpmdec
if __name__ == "__main__":
    t = Table.read(sys.argv[1])
    print("stage-1 rows", len(t))
    cp, ix = np.unique(np.array(t["cone_pid"]), return_index=True)
    zp = field_zp(list(cp), np.array(t["prim_ra"], float)[ix], np.array(t["prim_dec"], float)[ix])
    n = len(t); zx = np.zeros(n); zy = np.zeros(n); ex = np.zeros(n); ey = np.zeros(n); nz = np.zeros(n, int)
    for k, c in enumerate(np.array(t["cone_pid"])):
        if c in zp: zx[k], zy[k], ex[k], ey[k], nz[k] = zp[c]
        else: zx[k], zy[k], ex[k], ey[k], nz[k] = t["zp1_ra"][k], t["zp1_dec"][k], 15.0, 15.0, 0
    t["zp_ra"] = zx; t["zp_dec"] = zy; t["zp_err_ra"] = ex; t["zp_err_dec"] = ey; t["zp_n"] = nz
    t["pmra_cw_corr"] = t["pmra_cw"] - zx; t["pmdec_cw_corr"] = t["pmdec_cw"] - zy
    t["sig_ra"] = np.sqrt((1.5 * t["sigpmra_cw"]) ** 2 + FLOOR ** 2 + ex ** 2)
    t["sig_dec"] = np.sqrt((1.5 * t["sigpmdec_cw"]) ** 2 + FLOOR ** 2 + ey ** 2)
    dx = t["pmra_cw_corr"] - t["pmra_prim"]; dy = t["pmdec_cw_corr"] - t["pmdec_prim"]; mu = np.hypot(t["pmra_prim"], t["pmdec_prim"])
    t["dmu"] = np.hypot(dx, dy); t["mu_prim"] = mu
    ok = (np.abs(dx) <= 2.5 * t["sig_ra"]) & (np.abs(dy) <= 2.5 * t["sig_dec"]) & ((t["sig_ra"] + t["sig_dec"]) / 2 <= mu / 4) & (t["dmu"] <= 0.35 * mu)
    print("pass final PM cut", int(ok.sum()), "weighted", float(np.sum(t["weight"][ok])))
    t = t[ok]
    if len(t):
        g = gaia_veto(np.array(t["ra"], float), np.array(t["dec"], float))
        t["gaia_g"], t["gaia_id"], t["gaia_sep"], t["gaia_plx"], t["gaia_pmra"], t["gaia_pmdec"] = g
        veto = np.isfinite(t["gaia_g"]) & (t["gaia_g"] < 20.0) & (t["gaia_sep"] <= 2.5 + np.hypot(t["pmra_prim"], t["pmdec_prim"]) * 1.2e-3)
        t["gaia_veto"] = veto
        print("Gaia G<20 counterpart (vetoed)", int(veto.sum()), "survive", int((~veto).sum()), "weighted survive", float(np.sum(t["weight"][~veto])))
    t.write(sys.argv[2], overwrite=True)
