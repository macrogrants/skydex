#!/usr/bin/env python3
"""Pilot frames P1/P2 (census members; planted copies excluded from rates):
timing, planted multi-pixel recovery in two frozen arms, PSF arm,
bright-star catalogue control. RULES.md frozen 2026-12-14 before this ran."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
import numpy as np

sys.path.insert(0, "code/muse_1007tracks")
import trackdetect as td
from fetchlib import fetch_detexp, fetch_cat, gate_wait, load1

WORK = "work/muse_1007tracks"
PILOTS = [
    dict(tag="P1", prog=1007, exp="r0100701001001003001_0001", det=1, filt="f062", texp=66.41188),
    dict(tag="P2", prog=1007, exp="r0100701001001014002_0001", det=1, filt="f146", texp=60.08694),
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
PLAN = [(s, sig) for s in SHAPES for sig in (12, 20, 40)] + [("psf", sig) for sig in (20, 40)]


def quiet_positions(sigB, dq, seed, n, yx_lo=20, yx_hi=4060):
    rng = np.random.default_rng(seed)
    picked = []
    tries = 0
    hw = ((dq.astype(np.uint64) & (2048 | 4096)) != 0)
    finite7 = np.isfinite(sigB)
    while len(picked) < n and tries < 1500000:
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
    return picked, tries


def plain_positions(sci, err, dq, seed, n, yx_lo=20, yx_hi=4060):
    """Arm2 positions: finite SCI/ERR, not HOT/WARM, >18 px apart; no sigB
    quiet cut (pixels are set absolutely to bg+sig*ERR)."""
    rng = np.random.default_rng(seed)
    picked = []; tries = 0
    hw = ((dq.astype(np.uint64) & (2048 | 4096)) != 0)
    ok = np.isfinite(sci) & np.isfinite(err) & (err > 0) & ~hw
    while len(picked) < n and tries < 400000:
        tries += 1
        y = int(rng.integers(yx_lo, yx_hi)); x = int(rng.integers(yx_lo, yx_hi))
        if not ok[y, x]:
            continue
        if any(abs(y-py) + abs(x-px) <= 18 for py, px in picked):
            continue
        picked.append((y, x))
    return picked, tries


def build_cells(pos):
    """Round-robin assignment across PLAN cells."""
    return [(PLAN[i % len(PLAN)][0], PLAN[i % len(PLAN)][1], y, x) for i, (y, x) in enumerate(pos)]


def planted_run(sci, err, dq, sigB0, bg):
    """Both arms on fresh copies. Arm1: quiet positions (found = denominator).
    Arm2: plain positions sought full. Returns rows."""
    fy = np.arange(-4, 5); fx = np.arange(-4, 5)
    yy, xx = np.meshgrid(fy, fx, indexing="ij")
    alpha = 1.7 / (2 * np.sqrt(2 ** (1 / 2.5) - 1))
    psf = (1 + (xx ** 2 + yy ** 2) / alpha ** 2) ** (-2.5)
    psf /= psf.max()
    total = sum(NPER for _ in PLAN)
    pos1, tries1 = quiet_positions(sigB0, dq, 20261214, total)
    print(f"arm1 quiet positions {len(pos1)}/{total} tries={tries1}", flush=True)
    pos2, tries2 = plain_positions(sci, err, dq, 20261214, total)
    print(f"arm2 plain positions {len(pos2)}/{total} tries={tries2}", flush=True)
    arm_pos = {"add": pos1, "bgadj": pos2}
    allrows = []
    for arm in ("add", "bgadj"):
        cells = build_cells(arm_pos[arm])
        sci2 = sci.copy()
        for shape, sig, y, x in cells:
            if shape == "psf":
                if arm == "add":
                    sci2[y-4:y+5, x-4:x+5] += sig * err[y-4:y+5, x-4:x+5] * psf
                else:
                    sci2[y-4:y+5, x-4:x+5] = bg[y-4:y+5, x-4:x+5] + sig * err[y-4:y+5, x-4:x+5] * psf
            else:
                for dy, dx in SHAPES[shape]:
                    if arm == "add":
                        sci2[y + dy, x + dx] += sig * err[y + dy, x + dx]
                    else:
                        sci2[y + dy, x + dx] = bg[y + dy, x + dx] + sig * err[y + dy, x + dx]
        res = td.detect_tracks(sci2, err, dq)
        clusters = [c for c in res['r'] if not c['sat_any']]
        pix2cls = {}
        for ci, c in enumerate(clusters):
            for yy2, xx2 in zip(c['ys'], c['xs']):
                pix2cls[(yy2, xx2)] = ci
        for shape, sig, y, x in cells:
            found = None
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if (y + dy, x + dx) in pix2cls:
                        found = clusters[pix2cls[(y + dy, x + dx)]]
                        break
                if found: break
            if found is None:
                allrows.append((arm, shape, sig, y, x, "MISS", 0, 0.0, 0.0))
            else:
                allrows.append((arm, shape, sig, y, x, found['cls'], found['npix'], found['elong'], found['perp']))
        del sci2, res
    return allrows, len(pos1), total


def star_control(pilot, res0):
    psf_flux, xs, ys = fetch_cat(pilot['prog'], pilot['exp'], pilot['det'], pilot['filt'])
    sel = psf_flux > 2e4
    xs = xs[sel]; ys = ys[sel]
    clusters = res0['r']
    pix2cls = {}
    for ci, c in enumerate(clusters):
        for yy, xx in zip(c['ys'], c['xs']):
            pix2cls[(yy, xx)] = ci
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
        bg = td.block_median(sci.astype(np.float32), 128)
        line = (f"{pilot['tag']} fetch={t1-t0:.1f}s({mode}) detect={t2-t1:.1f}s load={load1():.1f} "
                f"real pool={len(res0['r'])} inv pool={len(res0['i'])} tallyR={res0['r_tally']} exptime={exptime:.3f}")
        print(line, flush=True)
        timing.append(line)
        rows, npos, ntot = planted_run(sci, err, dq, res0['sigB'], bg)
        for arm, shape, sig, y, x, cls, npix, elong, perp in rows:
            allrows.append((pilot['tag'], arm, shape, sig, y, x, cls, npix, elong, perp))
        star_lines.append(f"{pilot['tag']} quiet positions {npos}/{ntot}")
        nrow, nmatch, cls_count = star_control(pilot, res0)
        n36 = cls_count.get("TRACK", 0) + cls_count.get("COMPACT", 0)
        tf = (cls_count.get("TRACK", 0) / n36) if n36 else 0.0
        line2 = (f"{pilot['tag']}: bright rows {nrow}, rows with headline match {nmatch}, "
                 f"matched cluster classes {cls_count}, TRACK fraction of matched 3-6px {tf:.4f}")
        print(line2, flush=True)
        star_lines.append(line2)
        del sci, err, dq, res0, bg
    with open(f"{WORK}/pilot_timing.txt", "w") as fh:
        fh.write("\n".join(timing) + "\n")
    with open(f"{WORK}/planted.csv", "w") as fh:
        fh.write("pilot,arm,shape,sig,y,x,cls,npix,elong,perp\n")
        for r in allrows:
            fh.write(",".join(str(v) for v in r) + "\n")
    lines = []
    for p in sorted(set(r[0] for r in allrows)):
        for arm in ("add", "bgadj"):
            lines.append(f"== {p} arm={arm}")
            for shape, sig in PLAN:
                cell = [r for r in allrows if r[0] == p and r[1] == arm and r[2] == shape and int(r[3]) == sig]
                exp = EXPECTED[shape]
                if exp == "NOTTRACK":
                    nok = sum(1 for r in cell if r[6] != "TRACK")
                    lines.append(f"{shape} sig{sig}: not-TRACK {nok}/{len(cell)} (expected {exp})")
                else:
                    nok = sum(1 for r in cell if r[6] == exp)
                    ndet = sum(1 for r in cell if r[6] != "MISS")
                    lines.append(f"{shape} sig{sig}: {exp} {nok}/{len(cell)}, detected {ndet}/{len(cell)}")
    txt = "\n".join(lines) + "\n\n" + "\n".join(star_lines) + "\n"
    print(txt, flush=True)
    with open(f"{WORK}/planted_summary.txt", "w") as fh:
        fh.write(txt)
    print("PILOT_PLANTED_DONE", flush=True)


if __name__ == "__main__":
    main()
