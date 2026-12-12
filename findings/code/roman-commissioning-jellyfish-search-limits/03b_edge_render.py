import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code/muse_jellyfish")
import l3io

# usage: 03_render_inspect.py <prog>
# Renders F158 thumbnails for ALL passers in prog (grouped by cell, data
# block re-fetched by range, released per cell), then montage sheets
# (20/sheet) in work/muse_jellyfish/figs/inspect/.

prog = str(sys.argv[1])
OUT = "work/muse_jellyfish/results"
TH = "work/muse_jellyfish/figs/inspect/thumbs"
os.makedirs(TH, exist_ok=True)
os.makedirs("work/muse_jellyfish/figs/inspect", exist_ok=True)

P = pd.read_csv(f"{OUT}/passers_all.csv", dtype={"prog": str})
P["passer_id"] = np.arange(len(P))
# measure_all needed for cell (passers_all came from M which has cell)
sub = P[P.prog == prog].copy()
_rendered = pd.read_csv(f"{OUT}/passers_{prog}_rendered.csv", dtype={"prog": str})
sub = sub[~sub.passer_id.isin(set(_rendered.passer_id))].copy()
print("edge-only passers", len(sub), flush=True)
print(prog, "passers", len(sub), flush=True)
cells = pd.read_csv(f"{OUT}/cells_{prog}.csv", dtype=str)
cellkey = dict(zip(cells.cell, cells.key))

def parse_wcsinfo(y):
    i = y.find("\n    wcsinfo:"); seg = y[i:i + 4000]
    def f(name):
        m = re.search(rf"\b{name}: ([-+0-9.eE]+)", seg); return float(m.group(1))
    m = re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]", seg)
    pc = np.array([[float(v) for v in m.group(1).split(",")], [float(v) for v in m.group(2).split(",")]])
    return f("ra_ref"), f("dec_ref"), f("x_ref"), f("y_ref"), f("pixel_scale_ref"), pc

def pix2world(x, yv, W):
    ra0, dec0, xr, yr, ps, pc = W; d0 = np.radians(dec0); cd = np.radians(ps)
    u = pc @ np.vstack([np.atleast_1d(x) - xr, np.atleast_1d(yv) - yr])
    xi, eta = cd * u[0], cd * u[1]; rho = np.hypot(xi, eta); c = np.arctan(rho)
    dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / np.maximum(rho, 1e-30), 0))
    ra = np.radians(ra0) + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    return np.degrees(ra) % 360, np.degrees(dec)

def world2pix(ra, dec, W):
    ra0, dec0, xr, yr, ps, pc = W; d0 = np.radians(dec0); cd = np.radians(ps)
    r = np.radians(np.atleast_1d(ra)); d = np.radians(np.atleast_1d(dec))
    dra = (r - np.radians(ra0) + np.pi) % (2 * np.pi) - np.pi
    den = np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(dra)
    xi = np.cos(d) * np.sin(dra) / den
    eta = (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(dra)) / den
    u = np.linalg.inv(pc) @ np.vstack([xi / cd, eta / cd])
    return u[0] + xr, u[1] + yr

HALF = 180  # 9.9 arcsec (edge passers only)
done = []; peak_rows = []
for cell, g in sub.groupby("cell"):
    key = cellkey.get(cell)
    if not isinstance(key, str):
        print("NOKEY", cell, flush=True); continue
    ytxt, offs, fb, size = l3io.header(key); W = parse_wcsinfo(ytxt)
    img = l3io.read_array(key, "data", hdr=(ytxt, offs, fb, size))
    xs, ys = world2pix(g.ra.values.astype(float), g.dec.values.astype(float), W)
    # jacobian for arrows
    x0, y0 = 2500.0, 2500.0
    ra00, dec00 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0], [y0], W)]
    ra10, dec10 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0 + 10], [y0], W)]
    ra01, dec01 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0], [y0 + 10], W)]
    cd = np.cos(np.radians(dec00))
    J = np.array([[(ra10 - ra00) * cd * 3600 / 10, (ra01 - ra00) * cd * 3600 / 10],
                  [(dec10 - dec00) * 3600 / 10, (dec01 - dec00) * 3600 / 10]])
    Jinv = np.linalg.inv(J)
    H, Wd = img.shape
    for (_, r), xv, yv in zip(g.iterrows(), xs, ys):
        pid = int(r.passer_id)
        cx, cy = int(round(xv)), int(round(yv))
        if not (HALF <= cx < Wd - HALF and HALF <= cy < H - HALF):
            print("EDGE", pid, cell, flush=True); continue
        st = img[cy - HALF:cy + HALF + 1, cx - HALF:cx + HALF + 1]
        med = np.nanmedian(st); mad = np.nanmedian(np.abs(st - med)) * 1.4826
        # peak-offset metric: brightest pixel within r<7arcsec of centre
        yy2, xx2 = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]
        sky_off = np.column_stack([(J @ np.array([xx2.ravel(), yy2.ravel()])).T]) if False else None
        Xg = J[0, 0] * xx2 + J[0, 1] * yy2; Yg = J[1, 0] * xx2 + J[1, 1] * yy2
        Rg = np.hypot(Xg, Yg)
        subv = np.where(Rg < 7.0, st - med, -np.inf)
        pkidx = int(np.nanargmax(subv))
        py_, px_ = np.unravel_index(pkidx, subv.shape)
        peak_offset = float(Rg[py_, px_])
        rec = (pid, peak_offset)
        p995 = np.nanpercentile(st, 99.5)
        scale = max(4 * mad, (p995 - med) / 4.0, 1e-30)
        disp = np.arcsinh(np.clip((st - med) / scale, -2, 12))
        pa = np.radians(float(r.pa_anti))
        anti_sky = np.array([np.sin(pa), np.cos(pa)]) * 8.0  # (dRA, dDec) arcsec
        anti_pix = Jinv @ anti_sky  # (dx_pix, dy_pix)
        fig, ax = plt.subplots(figsize=(3.2, 3.2))
        ax.imshow(disp, origin="lower", cmap="gray_r", vmin=-0.6, vmax=3.0, interpolation="nearest")
        ax.plot([HALF], [HALF], marker="+", ms=10, mew=1.5, color="white")
        ax.annotate("", xy=(HALF + anti_pix[0], HALF + anti_pix[1]), xytext=(HALF, HALF),
                    arrowprops=dict(arrowstyle="->", color="cyan", lw=1.6))
        ax.annotate("", xy=(HALF - anti_pix[0], HALF - anti_pix[1]), xytext=(HALF, HALF),
                    arrowprops=dict(arrowstyle="->", color="red", lw=1.2))
        ax.set_xlim(0, 2 * HALF); ax.set_ylim(0, 2 * HALF); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"#{pid} m{r.m158:.1f} S{r.S_tail:.0f} tf{r.tail_frac:.2f} sh{r.shift_anti:.2f} "
                     f"{'C' if bool(r.companion) else '-'} {r.kind[:4]}", fontsize=8)
        fig.tight_layout(pad=0.3)
        fig.savefig(f"{TH}/thumb_{pid:04d}.png", dpi=130); plt.close(fig)
        done.append(pid)
        peak_rows.append(dict(passer_id=pid, peak_offset_arcsec=peak_offset,
                              peak_sky_dx=float(Xg[py_, px_]), peak_sky_dy=float(Yg[py_, px_])))
    del img
    print(prog, cell, "thumbs done, total", len(done), flush=True)

sub2 = sub[sub.passer_id.isin(done)].sort_values("passer_id")
pk = pd.DataFrame(peak_rows)
if len(pk):
    sub2 = sub2.merge(pk, on="passer_id", how="left")
sub2.to_csv(f"{OUT}/passers_{prog}_edge_rendered.csv", index=False)
# montage sheets 5x4
ids = sub2.passer_id.values
for si in range(0, len(ids), 20):
    chunk = ids[si:si + 20]
    fig, axes = plt.subplots(4, 5, figsize=(16, 13))
    for ax in axes.ravel():
        ax.axis("off")
    for k, pid in enumerate(chunk):
        ax = axes.ravel()[k]
        im = plt.imread(f"{TH}/thumb_{int(pid):04d}.png")
        ax.imshow(im); ax.axis("off")
    fig.suptitle(f"prog {prog} passers sheet {si//20+1}: ids {chunk[0]}-{chunk[-1]}  (cyan=anti-centre/away, red=toward centre)", fontsize=13)
    fig.tight_layout()
    fig.savefig(f"work/muse_jellyfish/figs/inspect/sheetedge_{prog}_{si//20+1:02d}.png", dpi=110)
    plt.close(fig)
    print("sheet", si // 20 + 1, flush=True)
print("RENDER DONE", prog, len(done))
