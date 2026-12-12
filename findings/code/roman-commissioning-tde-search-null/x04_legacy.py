"""Pre-event ground-based photometry and position of candidate hosts from the DESI Legacy Imaging Surveys DR10 tractor catalogue, read from the
public Legacy Survey sky viewer (catalogue record of the object inside a small box; anonymous, read-only).  Used to ask whether the point-like
core that Roman sees at its first date was there in 2015-2020, and where the pre-event light is centred.
(The NOIRLab Data Lab TAP service was tried first on 2026-12-12 and answered "Cannot get a connection, pool error"; not used.)
usage: x04_legacy.py <positions.csv with id,ra,dec> <out.csv> [half_box_arcsec=1.5]
Control: a position of the same list is "found" (the service answers and the survey covers the field); an empty answer is recorded as none."""
import os, sys, re, time
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd, requests
UA = {"User-Agent": "astro-catalogue-check/1.0"}; URL = "https://www.legacysurvey.org/viewer/ls-dr10/cat.json"
P = pd.read_csv(sys.argv[1]); hb = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5; rows = []
for p in P.itertuples():
    stamp = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()); d = hb / 3600.0; dr = d / np.cos(np.radians(p.dec))
    try:
        r = requests.get(URL, params=dict(ralo=p.ra - dr, rahi=p.ra + dr, declo=p.dec - d, dechi=p.dec + d), headers=UA, timeout=90); r.raise_for_status()
        kv = dict(re.findall(r"<th>\s*(.*?)\s*</th>\s*<td>\s*(.*?)\s*</td>", r.text, flags=re.S))
    except Exception as e:
        rows.append(dict(id=p.id, status="FAILED %s: NOT CHECKED" % str(e)[:80], time=stamp)); continue
    if "flux_r" not in kv: rows.append(dict(id=p.id, status="none within a box of +-%.1f arcsec" % hb, time=stamp)); continue
    g = lambda k: float(kv[k]) if k in kv and kv[k] not in ("", "nan") else np.nan
    o = dict(id=p.id, status="found", time=stamp, ls_release=kv.get("release"), ls_brick=kv.get("brickname"), ls_objid=kv.get("objid"), type=kv.get("type"), ls_ra=g("ra"), ls_dec=g("dec"),
             dE_arcsec=(g("ra") - p.ra) * np.cos(np.radians(p.dec)) * 3600, dN_arcsec=(g("dec") - p.dec) * 3600, eE_arcsec=3600 / np.sqrt(g("ra_ivar")), eN_arcsec=3600 / np.sqrt(g("dec_ivar")),
             shape_r=g("shape_r"), psfsize_r=g("psfsize_r"), mjd_min=g("mjd_min"), mjd_max=g("mjd_max"))
    o["sep_arcsec"] = float(np.hypot(o["dE_arcsec"], o["dN_arcsec"]))
    for b in ("g", "r", "i", "z", "w1", "w2"):     # tractor fluxes are in nanomaggies; 1 nanomaggy = 3631 nJy (AB)
        f = g("flux_" + b); iv = g("flux_ivar_" + b); o["flux_%s_nJy" % b] = f * 3631.0; o["err_%s_nJy" % b] = 3631.0 / np.sqrt(iv) if iv > 0 else np.nan
        if b in "griz": o["nobs_" + b] = g("nobs_" + b)
    rows.append(o)
R = pd.DataFrame(rows); R.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); print(R.round(3).T.to_string())
