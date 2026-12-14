#!/usr/bin/env python3
"""Census over frozen 144 det-exp (RULES.md). Gated per fetch, resumable.
Asserts each cell exptime equals its class value within 0.01 s (stop rule)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, sys, time
import numpy as np

sys.path.insert(0, "code/muse_1007tracks")
import trackdetect as td
from fetchlib import fetch_detexp, gate_wait, load1

WORK = "work/muse_1007tracks"
OUT = f"{WORK}/chunks"
os.makedirs(OUT, exist_ok=True)

CLSIDX = {"PAIR": 0, "TRACK": 1, "COMPACT": 2}


def pack(cl):
    if not cl:
        return dict(y=np.array([], int), x=np.array([], int), npix=np.array([], int),
                    cls=np.array([], int), peak=np.array([]), second=np.array([]),
                    sumsig=np.array([]), elong=np.array([]), perp=np.array([]), pa=np.array([]),
                    sat=np.array([], int), jumpany=np.array([], int), jumppeak=np.array([], int),
                    dnupeak=np.array([], int), persistpeak=np.array([], int), outlierpeak=np.array([], int),
                    pix_y=np.array([], int), pix_x=np.array([], int), pix_start=np.array([0], int))
    ys = []; xs = []; starts = [0]
    for c in cl:
        ys += c["ys"]; xs += c["xs"]; starts.append(len(ys))
    return dict(y=np.array([c["y"] for c in cl]), x=np.array([c["x"] for c in cl]),
                npix=np.array([c["npix"] for c in cl]), cls=np.array([CLSIDX[c["cls"]] for c in cl]),
                peak=np.array([c["peak_sig"] for c in cl]), second=np.array([c["second_sig"] for c in cl]),
                sumsig=np.array([c["sum_sig"] for c in cl]), elong=np.array([c["elong"] for c in cl]),
                perp=np.array([c["perp"] for c in cl]), pa=np.array([c["pa"] for c in cl]),
                sat=np.array([c["sat_any"] for c in cl]), jumpany=np.array([c["jump_any"] for c in cl]),
                jumppeak=np.array([c["jump_peak"] for c in cl]), dnupeak=np.array([c["dnu_peak"] for c in cl]),
                persistpeak=np.array([c["persist_peak"] for c in cl]),
                outlierpeak=np.array([c["outlier_peak"] for c in cl]),
                pix_y=np.array(ys, int), pix_x=np.array(xs, int), pix_start=np.array(starts, int))


def main():
    rows = list(csv.DictReader(open(f"{WORK}/sample.csv")))
    print("selected det-exp:", len(rows), flush=True)
    assert len(rows) == 144, len(rows)
    done = 0
    for r in rows:
        cell = r["cell"]; ptg = int(r["pointing"]); prog = int(r["prog"]); filt = r["filt"]
        texp_class = float(r["texp_class"]); exp = r["exp"]; d = int(r["det"]); rep = int(r["repeat"])
        out = f"{OUT}/cell{cell}_{exp}_wfi{d:02d}.npz"
        if os.path.exists(out):
            done += 1; continue
        gate_wait(f"cell{cell} {exp} wfi{d:02d}")
        t0 = time.time()
        sci, err, dq, exptime, mode = fetch_detexp(prog, exp, d, filt)
        tdl = time.time() - t0
        if abs(exptime - texp_class) >= 0.01:
            print(f"STOP exptime mismatch cell {cell}: {exptime} vs {texp_class}", flush=True)
            raise SystemExit("EXPTIME_CLASS_MISMATCH")
        t1 = time.time()
        res = td.detect_tracks(sci, err, dq)
        tp = time.time() - t1
        hw_y, hw_x = np.nonzero(((dq.astype(np.uint64) & (2048 | 4096)) != 0) & np.isfinite(sci) & np.isfinite(err))
        dn_y, dn_x = np.nonzero(((dq.astype(np.uint64) & 1) != 0) & np.isfinite(sci) & np.isfinite(err))
        data = dict(cell=cell, pointing=ptg, prog=prog, exp=exp, det=d, filt=filt, repeat=rep,
                    texp_class=texp_class, exptime=exptime,
                    valid_count=res["valid_count"], mode=mode, dl_sec=tdl, parse_sec=tp,
                    r_cand_y=res["r_cand_y"], r_cand_x=res["r_cand_x"],
                    i_cand_y=res["i_cand_y"], i_cand_x=res["i_cand_x"],
                    hw_y=hw_y.astype(np.int32), hw_x=hw_x.astype(np.int32),
                    dn_y=dn_y.astype(np.int32), dn_x=dn_x.astype(np.int32),
                    r_tally_single=res["r_tally"]["single"], r_tally_extended=res["r_tally"]["extended"],
                    r_tally_lowpeak=res["r_tally"]["multi_lowpeak"],
                    i_tally_single=res["i_tally"]["single"], i_tally_extended=res["i_tally"]["extended"],
                    i_tally_lowpeak=res["i_tally"]["multi_lowpeak"])
        for pre in ("r", "i"):
            for k, v in pack(res[pre]).items():
                data[pre + "_" + k] = v
        np.savez_compressed(out, **data)
        done += 1
        print(f"done {done}/144 cell{cell} p{ptg} {filt} {exp} wfi{d:02d} real={len(res['r'])} inv={len(res['i'])} "
              f"fetch={tdl:.0f}s({mode}) detect={tp:.0f}s load={load1():.1f}", flush=True)
        del sci, err, dq, res
    print("CENSUS_COMPLETE", done, flush=True)


if __name__ == "__main__":
    main()
