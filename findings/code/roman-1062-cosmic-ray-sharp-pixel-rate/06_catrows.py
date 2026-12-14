#!/usr/bin/env python3
"""Catalogue-row test (RULES.md): L4 rows of the first selected exposure per
filter with a kept clean cluster within 2/5 px; shifted (+50,+50) control.
Sparse range reads of x_psf/y_psf only. Gated per detector-exposure."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import io
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from scipy.spatial import cKDTree

sys.path.insert(0, "code")
sys.path.insert(0, "code/muse_edfcosmic")
from s3util import ls  # noqa: E402
from fetchlib import gate_wait  # noqa: E402
from unions import build, clean_mask  # noqa: E402

WORK = "work/muse_edfcosmic"
BUCKET = "https://stpubdata.s3.amazonaws.com/"


class SparseFile(io.RawIOBase):
    def __init__(self, key, size, sess):
        self.key, self.size, self.pos, self.sess = key, size, 0, sess
        self.chunks = []

    def fetch(self, start, end):
        for attempt in range(6):
            try:
                r = self.sess.get(BUCKET + self.key, headers={"Range": f"bytes={start}-{end}"}, timeout=180)
                if r.status_code not in (200, 206):
                    raise IOError(f"HTTP {r.status_code} for {self.key}")
                self.chunks.append((start, r.content))
                return r.content
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(2 * (attempt + 1))

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos

    def _get(self, start, n):
        end = min(start + n, self.size)
        for s, d in self.chunks:
            if s <= start and end <= s + len(d):
                return d[start - s:end - s]
        return self.fetch(start, end - 1)

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        d = self._get(self.pos, n)
        self.pos += len(d)
        return d

    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d
        return len(d)


def main():
    sel = []
    for line in open(f"{WORK}/selected_exposures.txt"):
        p = line.split()
        if len(p) == 3 and p[0] != 'pilot':
            sel.append((p[0], p[1], p[2]))
    first = {}
    for filt, exp, date in sel:
        first.setdefault((filt, date), exp)
    print("first selected per (filter,date):", first, flush=True)
    data, union, _ = build(WORK)
    kept = {}
    for fpath, z in data.items():
        filt = str(z["filt"]); exp = str(z["exp"]); date = str(z["date"])
        if first.get((filt, date)) != exp:
            continue
        kr = clean_mask(z, "r", union[(filt, date, int(z["det"]))])
        kept[(filt, date, int(z["det"]))] = (z["r_y"][kr], z["r_x"][kr])
    _, keys = ls("roman/public/1062/L4/")
    size = {k: s for k, m, s in keys if k.endswith("_cat.parquet")}
    sess = requests.Session()
    rows = []
    for (filt, date), exp in sorted(first.items()):
        for det in range(1, 19):
            gate_wait(f"catrows {filt} {date} wfi{det:02d}")
            key = f"roman/public/1062/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
            if key not in size:
                print("MISSING L4", key, flush=True)
                rows.append(dict(filt=filt, date=date, exp=exp, det=det, n_rows=0, n_events=0,
                                 within2=0, within5=0, shift2=0, shift5=0, missing=1))
                continue
            f = SparseFile(key, size[key], sess)
            tail = f.fetch(size[key] - min(140000, size[key]), size[key] - 1)
            flen = int.from_bytes(tail[-8:-4], "little")
            if flen + 8 > len(tail):
                f.fetch(size[key] - (flen + 8), size[key] - 1)
            pf = pq.ParquetFile(f)
            t = pf.read(columns=["x_psf", "y_psf"]).to_pandas()
            t = t[np.isfinite(t.x_psf) & np.isfinite(t.y_psf)]
            pts = t[["y_psf", "x_psf"]].to_numpy(float)
            ys, xs = kept.get((filt, date, det), (np.array([]), np.array([])))
            ev = np.column_stack([ys, xs]).astype(float) if len(ys) else np.zeros((0, 2))
            out = dict(filt=filt, date=date, exp=exp, det=det, n_rows=len(t), n_events=len(ev), missing=0)
            if len(ev):
                tree = cKDTree(ev)
                dmin, _ = tree.query(pts, k=1)
                out["within2"] = int((dmin <= 2).sum()); out["within5"] = int((dmin <= 5).sum())
                dsh, _ = tree.query(pts + 50.0, k=1)
                out["shift2"] = int((dsh <= 2).sum()); out["shift5"] = int((dsh <= 5).sum())
            else:
                out.update(within2=0, within5=0, shift2=0, shift5=0)
            rows.append(out)
            print(out, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"{WORK}/catrows.csv", index=False)
    for (filt, date), g in df.groupby(["filt","date"]):
        n = int(g.n_rows.sum())
        print(f"{filt} {date}: rows={n} within2={int(g.within2.sum())} ({100*g.within2.sum()/max(n,1):.3f}%) "
              f"within5={int(g.within5.sum())} ({100*g.within5.sum()/max(n,1):.3f}%) "
              f"shift2={int(g.shift2.sum())} ({100*g.shift2.sum()/max(n,1):.4f}%) missing={int(g.missing.sum())}", flush=True)
    n = int(df.n_rows.sum())
    print(f"ALL: rows={n} within2={int(df.within2.sum())} ({100*df.within2.sum()/max(n,1):.3f}%) "
          f"shift2={int(df.shift2.sum())} ({100*df.shift2.sum()/max(n,1):.4f}%)", flush=True)
    print("CATROWS_DONE", flush=True)


if __name__ == "__main__":
    main()
