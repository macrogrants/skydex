"""Fetch per-exposure L4 source catalogs (+ the small per-detector _wcs.asdf) for a program,
keep only the needed columns, delete the raw parquet, and write one compact parquet per exposure-id.
usage (from the project root):  01_fetch_catalogs.py <prog> [nthreads]
outputs: work/transients/cat/<prog>/<exp>_<filt>.parquet   (all 18 detectors of one exposure)
         work/transients/wcs/<prog>/<file>_wcs.asdf
         work/transients/cat/<prog>/footprints.csv   (exp,det,filt,t0,t1,s_region)
Resumable: skips exposures already written."""
import sys, os, warnings, collections, csv
sys.path.insert(0, "code")
from s3util import get
import pyarrow as pa, pyarrow.parquet as pq, numpy as np
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore")
prog = sys.argv[1]; nth = int(sys.argv[2]) if len(sys.argv) > 2 else 10
COLS = ["label", "x_centroid", "y_centroid", "x_psf", "y_psf", "ra", "dec", "ra_psf", "dec_psf", "ra_psf_err", "dec_psf_err",
        "segment_area", "semimajor", "semiminor", "fwhm", "ellipticity", "kron_radius", "nn_distance", "det_template",
        "det_significance", "sharpness", "roundness1", "is_extended", "fluxfrac_radius_50", "aper_bkg_flux",
        "aper01_flux", "aper01_flux_err", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
        "aper08_flux", "aper08_flux_err", "psf_flux", "psf_flux_err", "segment_flux", "kron_flux", "kron_flux_err",
        "warning_flags", "image_flags", "psf_flags", "psf_gof", "psf_cfit"]
out = "work/transients/cat/%s" % prog; os.makedirs(out, exist_ok=True)
wout = "work/transients/wcs/%s" % prog; os.makedirs(wout, exist_ok=True)
tmp = "work/transients/tmp/raw_%s" % prog; os.makedirs(tmp, exist_ok=True)
groups = collections.defaultdict(list)
for line in open("data/index/keys.tsv"):
    k = line.split("\t")[0]
    if k.startswith("roman/public/%s/L4/" % prog) and k.endswith("_cat.parquet") and "_wfi" in k:
        b = os.path.basename(k); p = b.split("_")           # r<visit>_<nnnn>_wfiNN_<filt>_cat.parquet
        groups[(p[0] + "_" + p[1], p[3])].append(k)
print(prog, len(groups), "exposures", sum(len(v) for v in groups.values()), "catalogs", flush=True)
def one(item):
    (exp, filt), keys = item
    dest = "%s/%s_%s.parquet" % (out, exp, filt)
    if os.path.exists(dest): return None
    tabs = []; foot = []
    for k in sorted(keys):
        b = os.path.basename(k); det = int(b.split("_wfi")[1][:2])
        f = get(k, tmp + "/" + b)
        t = pq.read_table(f); md = t.schema.metadata
        t = t.select(COLS)
        n = t.num_rows
        t = t.append_column("det", pa.array(np.full(n, det, np.int8)))
        tabs.append(t)
        foot.append((exp, det, filt, md[b"roman.meta.exposure.start_time"].decode(), md[b"roman.meta.exposure.end_time"].decode(),
                     md[b"roman.meta.wcsinfo.s_region"].decode(), n))
        os.remove(f)
        wk = k.replace("/L4/", "/L2/").replace("_cat.parquet", "_wcs.asdf")
        try: get(wk, wout + "/" + os.path.basename(wk))
        except Exception as e: print("WCS FAIL", wk, e, flush=True)
    t = pa.concat_tables(tabs)
    pq.write_table(t, dest + ".part", compression="zstd"); os.replace(dest + ".part", dest)
    with open(dest.replace(".parquet", ".foot.csv"), "w", newline="") as fh: csv.writer(fh).writerows(foot)
    return exp
with ThreadPoolExecutor(nth) as ex:
    for i, r in enumerate(ex.map(one, sorted(groups.items()))):
        if i % 10 == 0: print(i, r, flush=True)
# merge footprints
rows = []
for f in sorted(os.listdir(out)):
    if f.endswith(".foot.csv"): rows += list(csv.reader(open(out + "/" + f)))
with open(out + "/footprints.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["exp", "det", "filt", "t0", "t1", "s_region", "nsrc"]); w.writerows(rows)
print("done", len(rows), "detector-exposures", flush=True)
