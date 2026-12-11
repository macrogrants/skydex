"""Blind shift-and-stack of the 2013-2018 DECam frames along every orbit allowed by the 2025-26 data alone.

Independent of the finder's precovery positions: the search grid is the 3-sigma region of the orbit fitted to the
2025-26 Rubin (X05) + DECam (W84) positions only; their full orbit is just one point in that region.

For each frame: background-subtracted, resampled +-150" grid centred on the recent-only prediction (Interstellar
Architect's measure.load_frame), matched-filter numerator/denominator (measure.maps), Legacy Surveys DR10 sources
masked (measure.catalogue / mask_for). For each grid orbit delta: per-frame offset = J_f delta (linear; the
predictions are within ~1' of the reference), S = sum num / sqrt(sum den) at those offsets.

Null: the same search with every frame's map displaced by an independent random offset (>= 20"), which breaks
any real alignment but keeps the noise, masks and look-elsewhere identical. p = fraction of null maxima >= real max.
Usage: stack_search.py RESULTS FRAMES_DIR CAT_DIR OUT_JSON [n_null]
"""
import sys, json
from pathlib import Path
import numpy as np
import pixmeasure as measure

res, fdir, cdir, outp = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
n_null = int(sys.argv[5]) if len(sys.argv) > 5 else 100
plan = json.load(open(res / "old_plan.json"))
cov = np.array(plan["cov_recent"])
d_all = np.array(plan["state_all"]) - np.array(plan["state_recent"])
PIX, HALF = measure.PIX, measure.HALF

frames, NUM, DEN, J = [], [], [], []
for fr in plan["frames"]:
    F = measure.load_frame(fr, fdir)
    if F is None or F["zp"] is None:
        continue
    g = dict(night=int(fr["mjd"] - 0.5), filt=fr["filt"] + "_" + fr["image"][4:17], frames=[fr])
    try:
        cat = measure.catalogue(g, cdir)
        M = measure.mask_for(cat, fr)
    except Exception as e:
        print("no catalogue for", fr["image"], e)
        continue
    if fr["image"].endswith("_vx.fits.fz"):          # engineering reprocessing; dominated the first run with S ~ 6e4
        print("skip", fr["image"]); continue
    a, b = measure.maps([F])
    # robustness: cap each frame's own significance at +-6 so one bad frame cannot dominate the stack
    Sf = np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-30)), 0)
    a = np.clip(Sf, -6, 6) * np.sqrt(np.maximum(b, 0))
    a = np.where(M | ~F["ok"], 0, a).astype(np.float32)
    b = np.where(M | ~F["ok"], 0, b).astype(np.float32)
    frames.append(dict(image=fr["image"], filt=fr["filt"], mjd=fr["mjd"], exptime=fr["exptime"], seeing=F["fw"] * PIX,
                       zp=F["zp"], depth5=float(-2.5 * np.log10(5 / np.sqrt(max(np.median(b[b > 0]), 1e-30))))))
    NUM.append(a); DEN.append(b); J.append([fr["J_ra"], fr["J_dec"]])
    print(fr["image"], fr["filt"], "5-sigma %.2f" % frames[-1]["depth5"], flush=True)
NUM, DEN, J = np.array(NUM), np.array(DEN), np.array(J)           # (nf, side, side), (nf, 2, 6)
nf = len(frames)
print(nf, "frames usable")

# principal directions of the allowed region in offset space
L = np.linalg.cholesky(cov)
JL = J.reshape(2 * nf, 6) @ L                                      # arcsec per unit-normal deviate
U, s, Vt = np.linalg.svd(JL, full_matrices=False)
per_frame_extent = np.abs(JL @ Vt.T).reshape(nf, 2, 6).max(axis=(0, 1))   # max |offset| per 1-sigma along each comp
print("1-sigma max per-frame extent along components (arcsec):", np.round(per_frame_extent, 3))
STEP = 0.25
axes = []
for k in range(6):
    m = per_frame_extent[k]
    n = int(np.ceil(2 * 3 * m / STEP)) + 1 if 3 * m > STEP / 2 else 1
    axes.append(np.linspace(-3, 3, n) if n > 1 else np.zeros(1))
print("grid sizes", [len(x) for x in axes])
mesh = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 6)
mesh = mesh[np.einsum("ij,ij->i", mesh, mesh) <= 9.0]             # inside the 3-sigma ellipsoid
z_all = np.linalg.solve(L, d_all) @ Vt.T                           # their orbit in component units
mesh = np.vstack([mesh, z_all[None, :]])
print("grid orbits", len(mesh), "their orbit at", np.round(z_all, 2), "Mahalanobis", round(float(np.sqrt(z_all @ z_all)), 2))
OFF = (mesh @ Vt) @ L.T                                            # state deltas (n,6)


def search(shift=None, chunk=20000, keep_best=False):
    best, arg = -np.inf, -1
    for c0 in range(0, len(OFF), chunk):
        D = OFF[c0:c0 + chunk]
        num = np.zeros(len(D)); den = np.zeros(len(D))
        for f in range(nf):
            e = D @ J[f, 0]; n = D @ J[f, 1]                       # arcsec offsets (east*cos dec, north)
            if shift is not None:
                e = e + shift[f, 0]; n = n + shift[f, 1]
            col = np.rint(HALF - e / PIX).astype(int); row = np.rint(HALF + n / PIX).astype(int)
            ok = (col >= 0) & (col < 2 * HALF + 1) & (row >= 0) & (row < 2 * HALF + 1)
            num[ok] += NUM[f][row[ok], col[ok]]; den[ok] += DEN[f][row[ok], col[ok]]
        S = np.where(den > 0, num / np.sqrt(np.maximum(den, 1e-30)), -np.inf)
        k = int(np.argmax(S))
        if S[k] > best:
            best, arg = float(S[k]), c0 + k
    return best, arg


def per_frame(idx):
    D = OFF[idx]
    out = []
    for f in range(nf):
        e = D @ J[f, 0]; n = D @ J[f, 1]
        col = int(np.rint(HALF - e / PIX)); row = int(np.rint(HALF + n / PIX))
        d = DEN[f][row, col]
        out.append(float(NUM[f][row, col] / np.sqrt(d)) if d > 0 else None)
    return out


Tmax, imax = search()
S_theirs = search_theirs = None
idx_t = len(OFF) - 1
num = sum(NUM[f][int(np.rint(HALF + OFF[idx_t] @ J[f, 1] / PIX)), int(np.rint(HALF - OFF[idx_t] @ J[f, 0] / PIX))] for f in range(nf))
den = sum(DEN[f][int(np.rint(HALF + OFF[idx_t] @ J[f, 1] / PIX)), int(np.rint(HALF - OFF[idx_t] @ J[f, 0] / PIX))] for f in range(nf))
S_theirs = float(num / np.sqrt(den))
THEIRS = ("c4d_141217_044100", "c4d_150112_024433", "c4d_150114_023717", "c4d_151205_031226", "c4d_160205_005916", "c4d_170831_082452", "c4d_181126_023922")
ind = [k for k, f in enumerate(frames) if not f["image"].startswith(THEIRS)]
def S_at(idx, fl):
    n_ = d_ = 0.0
    for f in fl:
        r_ = int(np.rint(HALF + OFF[idx] @ J[f, 1] / PIX)); c_ = int(np.rint(HALF - OFF[idx] @ J[f, 0] / PIX))
        n_ += NUM[f][r_, c_]; d_ += DEN[f][r_, c_]
    return float(n_ / np.sqrt(d_)) if d_ > 0 else None
S_theirs_indep = S_at(idx_t, ind)
print("S on their orbit using only the %d frames they did not use: %s" % (len(ind), S_theirs_indep))
sep = [float(np.hypot(*((OFF[imax] - OFF[idx_t]) @ J[f].T))) for f in range(nf)]
print("blind max S %.2f at grid orbit %d; S on their orbit %.2f; max per-frame separation from their orbit %.2f\"" % (Tmax, imax, S_theirs, max(sep)))
rng = np.random.default_rng(42)
nulls = []
for k in range(n_null):
    ang = rng.uniform(0, 2 * np.pi, nf); rad = rng.uniform(20, 60, nf)
    sh = np.stack([rad * np.cos(ang), rad * np.sin(ang)], 1)
    nulls.append(search(sh)[0])
    if k % 10 == 0:
        print("null", k, round(nulls[-1], 2), flush=True)
nulls = np.array(nulls)
p = float((1 + (nulls >= Tmax).sum()) / (1 + len(nulls)))
out = dict(n_frames=nf, frames=frames, grid_orbits=int(len(OFF)), their_orbit_mahalanobis=float(np.sqrt(z_all @ z_all)),
           blind_max_S=Tmax, S_on_their_orbit_unused_frames_only=S_theirs_indep, n_unused_frames=len(ind), blind_peak_per_frame_sep_from_their_orbit_arcsec=sep, S_on_their_orbit=S_theirs,
           per_frame_S_at_blind_peak=per_frame(imax), per_frame_S_on_their_orbit=per_frame(idx_t),
           null_max=nulls.tolist(), null_median=float(np.median(nulls)), null_99=float(np.percentile(nulls, 99)), p=p,
           blind_peak_state_delta=OFF[imax].tolist())
json.dump(out, open(outp, "w"), indent=1)
print("p", p, "null median %.2f 99%% %.2f max %.2f" % (np.median(nulls), np.percentile(nulls, 99), nulls.max()))
