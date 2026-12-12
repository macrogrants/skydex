"""Task 8: one all-sky MAST CAOM query per dispersing element (obs_collection=ROMAN, filters=PRISM / GRISM) with footprints.
Read-only, anonymous.  Output work/transients2/spec/mast_caom_dispersed_regions.json (list of rows: obs_id, filters, t_min, t_exptime,
calib_level, s_region); the query time is logged in work/transients2/spec/queries_mast.log."""
import json, time, requests, os
W = "work/transients2/spec"; rows = []
for el in ("PRISM", "GRISM"):
    page = 1
    while True:
        req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 15000, "page": page,
               "params": {"columns": "obs_id,filters,t_min,t_exptime,calib_level,s_region", "filters": [{"paramName": "obs_collection", "values": ["ROMAN"]}, {"paramName": "filters", "values": [el]}]}}
        for k in range(4):
            try:
                r = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, headers={"User-Agent": "python-requests"}, timeout=900); j = r.json(); break
            except Exception as e:
                print("retry", el, page, repr(e)[:100], flush=True); time.sleep(20)
        d = j.get("data", []); rows += d; pg = j.get("paging", {})
        open(W + "/queries_mast.log", "a").write("%s  Mast.Caom.Filtered ROMAN filters=%s page %d  status=%s rows=%d\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), el, page, j.get("status"), len(d)))
        print(el, page, j.get("status"), len(d), pg, flush=True)
        if len(d) < 15000 or page >= pg.get("pagesTotal", page): break
        page += 1
json.dump(rows, open(W + "/mast_caom_dispersed_regions.json", "w"))
print("rows", len(rows), "with s_region", sum(1 for r in rows if r.get("s_region")))
