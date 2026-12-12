"""(Copy of code/transients2/03_fetch_catalogs.py with the output directory changed to work/tde/cat/<prog>, made 2026-12-12 because the shared
catalogue cache of programs 1089, 1009 and 1093 was no longer on disk.)
Fetch per-exposure L4 source catalogues for the visits listed in work/transients2/census/visits_to_fetch.csv (one program per call),
keep the columns the search uses (fluxes as float32), and write one compact parquet per exposure (all 18 detectors) plus a footprint table.
Raw parquets are held in memory only.  Programs 1062, 1049, 1084 were already fetched by the first search (work/transients/cat/) and are
read from there, not re-fetched.
usage: 00b_fetch_cat.py <prog> [nthreads=3] [--all-visits] [--filters f087,f158]
outputs: work/tde/cat/<prog>/<exp>_<filt>.parquet ; work/tde/cat/<prog>/footprints.csv
         (exp,det,filt,t0,t1,s_region,nsrc, then exptime,ra_v1,dec_v1,pa_v3,ma_table)   Resumable."""
import sys, os, io, re, csv, collections, warnings, numpy as np, pandas as pd, requests
import pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore"); pa.set_cpu_count(1); pa.set_io_thread_count(1)
prog = sys.argv[1]; nth = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 3
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
F64 = ["ra", "dec", "ra_psf", "dec_psf"]
# (programs 1042 and part of 1096 were fetched with ten more columns - centroid pixel position, semimajor, ellipticity, kron_radius, aper01,
#  kron_flux_err, segment_flux, psf_gof - which the search does not use; dropped afterwards to stay within the disk budget)
F32 = ["x_psf", "y_psf", "segment_area", "fwhm", "nn_distance", "sharpness", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
       "aper08_flux", "aper08_flux_err", "psf_flux", "psf_flux_err", "kron_flux"]
OTHER = ["is_extended", "warning_flags", "image_flags", "psf_flags"]
out = "work/tde/cat/%s" % prog; os.makedirs(out, exist_ok=True)
if "--all-visits" in sys.argv: visits = None
else:
    vf = pd.read_csv("work/transients2/census/visits_to_fetch.csv", dtype={"prog": str}); visits = set(vf.visit[vf.prog == prog])
FILT = set(sys.argv[sys.argv.index("--filters") + 1].split(",")) if "--filters" in sys.argv else None   # added 2026-12-12: only these filters
groups = collections.defaultdict(list)
for l in open("data/index/keys.tsv"):
    if not l.startswith("roman/public/%s/L4/" % prog): continue
    k = l.split("\t")[0]; m = re.search(r"/(r\d{19})_(\d{4})_wfi(\d\d)_(f\d{3})_cat\.parquet$", k)
    if m and FILT and m.group(4) not in FILT: continue
    if m and (visits is None or m.group(1) in visits): groups[(m.group(1) + "_" + m.group(2), m.group(4))].append(k)
print(prog, len(groups), "exposures", sum(len(v) for v in groups.values()), "catalogues", flush=True)
sess = requests.Session(); sess.headers.update(UA)
def fetch(k):
    for a in range(6):
        try:
            r = sess.get(B + k, timeout=300); r.raise_for_status(); return r.content
        except Exception as e: err = e
    raise err
def one(item):
    (exp, filt), keys = item
    dest = "%s/%s_%s.parquet" % (out, exp, filt)
    if os.path.exists(dest): return None
    tabs = []; foot = []
    for k in sorted(keys):
        det = int(k.split("_wfi")[1][:2])
        t = pq.read_table(io.BytesIO(fetch(k))); md = {a.decode(): b.decode() for a, b in t.schema.metadata.items() if a.startswith(b"roman.meta")}
        cols = {c: t[c].cast(pa.float64()) for c in F64}; cols.update({c: t[c].cast(pa.float32()) for c in F32}); cols.update({c: t[c] for c in OTHER})
        cols["det"] = pa.array(np.full(t.num_rows, det, np.int8)); tabs.append(pa.table(cols))
        g = lambda n: md.get("roman.meta." + n, "")
        foot.append((exp, det, filt, g("exposure.start_time"), g("exposure.end_time"), g("wcsinfo.s_region"), t.num_rows, g("exposure.effective_exposure_time"),
                     g("pointing.ra_v1"), g("pointing.dec_v1"), g("pointing.pa_v3"), g("exposure.ma_table_name")))
    pq.write_table(pa.concat_tables(tabs), dest + ".part", compression="zstd", compression_level=6); os.replace(dest + ".part", dest)
    with open(dest.replace(".parquet", ".foot.csv"), "w", newline="") as fh: csv.writer(fh).writerows(foot)
    return exp
with ThreadPoolExecutor(nth) as ex:
    for i, r in enumerate(ex.map(one, sorted(groups.items()))):
        if i % 50 == 0: print(i, r, flush=True)
rows = []
for f in sorted(os.listdir(out)):
    if f.endswith(".foot.csv"): rows += list(csv.reader(open(out + "/" + f)))
with open(out + "/footprints.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["exp", "det", "filt", "t0", "t1", "s_region", "nsrc", "exptime", "ra_v1", "dec_v1", "pa_v3", "ma_table"]); w.writerows(rows)
print("done", prog, len(rows), "detector-exposures", flush=True)
