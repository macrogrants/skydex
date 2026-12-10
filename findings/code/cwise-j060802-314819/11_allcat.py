"""VizieR all-catalogue cone (8 arcsec at the VHS position; the 2010-2020 track is inside it) on the mirrors, with retries.
An answer counts only if it names tables AND contains the CatWISE2020 table (II/365), which must match every target; anything
else is recorded as 'not checked'. Usage: 11_allcat.py targets.txt outdir   (targets: name ra dec)"""
import sys, os, time, json, requests
UA = "python-astro-client"
MIRRORS = ["https://vizier.cfa.harvard.edu", "http://vizier.idia.ac.za", "https://vizier.cds.unistra.fr"]
out = sys.argv[2]; os.makedirs(out, exist_ok=True); summ = {}
sf = os.path.join(out, "allcat_summary.json")
if os.path.exists(sf): summ = json.load(open(sf))
for l in open(sys.argv[1]):
    n, a, d = l.split()
    if summ.get(n, {}).get("status") == "ok": continue
    st = "not checked"; tabs = []
    for rnd in range(3):
        for h in MIRRORS:
            try:
                r = requests.get(h + "/viz-bin/asu-tsv", params={"-c": "%s %s" % (a, d), "-c.rs": "8", "-out.max": "5", "-out.add": "_r,_RAJ2000,_DEJ2000"}, headers={"User-Agent": UA}, timeout=700)
                t = r.text; names = [x[6:].strip() for x in t.splitlines() if x.startswith("#Name:")]
                if r.status_code == 200 and any(x.startswith("II/365") for x in names) and "QUERY_STATUS=ERROR" not in t:
                    open(os.path.join(out, "allcat_%s.tsv" % n), "w").write(t); st = "ok"; tabs = names; mirror = h; break
                print(n, h, "invalid answer", r.status_code, len(t), flush=True)
            except Exception as e:
                print(n, h, repr(e)[:80], flush=True)
            time.sleep(20)
        if st == "ok": break
        time.sleep(120)
    summ[n] = {"status": st, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "n_tables": len(tabs), "tables": tabs, "mirror": mirror if st == "ok" else ""}
    json.dump(summ, open(sf, "w"), indent=1); print(n, st, len(tabs), flush=True)
