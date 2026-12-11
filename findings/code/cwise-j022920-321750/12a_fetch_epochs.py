# Fetch epoch-resolved public astrometry for one candidate: Pan-STARRS1 DR2 detections (MAST) of the PS1 object
# nearest the co-moving track, and NEOWISE-R single exposures (IRSA) within 3 arcsec of the track.
# usage: 12a_fetch_epochs.py <ra> <dec> <epoch_catwise_yr> <pmra_prim> <pmdec_prim> <out_ps1.csv> <out_neowise.csv>
import sys, io, csv, math, requests; sys.path.insert(0, "code")
from tap import tap_async
S = requests.Session(); S.headers["User-Agent"] = "python-astro-client"
ra, dec, t0, mura, mude = map(float, sys.argv[1:6]); cd = math.cos(math.radians(dec))
r = S.get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv", params=dict(ra=ra, dec=dec, radius=4 / 3600, columns="[objID,raMean,decMean,epochMean,nDetections,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag]"), timeout=120); r.raise_for_status()
rows = [x for x in csv.DictReader(io.StringIO(r.text)) if float(x["nDetections"]) >= 3]
best = None
for x in rows:
    ep = 2000 + (float(x["epochMean"]) - 51544.5) / 365.25; dt = ep - t0
    d = math.hypot((float(x["raMean"]) - ra) * cd * 3600 - mura * 1e-3 * dt, (float(x["decMean"]) - dec) * 3600 - mude * 1e-3 * dt)
    if best is None or d < best[0]: best = (d, x)
print("PS1 objects with >=3 detections within 4 arcsec:", len(rows), "| nearest to track:", best and (round(best[0], 2), best[1]))
if best:
    r = S.get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv", params=dict(objID=best[1]["objID"], columns="[objID,detectID,filterID,obsTime,ra,dec,raErr,decErr,psfFlux,psfFluxErr,psfQfPerfect,infoFlag,infoFlag2,infoFlag3]"), timeout=180); r.raise_for_status()
    open(sys.argv[6], "w").write(r.text); print("PS1 detections", r.text.count("\n") - 1)
else: open(sys.argv[6], "w").write("objID,detectID,filterID,obsTime,ra,dec,raErr,decErr,psfFlux,psfFluxErr,psfQfPerfect,infoFlag,infoFlag2,infoFlag3\n")
q = f"SELECT ra,dec,sigra,sigdec,mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,w1snr,w2snr,qual_frame,qi_fact,saa_sep,moon_masked,cc_flags,nb,na,w1rchi2 FROM neowiser_p1bs_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{3.0/3600}))=1"
t = tap_async("https://irsa.ipac.caltech.edu/TAP", q, maxrec=100000)
for c, n in (("moon_masked", 2), ("cc_flags", 4)):   # keep leading zeros of flag strings
    t[c] = [str(v).zfill(n) if str(v).isdigit() else str(v) for v in t[c]]
t.write(sys.argv[7], format="csv", overwrite=True); print("NEOWISE exposures", len(t))
