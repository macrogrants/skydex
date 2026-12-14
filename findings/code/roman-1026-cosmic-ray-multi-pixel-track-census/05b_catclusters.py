#!/usr/bin/env python3
"""Supplementary cluster-centric catalogue association (RULES Amendment A1,
2026-12-14, dated after census counts seen; diagnostic only, no cut or
headline change): per Tier-A clean real class, fraction of clusters with
an L4 row within 2 px (Chebyshev) of any cluster pixel; shifted
(+50,+50) control. Clusters reconstructed as 8-connected components of
the Tier-A clean pixel list (clean_clusters.csv) per detector and class."""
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
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, "code"); sys.path.insert(0, "code/muse_1026tracks")
from s3util import ls  # noqa: E402
from fetchlib import gate_wait  # noqa: E402

WORK = "work/muse_1026tracks"; BUCKET = "https://stpubdata.s3.amazonaws.com/"
EXP = "r0102601001001001001_0001"; FILT = "f146"; DETS = list(range(1, 19))
H = W = 4088


class SparseFile(io.RawIOBase):
    def __init__(self, key, size, sess):
        self.key, self.size, self.pos, self.sess = key, size, 0, sess; self.chunks = []
    def fetch(self, start, end):
        for attempt in range(6):
            try:
                r = self.sess.get(BUCKET + self.key, headers={"Range": f"bytes={start}-{end}"}, timeout=180)
                if r.status_code not in (200, 206): raise IOError(f"HTTP {r.status_code} for {self.key}")
                self.chunks.append((start, r.content)); return r.content
            except Exception:
                if attempt == 5: raise
                time.sleep(2 * (attempt + 1))
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off); return self.pos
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


def main():
    _, keys = ls("roman/public/1026/L4/")
    size = {k: s for k, m, s in keys if k.endswith("_cat.parquet")}
    cl = pd.read_csv(f"{WORK}/clean_clusters.csv")
    sess = requests.Session(); rows = []
    struct = np.ones((3, 3), int)
    for det in DETS:
        gate_wait(f"catclusters wfi{det:02d}")
        key = f"roman/public/1026/L4/{EXP}_wfi{det:02d}_{FILT}_cat.parquet"
        f = SparseFile(key, size[key], sess)
        tail = f.fetch(size[key] - min(140000, size[key]), size[key] - 1)
        flen = int.from_bytes(tail[-8:-4], "little")
        if flen + 8 > len(tail): f.fetch(size[key] - (flen + 8), size[key] - 1)
        pf = pq.ParquetFile(f); t = pf.read(columns=["x_psf", "y_psf"]).to_pandas()
        t = t[np.isfinite(t.x_psf) & np.isfinite(t.y_psf)]
        pts = t[["y_psf", "x_psf"]].to_numpy(float)
        tree = cKDTree(pts) if len(pts) else None
        sub = cl[cl.det == det]
        for clsn in ("PAIR", "TRACK", "COMPACT"):
            s2 = sub[sub.cls == clsn]
            if not len(s2) or tree is None:
                rows.append(dict(det=det, cls=clsn, n_clusters=0, matched2=0, shift2=0)); continue
            mask = np.zeros((H, W), bool)
            mask[s2.y.to_numpy(int), s2.x.to_numpy(int)] = True
            lab, n = ndimage.label(mask, structure=struct)
            del mask
            objs = ndimage.find_objects(lab)
            matched = 0; shifted = 0
            for ci, sl in enumerate(objs, 1):
                if sl is None: continue
                ys0, xs0 = np.nonzero(lab[sl] == ci)
                pix = np.column_stack([ys0 + sl[0].start, xs0 + sl[1].start]).astype(float)
                hits = tree.query_ball_point(pix, r=2.0, p=np.inf)
                if any(len(h) for h in hits): matched += 1
                hits2 = tree.query_ball_point(pix + 50.0, r=2.0, p=np.inf)
                if any(len(h) for h in hits2): shifted += 1
            del lab
            rows.append(dict(det=det, cls=clsn, n_clusters=int(n), matched2=int(matched), shift2=int(shifted)))
            print(rows[-1], flush=True)
    df = pd.DataFrame(rows); df.to_csv(f"{WORK}/catclusters.csv", index=False)
    for clsn, g in df.groupby("cls"):
        nc = int(g.n_clusters.sum()); m = int(g.matched2.sum()); s = int(g.shift2.sum())
        print(f"{clsn}: clusters={nc} matched2={m} ({100*m/max(nc,1):.2f}%) shift2={s} ({100*s/max(nc,1):.2f}%)", flush=True)
    print("CATCLUSTERS_DONE", flush=True)


if __name__ == "__main__":
    main()
