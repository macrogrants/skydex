"""Download the DECam pipeline-calibrated ('ooi') exposures of one night of one sequence from the NOIRLab Astro Data Archive.
usage: B3_fetch_decam.py <planet> <caldat YYYY-MM-DD> <filter> [threads=8] [--max N]
The archive serves whole files only (HTTP Range is ignored) at about 1.2 MB/s per connection, so several connections are used.
Anonymous GETs with a generic client name. Files go to work/satellite/decam/<caldat>/ (data only, no code there); a manifest is written."""
import sys, os, time, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
planet, night, filt = sys.argv[1:4]; NTH = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 8; W = "work/satellite"; out = "%s/decam/%s" % (W, night); os.makedirs(out, exist_ok=True)
d = pd.read_csv(W + "/B1_decam_exposures.csv"); d = d[(d.planet == planet) & (d.caldat.astype(str).str[:10] == night) & (d.ifilter.fillna("").str.split().str[0] == filt)].drop_duplicates("dateobs_min").sort_values("dateobs_min")
if "--reverse" in sys.argv: d = d.iloc[::-1]
if "--max" in sys.argv: d = d.iloc[:int(sys.argv[sys.argv.index("--max") + 1])]
d["fn"] = d.archive_filename.str.split("/").str[-1]; d.sort_values("dateobs_min").to_csv(out + "/manifest.csv", index=False); UA = {"User-Agent": "archive-coverage-check/1.0"}
def get(r):
    f = "%s/%s" % (out, r.fn)
    if os.path.exists(f) and os.path.getsize(f) == r.filesize: return 0
    if os.path.exists(f + ".part") and time.time() - os.path.getmtime(f + ".part") < 120: return 0        # another instance is on it
    for attempt in range(5):
        try:
            t0 = time.time(); q = requests.get("https://astroarchive.noirlab.edu/api/retrieve/%s/" % r.md5sum, headers=UA, timeout=300, stream=True); q.raise_for_status()
            with open(f + ".part", "wb") as fh:
                for ch in q.iter_content(1 << 20): fh.write(ch)
            if os.path.getsize(f + ".part") != r.filesize: raise IOError("size %d != %d" % (os.path.getsize(f + ".part"), r.filesize))
            os.replace(f + ".part", f); print("%s %.0f MB %.0fs" % (r.fn, r.filesize / 1e6, time.time() - t0), flush=True); return r.filesize
        except Exception as e:
            print("retry", r.fn, repr(e)[:120], flush=True); time.sleep(10)
    print("FAILED", r.fn, flush=True); return 0
print(len(d), "exposures, %.1f GB" % (d.filesize.sum() / 1e9), flush=True)
with ThreadPoolExecutor(NTH) as ex: tot = sum(ex.map(get, d.itertuples()))
print("done %.1f GB" % (tot / 1e9))
