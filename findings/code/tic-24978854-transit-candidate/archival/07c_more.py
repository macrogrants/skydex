"""D11 step 7c: lookups repeated with working controls or through mirrors: SIMBAD (CfA mirror; control pi Men), arXiv (control
TIC 470710327), VizieR Harvard mirror for LAMOST, GALAH, RAVE and VSX (an answer counts only when the reply names the table),
GALAH DR4 at Data Central. Usage: 07c_more.py <tic>"""
import sys, json, csv, io, re, time, requests, warnings
warnings.filterwarnings("ignore")
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; ra, dec = C["ra"], C["dec"]; UA = {"User-Agent": "python-requests (archive-check)"}; out = {}
def simbad(a, d, r):
    x = requests.post("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": f"SELECT main_id, otype, ra, dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{r/3600}))"}, headers=UA, timeout=90); time.sleep(1)
    if x.status_code != 200 or x.text.lstrip().startswith("<"): raise RuntimeError(f"HTTP {x.status_code}")
    return list(csv.DictReader(io.StringIO(x.text)))
try: rows = simbad(ra, dec, 30); ctl = simbad(84.291198, -80.469119, 15); out["SIMBAD_CfA"] = dict(status="ok" if ctl else "control failed", radius_arcsec=30, n=len(rows), rows=rows[:5], control_pi_Men=[c["main_id"] for c in ctl][:2])
except Exception as e: out["SIMBAD_CfA"] = dict(status="unreachable or failed", error=repr(e)[:200])
try:
    o = {}
    for nm, s in (("target", f'all:"TIC {tic}"'), ("control", 'all:"TIC 470710327"'), ("negative", 'all:"TIC 999999999999"')):
        x = requests.get("https://export.arxiv.org/api/query", params={"search_query": s, "max_results": 5}, headers=UA, timeout=60); time.sleep(3.2)
        m = re.search(r"totalResults[^>]*>\s*(\d+)\s*<", x.text); o[nm] = dict(http=x.status_code, n=(int(m.group(1)) if m else None), titles=[re.sub(r"\s+", " ", t_)[:90] for t_ in re.findall(r"<entry>.*?<title>(.*?)</title>", x.text, flags=re.S)][:3])
    o["status"] = "ok" if (o["control"]["n"] or 0) > 0 and o["negative"]["n"] == 0 and o["target"]["n"] is not None else "control failed or no answer"; out["arXiv"] = o
except Exception as e: out["arXiv"] = dict(status="unreachable or failed", error=repr(e)[:200])
V = {}
for nm, src in (("LAMOST (V/162, tables dr11*)", "V/162"), ("LAMOST (V/164, tables dr5*)", "V/164"), ("LAMOST (V/153, tables dr4*)", "V/153"), ("GALAH DR3 (III/286)", "III/286"), ("RAVE DR6 (III/283)", "III/283"), ("AAVSO VSX (B/vsx/vsx)", "B/vsx/vsx")):
    try:
        x = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": src, "-c": f"{ra} {dec}", "-c.rs": "10", "-out.max": "20", "-out": "**" if False else "*"}, headers=UA, timeout=60); time.sleep(1)
        named = re.findall(r"^#Name: (\S+)", x.text, flags=re.M); tables_seen = re.findall(r"^#Table\s+(\S+)", x.text, flags=re.M); nrow = len([l for l in x.text.splitlines() if l and not l.startswith("#") and "\t" in l])
        err = re.search(r"(?i)database|error|No catalogue", x.text[:1500])
        V[nm] = dict(http=x.status_code, tables_named=named[:6], data_lines=nrow, counted=bool(named), note=(err.group(0) if err and not named else ""))
    except Exception as e: V[nm] = dict(counted=False, note="not checked: " + repr(e)[:120])
out["VizieR_CfA"] = V
try:
    x = requests.post("https://datacentral.org.au/vo/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": f"SELECT TOP 5 sobject_id, ra, dec, rv_comp_1, e_rv_comp_1 FROM galah_dr4.allstar WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{10/3600}))"}, headers=UA, timeout=90)
    out["GALAH_DR4_DataCentral"] = dict(status="ok", n=max(len(x.text.strip().splitlines()) - 1, 0), rows=x.text.strip().splitlines()[1:3]) if x.status_code == 200 and not x.text.lstrip().startswith("<") else dict(status="unreachable or failed", error=f"HTTP {x.status_code} " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x.text))[:160])
except Exception as e: out["GALAH_DR4_DataCentral"] = dict(status="unreachable or failed", error=repr(e)[:200])
json.dump(out, open(f"archives_c_{tic}.json", "w"), indent=1)
for k, v in out.items(): print(k, json.dumps(v)[:900])
