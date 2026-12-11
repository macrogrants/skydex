# Follow-up of survivors: multi-survey photometry and astrometry at each candidate.
#   2MASS, AllWISE, Gaia DR3: VizieR (CfA mirror; it returned no rows for PS1/VHS/UKIDSS/SDSS on 2026-12-09, so those
#   come from their home archives). Pan-STARRS1 DR2 mean objects: MAST catalogs API. UKIDSS LAS DR11PLUS, UHS DR2:
#   WFCAM Science Archive; VHS DR6: VISTA Science Archive (both through astroquery). A lookup that fails is recorded
#   under "failed" and is never treated as a non-detection.
# usage: 07_followup.py <refined.csv> <outdir>
import sys, os, io, time, json, numpy as np, requests
from astropy.table import Table
from astropy.time import Time
S = requests.Session(); S.headers["User-Agent"] = "python-astro-client"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
# catalogue -> (ra col, dec col, epoch getter, band map)
def yr_from_mjd(m): return 2000.0 + (m - 51544.5) / 365.25
CATS = {
 "II/246/out":     dict(cols="RAJ2000,DEJ2000,JD,Jmag,e_Jmag,Hmag,e_Hmag,Kmag,e_Kmag,Qflg,Cflg", ep=lambda r: yr_from_mjd(float(r["JD"]) - 2400000.5), ep_default=None, name="2MASS"),
 "II/328/allwise": dict(cols="RAJ2000,DEJ2000,W1mag,e_W1mag,W2mag,e_W2mag,pmRA,e_pmRA,pmDE,e_pmDE,ccf,ex", ep=lambda r: 2010.5, ep_default=2010.5, name="AllWISE"),
 "I/355/gaiadr3":  dict(cols="RA_ICRS,DE_ICRS,Source,Gmag,RPmag,Plx,e_Plx,pmRA,pmDE", ep=lambda r: 2016.0, ep_default=2016.0, name="GaiaDR3"),
}
def viz(cat, ra, dec, rad, tries=3):
    p = {"-source": cat, "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": f"{rad:.1f}", "-out.max": "50", "-out": CATS[cat]["cols"], "-c.eq": "J2000"}
    for k in range(tries):
        try:
            r = S.get(VIZ, params=p, timeout=90)
            if r.status_code != 200: raise RuntimeError(r.status_code)
            if "#INFO" not in r.text and "#RESOURCE" not in r.text and "VizieR" not in r.text: raise RuntimeError("bad page")
            lines = [l for l in r.text.split("\n") if l and not l.startswith("#")]
            if len(lines) < 4: return []
            hdr = lines[0].split("\t"); out = []
            for l in lines[3:]:
                v = l.split("\t")
                if len(v) == len(hdr): out.append(dict(zip(hdr, [x.strip() for x in v])))
            return out
        except Exception as e:
            err = e; time.sleep(3 * (k + 1))
    return None   # lookup failed: "not checked"
from astropy.coordinates import SkyCoord
import astropy.units as u
def ps1(ra, dec, rad):
    cols = "[objName,raMean,decMean,epochMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,iMeanPSFMagErr,zMeanPSFMag,zMeanPSFMagErr,yMeanPSFMag,yMeanPSFMagErr,iMeanKronMag,zMeanKronMag,qualityFlag]"
    for k in range(3):
        try:
            r = S.get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv", params=dict(ra=ra, dec=dec, radius=rad / 3600, columns=cols), timeout=90)
            if r.status_code != 200: raise RuntimeError(r.status_code)
            if not r.text.strip(): return []
            t = Table.read(io.BytesIO(r.content), format="csv")
            return [dict(RAJ2000=float(x["raMean"]), DEJ2000=float(x["decMean"]), mjd=float(x["epochMean"]), **{c: (float(x[c]) if c != "objName" else str(x[c])) for c in t.colnames if c not in ("raMean", "decMean", "epochMean")}) for x in t]
        except Exception as e:
            time.sleep(3 * (k + 1))
    return None
def wfau(kind, ra, dec, rad):
    try:
        c = SkyCoord(ra, dec, unit="deg")
        if kind == "VHS":
            from astroquery.vsa import Vsa
            t = Vsa.query_region(c, radius=rad * u.arcsec, programme_id="VHS", database="VHSDR6")
            keep = ["ra", "dec", "jMjd", "ksMjd", "yAperMag3", "yAperMag3Err", "jAperMag3", "jAperMag3Err", "hAperMag3", "hAperMag3Err", "ksAperMag3", "ksAperMag3Err", "mergedClass"]
        else:
            from astroquery.ukidss import Ukidss
            Ukidss.programmes_short["UHS"] = 107
            if kind == "UKIDSS-LAS":
                t = Ukidss.query_region(c, radius=rad * u.arcsec, programme_id="LAS", database="UKIDSSDR11PLUS")
                keep = ["ra", "dec", "epoch", "yAperMag3", "yAperMag3Err", "j_1AperMag3", "j_1AperMag3Err", "hAperMag3", "hAperMag3Err", "kAperMag3", "kAperMag3Err", "mergedClass"]
            else:
                t = Ukidss.query_region(c, radius=rad * u.arcsec, programme_id="UHS", database="UHSDR2")
                keep = ["ra", "dec", "jMjd", "kMjd", "jAperMag3", "jAperMag3Err", "kAperMag3", "kAperMag3Err", "mergedClass"]
        out = []
        for x in t:
            d = {k: float(x[k]) for k in keep if k in t.colnames}
            d["RAJ2000"] = d.pop("ra"); d["DEJ2000"] = d.pop("dec"); out.append(d)
        return out
    except Exception as e:
        print("   wfau", kind, "failed:", repr(e)[:200], flush=True)
        return None
def ep_of(name, r):
    if name == "PS1": return yr_from_mjd(r["mjd"])
    if name == "UKIDSS-LAS": return r.get("epoch", np.nan)
    for k in ("jMjd", "ksMjd", "kMjd"):
        if k in r and np.isfinite(r[k]) and r[k] > 50000: return yr_from_mjd(r[k])
    return np.nan
def fnum(x):
    try: return float(x)
    except Exception: return np.nan
if __name__ == "__main__":
    t = Table.read(sys.argv[1]); outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    res = []
    for row in t:
        name = str(row["source_name"]); ra0 = float(row["ra"]); dec0 = float(row["dec"]); t0 = yr_from_mjd(float(row["meanobsmjd"]))
        mura = float(row["pmra_prim"]); mude = float(row["pmdec_prim"]); mu = np.hypot(mura, mude)
        rad = 4.0 + mu * 1e-3 * 18
        fn = f"{outdir}/{name}.json"
        if os.path.exists(fn): res.append(json.load(open(fn))); continue
        rec = dict(source_name=name, ra=ra0, dec=dec0, epoch_cw=t0, cats={}, failed=[])
        sources = [(d["name"], (lambda cat=cat: viz(cat, ra0, dec0, rad)), d["ep"], d["ep_default"]) for cat, d in CATS.items()]
        sources += [("PS1", lambda: ps1(ra0, dec0, rad), lambda r: ep_of("PS1", r), 2012.5),
                    ("VHS", lambda: wfau("VHS", ra0, dec0, rad) if dec0 < 5 else [], lambda r: ep_of("VHS", r), 2013.5),
                    ("UKIDSS-LAS", lambda: wfau("UKIDSS-LAS", ra0, dec0, rad) if -3 < dec0 < 17 or (dec0 > 20 and dec0 < 40) else [], lambda r: ep_of("UKIDSS-LAS", r), 2009.0),
                    ("UHS", lambda: wfau("UHS", ra0, dec0, rad) if dec0 > -1 else [], lambda r: ep_of("UHS", r), 2015.0)]
        for cname, getter, epf, epd in sources:
            rows = getter()
            if rows is None: rec["failed"].append(cname); continue
            ent = []
            for r in rows:
                rak = "RAJ2000" if "RAJ2000" in r else "RA_ICRS"; dek = "DEJ2000" if "DEJ2000" in r else "DE_ICRS"
                ra = fnum(r[rak]); de = fnum(r[dek])
                try: ep = epf(r)
                except Exception: ep = epd
                if ep is None or not np.isfinite(ep) or ep < 1990 or ep > 2027: ep = epd
                dt = ep - t0
                pra = ra0 + mura * 1e-3 * dt / 3600 / np.cos(np.radians(dec0)); pde = dec0 + mude * 1e-3 * dt / 3600
                d_track = np.hypot((ra - pra) * np.cos(np.radians(dec0)), de - pde) * 3600
                d_static = np.hypot((ra - ra0) * np.cos(np.radians(dec0)), de - dec0) * 3600
                e = dict(ra=ra, dec=de, epoch=ep, d_track=d_track, d_static=d_static, shift_expected=mu * 1e-3 * abs(dt))
                e.update({k: v for k, v in r.items() if k not in (rak, dek)})
                ent.append(e)
            rec["cats"][cname] = ent
            time.sleep(0.2)
        json.dump(rec, open(fn, "w"), indent=1); res.append(rec)
        print(name, {k: len(v) for k, v in rec["cats"].items()}, "failed", rec["failed"], flush=True)
