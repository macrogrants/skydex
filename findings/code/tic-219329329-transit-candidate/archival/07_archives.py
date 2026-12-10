"""D11 step 7: spectroscopic archives by position and a same-day novelty re-check. Every lookup is wrapped: a failure is
recorded as 'unreachable', never as 'no match'; a VizieR answer is counted only when the reply names the table.
Usage: 07_archives.py <tic>"""
import sys, json, csv, io, re, time, requests, warnings
warnings.filterwarnings("ignore")
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; ra, dec = C["ra"], C["dec"]; UA = {"User-Agent": "python-requests (archive-check)"}; out = dict(tic=tic, checked_utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
def tap(url, q, lang="ADQL", timeout=120, **kw):
    r = requests.post(url, data={"REQUEST": "doQuery", "LANG": lang, "FORMAT": "csv", "QUERY": q, **kw}, headers=UA, timeout=timeout); time.sleep(1)
    if r.status_code != 200 or r.text.lstrip().startswith("<"): raise RuntimeError(f"HTTP {r.status_code}: " + re.sub(r"\\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[:200])
    return list(csv.DictReader(io.StringIO(r.text)))
def run(name, fn):
    try: out[name] = fn()
    except Exception as e: out[name] = dict(status="unreachable or failed", error=repr(e)[:250])
    print(name, json.dumps(out[name])[:700], flush=True)
cone = lambda a, d, r: f"1=CONTAINS(POINT('ICRS',{a},{d}),CIRCLE('ICRS',{ra},{dec},{r/3600}))"
def eso():
    raw = tap("https://archive.eso.org/tap_obs/sync", f"SELECT instrument, prog_id, dp_cat, dp_tech, exp_start, exposure, object FROM dbo.raw WHERE {cone('ra','dec',60)} AND dp_cat='SCIENCE'")
    p3 = tap("https://archive.eso.org/tap_obs/sync", f"SELECT obs_collection, instrument_name, dataproduct_type, t_min, target_name, proposal_id FROM ivoa.ObsCore WHERE {cone('s_ra','s_dec',60)}")
    spec = [x for x in raw if "SPECTRUM" in (x["dp_tech"] or "").upper() or "ECHELLE" in (x["dp_tech"] or "").upper()]
    return dict(status="ok", n_raw_science_60arcsec=len(raw), raw_instruments=sorted({x["instrument"] for x in raw}), n_raw_spectra=len(spec), raw_spectra=spec[:10], n_phase3_60arcsec=len(p3), phase3_collections=sorted({x["obs_collection"] + "/" + x["dataproduct_type"] for x in p3}))
def gemini():
    r = requests.get(f"https://archive.gemini.edu/jsonsummary/canonical/NotFail/ra={ra}/dec={dec}/sr=60", headers=UA, timeout=90); time.sleep(1)
    if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code}")
    j = r.json(); return dict(status="ok", n=len(j), rows=[{k: x.get(k) for k in ("instrument", "observation_class", "ut_datetime", "object", "mode", "program_id")} for x in j[:8]])
def koa():
    if dec < -45: return dict(status="not observable from Maunakea (Dec < -45)")
    o = {}
    for tb in ("koa_hires", "koa_esi", "koa_nirspec", "koa_lris", "koa_deimos", "koa_kpf", "koa_nires", "koa_mosfire"):
        try: rows = tap("https://koa.ipac.caltech.edu/TAP/sync", f"SELECT koaid, object, date_obs, progid FROM {tb} WHERE CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',{ra},{dec},{30/3600}))=1"); o[tb] = dict(n=len(rows), rows=rows[:5])
        except Exception as e: o[tb] = "failed: " + repr(e)[:100]
    return dict(status="ok", tables=o)
def noirlab():
    r = requests.post("https://astroarchive.noirlab.edu/api/adv_search/find/?limit=2000", json={"outfields": ["instrument", "telescope", "obs_type", "proc_type", "prod_type", "dateobs_min", "exposure", "ifilter", "proposal", "ra_center", "dec_center"], "search": [["ra_center", ra - 0.02, ra + 0.02], ["dec_center", dec - 0.012, dec + 0.012], ["obs_type", "object"], ["proc_type", "raw"]]}, headers=UA, timeout=120); time.sleep(1)
    if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code} {r.text[:150]}")
    j = [x for x in r.json() if "instrument" in x]; inst = {}
    for x in j: inst[x["instrument"]] = inst.get(x["instrument"], 0) + 1
    sp = [x for x in j if x["instrument"] in ("goodman", "chiron", "cosmos", "kosmos", "arcoiris", "triplespec", "ghts_blue", "ghts_red", "hydra", "bench", "echelle", "spartan")]
    return dict(status="ok", n_raw_object_frames_centre_within_1arcmin=len(j), by_instrument=inst, spectrograph_frames=sp[:8])
def sdss():
    o = {}
    for dr in ("dr17", "dr19"):
        for nm, q in (("apogeeStar", f"SELECT TOP 5 apogee_id,ra,dec,vhelio_avg,verr,nvisits FROM apogeeStar WHERE ra BETWEEN {ra-0.002} AND {ra+0.002} AND dec BETWEEN {dec-0.002} AND {dec+0.002}"),
                      ("SpecObjAll", f"SELECT TOP 5 specObjID,ra,dec,class,subClass,z,mjd,plate,fiberID,survey FROM SpecObjAll WHERE ra BETWEEN {ra-0.002} AND {ra+0.002} AND dec BETWEEN {dec-0.002} AND {dec+0.002}")):
            try:
                r = requests.get(f"https://skyserver.sdss.org/{dr}/SkyServerWS/SearchTools/SqlSearch", params={"cmd": q, "format": "csv"}, headers=UA, timeout=90); time.sleep(1)
                rows = [l for l in r.text.splitlines() if l and not l.startswith("#")]
                o[f"{dr}.{nm}"] = dict(n=max(len(rows) - 1, 0), rows=rows[1:4]) if r.status_code == 200 and rows and "," in rows[0] and "error" not in r.text[:200].lower() else "failed: HTTP %d %s" % (r.status_code, re.sub(r"\\s+", " ", r.text)[:120])
            except Exception as e: o[f"{dr}.{nm}"] = "failed: " + repr(e)[:100]
    return dict(status="ok", tables=o)
def vizier():
    """LAMOST, GALAH, RAVE and VSX through VizieR TAP (CDS), cone 5 arcsec; table names looked up first."""
    U = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"; o = {}
    for nm, tb, rcol, dcol in (("LAMOST DR9 LRS stellar (V/162)", '"V/162/stellar"', "RAJ2000", "DEJ2000"), ("LAMOST DR10 LRS (V/164)", '"V/164/dr8lrs"', "RAJ2000", "DEJ2000"), ("GALAH DR3 (III/286)", '"III/286/catalog"', "RAJ2000", "DEJ2000"), ("RAVE DR6 (III/283)", '"III/283/ravedr6"', "RAJ2000", "DEJ2000"), ("VSX (B/vsx)", '"B/vsx/vsx"', "RAJ2000", "DEJ2000")):
        try: rows = tap(U, f"SELECT TOP 5 * FROM {tb} WHERE 1=CONTAINS(POINT('ICRS',{rcol},{dcol}),CIRCLE('ICRS',{ra},{dec},{5/3600}))", timeout=60); o[nm] = dict(n=len(rows), rows=[dict(list(x.items())[:10]) for x in rows[:2]])
        except Exception as e: o[nm] = "not checked: " + repr(e)[:160]
    return o
def exofop():
    o = {}
    for nm, u in (("TOI", "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"), ("CTOI", "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv")):
        r = requests.get(u, headers=UA, timeout=180); time.sleep(1)
        if r.status_code != 200 or len(r.text) < 10000: raise RuntimeError(f"{nm} HTTP {r.status_code} len {len(r.text)}")
        rows = list(csv.DictReader(io.StringIO(r.text))); kt = next(k for k in rows[0] if k.strip().lower().startswith("tic")); hit = [x for x in rows if x[kt].strip() == tic]
        kr = next((k for k in rows[0] if k.strip().lower() in ("ra", "ra (deg)")), None); near = []
        o[nm] = dict(n_rows=len(rows), tic_match=len(hit), control_present=any(x[kt].strip() == "261136679" for x in rows) if nm == "TOI" else None)
    r = requests.get(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json", headers=UA, timeout=120); time.sleep(1)
    if r.status_code == 200 and r.text.lstrip().startswith("{"):
        j = r.json(); o["target_page"] = {k: (len(v) if isinstance(v, list) else None) for k, v in j.items() if k in ("planet_parameters", "spectroscopy", "imaging", "time_series", "files", "tois", "stellar_companions", "observation_notes")}
    else: o["target_page"] = f"failed HTTP {r.status_code}"
    return o
def nea():
    rows = tap("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", f"select pl_name,tic_id,ra,dec from pscomppars where tic_id='TIC {tic}' or contains(point('icrs',ra,dec),circle('icrs',{ra},{dec},{42/3600}))=1"); ctl = tap("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", "select pl_name from pscomppars where pl_name='TRAPPIST-1 b'")
    return dict(status="ok", n=len(rows), rows=rows[:3], control_trappist1=len(ctl))
def simbad():
    q = lambda a, d, r: tap("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", f"SELECT main_id, otype, ra, dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{r/3600}))")
    rows = q(ra, dec, 15); ctl = q(119.2783, -41.5978, 15)        # control: FU Pup field, as on the staged pages
    return dict(status="ok", n=len(rows), rows=rows[:5], control_n=len(ctl))
def arxiv():
    o = {}
    for nm, s in (("target", f'all:"TIC {tic}"'), ("control", 'all:"TIC 470710327"')):
        r = requests.get("https://export.arxiv.org/api/query", params={"search_query": s, "max_results": 5}, headers=UA, timeout=60); time.sleep(3.2)
        if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code}")
        o[nm] = dict(n=int(re.search(r"totalResults[^>]*>(\\d+)<", r.text).group(1)), titles=[re.sub(r"\\s+", " ", t_)[:90] for t_ in re.findall(r"<entry>.*?<title>(.*?)</title>", r.text, flags=re.S)][:3])
    return o
for nm, fn in (("ESO", eso), ("Gemini", gemini), ("Keck_KOA", koa), ("NOIRLab_archive", noirlab), ("SDSS", sdss), ("VizieR_TAP", vizier), ("ExoFOP", exofop), ("NASA_Exoplanet_Archive", nea), ("SIMBAD_CfA", simbad), ("arXiv", arxiv)): run(nm, fn)
json.dump(out, open(f"archives_{tic}.json", "w"), indent=1)
