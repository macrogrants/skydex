"""Extra novelty paths for the transit pass: NASA Exoplanet Archive (confirmed planets and its TOI table) and the MAST TESS TCE
service (exo.mast). Read-only lookups. Each returns (status, text) with status match / no_match / error."""
import requests, csv, io
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}
def nasa_ea(tic):
    try:
        out = []
        for tab, col in (("ps", "pl_name"), ("toi", "toi")):
            key = "tic_id='TIC %d'" % int(tic) if tab == "ps" else "tid=%d" % int(tic)
            r = requests.get("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", params={"query": "select distinct %s from %s where %s" % (col, tab, key), "format": "csv"}, headers=UA, timeout=90)
            if r.status_code != 200 or "ERROR" in r.text[:200].upper(): return "error", "%s HTTP %s %s" % (tab, r.status_code, r.text[:80])
            rows = list(csv.reader(io.StringIO(r.text)))[1:]
            out += ["%s:%s" % (tab, x[0]) for x in rows if x]
        return ("match" if out else "no_match"), "; ".join(out)
    except Exception as e: return "error", repr(e)[:100]
def tce(tic):
    try:
        r = requests.get("https://exo.mast.stsci.edu/api/v0.1/dvdata/tess/%d/tces/" % int(tic), headers=UA, timeout=60)
        if r.status_code != 200: return "error", "HTTP %s" % r.status_code
        t = r.json().get("TCE", [])
        return ("match" if t else "no_match"), "; ".join(map(str, t))[:300]
    except Exception as e: return "error", repr(e)[:100]
if __name__ == "__main__":
    print("NASA EA pi Men (TIC 261136679):", nasa_ea(261136679)); print("NASA EA empty (TIC 123):", nasa_ea(123))
    print("TCE pi Men:", tce(261136679)); print("TCE empty (TIC 123):", tce(123))
