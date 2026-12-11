"""Re-render the 13 submission galaxies with a PSF-matched colour pipeline; fetch Euclid redshifts."""
import os, sys, io, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import euclid_hunt as eh
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter

OUT = os.environ.get("OUT", "out"); os.makedirs(OUT, exist_ok=True)
T = pd.read_csv(os.environ.get("TARGETS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog.csv")))

def colour_v2(cut, size=512, soft=0.0025, top=0.8, sat=1.2, smooth=1.0, psf_match=2.0):
    """Fixes vs v1: (1) VIS (0.16" PSF) is blurred to the NISP PSF (~0.5") before colour ratios, so
    sharp cores no longer turn blue; (2) 3x3 median filter on NISP removes hot-pixel/cosmic dots;
    (3) masked (exact 0) or off-tile pixels are drawn neutral grey-black, not coloured;
    (4) colour is faded where VIS is near saturation of the stretch, so bright cores stay white."""
    cut = {k: np.flipud(v) for k, v in cut.items()}
    vis = cut["VIS"]; bad = ~np.isfinite(vis) | (vis == 0)
    visf = np.nan_to_num(vis)
    lum = np.clip(np.arcsinh(visf / soft) / np.arcsinh(top / soft), 0, 1)
    b = gaussian_filter(visf * eh.BALANCE["VIS"], np.hypot(psf_match, smooth))
    g = gaussian_filter(median_filter(np.nan_to_num(cut["NIR-Y"]), 3) * eh.BALANCE["NIR-Y"], smooth)
    r = gaussian_filter(median_filter(np.nan_to_num(cut["NIR-H"]), 3) * eh.BALANCE["NIR-H"], smooth)
    g = np.minimum(g, np.maximum(r, b))
    i = (r + g + b) / 3
    noise = 1.4826 * np.median(np.abs(i - np.median(i))) + 1e-9
    w = np.clip((i / noise - 3) / 12, 0, 1) * np.clip((1 - lum) / 0.15, 0, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        chroma = np.stack([r, g, b], -1) / np.where(i > 0, i, np.inf)[..., None]
    chroma = np.clip(1 + sat * (np.nan_to_num(chroma, nan=1.0) - 1), 0, 3)
    chroma = 1 + w[..., None] * (chroma - 1)
    rgb = lum[..., None] * chroma
    rgb = rgb / np.maximum(1, rgb.max(-1, keepdims=True))
    rgb[bad] = 0.08
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    return img.resize((size, size), Image.LANCZOS)

fs = eh.s3fs_anon()
rows = []
for tid, g in T.groupby("tileid"):
    tile = eh.open_tile(fs, int(tid))
    sizes = eh.cutout_size_pix(g.semimajor_axis.values)
    cuts = eh.cutouts(fs, tile, g.ra.values, g.dec.values, sizes)
    for (_, r), c, s in zip(g.iterrows(), cuts, sizes):
        old = eh.colour_image(c, size=256); new = colour_v2(c)
        old.save(f"{OUT}/{r.id}_v1.jpg", quality=90)
        new.save(f"{OUT}/{r.id}.webp", quality=82)
        np.savez_compressed(f"{OUT}/{r.id}_cut.npz", **c)
        rows.append(dict(id=r.id, fov_arcsec=float(s * eh.PIX_ARCSEC)))
        print(r.id, "done", flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/fov.csv", index=False)

import pyvo
tap = pyvo.dal.TAPService("https://irsa.ipac.caltech.edu/TAP")
ids = ",".join(str(int(x)) for x in T.object_id)
pz = tap.run_sync(f"SELECT object_id, phz_median, phz_70_int_1, phz_70_int_2, phz_mode_1, phz_flags, phz_classification "
                  f"FROM euclid_dr1_phz_photo_z_wide WHERE object_id IN ({ids})").to_table().to_pandas()
sz = tap.run_sync(f"SELECT object_id, spe_rank, spe_z, spe_z_err, spe_z_prob FROM "
                  f"euclid_dr1_spectro_z_spe_galaxy_candidates_wide_survey WHERE object_id IN ({ids}) AND spe_rank = 0").to_table().to_pandas()
z = T[["id", "object_id"]].merge(pz, on="object_id", how="left").merge(sz, on="object_id", how="left")
z.to_csv(f"{OUT}/redshifts.csv", index=False)
print(z.to_string())
