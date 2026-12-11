"""Independent epochs for one candidate companion: 2MASS PSC (IRSA), Pan-STARRS1 DR2 single detections (MAST),
VHS DR6 (VSA TAP, where covered), CatWISE2020 (IRSA). Positions are compared with the track predicted from the
companion's own Gaia DR4 position + motion and with the track using the PRIMARY's DR4 motion. A weighted linear fit
of the non-Gaia positions (2MASS + PS1 detections + VHS) gives a Gaia-independent proper motion.
usage: python3 10_epochs.py <comp_ra> <comp_dec> <pmra> <pmdec> <prim_pmra> <prim_pmdec> <out.json>   (DR4 epoch 2017.5)"""
import sys, io, json, math, time, urllib.request, urllib.parse
import numpy as np, pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (generic research client)"}
ra0, de0, pmra, pmde, ppra, ppde = map(float, sys.argv[1:7]); OUT = sys.argv[7]; T0 = 2017.5
cosd = math.cos(math.radians(de0))
def get(url, data=None, timeout=120):
    d = urllib.parse.urlencode(data).encode() if data else None
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(url, data=d, headers=UA), timeout=timeout).read().decode()
        except Exception: time.sleep(4)
    return ""
def pred(t, pa, pd_):
    return ra0 + pa * (t - T0) / 3.6e6 / cosd, de0 + pd_ * (t - T0) / 3.6e6
def off(ra, de, t):  # offsets (arcsec, E and N) from the companion's own DR4 track and from the primary-motion track
    a1, d1 = pred(t, pmra, pmde); a2, d2 = pred(t, ppra, ppde)
    return ((ra - a1) * cosd * 3600, (de - d1) * 3600, (ra - a2) * cosd * 3600, (de - d2) * 3600)
pts = []
# 2MASS
a, d = pred(1999.0, pmra, pmde)
t = get("https://irsa.ipac.caltech.edu/TAP/sync", {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY":
        f"SELECT ra,dec,err_maj,jdate,j_m,h_m,k_m,ph_qual,cc_flg,designation FROM fp_psc WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{4/3600}))=1"})
if t.startswith("ra"):
    df = pd.read_csv(io.StringIO(t))
    for r in df.itertuples():
        ep = 2000.0 + (r.jdate - 2451544.5) / 365.25
        pts.append(dict(src="2MASS " + r.designation, t=ep, ra=r.ra, dec=r.dec, err=max(r.err_maj, 0.08), mag=f"J={r.j_m} H={r.h_m} Ks={r.k_m} q={r.ph_qual} cc={r.cc_flg}"))
# PS1 detections of the nearest mean object
a, d = pred(2012.0, pmra, pmde)
t = get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?" + urllib.parse.urlencode(dict(ra=a, dec=d, radius=1.5 / 3600, columns="[objID,raMean,decMean,nDetections]")))
ps_obj = None
if t.startswith("objID"):
    m = pd.read_csv(io.StringIO(t))
    if len(m):
        m["s"] = np.hypot((m.raMean - a) * cosd, m.decMean - d) * 3600; m = m.sort_values(["s"]); ps_obj = int(m.objID.iloc[0])
if ps_obj:
    t = get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?" + urllib.parse.urlencode(dict(objID=ps_obj, columns="[objID,obsTime,ra,dec,raErr,decErr,filterID,psfFlux,psfQfPerfect]")))
    if t.startswith("objID"):
        for r in pd.read_csv(io.StringIO(t)).itertuples():
            if not (r.psfQfPerfect > 0.85): continue
            ep = 2000.0 + (r.obsTime - 51544.5) / 365.25
            e = max(float(np.hypot(r.raErr, r.decErr)) / math.sqrt(2), 0.03) if r.raErr == r.raErr else 0.1
            pts.append(dict(src=f"PS1 det f{r.filterID}", t=ep, ra=r.ra, dec=r.dec, err=e, mag=""))
# VHS DR6 (box query; VSA TAP has no CONTAINS)
a, d = pred(2013.0, pmra, pmde); h = 3 / 3600
if True:
    t = get("http://tap.roe.ac.uk/vsa/sync", {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY":
            f"SELECT ra,dec,jAperMag3,hAperMag3,ksAperMag3,jAperMag3Err,ksAperMag3Err FROM VHSDR6.vhsSource WHERE ra BETWEEN {a - h / cosd} AND {a + h / cosd} AND dec BETWEEN {d - h} AND {d + h}"})
vhs = []
if t.startswith("ra"):
    for r in pd.read_csv(io.StringIO(t)).itertuples():
        vhs.append(dict(ra=r.ra, dec=r.dec, J=r.jAperMag3, H=r.hAperMag3, Ks=r.ksAperMag3, eJ=r.jAperMag3Err, eKs=r.ksAperMag3Err))
        pts.append(dict(src="VHS DR6 (epoch ~2013, assumed 2013.0)", t=2013.0, ra=r.ra, dec=r.dec, err=0.1, mag=f"J={r.jAperMag3:.3f} Ks={r.ksAperMag3:.3f}"))
# fit: positions relative to the DR4 position, linear in time (non-Gaia points only)
fit = None
P = [p for p in pts]
if len(P) >= 3 and max(p["t"] for p in P) - min(p["t"] for p in P) > 2:
    tt = np.array([p["t"] - T0 for p in P]); w = 1 / np.array([p["err"] for p in P]) ** 2
    x = np.array([(p["ra"] - ra0) * cosd * 3600 for p in P]); y = np.array([(p["dec"] - de0) * 3600 for p in P])
    A = np.c_[np.ones_like(tt), tt]; W = np.diag(w)
    res = {}
    for nm, v in (("pmra", x), ("pmdec", y)):
        C = np.linalg.inv(A.T @ W @ A); b = C @ A.T @ W @ v
        r = v - A @ b; chi2 = float(r @ W @ r); dof = max(len(v) - 2, 1); s = math.sqrt(max(chi2 / dof, 1.0))
        res[nm] = (float(b[1] * 1000), float(math.sqrt(C[1, 1]) * s * 1000))
    fit = dict(n=len(P), span_yr=float(tt.max() - tt.min()), pmra=res["pmra"], pmdec=res["pmdec"])
for p in pts:
    p["off_own_E"], p["off_own_N"], p["off_prim_E"], p["off_prim_N"] = [round(float(v), 3) for v in off(p["ra"], p["dec"], p["t"])]
json.dump(dict(dr4=dict(ra=ra0, dec=de0, pmra=pmra, pmdec=pmde, epoch=T0), primary_pm=[ppra, ppde], ps1_objID=ps_obj,
               points=pts, vhs=vhs, nongaia_fit=fit), open(OUT, "w"), indent=1, default=str)
print(json.dumps(dict(n_points=len(pts), fit=fit, vhs=vhs, twomass=[p for p in pts if p["src"].startswith("2MASS")]), indent=1, default=str))
