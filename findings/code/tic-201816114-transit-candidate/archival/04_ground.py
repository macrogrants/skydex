"""D11 step 4: resolved or multi-band single-epoch photometry from public surveys, folded on the TESS ephemeris.
Surveys (each wrapped so that a failure is recorded as 'unreachable', never as 'no data'):
  NSC DR2 single-epoch measurements (NOIRLab Astro Data Lab TAP; DECam incl. DES exposures), SkyMapper DR4 photometry table
  (ANU TAP), Pan-STARRS DR2 detections (MAST catalogs API), ZTF light curves (IRSA; Dec > -28), SuperWASP time series
  (NASA Exoplanet Archive TAP), VHS (Data Lab).
Times: MJD (UTC, mid-exposure where the survey gives it) -> BJD_TDB with astropy. A point is 'in transit' when
|t - t_mid| < 0.5 * T14 * 0.8 (inner 80 per cent), 'near' when within 0.5 * T14 + ephemeris error.
Usage: 04_ground.py <tic>"""
import sys, json, csv, io, time, numpy as np, requests, warnings
warnings.filterwarnings("ignore")
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation
import astropy.units as u
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; F = json.load(open(f"fit_{tic}.json")); fp = F.get("density_prior") or F["density_free"]
P, eP = fp["P_d"]; T0, eT0 = fp["T0_btjd"]; T14 = fp["T14_h"][0] / 24; ra, dec = C["ra"], C["dec"]; sc = SkyCoord(ra, dec, unit="deg")
UA = {"User-Agent": "python-requests (archive-check)"}
def bjd(mjd):
    t = Time(np.atleast_1d(np.array(mjd, float)), format="mjd", scale="utc", location=EarthLocation.of_site("ctio")); return (t.tdb + t.light_travel_time(sc)).jd - 2457000.0
def fold(mjd):
    b = bjd(mjd); n = np.round((b - T0) / P); dt = b - T0 - n * P; return b, n.astype(int), dt, np.hypot(eT0, n * eP)
def tap(url, q, fmt="csv", post=True, timeout=180):
    d = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": q}
    r = requests.post(url, data=d, headers=UA, timeout=timeout) if post else requests.get(url, params=d, headers=UA, timeout=timeout); time.sleep(1)
    if r.status_code != 200 or r.text.lstrip().startswith("<"): raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
    return list(csv.DictReader(io.StringIO(r.text)))
def summarise(rows, kt, km, ke, kf, extra=()):
    """rows -> per-filter medians and the points in or near transit."""
    if not rows: return dict(n=0)
    mjd = np.array([float(r[kt]) for r in rows]); b, n, dt, et = fold(mjd); o = dict(n=len(rows), filters={}, in_transit=[], near_transit=[], mjd_range=[round(float(mjd.min()), 1), round(float(mjd.max()), 1)])
    for f in sorted({r[kf] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r[kf] == f]; m = np.array([float(rows[i][km]) for i in idx]); e = np.array([float(rows[i][ke] or "nan") for i in idx]); out = np.abs(dt[idx]) > 0.5 * T14 + 3 * et[idx] + 0.01
        good = np.isfinite(m) & (m > 5) & (m < 30); med = float(np.median(m[good & out])) if (good & out).sum() else float("nan"); sd = float(1.4826 * np.median(np.abs(m[good & out] - med))) if (good & out).sum() > 2 else float("nan")
        o["filters"][f] = dict(n=int(good.sum()), median_mag=round(med, 3), robust_scatter_mag=round(sd, 3), median_err_mag=round(float(np.nanmedian(e[good])), 3) if good.sum() else None)
        for j, i in enumerate(idx):
            if not good[j]: continue
            rec = dict(filter=f, mjd=round(float(mjd[i]), 5), btjd=round(float(b[i]), 5), cycle=int(n[i]), dt_h=round(24 * float(dt[i]), 2), ephem_err_h=round(24 * float(et[i]), 2), mag=round(float(m[j]), 3), err=round(float(e[j]), 3), dmag_vs_median=round(float(m[j] - med), 3), **{x: rows[i].get(x) for x in extra})
            if abs(dt[i]) < 0.4 * T14: o["in_transit"].append(rec)
            elif abs(dt[i]) < 0.5 * T14 + 2 * et[i]: o["near_transit"].append(rec)
    return o
out = dict(tic=tic, P=P, T0=T0, T14_h=round(24 * T14, 2)); r6 = 6 / 3600
def run(name, fn):
    try: out[name] = fn(); print(name, json.dumps(out[name])[:1500], flush=True)
    except Exception as e: out[name] = dict(status="unreachable or failed", error=repr(e)[:300]); print(name, out[name], flush=True)
DL = "https://datalab.noirlab.edu/tap/sync"
def nsc():
    ob = tap(DL, f"SELECT id,ra,dec,ndet,gmag,rmag,imag,zmag,fwhm,class_star FROM nsc_dr2.object WHERE 't'=q3c_radial_query(ra,dec,{ra},{dec},{r6})")
    if not ob: return dict(status="ok", objects=[], n=0)
    ids = ",".join("'%s'" % x["id"] for x in ob); ms = tap(DL, f"SELECT objectid,mjd,filter,mag_auto,magerr_auto,mag_aper2,magerr_aper2,fwhm,flags,ra,dec FROM nsc_dr2.meas WHERE objectid IN ({ids})", timeout=240)
    o = dict(status="ok", objects=ob); o.update(summarise(ms, "mjd", "mag_auto", "magerr_auto", "filter", ("objectid", "fwhm", "flags"))); return o
def skymapper():
    U = "https://api.skymapper.nci.org.au/public/tap/sync"
    ob = tap(U, f"SELECT object_id,raj2000,dej2000,g_psf,r_psf,i_psf,z_psf,ngood FROM dr4.master WHERE 1=CONTAINS(POINT('ICRS',raj2000,dej2000),CIRCLE('ICRS',{ra},{dec},{r6}))")
    if not ob: return dict(status="ok", objects=[], n=0)
    ids = ",".join(x["object_id"] for x in ob); ms = tap(U, f"SELECT p.object_id,p.image_id,p.filter,p.mag_psf,p.e_mag_psf,p.flags,i.date,i.exp_time FROM dr4.photometry p JOIN dr4.images i ON p.image_id=i.image_id WHERE p.object_id IN ({ids})")
    for x in ms: x["mjd"] = float(x["date"]) + float(x["exp_time"]) / 172800
    o = dict(status="ok", objects=ob); o.update(summarise(ms, "mjd", "mag_psf", "e_mag_psf", "filter", ("object_id", "flags", "exp_time"))); return o
def ps1():
    if dec < -31: return dict(status="outside survey (Dec < -30)")
    r = requests.get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv", params=dict(ra=ra, dec=dec, radius=r6, columns="[objID,obsTime,filterID,psfFlux,psfFluxErr,psfQfPerfect,ra,dec,expTime]"), headers=UA, timeout=180); time.sleep(1)
    if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code} {r.text[:200]}")
    rows = [x for x in csv.DictReader(io.StringIO(r.text)) if float(x["psfFlux"] or 0) > 0]
    for x in rows: f = float(x["psfFlux"]); x["mag"] = 8.9 - 2.5 * np.log10(f); x["err"] = 1.0857 * float(x["psfFluxErr"]) / f; x["filter"] = "grizy"[int(x["filterID"]) - 1]; x["mjd"] = float(x["obsTime"]) + float(x["expTime"]) / 172800
    o = dict(status="ok"); o.update(summarise(rows, "mjd", "mag", "err", "filter", ("objID", "psfQfPerfect"))); return o
def ztf():
    if dec < -28: return dict(status="outside survey (Dec < -28)")
    r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves", params=dict(POS=f"CIRCLE {ra} {dec} 0.0006", FORMAT="csv", BAD_CATFLAGS_MASK=32768), headers=UA, timeout=300); time.sleep(1)
    if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code} {r.text[:200]}")
    rows = list(csv.DictReader(io.StringIO(r.text))); o = dict(status="ok"); open(f"ztf_{tic}.csv", "w").write(r.text)
    o.update(summarise(rows, "mjd", "mag", "magerr", "filtercode", ("oid", "catflags"))); return o
def wasp():
    rows = tap("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", f"SELECT * FROM superwasptimeseries WHERE ra BETWEEN {ra-0.01} AND {ra+0.01} AND dec BETWEEN {dec-0.006} AND {dec+0.006}")
    return dict(status="ok", n=len(rows), rows=[{k: v for k, v in list(x.items())[:8]} for x in rows[:3]])
def vhs():
    rows = tap(DL, f"SELECT * FROM vhs_dr5.vhs_cat_v3 WHERE 't'=q3c_radial_query(ra2000,dec2000,{ra},{dec},{r6})")
    o = dict(status="ok", n=len(rows), epochs=[])
    for x in rows:
        for b_ in ("y", "j", "h", "ks"):
            if x.get(b_ + "mjd") not in (None, "", "NaN") and float(x[b_ + "mjd"]) > 0:
                bb, n, dt, et = fold([float(x[b_ + "mjd"])]); o["epochs"].append(dict(band=b_, mjd=round(float(x[b_ + "mjd"]), 4), dt_h=round(24 * float(dt[0]), 2), in_transit=bool(abs(dt[0]) < 0.4 * T14), apermag3=x.get(b_ + "apermag3"), err=x.get(b_ + "apermag3err")))
    return o
for nm, fn in (("NSC_DR2", nsc), ("SkyMapper_DR4", skymapper), ("PanSTARRS_DR2_detections", ps1), ("ZTF", ztf), ("SuperWASP", wasp), ("VHS_DR5", vhs)): run(nm, fn)
json.dump(out, open(f"ground_{tic}.json", "w"), indent=1)
