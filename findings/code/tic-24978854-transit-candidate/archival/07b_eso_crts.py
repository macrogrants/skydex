"""D11 step 7b: ESO archive (raw science frames and phase-3 products, incl. HARPS / FEROS / UVES / ESPRESSO / NGTS) and CRTS
(Catalina CSDR2 cone service) by position. Failures are recorded as 'unreachable'. Usage: 07b_eso_crts.py <tic>"""
import sys, json, csv, io, re, time, requests, warnings
warnings.filterwarnings("ignore")
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; ra, dec = C["ra"], C["dec"]; UA = {"User-Agent": "python-requests (archive-check)"}; out = {}
def tap(q):
    r = requests.post("https://archive.eso.org/tap_obs/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=UA, timeout=120); time.sleep(1)
    if r.status_code != 200 or r.text.lstrip().startswith("<"): raise RuntimeError(f"HTTP {r.status_code}: " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[:200])
    return list(csv.DictReader(io.StringIO(r.text)))
try:
    raw = tap(f"SELECT instrument, prog_id, dp_cat, dp_tech, exp_start, exposure, object FROM dbo.raw WHERE ra BETWEEN {ra - 0.03} AND {ra + 0.03} AND dec BETWEEN {dec - 0.0167} AND {dec + 0.0167} AND dp_cat='SCIENCE'")
    spec = [x for x in raw if re.search("SPECTRUM|ECHELLE|IFU|MOS", (x["dp_tech"] or "").upper())]
    out["ESO_raw"] = dict(status="ok", box="+-1 arcmin", n_science=len(raw), instruments=sorted({x["instrument"] for x in raw}), n_spectra=len(spec), spectra=spec[:10])
except Exception as e: out["ESO_raw"] = dict(status="unreachable or failed", error=repr(e)[:250])
try:
    p3 = tap(f"SELECT obs_collection, instrument_name, dataproduct_type, t_min, target_name, proposal_id FROM ivoa.ObsCore WHERE INTERSECTS(s_region, CIRCLE('', {ra}, {dec}, {30/3600}))=1")
    out["ESO_phase3"] = dict(status="ok", radius_arcsec=30, n=len(p3), collections=sorted({x["obs_collection"] + "/" + x["instrument_name"] + "/" + x["dataproduct_type"] for x in p3}), spectra=[x for x in p3 if x["dataproduct_type"] == "spectrum"][:10])
    ctl = tap("SELECT TOP 3 obs_collection, instrument_name FROM ivoa.ObsCore WHERE INTERSECTS(s_region, CIRCLE('', 84.2912, -80.4692, 0.01))=1 AND dataproduct_type='spectrum'"); out["ESO_phase3"]["control_pi_Men_spectra"] = len(ctl)
except Exception as e: out["ESO_phase3"] = dict(status="unreachable or failed", error=repr(e)[:250])
try:
    r = requests.post("http://nunuku.caltech.edu/cgi-bin/getcssconedb_release_img.cgi", data={"RA": ra, "Dec": dec, "Rad": 0.05, "DB": "photcat", "OUT": "csv", "SHORT": "short", "IMG": "nun"}, headers=UA, timeout=60)
    m = re.search(r'href="?(http[^">]+\.csv)', r.text); 
    if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code}")
    if m: t = requests.get(m.group(1), headers=UA, timeout=60).text; rows = list(csv.DictReader(io.StringIO(t))); out["CRTS"] = dict(status="ok", n=len(rows), median_mag=(sorted(float(x["Mag"]) for x in rows)[len(rows) // 2] if rows else None)); open(f"crts_{tic}.csv", "w").write(t)
    else: out["CRTS"] = dict(status="ok" if "No Objects" in r.text or "no light curve" in r.text.lower() else "unclear answer", n=0, note=re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[:160])
except Exception as e: out["CRTS"] = dict(status="unreachable or failed", error=repr(e)[:200])
json.dump(out, open(f"archives_b_{tic}.json", "w"), indent=1); print(json.dumps(out)[:1800])
