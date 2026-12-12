"""Gaia-independent epochs and photometry for one candidate companion: 2MASS PSC and CatWISE2020 (IRSA TAP),
Pan-STARRS1 DR2 mean object + single detections (MAST, dec > -30), SkyMapper DR4 (dec < +2).
Each position is compared with the track through the companion's Gaia DR4 position (epoch 2017.5) using the HOST
star's DR4 motion, and with the DR4 position itself (no motion). A weighted linear fit of all non-Gaia positions
(2MASS, PS1 detections, SkyMapper mean) gives a proper motion that uses no Gaia data. Failed lookups are recorded as
'error', never as 'no match'. Adapted from the D14/D14v scripts (gaia-dr4-hd34239-b 10_epochs.py, ucac4 epochs.py).
usage: python3 epochs.py <comp_ra> <comp_dec> <host_pmra> <host_pmdec> <out.json>"""
import sys, io, json, math, time, urllib.request, urllib.parse
import numpy as np, pandas as pd
UA = {"User-Agent": "skydex-client"}
ra0, de0, ppra, ppde = map(float, sys.argv[1:5]); OUT = sys.argv[5]; T0 = 2017.5; cd = math.cos(math.radians(de0))
def get(url, data=None):
    d = urllib.parse.urlencode(data).encode() if data else None
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(url, data=d, headers=UA), timeout=120).read().decode()
        except Exception: time.sleep(4)
    return None
def tap(url, q):
    t = get(url, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
    if t is None or t.lstrip().startswith("<"): return None
    return pd.read_csv(io.StringIO(t))
def track(t): return ra0 + ppra * (t - T0) / 3.6e6 / cd, de0 + ppde * (t - T0) / 3.6e6
def rec(src, t, ra, dec, err, **kw):
    a, d = track(t)
    return dict(src=src, t=round(t, 3), ra=ra, dec=dec, err=err, off_E=round((ra - ra0) * cd * 3600, 3), off_N=round((dec - de0) * 3600, 3),
                from_track=round(math.hypot((ra - a) * cd, dec - d) * 3600, 3), from_stationary=round(math.hypot((ra - ra0) * cd, dec - de0) * 3600, 3), **kw)
pts, status, phot = [], {}, {}
a, d = track(1999.0)
df = tap("https://irsa.ipac.caltech.edu/TAP/sync", f"SELECT designation,ra,dec,err_maj,jdate,j_m,j_msigcom,h_m,h_msigcom,k_m,k_msigcom,ph_qual,cc_flg FROM fp_psc WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{3/3600}))=1")
status["2MASS"] = "error" if df is None else f"{len(df)} rows"
for x in (df.itertuples() if df is not None else []):
    pts.append(rec("2MASS " + x.designation, 2000 + (x.jdate - 2451544.5) / 365.25, x.ra, x.dec, max(float(x.err_maj), 0.08), J=x.j_m, eJ=x.j_msigcom, H=x.h_m, eH=x.h_msigcom, Ks=x.k_m, eKs=x.k_msigcom, q=x.ph_qual, cc=x.cc_flg))
a, d = track(2015.5)
df = tap("https://irsa.ipac.caltech.edu/TAP/sync", f"SELECT source_name,ra,dec,sigra,sigdec,pmra,pmdec,sigpmra,sigpmdec,w1mpro,w1sigmpro,w2mpro,w2sigmpro,meanobsmjd,ab_flags FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{3/3600}))=1")
status["CatWISE2020"] = "error" if df is None else f"{len(df)} rows"
for x in (df.itertuples() if df is not None else []):
    pts.append(rec("CatWISE2020 " + x.source_name, 2000 + (x.meanobsmjd - 51544.5) / 365.25, x.ra, x.dec, round(math.hypot(x.sigra, x.sigdec) / math.sqrt(2), 3),
                   pmra=round(1000 * x.pmra, 1), pmdec=round(1000 * x.pmdec, 1), e_pmra=round(1000 * x.sigpmra, 1), e_pmdec=round(1000 * x.sigpmdec, 1),
                   W1=x.w1mpro, eW1=x.w1sigmpro, W2=x.w2mpro, eW2=x.w2sigmpro, ab=x.ab_flags, fit=False))
if de0 > -30:
    a, d = track(2012.0)
    t = get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?" + urllib.parse.urlencode(dict(
        ra=a, dec=d, radius=2.0 / 3600, columns="[objID,raMean,decMean,epochMean,raMeanErr,decMeanErr,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag,gMeanPSFMagErr,rMeanPSFMagErr,iMeanPSFMagErr,zMeanPSFMagErr,yMeanPSFMagErr,iMeanKronMag]")))
    status["PS1 mean"] = "error" if t is None else ("0 rows" if not t.startswith("objID") else f"{t.count(chr(10)) - 1} rows")
    if t and t.startswith("objID"):
        m = pd.read_csv(io.StringIO(t), dtype={"objID": str})
        if len(m):
            m["s"] = np.hypot((m.raMean - a) * cd, m.decMean - d) * 3600; m = m.sort_values("s"); o = m.iloc[0]
            phot["PS1"] = {k: (None if pd.isna(o[k]) or o[k] < -100 else round(float(o[k]), 3)) for k in m.columns if "Mag" in k}
            phot["PS1"]["objID"] = str(o.objID); phot["PS1"]["sep_from_2012_track"] = round(float(o.s), 3)
            t2 = get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?" + urllib.parse.urlencode(dict(objID=str(o.objID), columns="[objID,obsTime,ra,dec,raErr,decErr,filterID,psfQfPerfect]")))
            status["PS1 det"] = "error" if t2 is None else "ok"
            if t2 and t2.startswith("objID"):
                for r in pd.read_csv(io.StringIO(t2)).itertuples():
                    if not (r.psfQfPerfect > 0.85): continue
                    e = max(float(np.hypot(r.raErr, r.decErr)) / math.sqrt(2), 0.03) if r.raErr == r.raErr else 0.1
                    pts.append(rec(f"PS1 det f{r.filterID}", 2000 + (r.obsTime - 51544.5) / 365.25, r.ra, r.dec, round(e, 3)))
            if not any(p["src"].startswith("PS1 det") for p in pts) and pd.notna(o.get("epochMean")):  # fallback: PS1 mean position at its mean epoch
                pts.append(rec("PS1 mean", 2000 + (o.epochMean - 51544.5) / 365.25, o.raMean, o.decMean, round(max(float(np.hypot(o.raMeanErr, o.decMeanErr)) / math.sqrt(2), 0.03), 3)))
if de0 < 2:
    a, d = track(2018.0)
    df = tap("https://api.skymapper.nci.org.au/public/tap/sync", f"SELECT object_id,raj2000,dej2000,e_raj2000,e_dej2000,mean_epoch,g_psf,r_psf,i_psf,e_i_psf,z_psf,e_z_psf FROM dr4.master WHERE 1=CONTAINS(POINT('ICRS',raj2000,dej2000),CIRCLE('ICRS',{a},{d},{3/3600}))")
    status["SkyMapper DR4"] = "error" if df is None else f"{len(df)} rows"
    for x in (df.itertuples() if df is not None else []):
        e = max(float(x.e_raj2000), float(x.e_dej2000)) / 1000 if x.e_raj2000 == x.e_raj2000 else 0.1
        pts.append(rec(f"SkyMapper DR4 {x.object_id}", 2000 + (x.mean_epoch - 51544.5) / 365.25, x.raj2000, x.dej2000, round(max(e, 0.05), 3), g=x.g_psf, r=x.r_psf, i=x.i_psf, ei=x.e_i_psf, z=x.z_psf, ez=x.e_z_psf))
fit = None
F = [p for p in pts if p.get("fit", True) and p["from_track"] < 1.5]
if len(F) >= 2 and max(p["t"] for p in F) - min(p["t"] for p in F) > 5:
    tt = np.array([p["t"] - T0 for p in F]); w = 1 / np.array([p["err"] for p in F]) ** 2
    A = np.c_[np.ones_like(tt), tt]; res = {}
    for nm, v in (("pmra", np.array([p["off_E"] for p in F])), ("pmdec", np.array([p["off_N"] for p in F]))):
        C = np.linalg.inv(A.T @ (A * w[:, None])); b = C @ (A.T @ (w * v)); r = v - A @ b
        s = math.sqrt(max(float(r @ (w * r)) / max(len(v) - 2, 1), 1.0))
        res[nm] = (round(float(b[1] * 1000), 1), round(float(math.sqrt(C[1, 1]) * s * 1000), 1))
    fit = dict(method="weighted linear fit of non-Gaia positions (2MASS, PS1 detections, SkyMapper), no Gaia data", n=len(F),
               span_yr=round(float(tt.max() - tt.min()), 2), pmra=res["pmra"], pmdec=res["pmdec"])
json.dump(dict(dr4=dict(ra=ra0, dec=de0, epoch=T0), host_pm=[ppra, ppde], lookups=status, phot=phot, points=pts, nongaia_fit=fit), open(OUT, "w"), indent=1, default=str)
print(json.dumps(dict(lookups=status, phot=phot, fit=fit, points=[{k: v for k, v in p.items() if k not in ("ra", "dec")} for p in pts if not p["src"].startswith("PS1 det")][:12],
                      n_ps1_det=sum(p["src"].startswith("PS1 det") for p in pts)), indent=1, default=str))
