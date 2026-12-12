"""Group B: put an astrometric solution on the identification charts of Chavira 1992 (RMxAA 24, 139; Figs. 3 and 6, copies of the
POSS red plate with hand-drawn ticks at the PHL objects) so that the star each tick points at can be named.

Steps: render the scanned page at 300 dpi; find the dark star blobs; match the brightest blobs to Gaia DR3 stars (G < 12.5) by a
translation vote at the scale implied by the page, then fit a six-parameter linear solution; report the residuals; write crops around
each target with and without the Gaia overlay.

Usage : 21_phl_chart.py            Output: work/oldpapers/phl/{chart_fig<N>_solution.json, <PHL>_fig<N>_crop.png, <PHL>_fig<N>_overlay.png}
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o, sheetlib as sl
import numpy as np, pandas as pd
import fitz
from scipy import ndimage
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(o.W, "phl"); os.makedirs(OUT, exist_ok=True)
PDF = os.path.join(o.W, "papers", "1992RMxAA..24..139C.pdf")
# name: (RA h m, Dec d m) B1950 as printed in Tables 1-3 of Chavira 1992, mpg, colour column as printed, figure numbers
PHL = {"PHL 269": (22, 23.9, -8, 36, 19.0, "B-V -0.2, U-B -0.3", [3, 6]), "PHL 284": (22, 26.6, -9, 4, 18.9, "B-V -0.2, U-B -0.2", [6]),
       "PHL 1897": (22, 23.9, -8, 34, 16.0, "U-B -0.2", [3]), "PHL 5143": (22, 23.8, -8, 33, 17.2, "U-V -0.3", [3]),
       "PHL 5166": (22, 24.7, -8, 48, 18.1, "U-V 0.0", [6]), "PHL 5209": (22, 26.4, -8, 38, 17.9, "U-V 0.0", [6])}
PAGE = {3: 7, 6: 10}; DPI = 300
# (x, y) page pixels at 110 dpi read by eye at the labelled tick, RA minutes (22h), Dec deg, arcmin (B1950, as printed in the tables)
ANCHORS = {6: [(495, 310, 26.4, -8, 38), (735, 300, 23.9, -8, 36), (490, 465, 26.6, -9, 4), (650, 395, 24.7, -8, 48), (497, 822, 26.4, -10, 2), (712, 985, 24.1, -10, 27),
               (210, 215, 29.4, -8, 21), (80, 900, 30.8, -10, 10), (100, 690, 30.6, -9, 42)],
           3: [(70, 265, 23.8, -8, 33), (75, 285, 23.9, -8, 34), (52, 305, 23.9, -8, 36), (665, 405, 17.3, -8, 53), (640, 250, 17.5, -8, 27), (600, 1000, 17.9, -10, 29),
               (95, 915, 23.2, -10, 14), (285, 960, 21.3, -10, 20), (445, 520, 19.5, -9, 8)]}


def pos(name):
    h, m, d, dm = PHL[name][:4]
    ra, dec = o.precess(15 * (h + m / 60.0), -(abs(d) + dm / 60.0), 1950.0)
    return float(ra), float(dec)


def render(fig):
    d = fitz.open(PDF); p = d[PAGE[fig] - 1]
    pm = p.get_pixmap(matrix=fitz.Matrix(DPI / 72.0, DPI / 72.0), colorspace=fitz.csGRAY)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width).astype(float)


def solve(fig, img):
    # chart area: drop the page margins (text) by keeping the central block
    H, W = img.shape
    dark = img < 110
    lab, n = ndimage.label(dark)
    area = ndimage.sum(dark, lab, np.arange(1, n + 1)); cy, cx = np.array(ndimage.center_of_mass(dark, lab, np.arange(1, n + 1))).T
    B = pd.DataFrame(dict(x=cx, y=cy, area=area)); B = B[(B.y > 0.14 * H) & (B.y < 0.90 * H) & (B.area >= 25)].sort_values("area", ascending=False).reset_index(drop=True)
    # sky: stars brighter than G 12.5 over the region of the plate
    names = [k for k, v in PHL.items() if fig in v[6]]
    pp = np.array([pos(k) for k in names]); ra0, dec0 = (336.75, -9.45) if fig == 6 else (335.6, -9.45)
    g = o.gaia("SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,1.6)) AND phot_g_mean_mag<12.5" % (ra0, dec0), "gaia_phl_chart_bright_fig%d" % fig)
    for c in ("ra", "dec", "phot_g_mean_mag", "bp_rp"): g[c] = pd.to_numeric(g[c], errors="coerce")
    g["rmag"] = g.phot_g_mean_mag - 0.4 * g.bp_rp.fillna(0.8)                     # rough red-plate magnitude
    g = g.sort_values("rmag").reset_index(drop=True)
    X, Y = o.tan_forward(g.ra.values, g.dec.values, ra0, dec0)                      # arcsec east, north
    # first guess from the hand-read page positions (pixels at 110 dpi) of labelled ticks and their printed 1950 positions (good to about 1.5 arcmin)
    an = ANCHORS[fig]; ax_ = np.array([[x * DPI / 110.0, y * DPI / 110.0] for x, y, *_ in an])
    sky = np.array([o.precess(15 * (22 + m / 60.0), -(abs(d) + dm / 60.0), 1950.0) for _, _, m, d, dm in an], float)
    aX, aY = o.tan_forward(sky[:, 0], sky[:, 1], ra0, dec0)
    M0 = np.c_[ax_, np.ones(len(ax_))]
    A = np.vstack([np.linalg.lstsq(M0, aX, rcond=None)[0], np.linalg.lstsq(M0, aY, rcond=None)[0]])
    votes = len(an); s = float(np.sqrt(abs(np.linalg.det(A[:, :2]))))
    # iterate: nearest blob for each star, linear fit pixel -> tangent plane
    for it, tol in enumerate([120, 80, 50, 30, 20, 15, 12, 12]):
        nb = min(len(B), 60 + 60 * it); ns = min(len(g), 120 + 120 * it)
        px = A[0, 0] * B.x.values[:nb] + A[0, 1] * B.y.values[:nb] + A[0, 2]; py = A[1, 0] * B.x.values[:nb] + A[1, 1] * B.y.values[:nb] + A[1, 2]
        d = np.hypot(px[:, None] - X[None, :ns], py[:, None] - Y[None, :ns]); j = d.argmin(1); ok = d[np.arange(nb), j] < tol
        M = np.c_[B.x.values[:nb][ok], B.y.values[:nb][ok], np.ones(ok.sum())]
        A = np.vstack([np.linalg.lstsq(M, X[j[ok]], rcond=None)[0], np.linalg.lstsq(M, Y[j[ok]], rcond=None)[0]])
        res = np.hypot(M @ A[0] - X[j[ok]], M @ A[1] - Y[j[ok]])
    sol = dict(fig=fig, page=PAGE[fig], dpi=DPI, ra0=ra0, dec0=dec0, A=A.tolist(), n_matched=int(ok.sum()), rms_arcsec=float(np.sqrt(np.mean(res ** 2))), median_res_arcsec=float(np.median(res)),
               scale_arcsec_per_px=float(np.sqrt(abs(np.linalg.det(A[:, :2])))), votes=float(votes))
    json.dump(sol, open(os.path.join(OUT, "chart_fig%d_solution.json" % fig), "w"), indent=1)
    return sol


def sky2chart(sol, ra, dec):
    A = np.array(sol["A"]); X, Y = o.tan_forward(np.atleast_1d(ra), np.atleast_1d(dec), sol["ra0"], sol["dec0"])
    Mi = np.linalg.inv(A[:, :2]); v = Mi @ np.vstack([X - A[0, 2], Y - A[1, 2]])
    return v[0], v[1]


def chart2sky(sol, x, y):
    A = np.array(sol["A"]); X = A[0, 0] * x + A[0, 1] * y + A[0, 2]; Y = A[1, 0] * x + A[1, 1] * y + A[1, 2]
    return o.tan_inverse(X, Y, sol["ra0"], sol["dec0"])


if __name__ == "__main__":
    for fig in (6, 3):
        img = render(fig); sol = solve(fig, img)
        print("Fig. %d: %d stars matched, rms %.1f arcsec, median residual %.1f arcsec, scale %.2f arcsec/px at %d dpi" % (fig, sol["n_matched"], sol["rms_arcsec"], sol["median_res_arcsec"], sol["scale_arcsec_per_px"], DPI))
        for name, v in PHL.items():
            if fig not in v[6]: continue
            ra, dec = pos(name); x, y = sky2chart(sol, ra, dec); x, y = float(x[0]), float(y[0])
            hw = int(260 / sol["scale_arcsec_per_px"])                                   # +/- 260 arcsec
            x0, x1, y0, y1 = int(x - hw), int(x + hw), int(y - hw), int(y + hw)
            sub = img[max(y0, 0):y1, max(x0, 0):x1]
            g = sl.gaia_cone(ra, dec, 300, name.replace(" ", "") + "_wide")
            gx, gy = sky2chart(sol, g.ra.values, g.dec.values)
            for kind in ("crop", "overlay"):
                fg, ax = plt.subplots(figsize=(7, 7)); ax.imshow(sub, cmap="gray", extent=[max(x0, 0), x1, y1, max(y0, 0)], vmin=0, vmax=255, interpolation="nearest")
                if kind == "overlay":
                    ax.plot([x], [y], "+", color="cyan", ms=18)
                    m = g.phot_g_mean_mag < 20.3
                    blue = m & (g.bp_rp < 0.5)
                    ax.scatter(gx[m & ~blue], gy[m & ~blue], s=50, facecolors="none", edgecolors="orange", lw=0.5)
                    ax.scatter(gx[blue], gy[blue], s=160, facecolors="none", edgecolors="deepskyblue", lw=1.2)
                    for q in np.where(blue)[0]: ax.text(gx[q] + 6, gy[q] - 6, "G %.1f\nBP-RP %.2f" % (g.phot_g_mean_mag[q], g.bp_rp[q]), color="deepskyblue", fontsize=7)
                ax.set_xlim(max(x0, 0), x1); ax.set_ylim(y1, max(y0, 0))
                ax.set_title("%s on Chavira 1992 Fig. %d (%s). Cyan cross: catalogue position; blue circles: Gaia BP-RP < 0.5; orange: other Gaia G < 20.3" % (name, fig, kind), fontsize=7)
                fg.tight_layout(); fg.savefig(os.path.join(OUT, "%s_fig%d_%s.png" % (name.replace(" ", ""), fig, kind)), dpi=80); plt.close(fg)
            print("  %s: catalogue position (%.4f, %.4f) at chart pixel (%.0f, %.0f)" % (name, ra, dec, x, y))
