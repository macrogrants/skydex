"""Second host/redshift pass for the program-1084 candidates P1084_T57 and P1084_T60 (adapted from c1020_host2.py), through endpoints that answered on 2026-12-11 (VizieR TAP at CDS, the SDSS
SkyServer and NOIRLab Data Lab did not): VizieR ASU at the CfA mirror for SDSS DR16 (V/154: photometry, photometric and spectroscopic
redshift) and the Legacy Surveys DR8 photometric redshifts of Duncan 2022 (VII/292); the Legacy Surveys viewer's DESI DR1 and SDSS
spectra layers.  Each path is first run on a control position.  Anonymous, generic client.
usage: p1084_host2.py <id>  -> work/transients2/p1084_t/<id>/host2.json"""
import sys, requests, io, json, time, numpy as np, pandas as pd
UA = {"User-Agent": "python-requests"}; CID = sys.argv[1]; RA, DEC = {"P1084_T57": (265.096375, 73.050169), "P1084_T60": (264.882793, 72.960745)}[CID]; out = {}
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def sep(ra1, dec1, ra2, dec2): return 3600 * np.hypot((np.asarray(ra2, float) - ra1) * np.cos(np.radians(dec1)), np.asarray(dec2, float) - dec1)
def viz(src, ra, dec, rad, cols="**"):
    r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": src, "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": str(rad), "-out": cols, "-out.max": "50"}, headers=UA, timeout=(20, 90)); r.raise_for_status()
    blocks = []; cur = []
    for l in r.text.splitlines():
        if l.startswith("#") or not l.strip():
            if cur: blocks.append(cur); cur = []
            continue
        cur.append(l)
    if cur: blocks.append(cur)
    res = []
    for b in blocks:
        if len(b) < 4: continue
        hdr = b[0].split("\t"); rows = [x.split("\t") for x in b[3:]]; d = pd.DataFrame(rows, columns=hdr).apply(lambda s: s.str.strip())
        rc = [c for c in d.columns if c in ("RA_ICRS", "RAJ2000", "RAdeg")][0]; dc = [c for c in d.columns if c in ("DE_ICRS", "DEJ2000", "DEdeg")][0]
        d["sep_arcsec"] = np.round(sep(ra, dec, pd.to_numeric(d[rc]), pd.to_numeric(d[dc])), 2); res += d.sort_values("sep_arcsec").to_dict("records")
    return res
def viewer(layer, ra, dec, half):
    dr = half / 3600 / np.cos(np.radians(dec)); dd = half / 3600
    r = requests.get("https://www.legacysurvey.org/viewer/%s/1/cat.json" % layer, params=dict(ralo=ra - dr, rahi=ra + dr, declo=dec - dd, dechi=dec + dd), headers=UA, timeout=(20, 60)); r.raise_for_status(); j = r.json()
    return [dict(ra=a, dec=b, name=n, sep_arcsec=round(float(sep(ra, dec, a, b)), 2)) for (a, b), n in zip(j.get("rd", []), j.get("name", []))]
def step(name, fn):
    try: out[name] = dict(status="OK", time=now(), result=fn())
    except Exception as e: out[name] = dict(status="FAILED", time=now(), error=repr(e)[:300])
    print(name, json.dumps(out[name], default=str)[:2500]); print()
SD = "objID,RA_ICRS,DE_ICRS,class,mode,umag,gmag,rmag,imag,zmag,e_rmag,zsp,e_zsp,zph,e_zph,<zph>"
step("control_sdss_dr16 (H-C host 140.686920 +27.093573, 5 arcsec)", lambda: viz("V/154/sdss16", 140.686920, 27.093573, 5, SD))
step("control_sdss_dr16_spec (QSO SDSS J092346.11+265709.5, 3 arcsec; SIMBAD z=1.92)", lambda: viz("V/154/sdss16", 140.942126, 26.952663, 3, SD))
step("sdss_dr16_10arcsec", lambda: viz("V/154/sdss16", RA, DEC, 10, SD))
step("control_legacy_dr8_photoz (H-C host, 5 arcsec)", lambda: viz("VII/292", 140.686920, 27.093573, 5))
step("legacy_dr8_photoz_duncan_10arcsec", lambda: viz("VII/292", RA, DEC, 10))
step("control_desi_dr1_viewer (QSO position, 30 arcsec box)", lambda: viewer("desi-spec-dr1", 140.942126, 26.952663, 30))
step("control_desi_dr1_viewer_wide (field, 10 arcmin box)", lambda: viewer("desi-spec-dr1", 140.93, 26.95, 600)[:8])
step("desi_dr1_viewer_10arcsec", lambda: viewer("desi-spec-dr1", RA, DEC, 10))
step("sdss_spec_viewer_10arcsec", lambda: viewer("sdss-spec", RA, DEC, 10) if False else viewer("sdss", RA, DEC, 10))
json.dump(out, open("work/transients2/p1084_t/%s/host2.json" % CID, "w"), indent=1, default=str)
