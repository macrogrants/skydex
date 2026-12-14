#!/usr/bin/env python3
"""Pilot frames (planted copies excluded from rates): timing, planted multi-pixel
recovery, PSF arm, bright-star catalogue control. One pilot per exposure-time
class (RULES.md frozen before this ran)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
import numpy as np

sys.path.insert(0, "code/muse_ecliptictracks")
import trackdetect as td
from fetchlib import fetch_detexp, fetch_cat, gate_wait, load1

WORK = "work/muse_ecliptictracks"
PILOTS = [
    dict(tag="pA_G307", prog=1020, exp="r0102001002001001001_0001", det=1, filt="f062", texp=306.76),
    dict(tag="pC_G120", prog=1020, exp="r0102005048001001001_0001", det=1, filt="f062", texp=120.17),
    dict(tag="pE_G294", prog=1083, exp="r0108303005001002001_0001", det=1, filt="f062", texp=294.11),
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
    """Plant all cells on one frame copy; detect once; match."""
    sci2 = sci.copy()
    fy = np.arange(-4, 5); fx = np.arange(-4, 5)
    yy, xx = np.meshgrid(fy, fx, indexing="ij")
    r2 = (xx ** 2 + yy ** 2)
    alpha = 1.7 / (2 * np.sqrt(2 ** (1 / 2.5) - 1))
    psf = (1 + r2 / alpha ** 2) ** (-2.5)
    psf /= psf.max()
    cells = []
    seed = 20261215
    total = sum(NPER for _ in SHAPES) * 3 + NPER * 2
    pos = quiet_positions(sigB0, dq, seed, total)
    print(f"quiet positions {len(pos)}/{total}", flush=True)
    it = iter(pos)
    for shape, offs in SHAPES.items():
        for sig in (12, 20, 40):
            for _ in range(NPER):
                y, x = next(it)
                cells.append((shape, sig, y, x))
                for dy, dx in offs:
                    sci2[y + dy, x + dx] += sig * err[y + dy, x + dx]
    for sig in (20, 40):
        for _ in range(NPER):
            y, x = next(it)
            cells.append(("psf", sig, y, x))
            sci2[y-4:y+5, x-4:x+5] += sig * err[y-4:y+5, x-4:x+5] * psf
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
    return rows, res


def star_control(pilot, res0):
    psf_flux, xs, ys = fetch_cat(pilot['prog'], pilot['exp'], pilot['det'], pilot['filt'])
    sel = psf_flux > 2e4
    xs = xs[sel]; ys = ys[sel]
    clusters = res0['r']
    pix2cls = {}
    for ci, c in enumerate(clusters):
        for yy2, xx2 in zip(c['ys'], c['xs']):
            pix2cls[(yy2, xx2)] = ci
    nrow = len(xs); nmatch = 0; cls_count = {}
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
                cls_count[cls] = cls_count.get(cls, 0) + 1
    return nrow, nmatch, cls_count


def main():
    os.makedirs(WORK, exist_ok=True)
    allrows = []
    star_lines = []
    timing = []
    for pilot in PILOTS:
        gate_wait(pilot['tag'])
        t0 = time.time()
        sci, err, dq, exptime, mode = fetch_detexp(pilot['prog'], pilot['exp'], pilot['det'], pilot['filt'])
        t1 = time.time()
        assert abs(exptime - pilot['texp']) < 0.01, (pilot, exptime)
        res0 = td.detect_tracks(sci, err, dq)
        t2 = time.time()
        sigB0 = res0['sigB']
        line = (f"{pilot['tag']} fetch={t1-t0:.1f}s({mode}) detect={t2-t1:.1f}s load={load1():.1f} "
                f"real pool={len(res0['r'])} inv pool={len(res0['i'])} tallyR={res0['r_tally']} exptime={exptime:.3f}")
        print(line, flush=True)
        timing.append(line)
        rows, _res = planted_run(sci, err, dq, sigB0)
        for shape, sig, y, x, cls, npix, elong, perp in rows:
            allrows.append((pilot['tag'], shape, sig, y, x, cls, npix, elong, perp))
        nrow, nmatch, cls_count = star_control(pilot, res0)
        line2 = (f"{pilot['tag']}: bright rows {nrow}, rows with headline match {nmatch}, "
                 f"matched cluster classes {cls_count}")
        print(line2, flush=True)
        star_lines.append(line2)
        del sci, err, dq, res0, _res
    with open(f"{WORK}/pilot_timing.txt", "w") as fh:
        fh.write("\n".join(timing) + "\n")
    with open(f"{WORK}/planted.csv", "w") as fh:
        fh.write("pilot,shape,sig,y,x,cls,npix,elong,perp\n")
        for r in allrows:
            fh.write(",".join(str(v) for v in r) + "\n")
    lines = []
    pilots = sorted(set(r[0] for r in allrows))
    for p in pilots:
        lines.append(f"== {p}")
        shapes = sorted(set(r[1] for r in allrows))
        for shape in shapes:
            for sig in sorted(set(r[2] for r in allrows if r[1] == shape)):
                cell = [r for r in allrows if r[0] == p and r[1] == shape and r[2] == sig]
                exp = EXPECTED[shape]
                if exp == "NOTTRACK":
                    nok = sum(1 for r in cell if r[5] != "TRACK")
                    lines.append(f"{shape} sig{sig}: not-TRACK {nok}/{len(cell)} (expected {exp})")
                else:
                    nok = sum(1 for r in cell if r[5] == exp)
                    ndet = sum(1 for r in cell if r[5] != "MISS")
                    lines.append(f"{shape} sig{sig}: {exp} {nok}/{len(cell)}, detected {ndet}/{len(cell)}")
    txt = "\n".join(lines) + "\n\n" + "\n".join(star_lines) + "\n"
    print(txt, flush=True)
    with open(f"{WORK}/planted_summary.txt", "w") as fh:
        fh.write(txt)
    print("PILOT_PLANTED_DONE", flush=True)


if __name__ == "__main__":
    main()
