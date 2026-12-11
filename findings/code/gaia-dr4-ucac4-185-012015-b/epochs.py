"""Gaia-independent epochs for one candidate companion where Pan-STARRS1 does not reach (dec < -30): 2MASS PSC and
CatWISE2020 (IRSA TAP), SkyMapper DR4 (SkyMapper TAP). Each position is compared with the track drawn through the
companion's Gaia DR4 position with the HOST star's DR4 motion (the brighter star of the host pair), and with the DR4 position itself (no motion). The 2MASS ->
SkyMapper positions give a proper motion that uses no Gaia data; CatWISE2020 gives its own (WISE-only) motion.
Same conventions as findings/code/gaia-dr4-hd34239-b/10_epochs.py (DR4 epoch 2017.5).
usage: python3 epochs.py <comp_ra> <comp_dec> <host_pmra> <host_pmdec> <out.json>"""
import sys, io, json, math, time, urllib.request, urllib.parse
import pandas as pd
UA = {"User-Agent": "skydex-client"}
ra0, de0, ppra, ppde = map(float, sys.argv[1:5]); OUT = sys.argv[5]; T0 = 2017.5; cd = math.cos(math.radians(de0))
def tap(url, q):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    for k in range(3):
        try: return pd.read_csv(io.StringIO(urllib.request.urlopen(urllib.request.Request(url, data=d, headers=UA), timeout=120).read().decode()))
        except Exception: time.sleep(4)
    return None  # failed lookup, reported as such
def track(t): return ra0 + ppra * (t - T0) / 3.6e6 / cd, de0 + ppde * (t - T0) / 3.6e6
def rec(src, t, ra, dec, err, **kw):
    a, d = track(t)
    return dict(src=src, t=round(t, 3), ra=ra, dec=dec, err=err, off_E=round((ra - ra0) * cd * 3600, 3), off_N=round((dec - de0) * 3600, 3),
                from_track=round(math.hypot((ra - a) * cd, dec - d) * 3600, 3), from_stationary=round(math.hypot((ra - ra0) * cd, dec - de0) * 3600, 3), **kw)
pts, status = [], {}
a, d = track(1999.0)
df = tap("https://irsa.ipac.caltech.edu/TAP/sync", f"SELECT designation,ra,dec,err_maj,jdate,j_m,j_msigcom,h_m,h_msigcom,k_m,k_msigcom,ph_qual FROM fp_psc WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{4/3600}))=1")
status["2MASS"] = "error" if df is None else f"{len(df)} rows"
for x in (df.itertuples() if df is not None else []):
    pts.append(rec("2MASS " + x.designation, 2000 + (x.jdate - 2451544.5) / 365.25, x.ra, x.dec, float(x.err_maj), J=x.j_m, eJ=x.j_msigcom, H=x.h_m, eH=x.h_msigcom, Ks=x.k_m, eKs=x.k_msigcom, q=x.ph_qual))
a, d = track(2015.5)
df = tap("https://irsa.ipac.caltech.edu/TAP/sync", f"SELECT source_name,ra,dec,sigra,sigdec,pmra,pmdec,sigpmra,sigpmdec,w1mpro,w1sigmpro,w2mpro,w2sigmpro,meanobsmjd FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{3/3600}))=1")
status["CatWISE2020"] = "error" if df is None else f"{len(df)} rows"
for x in (df.itertuples() if df is not None else []):
    pts.append(rec("CatWISE2020 " + x.source_name, 2000 + (x.meanobsmjd - 51544.5) / 365.25, x.ra, x.dec, round(math.hypot(x.sigra, x.sigdec) / math.sqrt(2), 3),
                   pmra=round(1000 * x.pmra, 1), pmdec=round(1000 * x.pmdec, 1), e_pmra=round(1000 * x.sigpmra, 1), e_pmdec=round(1000 * x.sigpmdec, 1), W1=x.w1mpro, eW1=x.w1sigmpro, W2=x.w2mpro, eW2=x.w2sigmpro))
a, d = track(2018.0)
df = tap("https://api.skymapper.nci.org.au/public/tap/sync", f"SELECT object_id,raj2000,dej2000,e_raj2000,e_dej2000,mean_epoch,i_psf,e_i_psf,z_psf,e_z_psf FROM dr4.master WHERE 1=CONTAINS(POINT('ICRS',raj2000,dej2000),CIRCLE('ICRS',{a},{d},{3/3600}))")
status["SkyMapper DR4"] = "error" if df is None else f"{len(df)} rows"
for x in (df.itertuples() if df is not None else []):
    e = max(float(x.e_raj2000), float(x.e_dej2000)) / 1000 if x.e_raj2000 == x.e_raj2000 else 0.1  # e_raj2000/e_dej2000 in mas
    pts.append(rec(f"SkyMapper DR4 {x.object_id}", 2000 + (x.mean_epoch - 51544.5) / 365.25, x.raj2000, x.dej2000, round(max(e, 0.05), 3), i=x.i_psf, ei=x.e_i_psf, z=x.z_psf, ez=x.e_z_psf))
fit = None
tm = [p for p in pts if p["src"].startswith("2MASS")]; sm = [p for p in pts if p["src"].startswith("SkyMapper")]
if tm and sm:
    p, q = tm[0], sm[0]; dt = q["t"] - p["t"]; s = math.hypot(p["err"], q["err"]) / dt * 1000
    fit = dict(method="2MASS -> SkyMapper DR4, no Gaia data", baseline_yr=round(dt, 2), pmra=round((q["ra"] - p["ra"]) * cd * 3.6e6 / dt, 1),
               pmdec=round((q["dec"] - p["dec"]) * 3.6e6 / dt, 1), err_each_axis=round(s, 1))
json.dump(dict(dr4=dict(ra=ra0, dec=de0, epoch=T0), primary_pm=[ppra, ppde], lookups=status, points=pts, nongaia_fit=fit), open(OUT, "w"), indent=1, default=str)
print(json.dumps(dict(lookups=status, fit=fit, points=[{k: v for k, v in p.items() if k in ("src", "t", "from_track", "from_stationary", "off_E", "off_N", "err")} for p in pts]), indent=1))
