"""Per-frame version of roman_pair200.py with PHYSICAL injections (Codex 2672): synthetic c5 injected at a common FRACTION of the
per-frame predicted flux of an unchanged c5 (pred_c5_f062_perframe.json, from the common-star relation of each frame).
Usage: roman_pair_frac.py BAND FRAME_INDEX NCTRL  -> roman_pair_frac_{BAND}_k{FRAME}.json ; combine with roman_pair_frac_combine.py"""
import os
import sys, glob, json, numpy as np, warnings, roman_datamodels as rdm
warnings.filterwarnings("ignore")
BAND, K, NCTRL = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sys.argv = ["x", "c5", "13.800142", "-37.734697", BAND]
exec(open("psfphot_roman.py").read().split("rows = []")[0])
from scipy.spatial import cKDTree
C5 = (13.8001418, -37.7346935); NB = (13.800317, -37.734838)
FRAC = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4]
dra, dde = NB[0]-C5[0], NB[1]-C5[1]
PR = json.load(open(f"pred_c5_{BAND}_perframe.json"))
files = []
for fn in sorted(glob.glob(f"dl_roman/*_{BAND}_cal.asdf")):
    dm = rdm.open(fn); x0, y0 = [float(v) for v in dm.meta.wcs.world_to_pixel_values(*C5)]
    if 80 < x0 < 4010 and 80 < y0 < 4010: files.append(fn)
assert [f.split("/")[-1] for f in files] == PR["files"], "file order mismatch"
def scene(fn):
    dm = rdm.open(fn); w = dm.meta.wcs; d0 = np.asarray(dm.data, float); dq = np.asarray(dm.dq)
    xc, yc = [float(v) for v in w.world_to_pixel_values(*C5)]; R = 70; xs, ys = int(xc)-R, int(yc)-R
    sub = d0[ys:ys+2*R+1, xs:xs+2*R+1]; msk = (dq[ys:ys+2*R+1, xs:xs+2*R+1] & 0b11) != 0
    _, med, std = sigma_clipped_stats(sub[~msk]); det = DAOStarFinder(fwhm=1.5, threshold=4*std)(np.where(msk, med, sub)-med)
    xy = [(float(a)+xs, float(b)+ys) for a, b in zip(det["xcentroid"], det["ycentroid"])]
    return dm, w, d0, dq, xy, (xc, yc), msk, (xs, ys, R)
# control positions: identical to roman_pair200 (seed 7, defined on frame 0)
dm, w, d0, dq, xy, pc, msk, _ = scene(files[0]); tr = cKDTree(np.array(xy)); rng = np.random.default_rng(7); ctrl = []
while len(ctrl) < NCTRL:
    p = np.array(pc) + rng.uniform(-60, 60, 2)
    if np.hypot(*(p-pc)) < 12: continue
    ra_, de_ = [float(v) for v in w.pixel_to_world_values(*p)]
    q = np.array([float(v) for v in w.world_to_pixel_values(ra_+dra, de_+dde)])
    if tr.query(p)[0] > 3 and tr.query(q)[0] > 3: ctrl.append((ra_, de_))
fn = files[K]; dm, w, d0, dq, xy, pc, msk, (xs, ys, R) = scene(fn)
err = np.asarray(dm.err, float); u = float(dm.meta.photometry.pixel_area)*1e12; e = epsf_for(fn, d0, dq)
big = np.ones_like(d0, bool); big[ys:ys+2*R+1, xs:xs+2*R+1] = msk
SAME = []
def fit(d, pts):
    loc = [q for q in xy if min(np.hypot(q[0]-p[0], q[1]-p[1]) for p in pts) > 1.5] + list(pts)
    init = Table(); init["x"] = [q[0] for q in loc]; init["y"] = [q[1] for q in loc]
    t = PSFPhotometry(e, fit_shape=(5, 5), grouper=SourceGrouper(min_separation=8), localbkg_estimator=LocalBackground(9, 13, MMMBackground()), aperture_radius=2, xy_bounds=(0.3, 0.3))(d, error=err, mask=big, init_params=init)
    SAME.append(len(set(t["group_id"][-2:])) == 1)
    return [float(v)*u for v in t["flux_fit"][-2:]], [float(v)*u for v in t["flux_err"][-2:]]
def inject(d, x, y, flux):
    m = e.copy(); m.x_0 = x; m.y_0 = y; m.flux = flux; ix, iy = int(round(x)), int(round(y)); yy, xx = np.mgrid[iy-8:iy+9, ix-8:ix+9]; d[iy-8:iy+9, ix-8:ix+9] += m(xx, yy)
pn = tuple(float(v) for v in w.world_to_pixel_values(*NB))
(fc, fnb), (ec, enb) = fit(d0, [pc, pn])
pred = PR["pred"][K]; out = dict(file=fn.split("/")[-1], pred=pred, target=[fc, ec], nb=[fnb, enb], grid={})
for fr in FRAC:
    rows = []
    for (ra_, de_) in ctrl:
        p = tuple(float(v) for v in w.world_to_pixel_values(ra_, de_)); q = tuple(float(v) for v in w.world_to_pixel_values(ra_+dra, de_+dde))
        d = d0.copy(); inject(d, *q, fnb/u); inject(d, *p, fr*pred/u)
        try: (a, b), (ea, eb) = fit(d, [p, q]); rows.append([a, ea])
        except Exception: rows.append([np.nan, np.nan])
    out["grid"][str(fr)] = rows
out["same_group_frac"] = float(np.mean(SAME))
json.dump(out, open(f"roman_pair_frac_{BAND}_k{K}.json", "w")); print("done", K, fc, pred)
