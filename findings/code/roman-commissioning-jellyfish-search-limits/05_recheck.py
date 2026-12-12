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

# Large recheck panels (MAD stretch + smoothed) for top centred undisturbed
# member passers without companion flag.
P = pd.read_csv("work/muse_jellyfish/results/passers_rendered_all.csv", dtype={"prog": str})
C = pd.read_csv("work/muse_jellyfish/results/classifications.csv")
M = P.merge(C, on="passer_id")
sel = M[(M.kind == "member") & (M.cls == "undisturbed") & (~M.companion) & (M.peak_offset_arcsec <= 2.0)].sort_values("S_tail", ascending=False).head(12)
sel.to_csv("work/muse_jellyfish/results/recheck_shortlist.csv", index=False)
print("shortlist", sel.passer_id.tolist(), flush=True)

def parse_wcsinfo(y):
    i = y.find("\n    wcsinfo:"); seg = y[i:i + 4000]
    def f(name):
        m = re.search(rf"\b{name}: ([-+0-9.eE]+)", seg); return float(m.group(1))
    m = re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]", seg)
    pc = np.array([[float(v) for v in m.group(1).split(",")], [float(v) for v in m.group(2).split(",")]])
    return f("ra_ref"), f("dec_ref"), f("x_ref"), f("y_ref"), f("pixel_scale_ref"), pc

def world2pix(ra, dec, W):
    ra0, dec0, xr, yr, ps, pc = W; d0 = np.radians(dec0); cd = np.radians(ps)
    r = np.radians(np.atleast_1d(ra)); d = np.radians(np.atleast_1d(dec))
    dra = (r - np.radians(ra0) + np.pi) % (2 * np.pi) - np.pi
    den = np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(dra)
    xi = np.cos(d) * np.sin(dra) / den
    eta = (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(dra)) / den
    u = np.linalg.inv(pc) @ np.vstack([xi / cd, eta / cd])
    return u[0] + xr, u[1] + yr

def pix2world(x, yv, W):
    ra0, dec0, xr, yr, ps, pc = W; d0 = np.radians(dec0); cd = np.radians(ps)
    u = pc @ np.vstack([np.atleast_1d(x) - xr, np.atleast_1d(yv) - yr])
    xi, eta = cd * u[0], cd * u[1]; rho = np.hypot(xi, eta); c = np.arctan(rho)
    dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / np.maximum(rho, 1e-30), 0))
    ra = np.radians(ra0) + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    return np.degrees(ra) % 360, np.degrees(dec)

HALF = 218
for (prog, cell), g in sel.groupby(["prog", "cell"]):
    cells = pd.read_csv(f"work/muse_jellyfish/results/cells_{prog}.csv", dtype=str)
    key = cells[cells.cell == cell].key.iloc[0]
    ytxt, offs, fb, size = l3io.header(key); W = parse_wcsinfo(ytxt)
    img = l3io.read_array(key, "data", hdr=(ytxt, offs, fb, size))
    x0, y0 = 2500.0, 2500.0
    ra00, dec00 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0], [y0], W)]
    ra10, dec10 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0 + 10], [y0], W)]
    ra01, dec01 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0], [y0 + 10], W)]
    cd = np.cos(np.radians(dec00))
    J = np.array([[(ra10 - ra00) * cd * 3600 / 10, (ra01 - ra00) * cd * 3600 / 10],
                  [(dec10 - dec00) * 3600 / 10, (dec01 - dec00) * 3600 / 10]])
    Jinv = np.linalg.inv(J)
    xs, ys = world2pix(g.ra.values.astype(float), g.dec.values.astype(float), W)
    for (_, r), xv, yv in zip(g.iterrows(), xs, ys):
        cx, cy = int(round(xv)), int(round(yv))
        st = img[cy - HALF:cy + HALF + 1, cx - HALF:cx + HALF + 1]
        med = np.nanmedian(st); mad = np.nanmedian(np.abs(st - med)) * 1.4826
        # 3x3 boxcar smooth for faint-tail panel
        sm = np.full_like(st, np.nan)
        finite = np.isfinite(st)
        filled = np.where(finite, st, med)
        k = np.ones((3, 3)) / 9.0
        sm = np.convolve(filled.ravel(), k.ravel(), mode="same").reshape(st.shape)
        pa = np.radians(float(r.pa_anti)); anti_pix = Jinv @ (np.array([np.sin(pa), np.cos(pa)]) * 8.0)
        fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
        for ax, arr, ttl in [(axes[0], st, "raw MAD stretch"), (axes[1], sm, "3x3 smoothed MAD stretch")]:
            disp = np.arcsinh(np.clip((arr - med) / max(3.5 * mad, 1e-30), -2, 12))
            ax.imshow(disp, origin="lower", cmap="gray_r", vmin=-0.6, vmax=3.0, interpolation="nearest")
            ax.plot([HALF], [HALF], marker="+", ms=12, mew=1.8, color="white")
            ax.annotate("", xy=(HALF + anti_pix[0], HALF + anti_pix[1]), xytext=(HALF, HALF),
                        arrowprops=dict(arrowstyle="->", color="cyan", lw=2))
            ax.annotate("", xy=(HALF - anti_pix[0], HALF - anti_pix[1]), xytext=(HALF, HALF),
                        arrowprops=dict(arrowstyle="->", color="red", lw=1.4))
            ax.set_xticks([]); ax.set_yticks([]); ax.set_title(ttl, fontsize=10)
        fig.suptitle(f"recheck #{int(r.passer_id)} prog{r.prog} {r.cluster_name} RA{r.ra:.5f} Dec{r.dec:.5f} m{r.m158:.1f} "
                     f"S{r.S_tail:.0f} tf{r.tail_frac:.2f} sh{r.shift_anti:.2f} (cyan=away red=toward)", fontsize=10)
        fig.tight_layout()
        fig.savefig(f"work/muse_jellyfish/figs/inspect/recheck_{int(r.passer_id):04d}.png", dpi=110)
        plt.close(fig)
        print("rendered", int(r.passer_id), flush=True)
    del img
print("DONE")
