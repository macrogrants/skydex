#!/usr/bin/env python3
"""Control-sample test for Roman lens candidate J162850.04+750754.6.

Question: does the same simple galaxy subtraction leave comparable residual light at
0.5-1.2" around other galaxies of similar brightness and colour in the same skycell?

Steps (all on the public Program 1020 Level-3 coadds of skycell 248p76x44y49):
  1. Detect sources on F158 (photutils Background2D 100x100 px, Gaussian smoothing sigma
     1.5 px, 3-sigma threshold, >= 25 pixels). Kron AB magnitude in F158.
  2. Keep objects with 16.5 < F158 < 21, then measure F062, F087, F158, F213 aperture
     fluxes in r = 0.5". Control cuts: |F158 - F158_target| < 1.5 mag,
     F087 - F158 > 0.45, photutils moment FWHM > 12 px, ellipticity < 0.6,
     > 10 px from the target, > 160 px from the skycell edge. This gives 45 objects.
  3. For the target and each control, in all 7 bands, cut a 301x301 px stamp, subtract a
     sigma-clipped border background, find the light centroid, subtract a copy rotated by
     180 degrees about it, and compute
        A = (sum|R| - sqrt(2/pi) * sum sigma_R) / (2 * F_gal(<3"))
     over the annulus 0.5" <= r < 1.2", where R is the residual and sigma_R combines the
     `err` of each pixel and of its rotated partner. A is the residual light that is not
     symmetric under 180-degree rotation, as a fraction of the galaxy light, after removing
     the expected noise contribution.
  4. Rank the target against controls grouped by a by-eye class made from F158 images
     (star / spiral-disk / blend / smooth). The class table below was made by one reviewer
     before the full residual montage of the 9 extra objects was seen, but after the
     residuals of the first 36 had been seen, so it is not fully blind. Stars are excluded
     from every ranking. Two smooth controls were judged by eye to show arc-like residuals
     at 0.5-1" in the isophote-model residual (column arc_like_residual_by_eye).

Outputs: control_sample.json, control_sample.csv (next to this script) and
findings/assets/<slug>/roman_controls.webp (target vs the two arc-like smooth controls
and four other smooth controls; F158 data and F087 isophote-model residual).

Command (from the repo root; downloads the 7 coadds, ~3.5 GB, if --data-dir lacks them):
    uv run --no-project --with asdf --with roman_datamodels --with gwcs --with astropy \
        --with numpy --with scipy --with matplotlib --with photutils --with pillow python -I \
        findings/code/roman-j162850-750754/control_sample.py --data-dir ./roman_248p76x44y49_cache
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import pathlib
import time
import urllib.request
import warnings

import asdf
import numpy as np
from scipy import ndimage

warnings.filterwarnings("ignore")

S3_BASE = "https://stpubdata.s3.amazonaws.com"
SKYCELL = "248p76x44y49"
BANDS = ("f062", "f087", "f106", "f129", "f158", "f184", "f213")
S3_KEYS = {
    "f062": "roman/public/1020/L3/r01020_p_v03007001002001_248p76x44y49_f062_coadd.asdf",
    "f087": "roman/public/1020/L3/r01020_p_v03007001007001_248p76x44y49_f087_coadd.asdf",
    "f106": "roman/public/1020/L3/r01020_p_v03007001003001_248p76x44y49_f106_coadd.asdf",
    "f129": "roman/public/1020/L3/r01020_p_v03007001004001_248p76x44y49_f129_coadd.asdf",
    "f158": "roman/public/1020/L3/r01020_p_v03007001005001_248p76x44y49_f158_coadd.asdf",
    "f184": "roman/public/1020/L3/r01020_p_v03007001006001_248p76x44y49_f184_coadd.asdf",
    "f213": "roman/public/1020/L3/r01020_p_v03007001001001_248p76x44y49_f213_coadd.asdf",
}
RA_DEG, DEC_DEG = 247.208515, 75.131829
PIX = 0.055  # arcsec per coadd pixel
SR_PER_PIX = (PIX / 206264.806) ** 2
HALF = 150  # stamp half-width in pixels
HERE = pathlib.Path(__file__).resolve().parent
SLUG = HERE.name
DEFAULT_ASSETS = HERE.parent.parent / "assets" / SLUG
DOWNLOAD_TIMEOUT_S = 1800
N_CONTROLS_EXPECTED = 45

# By-eye class from F158 stamps, keyed by catalogue pixel position (x, y) in the skycell.
# Matched to the rebuilt catalogue within 2 px; any miss stops the script.
VISUAL_CLASS = {
    (275.96, 304.96): "spiral-disk", (4431.14, 350.13): "smooth", (1993.03, 414.46): "spiral-disk",
    (946.14, 502.95): "spiral-disk", (1539.73, 591.09): "star", (308.41, 1052.91): "smooth",
    (3746.54, 1150.64): "star", (3481.84, 1625.05): "star", (1450.78, 1676.50): "blend",
    (3106.76, 1714.64): "smooth", (2864.46, 1764.33): "star", (525.71, 1801.15): "star",
    (2644.44, 1832.36): "spiral-disk", (673.65, 2059.94): "smooth", (3443.74, 2078.67): "star",
    (840.13, 2380.18): "blend", (3341.80, 2455.50): "smooth", (2320.74, 2514.01): "spiral-disk",
    (2835.71, 2545.33): "smooth", (608.53, 2670.03): "smooth", (4595.70, 2675.19): "smooth",
    (2081.02, 2953.72): "blend", (2297.02, 3068.26): "smooth", (1690.74, 3106.99): "smooth",
    (2814.26, 3091.86): "star", (3234.03, 3108.25): "blend", (702.01, 3207.86): "smooth",
    (3599.31, 3236.68): "smooth", (3289.81, 3530.83): "smooth", (1009.86, 3581.91): "smooth",
    (3905.87, 3615.00): "spiral-disk", (1104.38, 3771.06): "star", (1602.92, 3783.87): "blend",
    (2801.84, 3977.97): "star", (2227.80, 4116.58): "smooth", (501.94, 4203.27): "smooth",
    (401.97, 4332.87): "smooth", (3610.09, 4352.30): "blend", (746.45, 4446.17): "blend",
    (1426.54, 4426.73): "smooth", (2048.40, 4538.21): "spiral-disk", (1675.04, 4567.79): "smooth",
    (2325.53, 4581.32): "smooth", (4041.93, 4596.88): "smooth", (1712.80, 4798.50): "smooth",
}
ARC_LIKE_BY_EYE = {(673.65, 2059.94), (2835.71, 2545.33)}  # smooth controls with pinwheel/arc residuals
MONTAGE_SMOOTH = [(4431.14, 350.13), (2227.80, 4116.58), (1675.04, 4567.79), (4041.93, 4596.88)]


def ensure_asdf_file(data_dir: pathlib.Path, band: str) -> pathlib.Path:
    for name in (pathlib.Path(S3_KEYS[band]).name, f"{SKYCELL}_{band}.asdf"):
        if (data_dir / name).exists():
            return data_dir / name
    data_dir.mkdir(parents=True, exist_ok=True)
    p = data_dir / pathlib.Path(S3_KEYS[band]).name
    url = f"{S3_BASE}/{S3_KEYS[band]}"
    print(f"downloading {url}", flush=True)
    tmp = p.with_suffix(".part")
    with urllib.request.urlopen(url, timeout=DOWNLOAD_TIMEOUT_S) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 22):
            f.write(chunk)
    tmp.rename(p)
    return p


def ab_mag(sum_mjy_sr: float) -> float:
    jy = sum_mjy_sr * 1e6 * SR_PER_PIX
    return float(-2.5 * np.log10(jy / 3631.0)) if jy > 0 else float("nan")


def border_bkg(d: np.ndarray) -> float:
    b = np.concatenate([d[:15].ravel(), d[-15:].ravel(), d[:, :15].ravel(), d[:, -15:].ravel()])
    b = b[np.isfinite(b)]
    for _ in range(5):
        m, s = np.median(b), 1.4826 * np.median(np.abs(b - np.median(b)))
        b = b[np.abs(b - m) < 3 * s]
    return float(np.median(b))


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


def iso_residual(d, cy, cx):
    """photutils isophote model residual (used only for the montage)."""
    from photutils.isophote import Ellipse, EllipseGeometry, build_ellipse_model
    for sma0, eps, pa in [(6, 0.15, 0.5), (10, 0.2, 1.5), (4, 0.1, 0.0), (15, 0.3, 2.5)]:
        try:
            iso = Ellipse(np.nan_to_num(d), EllipseGeometry(x0=cx, y0=cy, sma=sma0, eps=eps, pa=pa)).fit_image(
                sma0=sma0, minsma=0.5, maxsma=60, step=0.1, fix_center=True, sclip=3, nclip=2)
            if len(iso) > 5:
                return d - build_ellipse_model(d.shape, iso, high_harmonics=False)
        except Exception:  # noqa: BLE001, S112 -- photutils raises varied errors on some stamps; next start or fallback
            continue
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]
    ri = np.hypot(yy - cy, xx - cx).astype(int)
    prof = np.array([np.median(d[ri == k]) for k in range(ri.max() + 1)])
    return d - prof[ri]


def build_catalogue(paths: dict) -> dict:
    from astropy.convolution import Gaussian2DKernel, convolve
    from photutils.background import Background2D, MedianBackground
    from photutils.segmentation import SourceCatalog, detect_sources

    with asdf.open(paths["f158"], lazy_load=True, memmap=True) as af:
        r = af["roman"]
        d = np.array(r["data"], dtype=float)
        e = np.array(r["err"], dtype=float)
        w = np.array(r["weight"])
        wcs = r["meta"]["wcs"]
        tx, ty = (float(v) for v in wcs.world_to_pixel_values(RA_DEG, DEC_DEG))
        good = np.isfinite(d) & (w > 0)
        d[~good] = 0
        bk = Background2D(d, (100, 100), filter_size=(3, 3), bkg_estimator=MedianBackground(), mask=~good)
        ds = d - bk.background
        k = Gaussian2DKernel(1.5)
        k.normalize()
        dc = convolve(ds, k)
        seg = detect_sources(dc, 3 * bk.background_rms, npixels=25, mask=~good)
        cat = SourceCatalog(ds, seg, convolved_data=dc, error=np.where(good, e, np.inf), mask=~good)
        t = cat.to_table(columns=["label", "xcentroid", "ycentroid", "kron_flux", "fwhm", "ellipticity"])
        n_detected = len(t)
        mag = -2.5 * np.log10(np.clip(np.array(t["kron_flux"], float), 1e-9, None) * 1e6 * SR_PER_PIX / 3631)
        x, y = np.array(t["xcentroid"]), np.array(t["ycentroid"])
        idx = np.where((mag > 16.5) & (mag < 21))[0]
        ra, dec = wcs.pixel_to_world_values(x[idx], y[idx])
    yy, xx = np.mgrid[-12:13, -12:13]
    ap = np.hypot(yy, xx) < 0.5 / PIX

    def apflux(img):
        out = np.full(len(idx), np.nan)
        for i, (xi, yi) in enumerate(zip(x[idx], y[idx])):
            xi, yi = int(np.rint(xi)), int(np.rint(yi))
            if 12 <= xi < img.shape[1] - 12 and 12 <= yi < img.shape[0] - 12:
                out[i] = np.nansum(img[yi - 12:yi + 13, xi - 12:xi + 13][ap])
        return out

    c = {"x": x[idx], "y": y[idx], "ra": np.asarray(ra), "dec": np.asarray(dec), "mag158": mag[idx],
         "fwhm": np.array(t["fwhm"])[idx], "ell": np.array(t["ellipticity"])[idx], "ap158": apflux(ds)}
    del d, ds, dc, e, w
    for b in ("f062", "f087", "f213"):
        with asdf.open(paths[b], lazy_load=True, memmap=True) as af:
            raw = np.array(af["roman"]["data"], dtype=float)
        bb = Background2D(np.nan_to_num(raw), (100, 100), filter_size=(3, 3),
                          bkg_estimator=MedianBackground(), mask=~np.isfinite(raw))
        c["ap" + b[1:]] = apflux(np.nan_to_num(raw) - bb.background)
        del raw
    with np.errstate(invalid="ignore", divide="ignore"):
        c["c87"] = -2.5 * np.log10(c["ap087"] / c["ap158"])
    dist = np.hypot(c["x"] - tx, c["y"] - ty)
    t_row = int(np.argmin(dist))
    with np.errstate(invalid="ignore"):
        sel = ((np.abs(c["mag158"] - c["mag158"][t_row]) < 1.5) & (c["c87"] > 0.45) & (c["fwhm"] > 12)
               & (dist > 10) & (c["x"] > 160) & (c["x"] < 4840) & (c["y"] > 160) & (c["y"] < 4840)
               & (c["ell"] < 0.6))
    return {"cat": c, "target_row": t_row, "target_xy": (tx, ty), "sel": np.where(sel)[0],
            "n_detected": n_detected, "n_in_mag_range": len(idx), "target_match_px": float(dist[t_row])}


def stamps(paths: dict, centres: list) -> dict:
    out = {}
    for b in BANDS:
        with asdf.open(paths[b], lazy_load=True, memmap=True) as af:
            r = af["roman"]
            st, er = [], []
            for x, y in centres:
                xi, yi = int(np.rint(x)), int(np.rint(y))
                sl = (slice(yi - HALF, yi + HALF + 1), slice(xi - HALF, xi + HALF + 1))
                st.append(np.array(r["data"][sl], dtype=float))
                er.append(np.array(r["err"][sl], dtype=float))
        out[b] = (st, er)
    return out


def asym_stat(d, e):
    d = d - border_bkg(d)
    d = np.where(np.isfinite(d), d, 0.0)
    e = np.where(np.isfinite(e) & (e > 0), e, np.nan)
    cy, cx = centroid(d, HALF, HALF)
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]
    r = np.hypot(yy - cy, xx - cx) * PIX
    fg = d[r < 3].sum()
    res = d - rot180(d, cy, cx)
    s2 = e ** 2 + rot180(np.nan_to_num(e), cy, cx) ** 2
    ann = (r >= 0.5) & (r < 1.2) & np.isfinite(s2) & (s2 > 0)
    a = (np.abs(res[ann]).sum() - np.sqrt(2 / np.pi) * np.sqrt(s2[ann]).sum()) / (2 * fg)
    return float(a), d, (cy, cx)


def rank(target_value, values):
    v = np.asarray(values)
    return {"rank": int(1 + np.sum(v > target_value)), "of": int(len(v) + 1),
            "control_median": round(float(np.median(v)), 4), "control_max": round(float(v.max()), 4)}


def make_montage(objs, path: pathlib.Path, max_bytes: int = 60_000) -> int:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    h = 40
    fig, axs = plt.subplots(2, len(objs), figsize=(1.75 * len(objs), 4.3))
    for j, o in enumerate(objs):
        cy, cx = o["centre"]
        sl = (slice(int(cy) - h, int(cy) + h + 1), slice(int(cx) - h, int(cx) + h + 1))
        g = o["img158"][sl][:, ::-1]  # East = +x in this skycell, so flip to put East left
        ri = o["iso087"][sl][:, ::-1]
        s = 1.4826 * np.median(np.abs(o["iso087"][sl])) + 1e-9
        axs[0, j].imshow(np.arcsinh(g / np.percentile(g, 60)), origin="lower", cmap="gray_r")
        axs[1, j].imshow(ndimage.gaussian_filter(ri, 1), origin="lower", cmap="RdBu_r", vmin=-4 * s, vmax=4 * s)
        axs[0, j].set_title(f"{o['id']} F158\n{o['label']}", fontsize=7)
        axs[1, j].set_title(f"F087 resid, A={o['A_f087']:.3f}", fontsize=7)
        for ax in axs[:, j]:
            ax.set_xticks([])
            ax.set_yticks([])
    fig.text(0.5, 0.01, 'North up, East left; 4.4" boxes; residual = data minus isophote model', ha="center", fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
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
    raise RuntimeError(f"montage WebP still over {max_bytes} bytes at quality 30")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=pathlib.Path, default=pathlib.Path("roman_248p76x44y49_cache"))
    ap.add_argument("--out-json", type=pathlib.Path, default=HERE / "control_sample.json")
    ap.add_argument("--out-csv", type=pathlib.Path, default=HERE / "control_sample.csv")
    ap.add_argument("--assets-dir", type=pathlib.Path, default=DEFAULT_ASSETS)
    args = ap.parse_args()
    t0 = time.time()
    paths = {b: ensure_asdf_file(args.data_dir, b) for b in BANDS}

    cb = build_catalogue(paths)
    c, sel = cb["cat"], cb["sel"]
    if len(sel) != N_CONTROLS_EXPECTED:
        raise RuntimeError(f"expected {N_CONTROLS_EXPECTED} controls, got {len(sel)}")
    keys = list(VISUAL_CLASS)
    objs = []
    for i in sel:
        dmin, kbest = min((np.hypot(c["x"][i] - kx, c["y"][i] - ky), (kx, ky)) for kx, ky in keys)
        if dmin > 2.0:
            raise RuntimeError(f"control at ({c['x'][i]:.1f},{c['y'][i]:.1f}) has no by-eye class within 2 px")
        objs.append({"id": f"c{i}", "row": int(i), "key": kbest, "x": float(c["x"][i]), "y": float(c["y"][i]),
                     "ra": float(c["ra"][i]), "dec": float(c["dec"][i]), "f158": float(c["mag158"][i]),
                     "c87": float(c["c87"][i]), "visual_class_by_eye": VISUAL_CLASS[kbest],
                     "arc_like_residual_by_eye": kbest in ARC_LIKE_BY_EYE})
    tr = cb["target_row"]
    target = {"id": "TARGET", "row": tr, "key": None, "x": cb["target_xy"][0], "y": cb["target_xy"][1],
              "ra": RA_DEG, "dec": DEC_DEG, "f158": float(c["mag158"][tr]), "c87": float(c["c87"][tr]),
              "visual_class_by_eye": "target", "arc_like_residual_by_eye": True}
    allobj = [target] + objs
    st = stamps(paths, [(o["x"], o["y"]) for o in allobj])
    for j, o in enumerate(allobj):
        for b in BANDS:
            a, d, cen = asym_stat(st[b][0][j], st[b][1][j])
            o[f"A_{b}"] = a
            if b == "f087":
                o["_d087"], o["centre"] = d, cen
            if b == "f158":
                o["_d158"] = d
        o["A_mean7"] = float(np.mean([o[f"A_{b}"] for b in BANDS]))

    groups = {
        "smooth": [o for o in objs if o["visual_class_by_eye"] == "smooth"],
        "spiral-disk": [o for o in objs if o["visual_class_by_eye"] == "spiral-disk"],
        "all_galaxies_smooth+spiral-disk+blend": [o for o in objs if o["visual_class_by_eye"] != "star"],
    }
    ranks = {}
    for g, members in groups.items():
        ranks[g] = {"n_controls": len(members)}
        for b in BANDS + ("mean7",):
            ranks[g][f"A_{b}"] = {"target": round(target[f"A_{b}"], 4),
                                  **rank(target[f"A_{b}"], [m[f"A_{b}"] for m in members])}
    arc_like = [o["id"] for o in objs if o["arc_like_residual_by_eye"]]

    # montage: target, the two arc-like smooth controls, four other smooth controls
    by_key = {o["key"]: o for o in objs}
    show = [target] + [o for o in objs if o["arc_like_residual_by_eye"]] + [by_key[k] for k in MONTAGE_SMOOTH]
    for o in show:
        o["iso087"] = iso_residual(o["_d087"], *o["centre"])
        o["img158"] = o["_d158"]
        o["label"] = "target" if o is target else ("smooth, arc-like" if o["arc_like_residual_by_eye"] else "smooth")
    nbytes = make_montage(show, args.assets_dir / "roman_controls.webp")

    cols = ["id", "x_pix", "y_pix", "ra_deg", "dec_deg", "f158_kron_ab", "f087_minus_f158_ap0p5arcsec"] + \
           [f"A_{b}" for b in BANDS] + ["A_mean7", "visual_class_by_eye", "arc_like_residual_by_eye"]
    with open(args.out_csv, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(cols)
        for o in allobj:
            wr.writerow([o["id"], f"{o['x']:.2f}", f"{o['y']:.2f}", f"{o['ra']:.6f}", f"{o['dec']:.6f}",
                         f"{o['f158']:.3f}", f"{o['c87']:.3f}"] + [f"{o[f'A_{b}']:.4f}" for b in BANDS] +
                        [f"{o['A_mean7']:.4f}", o["visual_class_by_eye"], o["arc_like_residual_by_eye"]])

    result = {
        "skycell": SKYCELL, "target_ra_deg": RA_DEG, "target_dec_deg": DEC_DEG,
        "statistic": "A = (sum|R| - sqrt(2/pi) sum sigma_R) / (2 F_gal(<3\")), R = data - 180deg rotation, "
                     "annulus 0.5-1.2\"",
        "catalogue": {"n_detected_f158": cb["n_detected"], "n_16p5_to_21_mag": cb["n_in_mag_range"],
                      "n_controls": len(objs), "target_catalogue_match_px": round(cb["target_match_px"], 2),
                      "target_f158_kron_ab": round(target["f158"], 3),
                      "target_f087_minus_f158": round(target["c87"], 3)},
        "class_counts": {k: sum(o["visual_class_by_eye"] == k for o in objs)
                         for k in ("star", "spiral-disk", "blend", "smooth")},
        "visual_class_caveat": "by eye from F158 stamps by one reviewer; not fully blind to residuals",
        "target_ranks": ranks,
        "smooth_controls_with_arc_like_residual_by_eye": {"count": len(arc_like), "of": len(groups["smooth"]),
                                                           "ids": arc_like},
        "montage_webp_bytes": nbytes,
        "runtime_s": round(time.time() - t0, 1),
    }
    args.out_json.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
