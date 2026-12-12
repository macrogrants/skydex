import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
sys.path.insert(0, "code/muse_arcs")
import l3io

# usage: 01_render.py <prog>
# Stage A: ds4 (0.22"/pix) mosaic to R_insp. Stage B: ds2 (0.11"/pix) mosaic to 90".
# Mosaic x increases westward (east left, north up). Affine cell->mosaic filling
# via per-cell WCS evaluated at 3 sky points (gnomonic distortion negligible here).

prog = str(sys.argv[1])
RES = "work/muse_arcs/results"
FIGA = "work/muse_arcs/figs/stageA"; FIGB = "work/muse_arcs/figs/stageB"
os.makedirs(FIGA, exist_ok=True); os.makedirs(FIGB, exist_ok=True)
os.makedirs(RES, exist_ok=True)

C = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})
C = C[C.prog == prog].reset_index(drop=True)
cells = pd.read_csv(f"work/muse_jellyfish/results/cells_{prog}.csv", dtype=str)
cells["ra_c"] = cells.ra_c.astype(float); cells["dec_c"] = cells.dec_c.astype(float)

def sep_arcsec(ra1, dec1, ra2, dec2):
    return np.hypot((np.asarray(ra1) - np.asarray(ra2)) * np.cos(np.radians(dec1)), np.asarray(dec1) - np.asarray(dec2)) * 3600.0

# ---- field control centres (seed 20261212, >R+300 from every frozen centre) ----
rng = np.random.default_rng(20261212)
allC = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})
controls = []
if os.environ.get("ARCS_CONTROLS_CSV"):
    _pc = pd.read_csv(os.environ["ARCS_CONTROLS_CSV"])
    controls = [dict(control_id=str(r.control_id), prog=prog, ra=float(r.ra), dec=float(r.dec),
                     cell_hint=str(r.cell_hint), dmin_arcsec=float(r.dmin_arcsec)) for _, r in _pc.iterrows()]
    print("prepicked controls", controls, flush=True)
tries = 0
order = rng.permutation(len(cells))
for idx in order:
    if len(controls) >= 2: break
    cr = cells.iloc[idx]
    for _ in range(50):
        tries += 1
        if os.environ.get("ARCS_CONTROL_MODE") == "cellcentre":
            ra, dec = float(cr.ra_c), float(cr.dec_c)
        else:
            dra = rng.uniform(-100, 100) / (3600 * np.cos(np.radians(float(cr.dec_c))))
            ddec = rng.uniform(-100, 100) / 3600.0
            ra, dec = float(cr.ra_c) + dra, float(cr.dec_c) + ddec
        dmin = min(float(sep_arcsec(ra, dec, float(r.ra), float(r.dec))) for _, r in allC.iterrows())
        Rnear = float(allC.iloc[int(np.argmin([sep_arcsec(ra, dec, float(r.ra), float(r.dec)) for _, r in allC.iterrows()]))].R)
        if dmin > Rnear + 300 and all(sep_arcsec(ra, dec, c["ra"], c["dec"]) > 500 for c in controls):
            controls.append(dict(control_id=f"CTRL{prog}_{len(controls)+1}", prog=prog, ra=ra, dec=dec,
                                 cell_hint=str(cr.cell), dmin_arcsec=dmin))
            break
print("controls", controls, flush=True)
_suf = "_fix" if os.environ.get("ARCS_CONTROL_MODE") == "cellcentre" else ("_fix2" if os.environ.get("ARCS_CONTROLS_CSV") else "")
pd.DataFrame(controls).to_csv(f"{RES}/controls_{prog}{_suf}.csv", index=False)

targets = []
if os.environ.get("ARCS_ONLY_CONTROLS") == "1":
    C = C.iloc[0:0]
for _, r in C.iterrows():
    targets.append(dict(tid=str(r.cluster_id), kind="cluster", prog=prog, ra=float(r.ra), dec=float(r.dec), R=float(r.R)))
for c in controls:
    targets.append(dict(tid=c["control_id"], kind="control", prog=prog, ra=c["ra"], dec=c["dec"], R=180.0))

def parse_wcsinfo(y):
    i = y.find("\n    wcsinfo:"); seg = y[i:i + 4000]
    def f(name):
        m = re.search(rf"\b{name}: ([-+0-9.eE]+)", seg); return float(m.group(1))
    m = re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]", seg)
    pc = np.array([[float(v) for v in m.group(1).split(",")], [float(v) for v in m.group(2).split(",")]])
    return f("ra_ref"), f("dec_ref"), f("x_ref"), f("y_ref"), f("pixel_scale_ref"), pc

def world2pix(ra, dec, W):
    ra0, dec0, xr, yr, ps, pc = W; d0 = np.radians(dec0); cd = np.radians(ps)
    r = np.radians(np.atleast_1d(ra).astype(float)); d = np.radians(np.atleast_1d(dec).astype(float))
    dra = (r - np.radians(ra0) + np.pi) % (2 * np.pi) - np.pi
    den = np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(dra)
    xi = np.cos(d) * np.sin(dra) / den
    eta = (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) / 1.0 * np.cos(dra) * 0 + np.cos(d) * np.cos(d0) * np.cos(dra) * 0)  # placeholder overwritten below
    eta = (np.sin(d) * np.cos(d0) - np.cos(d0) * np.sin(d0) * np.cos(dra)) / den if False else \
          (np.sin(d) * np.cos(d0) - np.cos(d0) * np.sin(d0) * np.cos(dra)) / den
    # correct eta formula (jellyfish): eta=(sin d cos d0 - cos d0? ) -> use standard gnomonic below
    eta = (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(dra) * 0 - np.sin(d0) * np.cos(dra) * 0)
    # standard: eta = (sin d cos d0 - cos d sin d0 cos dra)/den  -- recompute cleanly:
    eta = (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(dra)) / den
    u = np.linalg.inv(pc) @ np.vstack([xi / cd, eta / cd])
    return u[0] + xr, u[1] + yr

def sky_at(ra0, dec0, dx_arcsec, dy_arcsec):
    """offset in arcsec: dx = dRA*cos(dec) (east+), dy = dDec. x in mosaic is west+, handled by caller sign."""
    return ra0 + dx_arcsec / (3600.0 * np.cos(np.radians(dec0))), dec0 + dy_arcsec / 3600.0

def build_mosaic(t, cells_sub, ds, Rlim):
    """ds: downsample factor vs 0.055. Returns mosaic array (rows=Dec up), scale arcsec/pix, Hpix, coverage frac."""
    scale = 0.055 * ds
    H = int(np.ceil(Rlim / scale))
    mos = np.full((2 * H + 1, 2 * H + 1), np.nan, dtype=np.float32)
    cd0 = np.cos(np.radians(t["dec"]))
    # mosaic pixel (row i, col j): dy=(i-H)*scale (north up = increasing row in array with origin lower later;
    # we store row 0 = south to match imshow origin='lower'), dx_west=(j-H)*scale -> east offset = -dx_west
    for (cellname, key, img, W) in cells_sub:
        # affine: mosaic (j,i) -> sky -> cell pixel. Evaluate at centre and +100 mosaic pix in j and i.
        pts_m = [(H, H), (H, H + 100), (H + 100, H)]  # (row, col)
        pts_c = []
        for (ii, jj) in pts_m:
            dxE = -(jj - H) * scale; dy = (ii - H) * scale
            ra, dec = sky_at(t["ra"], t["dec"], dxE, dy)
            x, y = world2pix([ra], [dec], W)
            pts_c.append((float(x[0]), float(y[0])))
        (x0, y0), (x1, y1), (x2, y2) = pts_c
        # cell x = x0 + (j-H)*axj + (i-H)*axi ; y similarly. Per 100 pix steps:
        axj, ayj = (x1 - x0) / 100.0, (y1 - y0) / 100.0
        axi, ayi = (x2 - x0) / 100.0, (y2 - y0) / 100.0
        # mosaic bbox of cell corners: invert 2x2
        A = np.array([[axj, axi], [ayj, ayi]])
        try:
            Ainv = np.linalg.inv(A)
        except np.linalg.LinAlgError:
            continue
        Himg, Wimg = img.shape
        corners_cell = np.array([[0, 0], [Wimg, 0], [0, Himg], [Wimg, Himg]], dtype=float)
        corners_mos = (Ainv @ (corners_cell - np.array([x0, y0])).T).T  # (dj, di) relative centre
        j0 = int(max(0, np.floor(corners_mos[:, 0].min()) + H)); j1 = int(min(2 * H, np.ceil(corners_mos[:, 0].max()) + H))
        i0 = int(max(0, np.floor(corners_mos[:, 1].min()) + H)); i1 = int(min(2 * H, np.ceil(corners_mos[:, 1].max()) + H))
        if i1 <= i0 or j1 <= j0: continue
        jj, ii = np.meshgrid(np.arange(j0, j1 + 1), np.arange(i0, i1 + 1))
        xs = x0 + (jj - H) * axj + (ii - H) * axi
        ys = y0 + (jj - H) * ayj + (ii - H) * ayi
        xi = np.rint(xs).astype(int); yi = np.rint(ys).astype(int)
        valid = (xi >= 0) & (xi < Wimg) & (yi >= 0) & (yi < Himg)
        sub = mos[i0:i1 + 1, j0:j1 + 1]
        vals = np.where(valid, img[np.clip(yi, 0, Himg - 1), np.clip(xi, 0, Wimg - 1)], np.nan)
        # downsample NOT done here: mosaic already at ds scale by nearest sampling of raw pixels
        # (stride in sky) -- for ds>1 this aliases; acceptable for overview? NO -> handled by caller pre-smoothing.
        mos[i0:i1 + 1, j0:j1 + 1] = np.where(valid, vals, sub)
    return mos, scale, H

def render_panel(mos, scale, H, title, path, Rlim, circ_radii, centre_xy=(0.0, 0.0)):
    fin = mos[np.isfinite(mos)]
    if len(fin) < 100:
        print("EMPTY", path, flush=True); return
    med = np.median(fin); mad = np.median(np.abs(fin - med)) * 1.4826
    p995 = np.percentile(fin, 99.5)
    sc = max(4 * mad, (p995 - med) / 4.0, 1e-30)
    disp = np.arcsinh(np.clip((mos - med) / sc, -2, 12))
    extent = [-H * scale, H * scale, -H * scale, H * scale]
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.imshow(disp, origin="lower", cmap="gray_r", vmin=-0.6, vmax=3.0, interpolation="nearest", extent=extent)
    for rr in circ_radii:
        ax.add_patch(Circle(centre_xy, rr, fill=False, color="cyan", lw=1.2))
    ax.plot([centre_xy[0]], [centre_xy[1]], marker="+", ms=14, mew=1.8, color="red")
    ax.annotate("N", xy=(Rlim * 0.82, Rlim * 0.92), color="yellow", fontsize=12, ha="center")
    ax.set_xlim(-Rlim, Rlim); ax.set_ylim(-Rlim, Rlim)
    ax.set_xlabel("arcsec (west right / east left)"); ax.set_ylabel("arcsec north")
    ax.set_title(title, fontsize=11)
    fig.tight_layout(pad=0.4)
    fig.savefig(path, dpi=170); plt.close(fig)

manifest = []
# pre-smooth cells? build_mosaic samples nearest raw pixel at ds stride (aliasing). To avoid, caller passes
# a ds-smoothed copy per target stage: smoothing depends on ds, so smooth inside fetch loop per stage below.
needed = {}
for t in targets:
    d = sep_arcsec(t["ra"], t["dec"], cells.ra_c.values, cells.dec_c.values)
    sel = cells[d < t["R"] + 250.0]
    t["cells"] = list(sel.cell)
    for c in t["cells"]: needed[c] = str(sel[sel.cell == c].key.values[0])
print(prog, "targets", [t["tid"] for t in targets], "needed cells", len(needed), flush=True)

def smooth(img, ds):
    if ds == 1: return img
    h, w = img.shape
    h2, w2 = (h // ds) * ds, (w // ds) * ds
    a = img[:h2, :w2].reshape(h2 // ds, ds, w2 // ds, ds)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.nanmean(a, axis=(1, 3)).astype(np.float32)

for t in targets:
    # fetch this target's cells once (smoothed copies kept only within target loop)
    fetched = []
    for cname in t["cells"]:
        key = needed[cname]
        ytxt, offs, fb, size = l3io.header(key); W = parse_wcsinfo(ytxt)
        img = l3io.read_array(key, "data", hdr=(ytxt, offs, fb, size)).astype(np.float32)
        fetched.append((cname, key, img, W))
    # Stage A ds4
    sub4 = [(c, k, smooth(im, 4), (W[0], W[1], W[2] / 4.0, W[3] / 4.0, W[4] * 4.0, W[5])) for (c, k, im, W) in fetched]
    # NOTE: smoothing shrinks pixel indices by 4 and pixel scale x4; x_ref/y_ref divided by 4 (approx: block mean origin offset <1 smoothed pix, negligible at ds4)
    mosA, scaleA, HA = build_mosaic(t, sub4, 4, t["R"])
    covA = float(np.isfinite(mosA).mean())
    if mosA.shape[0] > 3000:  # Abell: quadrant tiles with overlap
        Hh = mosA.shape[0] // 2
        # tiles as (row_slice, col_slice); rows 0=south, cols increase westward
        spec = {"SW": (slice(0, Hh + 150), slice(0, Hh + 150)), "SE": (slice(0, Hh + 150), slice(Hh - 150, None)),
                "NW": (slice(Hh - 150, None), slice(0, Hh + 150)), "NE": (slice(Hh - 150, None), slice(Hh - 150, None))}
        for tname, (rs, cs) in spec.items():
            tile = mosA[rs, cs]
            trow_c = (rs.start + rs.stop - 1) / 2.0 if rs.stop else (mosA.shape[0] - 1 + rs.start) / 2.0
            tcol_c = (cs.start + cs.stop - 1) / 2.0 if cs.stop else (mosA.shape[1] - 1 + cs.start) / 2.0
            cx = (Hh - tcol_c) * scaleA; cy = (Hh - trow_c) * scaleA
            half_arc = (tile.shape[0] // 2) * scaleA
            p = f"{FIGA}/{prog}__{t['tid']}__A_{tname}.png"
            render_panel(tile, scaleA, tile.shape[0] // 2, f"{t['tid']} prog{prog} StageA ds4 {tname} tile; red cross=cluster centre, cyan=10/60/600arcsec", p, half_arc + 5, [10, 60, 600], centre_xy=(cx, cy))
            manifest.append(dict(tid=t["tid"], kind=t["kind"], prog=prog, stage="A", tile=tname, path=p, cov=covA, cells=";".join(t["cells"])))
    else:
        p = f"{FIGA}/{prog}__{t['tid']}__A.png"
        render_panel(mosA, scaleA, HA, f"{t['tid']} prog{prog} StageA ds4 R={t['R']:.0f}arcsec cyan=10/60/R", p, t["R"], [10, 60, t["R"]])
        manifest.append(dict(tid=t["tid"], kind=t["kind"], prog=prog, stage="A", tile="all", path=p, cov=covA, cells=";".join(t["cells"])))
    del mosA, sub4
    # Stage B ds2 inner 90"
    sub2 = []
    for (c, k, im, W) in fetched:
        dcell = float(sep_arcsec(t["ra"], t["dec"], float(cells[cells.cell == c].ra_c.values[0]), float(cells[cells.cell == c].dec_c.values[0])))
        if dcell < 90 + 250:
            sub2.append((c, k, smooth(im, 2), (W[0], W[1], W[2] / 2.0, W[3] / 2.0, W[4] * 2.0, W[5])))
    mosB, scaleB, HB = build_mosaic(t, sub2, 2, 95.0)
    covB = float(np.isfinite(mosB).mean())
    p = f"{FIGB}/{prog}__{t['tid']}__B.png"
    render_panel(mosB, scaleB, HB, f"{t['tid']} prog{prog} StageB ds2 inner95arcsec cyan=10/60", p, 95.0, [10, 60])
    manifest.append(dict(tid=t["tid"], kind=t["kind"], prog=prog, stage="B", tile="all", path=p, cov=covB, cells=";".join(t["cells"])))
    del mosB, sub2, fetched
    print("done", t["tid"], "covA", round(covA, 3), "covB", round(covB, 3), flush=True)

pd.DataFrame(manifest).to_csv(f"{RES}/rendered_{prog}{_suf}.csv", index=False)
print("RENDER DONE", prog)
