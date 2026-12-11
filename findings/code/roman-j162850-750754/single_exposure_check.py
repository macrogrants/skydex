#!/usr/bin/env python3
"""Single-exposure check for Roman lens candidate J162850.04+750754.6 (F106).

Within 3" of the deflector, the F106 Level-3 coadd of skycell 248p76x44y49 is built from
exactly two Level-2 exposures, on two different detectors at two dither positions:
r0102003007001003001_0001_wfi12 and r0102003007001003001_0002_wfi03 (context bits 1 and 2
of the coadd; the script re-derives this when the L3 F106 coadd is in --data-dir).

For each exposure separately the script:
  * cuts out the deflector, subtracts a 180-degree rotated copy about the light centroid,
  * measures the residual signal-to-noise of knots K1-K4 in two ways:
      - "native": aperture r=0.2" on the native-pixel residual, noise from the cal `err` array
        (err of pixel and of its rotated partner added in quadrature);
      - "resampled": aperture r=0.15" on a North-up 0.055"/px resampling, noise from the
        robust scatter of the residual beyond 1.65", times 2 to allow for resampling
        correlation (the method of the first blind check; approximate);
  * reports data-quality (DQ) flags within 2" and within 0.2" of each knot,
and writes single_exposure_check.json plus a North-up East-left WebP.

Command (from the repo root; downloads ~430 MB into --l2-dir if the files are missing):
    uv run --no-project --with asdf --with roman_datamodels --with gwcs --with astropy \
        --with numpy --with scipy --with matplotlib --with pillow python -I \
        findings/code/roman-j162850-750754/single_exposure_check.py \
        --l2-dir ./roman_1020_l2_cache --data-dir ./roman_248p76x44y49_cache
"""
from __future__ import annotations

import argparse
import io
import json
import pathlib
import time
import urllib.request

import asdf
import numpy as np
from scipy import ndimage

S3_BASE = "https://stpubdata.s3.amazonaws.com"
L2_KEYS = (
    "roman/public/1020/L2/r0102003007001003001_0001_wfi12_f106_cal.asdf",
    "roman/public/1020/L2/r0102003007001003001_0002_wfi03_f106_cal.asdf",
)
L3_F106_KEY = "roman/public/1020/L3/r01020_p_v03007001003001_248p76x44y49_f106_coadd.asdf"
SKYCELL = "248p76x44y49"
RA_DEG, DEC_DEG = 247.208515, 75.131829
# Claimed knots: (radius arcsec, position angle deg East of North)
KNOTS = {"K1": (1.06, -171.0), "K2": (0.60, 56.0), "K3": (0.86, -50.0), "K4": (0.82, -70.0)}
HERE = pathlib.Path(__file__).resolve().parent
SLUG = HERE.name
DEFAULT_ASSETS = HERE.parent.parent / "assets" / SLUG
DOWNLOAD_TIMEOUT_S = 900


def ensure(path_dir: pathlib.Path, key: str) -> pathlib.Path:
    path_dir.mkdir(parents=True, exist_ok=True)
    p = path_dir / pathlib.Path(key).name
    if p.exists() and p.stat().st_size > 1_000_000:
        return p
    url = f"{S3_BASE}/{key}"
    print(f"downloading {url}", flush=True)
    tmp = p.with_suffix(".part")
    with urllib.request.urlopen(url, timeout=DOWNLOAD_TIMEOUT_S) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 22):
            f.write(chunk)
    tmp.rename(p)
    return p


def find_l3(data_dir: pathlib.Path | None) -> pathlib.Path | None:
    if data_dir is None:
        return None
    for name in (pathlib.Path(L3_F106_KEY).name, f"{SKYCELL}_f106.asdf"):
        if (data_dir / name).exists():
            return data_dir / name
    return None


def l3_context(l3_path: pathlib.Path) -> dict:
    with asdf.open(l3_path, lazy_load=True, memmap=True) as af:
        r = af["roman"]
        members = list(r["meta"]["resample"]["members"])
        x, y = r["meta"]["wcs"].world_to_pixel_values(RA_DEG, DEC_DEG)
        xi, yi = int(np.rint(float(x))), int(np.rint(float(y)))
        h = 60
        ctx = np.array(r["context"][0][yi - h:yi + h + 1, xi - h:xi + h + 1])
    yy, xx = np.mgrid[-h:h + 1, -h:h + 1]
    vals = np.unique(ctx[np.hypot(yy, xx) * 0.055 < 3.0])
    used = sorted({i for v in vals for i in range(32) if (int(v) >> i) & 1})
    return {"context_values_within_3arcsec": [int(v) for v in vals],
            "member_files_within_3arcsec": [members[i] for i in used]}


def centroid(d, y0, x0, r=4.0, n_iter=5):
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]
    for _ in range(n_iter):
        m = (yy - y0) ** 2 + (xx - x0) ** 2 < r ** 2
        w = np.clip(d, 0, None) * m
        y0, x0 = (w * yy).sum() / w.sum(), (w * xx).sum() / w.sum()
    return y0, x0


def rot180(d, cy, cx):
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]].astype(float)
    return ndimage.map_coordinates(np.nan_to_num(d), [2 * cy - yy, 2 * cx - xx], order=3,
                                   mode="constant", cval=0.0)


def analyse(path: pathlib.Path) -> tuple[dict, np.ndarray, np.ndarray]:
    with asdf.open(path, lazy_load=False, memmap=False) as af:
        r = af["roman"]
        w = r["meta"]["wcs"]
        x, y = (float(v) for v in w.invert(RA_DEG, DEC_DEG))
        xn, yn = (float(v) for v in w.invert(RA_DEG, DEC_DEG + 1 / 3600.0))
        xe, ye = (float(v) for v in w.invert(RA_DEG + 1 / 3600.0 / np.cos(np.radians(DEC_DEG)), DEC_DEG))
        xi, yi = int(np.rint(x)), int(np.rint(y))
        h = 30
        sl = (slice(yi - h, yi + h + 1), slice(xi - h, xi + h + 1))
        data = np.array(r["data"][sl], dtype=float)
        err = np.array(r["err"][sl], dtype=float)
        dq = np.array(r["dq"][sl])
        meta = {"detector": str(r["meta"]["instrument"]["detector"]),
                "optical_element": str(r["meta"]["instrument"]["optical_element"])}
    nvec = np.array([xn - x, yn - y])  # native pixels per arcsec toward North
    evec = np.array([xe - x, ye - y])  # native pixels per arcsec toward East
    pix_arcsec = 1.0 / np.linalg.norm(nvec)
    yy, xx = np.mgrid[-h:h + 1, -h:h + 1]
    sky = np.median(data[np.hypot(yy, xx) > 22])
    d = np.nan_to_num(data - sky)
    cy, cx = centroid(d, h + (y - yi), h + (x - xi))

    # native-pixel 180-degree residual with err-based noise
    res = d - rot180(d, cy, cx)
    e2 = np.nan_to_num(err) ** 2
    var = e2 + rot180(e2, cy, cx)
    gy, gx = np.mgrid[:d.shape[0], :d.shape[1]]
    out: dict = {"file": path.name, **meta, "target_pixel_xy": [round(x, 2), round(y, 2)],
                 "native_pixel_scale_arcsec": round(pix_arcsec, 4), "knots": {}}
    for name, (rr, pa) in KNOTS.items():
        off = rr * (np.sin(np.radians(pa)) * evec + np.cos(np.radians(pa)) * nvec)
        ky, kx = cy + off[1], cx + off[0]
        m = np.hypot(gy - ky, gx - kx) * pix_arcsec < 0.2
        sn_native = res[m].sum() / np.sqrt(var[m].sum())
        out["knots"][name] = {"sn_native_err": round(float(sn_native), 1),
                              "dq_flagged_pixels_within_0p2arcsec": int((dq[m] != 0).sum())}
    r2 = np.hypot(gy - cy, gx - cx) * pix_arcsec < 2.0
    out["dq_within_2arcsec"] = {"n_pixels": int(r2.sum()), "n_flagged": int((dq[r2] != 0).sum()),
                                "unique_values": [int(v) for v in np.unique(dq[r2])]}

    # resampled North-up East-left grid (0.055"/px), as in the first blind check
    g = np.arange(-2.5, 2.5001, 0.055)
    E, N = np.meshgrid(-g, g)
    px = h + (x - xi) + E * evec[0] + N * nvec[0]  # centred on the WCS target position
    py = h + (y - yi) + E * evec[1] + N * nvec[1]
    sk = ndimage.map_coordinates(d, [py, px], order=3)
    c0 = len(g) // 2
    sy, sx = centroid(sk, c0, c0)
    rs = sk - rot180(sk, sy, sx)
    ry, rx = np.mgrid[:len(g), :len(g)]
    s = 1.4826 * np.median(np.abs(rs[np.hypot(ry - sy, rx - sx) > 30]))
    for name, (rr, pa) in KNOTS.items():
        ky = sy + rr * np.cos(np.radians(pa)) / 0.055
        kx = sx - rr * np.sin(np.radians(pa)) / 0.055  # East is to the left
        m = np.hypot(ry - ky, rx - kx) < 0.15 / 0.055
        out["knots"][name]["sn_resampled_approx"] = round(float(rs[m].sum() / (s * np.sqrt(m.sum()) * 2)), 1)
    return out, sk, rs


def make_webp(panels, path: pathlib.Path, max_bytes: int = 40_000) -> int:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    fig, axs = plt.subplots(2, len(panels), figsize=(2.3 * len(panels), 4.8))
    ext = [2.5, -2.5, -2.5, 2.5]
    for j, (label, sk, rs) in enumerate(panels):
        ry, rx = np.mgrid[:rs.shape[0], :rs.shape[1]]
        outer = np.hypot(ry - rs.shape[0] // 2, rx - rs.shape[1] // 2) > 30
        s = 1.4826 * np.median(np.abs(rs[outer] - np.median(rs[outer])))
        img = np.arcsinh(sk / (3 * s))
        axs[0, j].imshow(img, origin="lower", extent=ext, cmap="gray_r",
                         vmin=np.percentile(img, 5), vmax=np.percentile(img, 99.8))
        axs[1, j].imshow(ndimage.gaussian_filter(rs, 1), origin="lower", extent=ext, cmap="RdBu_r",
                         vmin=-3 * s, vmax=3 * s)
        axs[0, j].set_title(f"{label} F106 data", fontsize=8)
        axs[1, j].set_title(f"{label} minus 180-deg rotation", fontsize=8)
        for ax in axs[:, j]:
            for k, (rr, pa) in KNOTS.items():
                ex, ny = rr * np.sin(np.radians(pa)), rr * np.cos(np.radians(pa))
                ax.plot(ex, ny, "+", color="lime", ms=6, mew=0.8)
                ax.text(ex - 0.12, ny + 0.12, k, color="lime", fontsize=6)
            ax.set_xlim(2, -2)
            ax.set_ylim(-2, 2)
            ax.tick_params(labelsize=6)
    fig.text(0.5, 0.005, "North up, East left; axes in arcsec", ha="center", fontsize=7)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100)
    plt.close(fig)
    img = Image.open(buf).convert("RGB")
    for q in (80, 70, 60, 50, 40, 30):
        out = io.BytesIO()
        img.save(out, format="WEBP", quality=q, method=6)
        if out.tell() <= max_bytes:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(out.getvalue())
            return out.tell()
    raise RuntimeError(f"WebP still over {max_bytes} bytes at quality 30")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--l2-dir", type=pathlib.Path, default=pathlib.Path("roman_1020_l2_cache"))
    ap.add_argument("--data-dir", type=pathlib.Path, default=None,
                    help="optional folder with the L3 F106 coadd, to re-derive which exposures cover the target")
    ap.add_argument("--out-json", type=pathlib.Path, default=HERE / "single_exposure_check.json")
    ap.add_argument("--assets-dir", type=pathlib.Path, default=DEFAULT_ASSETS)
    args = ap.parse_args()
    t0 = time.time()
    result: dict = {"target_ra_deg": RA_DEG, "target_dec_deg": DEC_DEG, "band": "F106",
                    "claimed_knots_r_arcsec_pa_deg": {k: list(v) for k, v in KNOTS.items()},
                    "exposures": []}
    l3 = find_l3(args.data_dir)
    result["l3_coverage"] = l3_context(l3) if l3 else "not checked (L3 F106 coadd not in --data-dir)"
    panels = []
    for key in L2_KEYS:
        p = ensure(args.l2_dir, key)
        res, sk, rs = analyse(p)
        result["exposures"].append(res)
        panels.append((res["file"].split("_")[1] + "_" + res["file"].split("_")[2], sk, rs))
    nbytes = make_webp(panels, args.assets_dir / "roman_f106_single_exposures.webp")
    result["webp_bytes"] = nbytes
    result["runtime_s"] = round(time.time() - t0, 1)
    args.out_json.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
