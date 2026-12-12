"""External catalogue / known-object checks for a candidate list.  Every query result is recorded with its UTC query time
and a status; an error or timeout is recorded as status 'FAILED' (never as 'no match').  Each query path is first run on a
position where a known object exists (positive control) and the outcome is recorded too.
(Copied from code/transients/07_crossmatch.py; changes: outputs under work/transients2/, no request to the Transient Name Server
(it refuses scripted clients; the Fink mirror is checked separately with code/skydex/tns_mirror.py), AAVSO VSX cone added.)
usage (from the project root): 12_crossmatch.py <field> <cands.csv> <tag> --times <iso1,iso2,...>
   --times: UTC times of the detection epochs, used for the solar-system-object queries
outputs: work/transients2/<field>/xmatch_<tag>.json (everything), xmatch_<tag>.csv (one line per candidate)
No identifying information is sent: generic User-Agent, anonymous public endpoints only."""
import sys, os, re, io, json, time, argparse, datetime, requests, numpy as np, pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("cands"); ap.add_argument("tag"); ap.add_argument("--times", default="")
ap.add_argument("--controls-only", action="store_true")
a = ap.parse_args()
UA = {"User-Agent": "python-requests"}
now = lambda: datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
def sep(ra1, dec1, ra2, dec2):
    # inputs in degrees -> separation in arcsec (first version wrongly applied np.degrees again; reported seps were 57.3x too large)
    return 3600 * np.hypot((np.asarray(ra2, float) - ra1) * np.cos(np.radians(dec1)), np.asarray(dec2, float) - dec1)

def tap(url, q, fmt="csv", timeout=90):
    r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT=fmt, QUERY=q), headers=UA, timeout=(20, timeout)); r.raise_for_status()
    if "QUERY_STATUS" in r.text[:2000] and "ERROR" in r.text[:2000]: raise RuntimeError(r.text[:300])
    return pd.read_csv(io.StringIO(r.text), sep="\t" if fmt == "tsv" else ",")

def q_simbad(ra, dec, rad=5.0):
    d = tap("https://simbad.harvard.edu/simbad/sim-tap/sync", "SELECT main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))=1" % (ra, dec, rad / 3600), "tsv")
    return [dict(name=str(r.main_id), otype=str(r.otype), sep=round(float(sep(ra, dec, r.ra, r.dec)), 2)) for r in d.itertuples()]
def q_ned(ra, dec, rad=5.0):
    d = tap("https://ned.ipac.caltech.edu/tap/sync", "SELECT prefname, prefphytype, ra, dec, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%f,%f,%f))=1" % (ra, dec, rad / 3600))
    return [dict(name=str(r.prefname), type=str(r.prefphytype), z=None if pd.isna(r.z) else float(r.z), sep=round(float(sep(ra, dec, r.ra, r.dec)), 2)) for r in d.itertuples()]
def q_gaia(ra, dec, rad=3.0):
    d = tap("https://gea.esac.esa.int/tap-server/tap/sync", "SELECT source_id, ra, dec, phot_g_mean_mag, pmra, pmdec, parallax, phot_variable_flag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))" % (ra, dec, rad / 3600))
    return [dict(source_id=str(r.source_id), G=float(r.phot_g_mean_mag), pmra=None if pd.isna(r.pmra) else float(r.pmra), pmdec=None if pd.isna(r.pmdec) else float(r.pmdec),
                 var=str(r.phot_variable_flag), sep=round(float(sep(ra, dec, r.ra, r.dec)), 2)) for r in d.itertuples()]
def q_catwise(ra, dec, rad=5.0):
    d = tap("https://irsa.ipac.caltech.edu/TAP/sync", "SELECT source_name, ra, dec, w1mpro, w2mpro, pmra, pmdec FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))=1" % (ra, dec, rad / 3600))
    return [dict(name=str(r.source_name), w1=float(r.w1mpro), w2=float(r.w2mpro), ra=float(r.ra), dec=float(r.dec), sep=round(float(sep(ra, dec, r.ra, r.dec)), 2)) for r in d.itertuples()]
def q_legacy(ra, dec, half=5.0):
    """Legacy Survey DR10 Tractor catalogue box (viewer endpoint returns an HTML table, one column per object)"""
    dd = half / 3600; dr = dd / np.cos(np.radians(dec))
    r = requests.get("https://www.legacysurvey.org/viewer/ls-dr10/cat.json", params=dict(ralo=ra - dr, rahi=ra + dr, declo=dec - dd, dechi=dec + dd), headers=UA, timeout=(20, 90)); r.raise_for_status()
    rows = {}
    for m in re.finditer(r"<tr>\s*<th>([^<]+)</th>(.*?)</tr>", r.text, re.S):
        rows[m.group(1).strip()] = [x.strip() for x in re.findall(r"<td>(.*?)</td>", m.group(2), re.S)]
    if "ra" not in rows:
        if "brickname" in r.text or "<table>" in r.text: return []
        raise RuntimeError("unexpected response")
    out = []
    for i in range(len(rows["ra"])):
        o = dict(type=rows["type"][i], sep=round(float(sep(ra, dec, float(rows["ra"][i]), float(rows["dec"][i]))), 2), ra=float(rows["ra"][i]), dec=float(rows["dec"][i]))
        for b in "griz":
            try:
                f = float(rows["flux_" + b][i]); o[b] = round(22.5 - 2.5 * np.log10(f), 2) if f > 0 else None
            except Exception: o[b] = None
        try: o["shape_r"] = float(rows["shape_r"][i])
        except Exception: pass
        out.append(o)
    return sorted(out, key=lambda o: o["sep"])
def q_jpl(ra, dec, iso, hw=1.0):
    """JPL small-body identification, GEOCENTRIC (code 500), +-hw deg box. Roman is at Sun-Earth L2 (~0.01 au from Earth), so the
    topocentric parallax of a main-belt asteroid is up to ~0.3 deg; hence the generous box."""
    h = ra / 15.0; hh = int(h); mm = int((h - hh) * 60); ss = int(round(((h - hh) * 60 - mm) * 60)) % 60
    ad = abs(dec); dd = int(ad); dm = int((ad - dd) * 60); ds = int(round(((ad - dd) * 60 - dm) * 60)) % 60
    p = {"sb-kind": "a", "mpc-code": "500", "obs-time": iso.replace("T", "_")[:19], "mag-required": "false", "two-pass": "true", "suppress-first-pass": "true", "req-elem": "false",
         "fov-ra-center": "%02d-%02d-%02d" % (hh, mm, ss), "fov-dec-center": "%s%02d-%02d-%02d" % ("M" if dec < 0 else "", dd, dm, ds), "fov-ra-hwidth": hw, "fov-dec-hwidth": hw}
    out = []
    for kind in ("a", "c"):
        p["sb-kind"] = kind
        r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=p, headers=UA, timeout=(20, 240)); r.raise_for_status(); j = r.json()
        if "error" in j or ("warning" in j and "no matching" not in str(j.get("warning"))): raise RuntimeError(str(j)[:300])
        f = j.get("fields_second") or j.get("fields_first") or []
        for row in j.get("data_second_pass", j.get("data_first_pass", [])) or []:
            out.append(dict(zip(f, row)))
    def _d(o):
        try: return float(o.get('Dist. from center Norm (")', 1e9))
        except Exception: return 1e9
    return sorted(out, key=_d)        # nearest first (up to 600 stored)
def q_skybot(ra, dec, iso, rad=1.0):
    from astropy.time import Time
    jd = Time(iso, scale="utc").jd
    r = requests.get("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php", params={"-ep": jd, "-ra": ra, "-dec": dec, "-rd": rad, "-mime": "text", "-output": "basic", "-loc": "500", "-from": "anon"}, headers=UA, timeout=(20, 180))
    if r.status_code == 204: return []
    r.raise_for_status()
    rows = [l for l in r.text.splitlines() if l and not l.startswith("#")]
    def _d(l):
        try: return float(l.split("|")[7])           # column 8 = angular distance from the cone centre (arcsec)
        except Exception: return 1e9
    return sorted(rows, key=_d)
def q_vsx(ra, dec, rad=10.0):
    r = requests.get("https://www.aavso.org/vsx/index.php", params={"view": "api.list", "ra": ra, "dec": dec, "radius": rad / 3600.0, "format": "json"}, headers=UA, timeout=(20, 60)); r.raise_for_status()
    v = r.json().get("VSXObjects", {}); v = v.get("VSXObject", []) if isinstance(v, dict) else []
    return [dict(name=x.get("Name"), type=x.get("VariabilityType"), ra=x.get("RA2000"), dec=x.get("Declination2000"), period=x.get("Period")) for x in v]
def run(name, fn, *args):
    t = now()
    for attempt in range(2):
        try:
            res = fn(*args); return dict(service=name, status="OK", n=len(res), time=t, result=res[:600])
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, str(e)[:200]); time.sleep(3)
    return dict(service=name, status="FAILED", time=t, error=err)

out = dict(query_started=now(), controls=[], candidates={})
# ---- positive controls: each query path must return a known object ----
ctl = [("simbad", q_simbad, (59.02335, -49.47764)), ("ned", q_ned, (59.02335, -49.47764)), ("gaia", q_gaia, (59.02061736, -49.49245661)),
       ("catwise", q_catwise, (59.02335, -49.47764)), ("legacy_dr10", q_legacy, (59.02335, -49.47764)),
       ("jpl_sbident", q_jpl, (150.1, 2.2, "2026-10-24T11:00:00")), ("skybot", q_skybot, (150.1, 2.2, "2026-10-24T11:00:00")),
       ("vsx", q_vsx, (291.36630, 42.78436, 30.0))]
for nm, fn, args in ctl:
    r = run(nm, fn, *args); r["control_args"] = list(args); r["control_passed"] = bool(r["status"] == "OK" and r["n"] > 0); r["result"] = r.get("result", [])[:3]
    out["controls"].append(r); print("CONTROL", nm, r["status"], r.get("n"), r.get("error", ""), flush=True)
okpath = {c["service"]: c["control_passed"] for c in out["controls"]}
fo = "work/transients2/%s/xmatch_%s" % (a.field, a.tag)
if not a.controls_only:
    c = pd.read_csv(a.cands, dtype={"id": str}); times = [t for t in a.times.split(",") if t]
    rows = []
    for r in c.itertuples():
        res = [run("simbad", q_simbad, r.ra, r.dec), run("ned", q_ned, r.ra, r.dec), run("gaia", q_gaia, r.ra, r.dec), run("catwise", q_catwise, r.ra, r.dec),
               run("legacy_dr10", q_legacy, r.ra, r.dec), run("vsx", q_vsx, r.ra, r.dec)]
        for t in times[:1]:
            res.append(run("jpl_sbident", q_jpl, r.ra, r.dec, t))
            res.append(run("skybot", q_skybot, r.ra, r.dec, t))
        out["candidates"][r.id] = dict(ra=r.ra, dec=r.dec, queries=res)
        row = dict(id=r.id, ra=r.ra, dec=r.dec)
        for q in res:
            s = q["service"]
            row[s] = ("FAILED" if q["status"] != "OK" else ("PATH_UNVERIFIED:" if not okpath.get(s) else "") + ("none" if q["n"] == 0 else "%d: %s" % (q["n"], json.dumps(q["result"][:2])[:160])))
        rows.append(row); print(row["id"], {k: str(v)[:60] for k, v in row.items() if k not in ("id", "ra", "dec")}, flush=True)
    pd.DataFrame(rows).to_csv(fo + ".csv", index=False)
out["query_finished"] = now()
json.dump(out, open(fo + ".json", "w"), indent=1, default=str)
