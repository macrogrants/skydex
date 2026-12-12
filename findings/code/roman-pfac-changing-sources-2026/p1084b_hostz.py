"""Redshift catalogues around the thirteen program-1084 positions through the endpoints that answered for P1084_T57/T60
(p1084_host2.py): VizieR ASU at the CfA mirror for SDSS DR16 (V/154: photometry, photometric and spectroscopic redshift) and the
Legacy Surveys DR8 photometric redshifts of Duncan 2022 (VII/292); the Legacy Surveys viewer's DESI DR1 spectra layer.  10 arcsec.
Milky Way reddening from the IRSA dust service.  Each path is first run on a control position.  Anonymous, generic client, sequential requests.
usage: p1084b_hostz.py -> work/transients2/p1084_b/hostz.json, hostz.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, requests, json, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
UA = {"User-Agent": "python-requests"}; C = B.cands(); out = {}; L = []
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
def dust(ra, dec):
    import re
    r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust", params={"locstr": "%.6f %.6f equ j2000" % (ra, dec)}, headers=UA, timeout=(20, 90)); r.raise_for_status(); s = r.text
    f = lambda tag: float(re.search(r"<%s>\s*([-\d.]+)" % tag, s).group(1)); return dict(ebv_sandf_mean=f("meanValueSandF"), ebv_sfd_mean=f("meanValueSFD"))
def step(name, fn):
    for k in range(2):
        try: out[name] = dict(status="OK", time=now(), result=fn()); break
        except Exception as e: out[name] = dict(status="not checked", time=now(), error=repr(e)[:200]); time.sleep(3)
    s = "%s | %s | %s | %s" % (name, out[name]["time"], out[name]["status"], json.dumps(out[name].get("result", out[name].get("error")), default=str)[:900]); L.append(s); print(s, flush=True)
SD = "objID,RA_ICRS,DE_ICRS,class,mode,umag,gmag,rmag,imag,zmag,e_rmag,zsp,e_zsp,zph,e_zph,<zph>"
step("control_sdss_dr16 (galaxy at 140.686920 +27.093573, 5 arcsec)", lambda: viz("V/154/sdss16", 140.686920, 27.093573, 5, SD))
step("control_legacy_dr8_photoz (same galaxy, 5 arcsec)", lambda: viz("VII/292", 140.686920, 27.093573, 5))
step("control_legacy_dr8_photoz_in_field (galaxy 4.6 arcsec from P1084_T57; 265.096375 +73.050169, 10 arcsec)", lambda: viz("VII/292", 265.096375, 73.050169, 10))
step("control_desi_dr1_viewer (QSO at 140.942126 +26.952663, 30 arcsec box)", lambda: viewer("desi-spec-dr1", 140.942126, 26.952663, 30))
for cid in B.IDS:
    ra, dec = float(C.loc[cid, "ra"]), float(C.loc[cid, "dec"])
    step(cid + " sdss_dr16_10arcsec", lambda: viz("V/154/sdss16", ra, dec, 10, SD)); time.sleep(0.5)
    step(cid + " legacy_dr8_photoz_duncan_10arcsec", lambda: viz("VII/292", ra, dec, 10)); time.sleep(0.5)
    step(cid + " desi_dr1_viewer_10arcsec", lambda: viewer("desi-spec-dr1", ra, dec, 10)); time.sleep(0.5)
    step(cid + " mw_dust", lambda: dust(ra, dec)); time.sleep(0.5)
json.dump(out, open(B.OUT + "hostz.json", "w"), indent=1, default=str); open(B.OUT + "hostz.txt", "w").write("\n".join(L) + "\n")
