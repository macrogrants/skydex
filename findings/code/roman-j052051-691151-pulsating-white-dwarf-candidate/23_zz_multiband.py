#!/usr/bin/env python
"""ZZ Ceti candidate RLMCV 09-011245: every exposure of the OTHER Roman programs on this field (1006, 1008, 1028, 1029,
1041, 1047) that covers the star.  For each exposure the detector whose footprint contains the star is found from the
footers of the per-exposure L4 catalogues (HTTP range requests); the catalogue PSF fluxes of the star and of all date-B
reference stars within 60 arcsec are stored (match radius 0.12 arcsec after removing the catalogue's median offset).

Output: work/lmcvar/zz/multiband_exposures.csv, work/lmcvar/zz/multiband_flux.parquet (long format)
usage (project root): python code/lmcvar/23_zz_multiband.py [--threads 4]
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, re, argparse, collections
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
sys.path.insert(0, os.path.join(V.ROOT, "code", "lmc"))
import common as LC          # earlier agent's I/O helper (remote range reader); imported, not modified
import pyarrow.parquet as pq

ZZ = os.path.join(V.W, "zz"); RA, DEC, DET, SID = 80.213913, -69.197687, "wfi09", 11245
COLS = ["ra", "dec", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "psf_flags", "image_flags"]
R_CMP = 60.0; R_MATCH = 0.12; CD = np.cos(np.radians(DEC))


def margin(s):
    v = [float(x) for x in re.findall(r"[-+]?\d+\.\d+", s)]
    if len(v) < 6: return None
    P = np.array(v).reshape(-1, 2); xy = np.c_[(P[:, 0] - RA) * CD, P[:, 1] - DEC] * 3600; n = len(xy); d = []
    for i in range(n):
        a, b = xy[i], xy[(i + 1) % n]; e = b - a; d.append((e[0] * (-a[1]) - e[1] * (-a[0])) / np.hypot(*e))
    d = np.array(d)
    return float(d.min()) if (d > 0).all() else (float((-d).min()) if (d < 0).all() else -1.0)


def footer(key, size):
    tail = LC.http_range(key, suffix=min(200000, size)); flen = int.from_bytes(tail[-8:-4], "little")
    if flen + 8 > len(tail): tail = LC.http_range(key, suffix=flen + 8)
    f = LC.SparseFile(key, size); f.add(size - len(tail), tail)
    pf = pq.ParquetFile(f); md = pf.schema_arrow.metadata or {}
    g = lambda k: md.get(("roman.meta." + k).encode(), b"").decode(errors="replace")
    meta = dict(s_region=g("wcsinfo.s_region"), start_time=g("exposure.start_time"), end_time=g("exposure.end_time"), exptime=g("exposure.exposure_time"), filt=g("instrument.optical_element"))
    return f, pf, meta


def columns(f, pf):
    rg = pf.metadata.row_group(0); names = set(pf.schema_arrow.names); cols = [c for c in COLS if c in names]; rngs = []
    for i in range(rg.num_columns):
        c = rg.column(i)
        if c.path_in_schema in cols:
            s = c.dictionary_page_offset if c.dictionary_page_offset is not None else c.data_page_offset
            s = min(s, c.data_page_offset); rngs.append([s, s + c.total_compressed_size])
    rngs.sort(); mg = []
    for s, e in rngs:
        if mg and s - mg[-1][1] <= 300000: mg[-1][1] = max(e, mg[-1][1])
        else: mg.append([s, e])
    for s, e in mg: f.fetch(s, e - 1)
    t = pf.read(columns=cols)
    return {n: t.column(n).to_numpy(zero_copy_only=False) for n in cols}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--threads", type=int, default=4); a = ap.parse_args()
    os.makedirs(ZZ, exist_ok=True)
    rows = []
    pat = re.compile(r"^roman/public/(\d{4})/L4/(r\d{19}_\d{4})_wfi(\d\d)_(f\d{3})_cat\.parquet$")
    for line in open(os.path.join(V.ROOT, "work", "lmc", "followup", "sizes_other.tsv")):
        k, s = line.rstrip("\n").split("\t"); m = pat.match(k)
        if m: rows.append((m.group(1), m.group(2), m.group(3), m.group(4), k, int(s)))
    K = pd.DataFrame(rows, columns=["program", "exp", "det", "filt", "key", "size"])
    E = collections.OrderedDict((e, g.set_index("det")) for e, g in K.groupby("exp", sort=True))
    print(len(K), "catalogue files,", len(E), "exposures", flush=True)
    st = pd.read_parquet(os.path.join(V.W, "s1", f"{DET}_d1_stars.parquet"), columns=["sid", "ra", "dec", "mag", "nn"])
    xi = (st.ra.values - RA) * CD * 3600; eta = (st.dec.values - DEC) * 3600; near = np.hypot(xi, eta) < R_CMP
    cmp_ = st[near].reset_index(drop=True); cxy = np.c_[xi[near], eta[near]]; tree = cKDTree(cxy)
    cmp_.to_csv(os.path.join(ZZ, "multiband_stars.csv"), index=False)
    # detector order: the detector that held the star most recently in this thread first, then the rest
    order0 = ["09", "08", "10", "06", "12", "07", "11", "05", "03", "04", "02", "01", "13", "14", "15", "16", "17", "18"]
    import threading; loc = threading.local()

    def one(exp):
        g = E[exp]; last = getattr(loc, "last", None); order = ([last] if last else []) + [d for d in order0 if d != last]
        nread = 0
        for d in order:
            if d not in g.index: continue
            k = g.loc[d]
            try:
                f, pf, meta = footer(k.key, int(k["size"])); nread += 1
            except Exception as e:
                continue
            mg = margin(meta["s_region"])
            if mg is None or mg < 3.0: continue
            loc.last = d
            try:
                c = columns(f, pf)
            except Exception as e:
                return dict(exp=exp, program=k.program, det=d, status="read error " + repr(e)[:80], nfoot=nread, **meta), None
            ok = np.isfinite(c["ra"]) & np.isfinite(c["psf_flux"])
            x = (c["ra"][ok] - RA) * CD * 3600; y = (c["dec"][ok] - DEC) * 3600; w = np.hypot(x, y) < R_CMP + 2
            idx = np.where(ok)[0][w]; x = x[w]; y = y[w]
            dd, j = tree.query(np.c_[x, y], distance_upper_bound=0.5)
            fl = c["psf_flux"][idx].astype("f8"); sn = fl / np.maximum(c["psf_flux_err"][idx].astype("f8"), 1e-9)
            b = np.isfinite(dd) & (sn > 30)
            if b.sum() < 15: return dict(exp=exp, program=k.program, det=d, status=f"only {b.sum()} bright matches", nfoot=nread, margin=mg, **meta), None
            ox = np.median(x[b] - cxy[j[b], 0]); oy = np.median(y[b] - cxy[j[b], 1])
            dd, j = tree.query(np.c_[x - ox, y - oy], distance_upper_bound=R_MATCH); b = np.isfinite(dd)
            out = pd.DataFrame(dict(exp=exp, sid=cmp_.sid.values[j[b]], flux=fl[b].astype("f4"), err=c["psf_flux_err"][idx][b].astype("f4"), pflag=c["psf_flags"][idx][b].astype("i8"),
                                    iflag=c["image_flags"][idx][b].astype("i8") if "image_flags" in c else 0, x=c["x_psf"][idx][b].astype("f4"), y=c["y_psf"][idx][b].astype("f4"), dmatch=dd[b].astype("f4")))
            return dict(exp=exp, program=k.program, det=d, status="ok", nfoot=nread, margin=mg, n=int(b.sum()), off_x=ox, off_y=oy, has_target=bool((out.sid == SID).any()), **meta), out
        return dict(exp=exp, program=g.program.iloc[0], det="", status="not covered", nfoot=nread, filt=g.filt.iloc[0].upper()), None

    ex_rows = []; parts = []
    with ThreadPoolExecutor(a.threads) as ex:
        for n, (row, out) in enumerate(ex.map(one, list(E))):
            ex_rows.append(row)
            if out is not None: parts.append(out)
            if n % 100 == 0: print(n, "/", len(E), row.get("program"), row.get("filt"), row.get("det"), row.get("status"), "covered so far:", len(parts), flush=True)
    X = pd.DataFrame(ex_rows); X.drop(columns=["s_region"], errors="ignore").to_csv(os.path.join(ZZ, "multiband_exposures.csv"), index=False)
    pd.concat(parts, ignore_index=True).to_parquet(os.path.join(ZZ, "multiband_flux.parquet"))
    print(X.groupby(["program", "status"]).size().to_string()); print("footers read:", int(X.nfoot.sum()))
