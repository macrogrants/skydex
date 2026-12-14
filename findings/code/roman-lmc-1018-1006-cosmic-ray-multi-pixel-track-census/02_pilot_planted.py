#!/usr/bin/env python3
"""Pilot frames (excluded from rates): planted multi-pixel recovery, PSF arm,
bright-star catalogue control. RULES.md frozen before this ran; crowded-field
quiet-pool mechanics as frozen there."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from collections import Counter
import numpy as np

sys.path.insert(0, "code/muse_lmctracks")
import trackdetect as td
from fetchlib import fetch_detexp, fetch_cat, gate_wait, load1

WORK = "work/muse_lmctracks"
PILOTS = [
    dict(tag="p1018A", prog=1018, exp="r0101801003001001002_0001", det=1, filt="f146"),
    dict(tag="p1006", prog=1006, exp="r0100601001001007001_0001", det=1, filt="f146"),
]
SHAPES = {
    "single": [(0, 0)],
    "pair_h": [(0, 0), (0, 1)],
    "pair_diag": [(0, 0), (1, 1)],
    "line3_h": [(0, 0), (0, 1), (0, 2)],
    "line3_diag": [(0, 0), (1, 1), (2, 2)],
    "line4_h": [(0, 0), (0, 1), (0, 2), (0, 3)],
    "line4_diag": [(0, 0), (1, 1), (2, 2), (3, 3)],
    "line6_h": [(0, i) for i in range(6)],
    "line6_vert": [(i, 0) for i in range(6)],
    "L3": [(0, 0), (0, 1), (1, 1)],
}
EXPECTED = {"single": "SINGLE", "pair_h": "PAIR", "pair_diag": "PAIR",
            "line3_h": "TRACK", "line3_diag": "TRACK", "line4_h": "TRACK",
            "line4_diag": "TRACK", "line6_h": "TRACK", "line6_vert": "TRACK",
            "L3": "COMPACT", "psf": "NOTTRACK"}
NPER = 40


def quiet_positions(sigB, dq, seed, n, yx_lo=20, yx_hi=4060):
    rng = np.random.default_rng(seed)
    picked = []
    tries = 0
    hw = ((dq.astype(np.uint64) & (2048 | 4096)) != 0)
    finite7 = np.isfinite(sigB)
    while len(picked) < n and tries < 400000:
        tries += 1
        y = int(rng.integers(yx_lo, yx_hi)); x = int(rng.integers(yx_lo, yx_hi))
        if sigB[y, x] >= 4 or hw[y, x]:
            continue
        if not finite7[y-3:y+4, x-3:x+4].all():
            continue
        if np.abs(sigB[y-3:y+4, x-3:x+4]).max() >= 6:
            continue
        if any(abs(y-py) + abs(x-px) <= 18 for py, px in picked):
            continue
        picked.append((y, x))
    return picked


def planted_run(sci, err, dq, sigB0):
    sci2 = sci.copy()
    fy = np.arange(-4, 5); fx = np.arange(-4, 5)
    yy, xx = np.meshgrid(fy, fx, indexing="ij")
    alpha = 1.7 / (2 * np.sqrt(2 ** (1 / 2.5) - 1))
    psf = (1 + (xx ** 2 + yy ** 2) / alpha ** 2) ** (-2.5)
    psf /= psf.max()
    cells = []
    total = sum(NPER for _ in SHAPES) * 3 + NPER * 2
    pos = quiet_positions(sigB0, dq, 20261214, total)
    print(f"quiet positions {len(pos)}/{total}", flush=True)
    it = iter(pos)
    def take(shape, sig):
        try:
            y, x = next(it)
        except StopIteration:
            return
        cells.append((shape, sig, y, x))
        if shape == "psf":
            sci2[y-4:y+5, x-4:x+5] += sig * err[y-4:y+5, x-4:x+5] * psf
        else:
            for dy, dx in SHAPES[shape]:
                sci2[y + dy, x + dx] += sig * err[y + dy, x + dx]
    for shape in SHAPES:
        for sig in (12, 20, 40):
            for _ in range(NPER):
                take(shape, sig)
    for sig in (20, 40):
        for _ in range(NPER):
            take("psf", sig)
    res = td.detect_tracks(sci2, err, dq)
    clusters = [c for c in res['r'] if not c['sat_any']]
    pix2cls = {}
    for ci, c in enumerate(clusters):
        for yy2, xx2 in zip(c['ys'], c['xs']):
            pix2cls[(yy2, xx2)] = ci
    rows = []
    for shape, sig, y, x in cells:
        found = None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (y + dy, x + dx) in pix2cls:
                    found = clusters[pix2cls[(y + dy, x + dx)]]
                    break
            if found: break
        if found is None:
            rows.append((shape, sig, y, x, "MISS", 0, 0.0, 0.0))
        else:
            rows.append((shape, sig, y, x, found['cls'], found['npix'], found['elong'], found['perp']))
    return rows, res, len(pos), total


def star_control(pilot, res0):
    psf_flux, xs, ys = fetch_cat(pilot['prog'], pilot['exp'], pilot['det'], pilot['filt'])
    sel = psf_flux > 2e4
    xs = xs[sel]; ys = ys[sel]
    clusters = res0['r']
    pix2cls = {}
    for ci, c in enumerate(clusters):
        for yy, xx in zip(c['ys'], c['xs']):
            pix2cls[(yy, xx)] = ci
    nrow = len(xs); nmatch = 0; cls_count = Counter(); matched36 = 0; track36 = 0
    for xv, yv in zip(xs, ys):
        cx = int(round(xv)); cy = int(round(yv))
        hits = set()
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if (cy + dy, cx + dx) in pix2cls:
                    hits.add(pix2cls[(cy + dy, cx + dx)])
        if hits:
            nmatch += 1
            for ci in hits:
                cls = clusters[ci]['cls']
                cls_count[cls] += 1
                if clusters[ci]['npix'] >= 3:
                    matched36 += 1
                    if cls == "TRACK":
                        track36 += 1
    return nrow, nmatch, cls_count, matched36, track36


def main():
    os.makedirs(WORK, exist_ok=True)
    allrows = []
    star_lines = []
    for pilot in PILOTS:
        gate_wait(pilot['tag'])
        t0 = time.time()
        sci, err, dq, exptime, mode = fetch_detexp(pilot['prog'], pilot['exp'], pilot['det'], pilot['filt'])
        t1 = time.time()
        res0 = td.detect_tracks(sci, err, dq)
        t2 = time.time()
        print(f"{pilot['tag']} fetch={t1-t0:.1f}s({mode}) detect={t2-t1:.1f}s load={load1():.1f} "
              f"real pool={len(res0['r'])} inv pool={len(res0['i'])} tallyR={res0['r_tally']} exptime={exptime:.3f}", flush=True)
        rows, _res, npos, total = planted_run(sci, err, dq, res0['sigB'])
        for shape, sig, y, x, cls, npix, elong, perp in rows:
            allrows.append((pilot['tag'], shape, sig, y, x, cls, npix, elong, perp))
        nrow, nmatch, cls_count, m36, t36 = star_control(pilot, res0)
        line = (f"{pilot['tag']}: quiet positions {npos}/{total}; bright rows {nrow}, "
                f"rows with headline match {nmatch} ({(nmatch/nrow if nrow else 0):.3f}), "
                f"matched cluster classes {dict(cls_count)}, TRACK among matched 3-6px {t36}/{m36}")
        print(line, flush=True)
        star_lines.append(line)
        del sci, err, dq, res0, _res
    with open(f"{WORK}/planted.csv", "w") as fh:
        fh.write("pilot,shape,sig,y,x,cls,npix,elong,perp\n")
        for r in allrows:
            fh.write(",".join(str(v) for v in r) + "\n")
    lines = []
    for p in sorted(set(r[0] for r in allrows)):
        lines.append(f"== {p}")
        for shape in sorted(set(r[1] for r in allrows if r[0] == p)):
            for sig in sorted(set(r[2] for r in allrows if r[0] == p and r[1] == shape)):
                cell = [r for r in allrows if r[0] == p and r[1] == shape and r[2] == sig]
                exp = EXPECTED[shape]
                if exp == "NOTTRACK":
                    nok = sum(1 for r in cell if r[5] != "TRACK")
                    lines.append(f"{shape} sig{sig}: not-TRACK {nok}/{len(cell)} (expected {exp})")
                else:
                    nok = sum(1 for r in cell if r[5] == exp)
                    ndet = sum(1 for r in cell if r[5] != "MISS")
                    lines.append(f"{shape} sig{sig}: {exp} {nok}/{len(cell)}, detected {ndet}/{len(cell)}")
    txt = "\n".join(lines) + "\n\nSTAR CONTROL\n" + "\n".join(star_lines) + "\n"
    print(txt, flush=True)
    with open(f"{WORK}/planted_summary.txt", "w") as fh:
        fh.write(txt)
    print("PILOT_PLANTED_DONE", flush=True)


if __name__ == "__main__":
    main()
