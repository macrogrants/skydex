import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""HTTP-range column reads of the frozen 40-exposure / 720-file LMC subset.
Columns include ra_psf/dec_psf (sibling slim caches lack them and truncate at
mag 17; this fetch is wide, mag [12,24]). Adapted from muse_lmcbf/02_build_slim.py
SparseFile (read-only provenance). Sequential, generic UA, resumable."""
import io, json, time
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import requests

W = "work/muse_lmcnonlin"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
COLS = ["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err",
        "sharpness", "aper08_flux", "image_flags", "psf_flags"]
GAP = 200000

class SparseFile(io.RawIOBase):
    def __init__(self, key, size, sess):
        self.key, self.size, self.pos, self.sess = key, size, 0, sess
        self.chunks = []; self.nbytes = 0
    def fetch(self, start, end):
        for attempt in range(6):
            try:
                r = self.sess.get(BUCKET + self.key, headers={"Range": f"bytes={start}-{end}"}, timeout=180)
                if r.status_code not in (200, 206):
                    raise IOError(f"HTTP {r.status_code} for {self.key}")
                self.chunks.append((start, r.content)); self.nbytes += len(r.content)
                return r.content
            except Exception:
                if attempt == 5: raise
                time.sleep(2 * (attempt + 1))
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos
    def _get(self, start, n):
        end = min(start + n, self.size)
        for s, d in self.chunks:
            if s <= start and end <= s + len(d): return d[start - s:end - s]
        return self.fetch(start, end - 1)
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        d = self._get(self.pos, n); self.pos += len(d); return d
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)

def open_remote(key, size, sess):
    f = SparseFile(key, size, sess)
    tail = f.fetch(size - min(140000, size), size - 1)
    flen = int.from_bytes(tail[-8:-4], "little")
    if flen + 8 > len(tail): tail = f.fetch(size - (flen + 8), size - 1)
    return f, pq.ParquetFile(f)

def main():
    audit = json.load(open(f"{W}/audit.json"))
    selmap = audit["selection"]["selected"]
    rows = json.load(open(f"{W}/cat_keys.json"))
    jobs = []
    for r in rows:
        if r["exp"] in selmap:
            prog, filt, epoch, raw = selmap[r["exp"]]
            jobs.append(dict(key=r["key"], size=r["size"], exp=r["exp"], det=r["det"],
                             prog=prog, filt=filt, epoch=epoch, raw_filt=raw))
    jobs.sort(key=lambda r: (r["prog"], r["filt"], r["epoch"], r["exp"], r["det"]))
    if not jobs: raise SystemExit("STOP: no jobs; run 00_audit.py first")
    with open(f"{W}/exposures_subset.csv", "w") as fh:
        fh.write("exp,prog,filt,epoch\n")
        for e in sorted(selmap): fh.write(e + "," + ",".join(selmap[e][:3]) + "\n")
    sess = requests.Session(); sess.headers["User-Agent"] = "muse-lmcnonlin/1.0"
    seen = set(); missing = {}
    for r in jobs:
        if r["raw_filt"] in seen: continue
        seen.add(r["raw_filt"])
        f, pf = open_remote(r["key"], r["size"], sess)
        me = [c for c in COLS if c not in pf.schema_arrow.names]
        if me: missing[r["key"]] = me
    with open(f"{W}/slim_schema_log.txt", "w") as fh:
        fh.write(f"raw filters checked: {sorted(seen)}\nfiles missing essential columns: {len(missing)}\n")
        for k, v in missing.items(): fh.write(f"MISSING {k}: {v}\n")
    print(f"schema pass: filters={sorted(seen)} missing_files={len(missing)}", flush=True)
    if missing: raise SystemExit(f"STOP: {len(missing)} files missing essential columns; see slim_schema_log.txt")
    slimdir = f"{W}/cat_slim"; os.makedirs(slimdir, exist_ok=True)
    t0 = time.time(); nfail = nskip = nrows = nbytes = 0; log = []
    for i, r in enumerate(jobs):
        dest = f"{slimdir}/{r['exp']}_wfi{r['det']:02d}_{r['raw_filt']}.parquet"
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            nskip += 1; continue
        try:
            f, pf = open_remote(r["key"], r["size"], sess); md = pf.metadata; ranges = []
            for rgi in range(md.num_row_groups):
                rg = md.row_group(rgi)
                for ci in range(rg.num_columns):
                    c = rg.column(ci)
                    if c.path_in_schema in COLS:
                        st = c.data_page_offset
                        if c.dictionary_page_offset is not None: st = min(st, c.dictionary_page_offset)
                        ranges.append((st, st + c.total_compressed_size))
            ranges.sort(); merged = []
            for st, en in ranges:
                if merged and st - merged[-1][1] <= GAP: merged[-1] = (merged[-1][0], en)
                else: merged.append((st, en))
            for st, en in merged: f.fetch(st, en - 1)
            t = pf.read(columns=COLS); nbytes += f.nbytes
            flux = t.column("psf_flux").to_numpy(zero_copy_only=False).astype(float)
            ra = t.column("ra_psf").to_numpy(zero_copy_only=False).astype(float)
            dec = t.column("dec_psf").to_numpy(zero_copy_only=False).astype(float)
            with np.errstate(divide="ignore", invalid="ignore"):
                mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            keep = (flux > 0) & np.isfinite(ra) & np.isfinite(dec) & (mag >= 12.0) & (mag <= 24.0)
            idx = np.where(keep)[0]; n = len(idx)
            tbl = pa.table({c: t.column(c).take(pa.array(idx)) for c in COLS})
            tbl = tbl.append_column("prog", pa.array([r["prog"]] * n))
            tbl = tbl.append_column("filt", pa.array([r["filt"]] * n))
            tbl = tbl.append_column("epoch", pa.array([r["epoch"]] * n))
            tbl = tbl.append_column("exp", pa.array([r["exp"]] * n))
            tbl = tbl.append_column("det", pa.array([r["det"]] * n, type=pa.int64()))
            pq.write_table(tbl, dest + ".tmp", compression="snappy")
            os.replace(dest + ".tmp", dest); nrows += n
        except Exception as ex:
            nfail += 1; log.append(f"FAIL {r['key']}: {ex!r}")
            if os.path.exists(dest + ".tmp"): os.remove(dest + ".tmp")
        if (i + 1) % 36 == 0 or i + 1 == len(jobs):
            print(f"{i+1}/{len(jobs)} skip={nskip} fail={nfail} rows={nrows} fetched={nbytes/1e9:.2f}GB elapsed={time.time()-t0:.0f}s", flush=True)
            with open(f"{W}/slim_log.txt", "w") as fh:
                fh.write(f"jobs={len(jobs)} done={i+1} skip={nskip} fail={nfail} rows_written={nrows} bytes_fetched={nbytes}\n" + "\n".join(log) + "\n")
    print(f"SLIM_DONE jobs={len(jobs)} skip={nskip} fail={nfail} rows={nrows} fetched={nbytes/1e9:.2f}GB elapsed={time.time()-t0:.0f}s", flush=True)
    with open(f"{W}/slim_log.txt", "w") as fh:
        fh.write(f"jobs={len(jobs)} done={len(jobs)} skip={nskip} fail={nfail} rows_written={nrows} bytes_fetched={nbytes}\n" + "\n".join(log) + "\n")

if __name__ == "__main__":
    main()
