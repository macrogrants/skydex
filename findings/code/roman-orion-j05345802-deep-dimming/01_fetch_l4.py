"""Download the per-exposure L4 source catalogues of one field and keep a compact copy (needed columns only).
usage: 01_fetch_l4.py <field> [nthreads]
Inputs : data/index/keys.tsv, public bucket.   Outputs: work/irvar/l4/<field>/<exposure_det_filter>.parquet, work/irvar/l4/<field>_index.csv
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import requests, pyarrow.parquet as pq, pyarrow as pa, pandas as pd, io
from concurrent.futures import ThreadPoolExecutor

field = sys.argv[1]; nth = int(sys.argv[2]) if len(sys.argv) > 2 else 8
F = FIELDS[field]
OUT = os.path.join(W, "l4", field); os.makedirs(OUT, exist_ok=True)
KEEP = ["ra_psf", "dec_psf", "ra_centroid", "dec_centroid", "x_psf", "y_psf", "x_centroid", "y_centroid", "psf_flux", "psf_flux_err",
        "aper01_flux", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err", "aper08_flux", "aper08_flux_err", "aper16_flux",
        "aper_bkg_flux", "aper_bkg_flux_err", "segment_flux", "kron_flux", "sharpness", "roundness1", "fwhm", "ellipticity", "is_extended",
        "segment_area", "nn_distance", "image_flags", "image_flags2", "psf_flags", "warning_flags", "psf_gof", "psf_cfit", "det_significance",
        "fluxfrac_radius_50", "label"]
MK = ["roman.meta.exposure.start_time", "roman.meta.exposure.end_time", "roman.meta.exposure.effective_exposure_time",
      "roman.meta.exposure.ma_table_name", "roman.meta.instrument.detector", "roman.meta.instrument.optical_element",
      "roman.meta.wcsinfo.s_region", "roman.meta.wcsinfo.ra_ref", "roman.meta.wcsinfo.dec_ref", "roman.meta.wcsinfo.roll_ref",
      "roman.meta.exposure.engineering_quality", "roman.meta.photometry.conversion_megajanskys", "roman.meta.visit.dither.primary_name"]
keys = []
pre = "roman/public/%d/L4/%s" % (F["prog"], F["prefix"])
for line in open(os.path.join(ROOT, "data/index/keys.tsv")):
    k = line.split("\t", 1)[0]
    if k.startswith(pre) and k.endswith("_cat.parquet") and "_wfi" in k and "_p_" not in k:
        keys.append(k)
print(field, len(keys), "catalogues", flush=True)
s = requests.Session(); s.headers.update(UA)


def one(k):
    base = os.path.basename(k)[:-len("_cat.parquet")]
    dest = os.path.join(OUT, base + ".parquet")
    meta_dest = dest + ".meta.json"
    if os.path.exists(dest) and os.path.exists(meta_dest):
        return json.load(open(meta_dest))
    for a in range(6):
        try:
            r = s.get(BUCKET + k, timeout=600); r.raise_for_status(); buf = r.content; break
        except Exception as e:
            if a == 5: return dict(file=base, error=str(e))
            time.sleep(2 * (a + 1))
    pf = pq.ParquetFile(io.BytesIO(buf))
    md = {kk.decode(): vv.decode(errors="replace") for kk, vv in (pf.schema_arrow.metadata or {}).items()}
    cols = [c for c in KEEP if c in pf.schema_arrow.names]
    t = pf.read(columns=cols)
    # float64 only for sky coordinates
    arrs = []; names = []
    for c in cols:
        col = t.column(c)
        if pa.types.is_floating(col.type) and not c.startswith(("ra_", "dec_")):
            col = col.cast(pa.float32())
        arrs.append(col); names.append(c)
    pq.write_table(pa.table(arrs, names=names), dest + ".tmp", compression="zstd")
    os.replace(dest + ".tmp", dest)
    m = dict(file=base, n=t.num_rows)
    for kk in md:
        for want in MK:
            if kk == want or (want.startswith(kk) and len(kk) >= 36) or kk.startswith(want[:40]) and want.startswith(kk[:40]):
                m[want.split("roman.meta.")[1]] = md[kk]
    json.dump(m, open(meta_dest, "w"))
    return m


with ThreadPoolExecutor(nth) as ex:
    rows = []
    for i, m in enumerate(ex.map(one, keys)):
        rows.append(m)
        if i % 100 == 0: print(i, m.get("file"), m.get("n"), flush=True)
df = pd.DataFrame(rows)
df.to_csv(os.path.join(W, "l4", field + "_index.csv"), index=False)
print("done", len(df), "errors:", int(df.get("error", pd.Series(dtype=object)).notna().sum()) if "error" in df else 0)
