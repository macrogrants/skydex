#!/usr/bin/env python3
"""Co-moving difference-image stacks (N up, E left) for the 12 candidates.

Needs the per-object 51x51 px boxes written by extract.py (roman-verify pipeline: for every one of the 120 pass-01
exposures a box of the L2 'data' image at the track-predicted position, plus a static-sky template = median of up to 10
same-filter exposures in which the object is >0.6 arcsec away). Those boxes are intermediate files and are not
committed (the L2 images are 466 GB; see README.md for how to rebuild them from s3://stpubdata/roman/public/1083/).

For each object: difference = box - template for every exposure inside the fitted arc, background-subtracted, shifted so
the predicted position is at the centre, inverse-variance weighted and averaged, rotated into N up / E left with the
detector WCS, and written as a 512x512 WebP (clean pixels, no marks: Skydex draws its own crosshair).

usage: python3 make_stamps.py --boxes BOXES_DIR --l2cal L2CAL_DIR --out OUT_DIR
"""
import argparse, glob, os, numpy as np, asdf
from scipy import ndimage as nd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--boxes", required=True); ap.add_argument("--l2cal", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--catalog", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog.csv"))
ap.add_argument("--montage", default=None, help="optional path for the labelled PNG montage")
a = ap.parse_args()
H = 25; yy, xx = np.mgrid[-H:H+1, -H:H+1]; PIX = 0.1095   # arcsec per pixel (WCS centre value 0.1102 x 0.1081)
os.makedirs(a.out, exist_ok=True)

def ap_snr(img, r=2.5):
    ring = [(15*np.cos(t), 15*np.sin(t)) for t in np.linspace(0, 2*np.pi, 16, endpoint=False)] + \
           [(9*np.cos(t), 9*np.sin(t)) for t in np.linspace(0.2, 2*np.pi+0.2, 8, endpoint=False)]
    def s(cx, cy):
        m = ((xx-cx)**2 + (yy-cy)**2) <= r*r; return np.nansum(img[m])
    f = s(0, 0); rs = np.array([s(dx, dy) for dx, dy in ring]); sg = 1.4826*np.median(np.abs(rs-np.median(rs)))
    return f/sg if sg > 0 else np.nan

def stack_object(oid, det):
    z = np.load(os.path.join(a.boxes, f"{oid}_{det}.npz"))
    sci, tm, x, y, inside, ntm = z["sci"], z["tm"], z["x"], z["y"], z["inside"], z["ntm"]
    ok = (ntm >= 3) & np.isfinite(sci[:, H-5:H+6, H-5:H+6]).all((1, 2)) & np.isfinite(tm[:, H-5:H+6, H-5:H+6]).all((1, 2))
    dx = x-np.round(x); dy = y-np.round(y); Ds = []
    for i in range(len(sci)):
        d = sci[i]-tm[i]; d = d-(np.nanmedian(d[(xx**2+yy**2) > 36]) if np.isfinite(d).any() else 0); d = np.nan_to_num(d)
        Ds.append(nd.shift(d, (-dy[i], -dx[i]), order=1, mode="nearest"))
    Ds = np.array(Ds)
    sig = np.array([1.4826*np.median(np.abs(d[(xx**2+yy**2) > 36])) for d in Ds])
    sel = ok & inside & (sig > 0); w = np.where(sel, 1/np.maximum(sig, 1e-9)**2, 0)
    S = (Ds*w[:, None, None]).sum(0)/w.sum()
    return S, ap_snr(S), int(sel.sum())

def north_up(S, det):
    f = os.path.join(a.l2cal, f"r0108301001001001001_0001_{det}_f146_cal.asdf")
    wcs = asdf.open(f, lazy_load=True, memmap=False).tree["roman"]["meta"]["wcs"]
    ra0, de0 = [float(v) for v in wcs.pixel_to_world_values(2044., 2044.)]
    e = 1/3600.
    px = lambda dra, dde: np.array([float(v) for v in wcs.world_to_pixel_values(ra0+dra/np.cos(np.radians(de0)), de0+dde)])
    p0 = px(0, 0); pe = (px(e, 0)-p0)/1.0; pn = (px(0, e)-p0)/1.0          # pixels per arcsec toward +RA (east) and +Dec (north)
    n = 512; fov = (2*H+1)*PIX; sc = fov/n
    u, v = np.meshgrid((np.arange(n)-(n-1)/2)*sc, (np.arange(n)-(n-1)/2)*sc)  # u right, v down (arcsec)
    dE = -u; dN = -v                                                           # E left, N up
    X = pe[0]*dE+pn[0]*dN; Y = pe[1]*dE+pn[1]*dN                                # offsets in input pixels (x, y)
    return nd.map_coordinates(S, [Y+H, X+H], order=3, mode="nearest"), fov

import csv
rows = list(csv.DictReader(open(a.catalog)))
out = {}
for r in rows:
    oid, det = r["obj_id"], r["detector"]
    S, snr, n = stack_object(oid, det)
    img, fov = north_up(S, det)
    lo, hi = np.percentile(img, 1), np.percentile(img, 99.8)
    sd = 1.4826*np.median(np.abs(S[(xx**2+yy**2) > 36]))
    v = np.arcsinh((img-np.median(S))/(3*sd))/np.arcsinh(1.0)
    v = np.clip((v+1.5)/(7.0), 0, 1)
    im = Image.fromarray((v*255).astype(np.uint8)).convert("L")
    im.save(os.path.join(a.out, f"{oid}_stack.webp"), "WEBP", quality=82, method=6)
    out[oid] = (img, snr, n, fov, det, r)
    print(oid, det, f"stack S/N {snr:.1f} from {n} epochs, fov {fov:.2f} arcsec")
if a.montage:
    fig, axs = plt.subplots(3, 4, figsize=(12.4, 9.6))
    for ax, (oid, (img, snr, n, fov, det, r)) in zip(axs.ravel(), out.items()):
        ax.imshow(img, cmap="gray", origin="upper", vmin=np.percentile(img, 2), vmax=np.percentile(img, 99.8))
        c = img.shape[0]/2; ax.plot([c], [c], "+", color="lime", ms=0.1)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{oid}  {det}  S/N {snr:.0f}\n{float(r['speed_arcsec_per_h']):.1f}\"/h  PA {float(r['pa_deg']):.0f}°  AB {float(r['kron_ab_median']):.1f}  n={r['n_det']}", fontsize=8.5)
        ax.annotate("", xy=(0.14, 0.86), xytext=(0.14, 0.7), xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", color="cyan", lw=1))
        ax.text(0.14, 0.89, "N", color="cyan", fontsize=7, ha="center", transform=ax.transAxes)
        ax.annotate("", xy=(0.3, 0.7), xytext=(0.14, 0.7), xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", color="cyan", lw=1))
        ax.text(0.33, 0.7, "E", color="cyan", fontsize=7, va="center", transform=ax.transAxes)
        ax.text(0.97, 0.03, f"{fov:.1f}\" box", color="white", fontsize=7, ha="right", transform=ax.transAxes)
    fig.suptitle("Roman WFI program 1083 (2026-09-30/10-01): co-moving difference-image stacks of the 12 candidates (N up, E left; each box 5.6\" wide)", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(a.montage, dpi=110)
