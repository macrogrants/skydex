import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, warnings, subprocess
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code/muse_arcs")
import l3io

# usage: 03_zoom.py <features_csv> [half_arcsec]
# features_csv columns: fid,tid,prog,ra,dec (approx centroid), cluster_ra,cluster_dec
# Renders native-res F158 + second-filter zooms side by side; red arrow = toward
# cluster centre, cyan = tangential direction. Prints nearest sample2 sources.

F = pd.read_csv(sys.argv[1], dtype={"prog": str})
HALF_AS = float(sys.argv[2]) if len(sys.argv) > 2 else 25.0
HALF = int(HALF_AS / 0.055)
os.makedirs("work/muse_arcs/figs/zoom", exist_ok=True)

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
    eta = (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(dra)) / den
    u = np.linalg.inv(pc) @ np.vstack([xi / cd, eta / cd])
    return u[0] + xr, u[1] + yr

def pix2sky_off(x, y, W, ra0, dec0):
    # sky offset (east, north) arcsec of pixel offset from (ra0,dec0) pixel: via pix->world on 2 points
    def pw(xx, yy):
        ra00, dec00, xr, yr, ps, pc = W; d0 = np.radians(dec00); cd = np.radians(ps)
        u = pc @ np.vstack([np.atleast_1d(xx) - xr, np.atleast_1d(yy) - yr])
        xi, eta = cd * u[0], cd * u[1]; rho = np.hypot(xi, eta); c = np.arctan(rho)
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / np.maximum(rho, 1e-30), 0))
        ra = np.radians(ra00) + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
        return np.degrees(ra) % 360, np.degrees(dec)
    ra_a, dec_a = [float(np.atleast_1d(v)[0]) for v in pw([x], [y])]
    ra_b, dec_b = [float(np.atleast_1d(v)[0]) for v in pw([x + 10], [y])]
    ra_c, dec_c = [float(np.atleast_1d(v)[0]) for v in pw([x], [y + 10])]
    cd0 = np.cos(np.radians(dec_a))
    J = np.array([[(ra_b - ra_a) * cd0 * 3600 / 10, (ra_c - ra_a) * cd0 * 3600 / 10],
                  [(dec_b - dec_a) * 3600 / 10, (dec_c - dec_a) * 3600 / 10]])
    return J

def find_key(cell, filt, prog, f158key):
    # same visit first
    cand = f158key.replace("_f158_", f"_{filt}_")
    try:
        ytxt, offs, fb, size = l3io.header(cand)
        return cand, ytxt, offs, fb, size
    except Exception:
        pass
    out = subprocess.run(["grep", "-m", "5", f"_{cell}_{filt}_coadd.asdf", "data/index/keys.tsv"],
                         capture_output=True, text=True, timeout=120).stdout
    for line in out.splitlines():
        k = line.split("\t")[0].strip()
        if f"/{prog}/" in k:
            try:
                ytxt, offs, fb, size = l3io.header(k)
                return k, ytxt, offs, fb, size
            except Exception:
                continue
    return None

out_rows = []
for _, r in F.iterrows():
    prog = str(r.prog)
    cells = pd.read_csv(f"work/muse_jellyfish/results/cells_{prog}.csv", dtype=str)
    # cell containing the point: nearest cell centre first, verify by fetching header WCS
    cells["ra_c"] = cells.ra_c.astype(float); cells["dec_c"] = cells.dec_c.astype(float)
    d = np.hypot((cells.ra_c.values - float(r.ra)) * np.cos(np.radians(float(r.dec))), cells.dec_c.values - float(r.dec)) * 3600
    order = np.argsort(d)[:4]
    chosen = None
    for oi in order:
        crow = cells.iloc[oi]
        key = str(crow.key)
        try:
            ytxt, offs, fb, size = l3io.header(key); W = parse_wcsinfo(ytxt)
        except Exception as e:
            print(r.fid, "cell header fail", crow.cell, e, flush=True); continue
        x, y = world2pix([float(r.ra)], [float(r.dec)], W)
        if 0 <= x[0] < 5000 and 0 <= y[0] < 5000:
            chosen = (str(crow.cell), key, W); break
    if chosen is None:
        print(r.fid, "NO CELL CONTAINING POINT", flush=True)
        out_rows.append(dict(fid=r.fid, status="no cell")); continue
    cell, f158key, W = chosen
    filt2 = "f106" if prog == "1084" else "f062"
    panels = []
    for filt, key in [("f158", f158key)]:
        ytxt, offs, fb, size = l3io.header(key)
        img = l3io.read_array(key, "data", hdr=(ytxt, offs, fb, size)).astype(np.float32)
        panels.append((filt, key, img, parse_wcsinfo(ytxt)))
    got2 = find_key(cell, filt2, prog, f158key)
    if got2 is not None:
        k2, y2, o2, fb2, s2 = got2
        img2 = l3io.read_array(k2, "data", hdr=(y2, o2, fb2, s2)).astype(np.float32)
        panels.append((filt2, k2, img2, parse_wcsinfo(y2)))
    else:
        print(r.fid, "no second filter key for", cell, filt2, flush=True)
    # arrows from F158 WCS jacobian at feature pixel
    x, y = world2pix([float(r.ra)], [float(r.dec)], panels[0][3])
    cx, cy = float(x[0]), float(y[0])
    J = pix2sky_off(cx, cy, panels[0][3], float(r.ra), float(r.dec))
    Jinv = np.linalg.inv(J)
    # toward cluster centre: sky vector (east,north) arcsec
    ve = (float(r.cluster_ra) - float(r.ra)) * np.cos(np.radians(float(r.dec))) * 3600
    vn = (float(r.cluster_dec) - float(r.dec)) * 3600
    nv = np.hypot(ve, vn); ve, vn = ve / nv, vn / nv
    to_centre_pix = Jinv @ (np.array([ve, vn]) * 12.0)
    tang_pix = Jinv @ (np.array([-vn, ve]) * 12.0)  # tangent (PA+90), sign immaterial for a line
    fig, axes = plt.subplots(1, len(panels), figsize=(6 * len(panels), 6))
    for ax, (filt, key, img, W) in zip(np.atleast_1d(axes), panels):
        xx, yy = world2pix([float(r.ra)], [float(r.dec)], W)
        ccx, ccy = int(round(float(xx[0]))), int(round(float(yy[0])))
        st = img[max(0, ccy - HALF):ccy + HALF + 1, max(0, ccx - HALF):ccx + HALF + 1]
        med = np.nanmedian(st); mad = np.nanmedian(np.abs(st - med)) * 1.4826
        p995 = np.nanpercentile(st, 99.5); sc = max(4 * mad, (p995 - med) / 4.0, 1e-30)
        disp = np.arcsinh(np.clip((st - med) / sc, -2, 12))
        ax.imshow(disp, origin="lower", cmap="gray_r", vmin=-0.6, vmax=3.0, interpolation="nearest")
        h, w = st.shape
        y0 = ccy - max(0, ccy - HALF); x0 = ccx - max(0, ccx - HALF)
        ax.plot([x0], [y0], marker="+", ms=12, mew=1.6, color="white")
        ax.annotate("", xy=(x0 + to_centre_pix[0], y0 + to_centre_pix[1]), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", color="red", lw=1.8))
        ax.annotate("", xy=(x0 + tang_pix[0] * 1.6, y0 + tang_pix[1] * 1.6), xytext=(x0 - tang_pix[0] * 1.6, y0 - tang_pix[1] * 1.6),
                    arrowprops=dict(arrowstyle="<->", color="cyan", lw=1.6))
        ax.set_title(f"{r.fid} {filt} cell {cell} (red=toward centre, cyan=tangential)", fontsize=10)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(pad=0.4)
    path = f"work/muse_arcs/figs/zoom/{r.fid}.png"
    fig.savefig(path, dpi=150); plt.close(fig)
    # nearest catalogue sources
    cat = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet", columns=["ra", "dec", "m158", "C1", "sn158"])
    sra = (cat.ra.values - float(r.ra)) * np.cos(np.radians(float(r.dec))) * 3600
    sdec = (cat.dec.values - float(r.dec)) * 3600
    srad = np.hypot(sra, sdec)
    near = np.argsort(srad)[:5]
    msg = "; ".join(f"{srad[i]:.1f}arcsec m158={cat.m158.values[i]:.2f} C1={cat.C1.values[i]:.2f}" for i in near)
    print(r.fid, cell, "panels", [p[0] for p in panels], "nearest:", msg, flush=True)
    out_rows.append(dict(fid=r.fid, tid=r.tid, prog=prog, cell=cell, zoom=path,
                         filters=",".join(p[0] for p in panels), nearest=msg))
    for _, _, im, _ in panels: del im
pd.DataFrame(out_rows).to_csv("work/muse_arcs/results/zoom_log.csv", index=False)
print("ZOOM DONE")
