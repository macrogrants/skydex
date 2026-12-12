#!/usr/bin/env python
"""Second attempt (2026-12-12) at the tables that were not served on 2026-12-11: Deras et al. 2019 (J/MNRAS/486/2791) and
Ofek et al. 2020 (J/MNRAS/499/5782), through every VizieR mirror in turn; AAVSO VSX live API; SIMBAD at CDS.
Each request uses a generic client name and carries only sky coordinates and catalogue names.  Log: work/m13/ext/query_log_retry.txt"""
import os, sys, io, datetime, requests
OUT = "/dev/null"
EXT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "work", "m13", "ext")
H = {"User-Agent": "astro-catalogue-check/1.0"}
MIRRORS = ["vizier.cds.unistra.fr", "vizier.cfa.harvard.edu", "vizier.idia.ac.za", "vizier.nao.ac.jp", "vizier.iucaa.in", "vizier.china-vo.org", "vizier.inasan.ru", "vizier.hia.nrc.ca"]
log = open(os.path.join(EXT, "query_log_retry.txt"), "a")
def L(what, status):
    line = f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\t{what}\t{status}"; print(line); log.write(line + "\n"); log.flush()
RA, DEC = 250.4235, 36.4613
for cat in ("J/MNRAS/486/2791", "J/MNRAS/499/5782"):
    got = False
    for m in MIRRORS:
        url = f"https://{m}/viz-bin/asu-tsv"
        try:
            r = requests.get(url, params={"-source": cat, "-c": f"{RA} {DEC}", "-c.rm": "45", "-out.max": "5000", "-out.all": "1"}, headers=H, timeout=40)
            body = r.text; rows = [l for l in body.splitlines() if l and not l.startswith("#")]
            ok = r.status_code == 200 and len(rows) > 3
            L(f"VizieR {cat} via {m}", f"HTTP {r.status_code}, {len(rows)} non-comment lines" + ("" if ok else "; first comment: " + next((l for l in body.splitlines() if l.startswith("#") and ("rror" in l or "No " in l or "nknown" in l)), "")[:120]))
            if ok:
                open(os.path.join(EXT, "viz_retry_" + cat.replace("/", "_") + ".tsv"), "w").write(body); got = True; break
        except Exception as ex:
            L(f"VizieR {cat} via {m}", "FAILED: " + repr(ex)[:120])
    L(f"VizieR {cat}", "SERVED" if got else "NOT SERVED by any mirror tried")
# AAVSO VSX live API: control = V1580 Her (V55)
try:
    r = requests.get("https://vsx.aavso.org/index.php", params=dict(view="api.list", ra="250.452012", dec="36.437174", radius="0.002", format="json"), headers=H, timeout=40)
    L("AAVSO VSX live API, control cone on V55", f"HTTP {r.status_code}; " + (r.text[:160].replace("\n", " ") if r.status_code == 200 else "not served"))
    open(os.path.join(EXT, "vsx_api_control.txt"), "w").write(f"HTTP {r.status_code}\n{r.text[:3000]}")
except Exception as ex:
    L("AAVSO VSX live API, control cone on V55", "FAILED: " + repr(ex)[:120])
# SIMBAD at CDS: control = V55
try:
    q = "SELECT main_id, otype, ra, dec FROM basic WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 250.452012, 36.437174, 0.0006))"
    r = requests.get("https://simbad.cds.unistra.fr/simbad/sim-tap/sync", params=dict(request="doQuery", lang="adql", format="csv", query=q), headers=H, timeout=40)
    L("SIMBAD at CDS, control cone on V55", f"HTTP {r.status_code}; " + r.text[:160].replace("\n", " | "))
except Exception as ex:
    L("SIMBAD at CDS, control cone on V55", "FAILED: " + repr(ex)[:120])
