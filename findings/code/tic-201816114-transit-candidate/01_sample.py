"""Step 1: K/M-dwarf sample. Takes the TIC ids that have a QLP light curve in the sector (s97_tics.txt, cut from
MAST's bulk-download script) and asks the MAST CTL (TIC 8.2 Candidate Target List) for those with
Teff < 4500 K and radius < 0.75 Rsun. Output sample.csv. Resumable (sample_done.txt)."""
import json, csv, os, sys, time, requests
UA = {"User-Agent": "python-requests (tess-search)"}
COLS = "ID,ra,dec,Tmag,Teff,rad,mass,logg,GAIA,lumclass,disposition,plx,contratio,priority"
B = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
ids = [l.strip() for l in open(os.environ.get("TICS", "s97_tics.txt")) if l.strip()]
done = set(open("sample_done.txt").read().split()) if os.path.exists("sample_done.txt") else set()
new = not os.path.exists("sample.csv")
fo = open("sample.csv", "a"); w = csv.writer(fo); fd = open("sample_done.txt", "a")
if new: w.writerow(COLS.split(","))
todo = [i for i in ids if i not in done]
for k in range(0, len(todo), B):
    b = todo[k:k + B]
    req = {"service": "Mast.Catalogs.Filtered.Ctl.Rows", "format": "json", "params": {"columns": COLS, "filters": [
        {"paramName": "ID", "values": [int(x) for x in b]},
        {"paramName": "Teff", "values": [{"min": 1000, "max": 4500}]},
        {"paramName": "rad", "values": [{"min": 0.01, "max": 0.75}]}]}, "pagesize": 100000, "page": 1}
    for t in range(4):
        try:
            r = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, headers=UA, timeout=180).json()
            if r.get("status") == "COMPLETE": break
        except Exception as e:
            r = None
        time.sleep(5 * (t + 1))
    else:
        print("FAILED batch", k, flush=True); continue
    for d in r["data"]: w.writerow([d.get(c) for c in COLS.split(",")])
    fd.write("\n".join(b) + "\n"); fo.flush(); fd.flush()
    if (k // B) % 10 == 0: print(time.strftime("%T"), k, len(todo), len(r["data"]), flush=True)
    time.sleep(0.5)
print("sample done")
