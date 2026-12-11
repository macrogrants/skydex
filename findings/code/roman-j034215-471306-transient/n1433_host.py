"""Host/context queries for G1089_T01 (RA 55.566163 Dec -47.218395): NED and SIMBAD cones (galaxies within 10 arcmin), NED redshift-independent
distances for the nearest large galaxy, Milky Way extinction (IRSA dust service).  Anonymous public endpoints, generic client name.
usage: n1433_host.py  -> work/transients2/n1433t1/host.json"""
import requests, io, json, time, numpy as np, pandas as pd
UA = {"User-Agent": "python-requests"}; RA, DEC = 55.566163, -47.218395; out = {}
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def sep(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(np.radians, (ra1, dec1, ra2, dec2)); h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(h))) * 3600
def tap(url, q, fmt="csv"):
    r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT=fmt, QUERY=q), headers=UA, timeout=(20, 120)); r.raise_for_status(); return r.text
def step(name, fn):
    try: out[name] = dict(status="OK", time=now(), result=fn())
    except Exception as e: out[name] = dict(status="FAILED", time=now(), error=repr(e)[:300])
    print(name, json.dumps(out[name])[:1500])
def simbad():
    t = tap("https://simbad.harvard.edu/simbad/sim-tap/sync", "SELECT main_id, otype, ra, dec, rvz_redshift, galdim_majaxis, galdim_minaxis, galdim_angle, morph_type FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))=1 AND galdim_majaxis > 0.5" % (RA, DEC, 600 / 3600), "tsv")
    d = pd.read_csv(io.StringIO(t), sep="\t"); d["sep_arcsec"] = sep(RA, DEC, d.ra, d.dec).round(1); return d.sort_values("sep_arcsec").to_dict("records")
def simbad_near():
    t = tap("https://simbad.harvard.edu/simbad/sim-tap/sync", "SELECT main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))=1" % (RA, DEC, 30 / 3600), "tsv")
    d = pd.read_csv(io.StringIO(t), sep="\t")
    if not len(d): return []
    d["sep_arcsec"] = sep(RA, DEC, d.ra.astype(float), d.dec.astype(float)).round(2); return d.sort_values("sep_arcsec").to_dict("records")
def ned():
    t = tap("https://ned.ipac.caltech.edu/tap/sync", "SELECT prefname, prefphytype, ra, dec, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%f,%f,%f))=1 AND z IS NOT NULL" % (RA, DEC, 600 / 3600))
    d = pd.read_csv(io.StringIO(t)); d["sep_arcsec"] = sep(RA, DEC, d.ra, d.dec).round(1); return d.sort_values("sep_arcsec").head(15).to_dict("records")
def ned_near():
    t = tap("https://ned.ipac.caltech.edu/tap/sync", "SELECT prefname, prefphytype, ra, dec, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%f,%f,%f))=1" % (RA, DEC, 15 / 3600))
    d = pd.read_csv(io.StringIO(t)); d["sep_arcsec"] = sep(RA, DEC, d.ra, d.dec).round(2); return d.sort_values("sep_arcsec").to_dict("records")
def ned_dist():
    r = requests.get("https://ned.ipac.caltech.edu/srs/ObjectLookup", params={"name": "NGC 1433", "aliases": "false"}, headers=UA, timeout=(20, 60)); r.raise_for_status(); j = r.json()
    res = dict(lookup={k: j.get(k) for k in ("Preferred", "ResultCode")})
    try:
        r = requests.get("https://ned.ipac.caltech.edu/cgi-bin/nDistance", params={"name": "NGC 1433"}, headers=UA, timeout=(20, 90)); res["ned_d_http"] = r.status_code
        if r.status_code == 200:
            import re
            t = re.sub(r"<[^>]+>", " ", r.text); res["ned_d_text"] = re.sub(r"\s+", " ", t)[:6000]
    except Exception as e: res["ned_d_http"] = "FAILED " + repr(e)[:200]
    return res
def simbad_dist():
    t = tap("https://simbad.harvard.edu/simbad/sim-tap/sync", "SELECT m.dist, m.unit, m.minus_err, m.plus_err, m.method, m.bibcode FROM mesDistance AS m JOIN ident AS i ON i.oidref = m.oidref WHERE i.id = 'NGC  1433'", "tsv")
    return pd.read_csv(io.StringIO(t), sep="\t").to_dict("records")
def dust():
    r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust", params={"locstr": "%.6f %.6f equ j2000" % (RA, DEC)}, headers=UA, timeout=(20, 90)); r.raise_for_status()
    import re
    s = r.text; f = lambda tag: float(re.search(r"<%s>\s*([-\d.]+)" % tag, s).group(1))
    return dict(ebv_sandf_mean=f("meanValueSandF"), ebv_sfd_mean=f("meanValueSFD"))
for n, f in (("simbad_galaxies_10arcmin", simbad), ("simbad_30arcsec", simbad_near), ("ned_with_z_10arcmin", ned), ("ned_15arcsec", ned_near), ("ned_ngc1433", ned_dist), ("simbad_distances_ngc1433", simbad_dist), ("mw_dust", dust)): step(n, f)
json.dump(out, open("work/transients2/n1433t1/host.json", "w"), indent=1, default=str)
