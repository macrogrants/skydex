"""D9 step 12: VSX lookups (VizieR B/vsx/vsx at CfA mirror, then CDS; and the AAVSO VSX API) within 42 arcsec, with controls.
Records Name, Type, Period and separation; a failed lookup is 'error', never 'no match'. -> vsx.csv"""
import csv, sys, time, json, requests
UA = {"User-Agent": "python-requests (tess-search)"}
def viz(host, ra, dec, rs=42):
    for k in range(10):                                     # the CfA mirror drops its database connection intermittently: retry
        st = viz1(host, ra, dec, rs)
        if st[0] != 'error': return st
        time.sleep(3)
    return st
def viz1(host, ra, dec, rs=42):
    try:
        r = requests.get(f"https://{host}/viz-bin/asu-tsv", params={"-source": "B/vsx/vsx", "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": str(rs), "-out": "_r,Name,Type,Period", "-out.max": "10"}, headers=UA, timeout=60)
        if r.status_code != 200 or "#INFO\tError" in r.text or "B_vsx_vsx" not in r.text: return "error", ""   # a complete answer names the table, also when it has no rows
        L = [l for l in r.text.split("\n") if l and not l.startswith("#")]; i = [k for k, l in enumerate(L) if l.startswith("---")]
        hit = [" | ".join(x.strip() for x in l.split("\t")) for l in L[i[0] + 1:]] if i else []
        return ("match", "; ".join(hit)) if hit else ("no_match", "")
    except Exception as e: return "error", repr(e)[:60]
def aavso(ra, dec, rs=42):
    try:
        r = requests.get("https://www.aavso.org/vsx/index.php", params={"view": "api.list", "ra": "%.6f" % ra, "dec": "%.6f" % dec, "radius": "%.5f" % (rs / 3600.0), "format": "json"}, headers=UA, timeout=60)
        if r.status_code != 200: return "error", "HTTP %d" % r.status_code
        j = r.json().get("VSXObjects", []); o = j.get("VSXObject", []) if isinstance(j, dict) else []
        return ("match", "; ".join("%s | %s | P=%s" % (x.get("Name"), x.get("VariabilityType"), x.get("Period")) for x in o)) if o else ("no_match", "")
    except Exception as e: return "error", repr(e)[:60]
ctl = {}
for nm, f in (("cfa", lambda a, b: viz("vizier.cfa.harvard.edu", a, b)), ("cds", lambda a, b: viz("vizier.cds.unistra.fr", a, b)), ("aavso", aavso)):
    ctl[nm] = [f(116.54204006622017, -16.10076483889331)[0], f(10.0, 10.0)[0]]; time.sleep(1)     # FU Pup; empty field
print("controls [known variable, empty field]:", ctl)
rows = list(csv.DictReader(open(sys.argv[1]))); out = []
for r in rows:
    ra, dec = float(r["ra"]), float(r["dec"]); o = dict(tic=r["tic"])
    for nm, f in (("cfa", lambda a, b: viz("vizier.cfa.harvard.edu", a, b)), ("cds", lambda a, b: viz("vizier.cds.unistra.fr", a, b)), ("aavso", aavso)):
        if ctl[nm] != ["match", "no_match"]: o[nm] = "not checked (control failed)"; continue
        st, tx = f(ra, dec); o[nm] = tx if st == "match" else st; time.sleep(1)
    out.append(o); print(o, flush=True)
json.dump(ctl, open("vsx_controls.json", "w")); w = csv.DictWriter(open("vsx.csv", "w"), fieldnames=["tic", "cfa", "cds", "aavso"]); w.writeheader(); w.writerows(out)
