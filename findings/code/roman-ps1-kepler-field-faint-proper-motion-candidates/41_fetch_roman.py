"""Field C step 4: Roman per-exposure L4 catalogues of program 1087 (F146, 28 s), reduced to the columns the search uses.
All 988 exposures are fetched from the public bucket (18 detector files per exposure, held in memory only). An exposure is
skipped if a reduced copy exists in work/transients2/cat/1087; that directory of the transient search held 520 of them when
this search began and was removed by its owner at 03:40 UTC on 2026-12-12, after which the 520 were fetched here too.
usage: 41_fetch_roman.py <part> <nparts> [<sub> <nsub>]      (run nparts copies, one per part)
out: work/pm/kepler1087/roman/<exp>_f146.parquet and .foot.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io, re, csv, collections, requests, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
part, npart = int(sys.argv[1]), int(sys.argv[2])
OUT = W + "/kepler1087/roman"; os.makedirs(OUT, exist_ok=True); T2 = ROOT + "/work/transients2/cat/1087"
B = "https://stpubdata.s3.amazonaws.com/"
F64 = ["ra_psf", "dec_psf"]; F32 = ["x_psf", "y_psf", "segment_area", "fwhm", "nn_distance", "sharpness", "aper02_flux", "aper04_flux", "aper08_flux", "psf_flux", "psf_flux_err", "kron_flux"]
OTHER = ["is_extended", "warning_flags", "image_flags", "psf_flags"]
groups = collections.defaultdict(list)
for l in open(ROOT + "/data/index/keys.tsv"):
    if not l.startswith("roman/public/1087/L4/"): continue
    k = l.split("\t")[0]; m = re.search(r"/(r\d{19}_\d{4})_wfi(\d\d)_(f\d{3})_cat\.parquet$", k)
    if m: groups[m.group(1)].append(k)
todo = [e for e in sorted(groups) if not os.path.exists("%s/%s_f146.parquet" % (T2, e))]
todo = [e for i, e in enumerate(todo) if i % npart == part]
if len(sys.argv) > 4: todo = [e for i, e in enumerate(todo) if i % int(sys.argv[4]) == int(sys.argv[3])]          # optional sub-split of one part: <sub> <nsub>
sess = requests.Session(); sess.headers.update(UA)
def fetch(k):
    for a in range(6):
        try:
            r = sess.get(B + k, timeout=300); r.raise_for_status(); return r.content
        except Exception as e: err = e
    raise err
for n, exp in enumerate(todo):
    dest = "%s/%s_f146.parquet" % (OUT, exp)
    if os.path.exists(dest): continue
    tabs = []; foot = []
    for k in sorted(groups[exp]):
        det = int(k.split("_wfi")[1][:2]); t = pq.read_table(io.BytesIO(fetch(k)))
        md = {a.decode(): b.decode() for a, b in t.schema.metadata.items() if a.startswith(b"roman.meta")}; g = lambda s: md.get("roman.meta." + s, "")
        cols = {c: t[c].cast(pa.float64()) for c in F64}; cols.update({c: t[c].cast(pa.float32()) for c in F32}); cols.update({c: t[c] for c in OTHER})
        cols["det"] = pa.array(np.full(t.num_rows, det, np.int8)); tabs.append(pa.table(cols))
        foot.append((exp, det, "f146", g("exposure.start_time"), g("exposure.end_time"), g("wcsinfo.s_region"), t.num_rows, g("exposure.effective_exposure_time"),
                     g("pointing.ra_v1"), g("pointing.dec_v1"), g("pointing.pa_v3"), g("exposure.ma_table_name")))
    pq.write_table(pa.concat_tables(tabs), dest + ".part", compression="zstd", compression_level=6); os.replace(dest + ".part", dest)
    with open(dest.replace(".parquet", ".foot.csv"), "w", newline="") as fh: csv.writer(fh).writerows(foot)
    if n % 20 == 0: print(part, n, len(todo), exp, flush=True)
print("done", part)
