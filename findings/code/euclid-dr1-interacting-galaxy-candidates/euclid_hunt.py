"""Euclid DR1 rare-galaxy hunt: catalog selection, fast cutouts, colour images.

Everything streams from the public, anonymous AWS bucket `nasa-irsa-euclid-dr1`:

* catalog  : IRSA's HATS Parquet copy of the DR1 MER Wide Survey catalog (columnar, so only the
             columns we ask for are read).
* images   : MER background-subtracted mosaics, one 19200 x 19200 float32 FITS per tile and band,
             0.1"/pix, all bands on the same pixel grid. Cutouts are read with byte-range requests
             (one range per image row), so a 20" cutout costs ~0.5 MB instead of 1.5 GB.

This file is embedded in the Colab notebook by `scripts/build_notebook.py`; edit it here.
"""
from __future__ import annotations

import io
import os
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

import numpy as np

BUCKET = "nasa-irsa-euclid-dr1"
HATS = (f"{BUCKET}/contributed/dr1/hats/reformatted_catalogs/mer_catalogue_wide_survey/"
        "euclid_dr1_reformatted_catalogs_mer_catalogue_wide_survey-hats")
MER = f"{BUCKET}/dr1/MER"
PIX_ARCSEC = 0.1
BANDS = ("VIS", "NIR-Y", "NIR-H")          # blue, green, red in the colour composite

CAT_COLS = [
    "object_id", "designation", "ra", "dec", "tileid",
    "flux_detection_total",                          # VIS Kron flux, uJy (when vis_det == 1)
    "flux_y_templfit", "flux_vis_to_y_templfit",
    "flux_h_templfit", "flux_vis_to_h_templfit",
    "segmentation_area", "semimajor_axis", "ellipticity", "position_angle", "mu_max",
    "point_like_prob", "spurious_prob", "det_quality_flag", "gaia_id",
]


def s3fs_anon():
    import s3fs
    return s3fs.S3FileSystem(anon=True, default_block_size=2**16)


# --------------------------------------------------------------------------------------------
# Catalog
# --------------------------------------------------------------------------------------------

def mag_to_flux(mag: float) -> float:
    """AB magnitude -> flux in uJy."""
    return 10 ** ((23.9 - mag) / 2.5)


def arrow_fs_anon():
    """pyarrow's C++ S3 client: much faster than s3fs for Parquet (parallel, pre-buffered)."""
    import pyarrow.fs as pafs
    return pafs.S3FileSystem(anonymous=True, region="us-east-1")


def list_partitions(fs) -> list[str]:
    """Return the HATS partition directories (Norder=*/Dir=*/Npix=*). fs: s3fs filesystem."""
    import pandas as pd
    with fs.open(f"{HATS}/partition_info.csv") as f:
        info = pd.read_csv(f)
    return [f"{HATS}/dataset/Norder={r.Norder}/Dir={r.Dir}/Npix={r.Npix}"
            for r in info.itertuples()]


def select_galaxies(afs, partition: str, mag_limit=21.0, min_area_pix=300,
                    max_point_like=0.5, max_spurious=0.3):
    """Bright, extended, non-spurious VIS-detected galaxies in one HATS partition (pandas).
    afs: arrow_fs_anon()."""
    import pyarrow.compute as pc
    import pyarrow.dataset as ds
    d = ds.dataset(partition, filesystem=afs, format="parquet")
    flt = ((pc.field("vis_det") == 1)
           & (pc.field("flux_detection_total") > mag_to_flux(mag_limit))
           & (pc.field("point_like_prob") < max_point_like)
           & (pc.field("spurious_prob") < max_spurious)
           & (pc.field("det_quality_flag") == 0)
           & (pc.field("segmentation_area") > min_area_pix))
    opts = ds.ParquetFragmentScanOptions(pre_buffer=True)
    df = d.to_table(columns=CAT_COLS, filter=flt, fragment_scan_options=opts).to_pandas()
    df["mag_vis"] = 23.9 - 2.5 * np.log10(df["flux_detection_total"])
    # VIS - H colour on PSF-matched photometry (red, massive ellipticals are good lens hosts)
    with np.errstate(divide="ignore", invalid="ignore"):
        df["vis_minus_h"] = -2.5 * np.log10(df["flux_vis_to_h_templfit"] / df["flux_h_templfit"])
    return df


# --------------------------------------------------------------------------------------------
# Mosaic access
# --------------------------------------------------------------------------------------------

@dataclass
class Mosaic:
    path: str
    nx: int
    ny: int
    offset: int                   # byte offset of the data unit
    crval: tuple
    crpix: tuple
    cd: tuple                     # (CD1_1, CD2_2), degrees/pixel; CD1_2 = CD2_1 = 0 on MER tiles
    to_ujy: float = 1.0           # multiply pixel values by this to get uJy (from MAGZERO)


@dataclass
class Tile:
    tileid: int
    bands: dict = field(default_factory=dict)   # band -> Mosaic

    def world_to_pixel(self, ra, dec):
        """Gnomonic (TAN) projection with the tile's own WCS; returns 0-based x, y."""
        m = self.bands["VIS"]
        ra0, dec0 = np.radians(m.crval[0]), np.radians(m.crval[1])
        ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
        cosc = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
        xi = np.cos(dec) * np.sin(ra - ra0) / cosc
        eta = (np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / cosc
        x = np.degrees(xi) / m.cd[0] + m.crpix[0] - 1
        y = np.degrees(eta) / m.cd[1] + m.crpix[1] - 1
        return x, y


def _read_header(fs, path):
    from astropy.io import fits
    raw = fs.cat_file(path, start=0, end=2880 * 4)
    cards = [raw[i:i + 80].decode("ascii", "replace") for i in range(0, len(raw), 80)]
    end = next(i for i, c in enumerate(cards) if c.startswith("END") and c[3:].strip() == "")
    hdr = fits.Header.fromstring("".join(cards[:end + 1]))
    return hdr, (end * 80 // 2880 + 1) * 2880


def open_tile(fs, tileid: int, bands=BANDS) -> Tile:
    files = fs.ls(f"{MER}/{tileid}/VIS/") + fs.ls(f"{MER}/{tileid}/NISP/")
    tile = Tile(tileid)
    for band in bands:
        pat = re.compile(rf"EUC_MER_BGSUB-MOSAIC-{band}_TILE")
        path = next(p for p in files if pat.search(p))
        hdr, off = _read_header(fs, path)
        assert hdr["BITPIX"] == -32 and hdr.get("CD1_2", 0) == 0 and hdr.get("CD2_1", 0) == 0
        tile.bands[band] = Mosaic(path, hdr["NAXIS1"], hdr["NAXIS2"], off,
                                  (hdr["CRVAL1"], hdr["CRVAL2"]), (hdr["CRPIX1"], hdr["CRPIX2"]),
                                  (hdr["CD1_1"], hdr["CD2_2"]),
                                  10 ** ((23.9 - hdr["MAGZERO"]) / 2.5))
    ref = tile.bands["VIS"]
    for b, m in tile.bands.items():   # all MER bands share one pixel grid; check it
        assert (m.nx, m.ny, m.crval, m.crpix, m.cd) == (ref.nx, ref.ny, ref.crval, ref.crpix,
                                                        ref.cd), f"{tileid} {b} grid differs"
    return tile


def cutouts(fs, tile: Tile, ras, decs, sizes_pix, bands=BANDS):
    """Return a list of dicts band -> (s, s) float32 array in uJy, one per galaxy.

    One byte range per galaxy and band: the contiguous span from the cutout's first to its last
    row (full mosaic rows in between, ~77 kB each). Fetching ~12 MB in one request beats
    hundreds of small per-row requests by a wide margin on S3. All ranges go out concurrently.
    VIS is ADU/s and NISP electrons/s in the files; MAGZERO converts both to uJy.
    Pixels outside the mosaic are NaN.
    """
    xs, ys = tile.world_to_pixel(ras, decs)
    paths, starts, ends, plan = [], [], [], []
    for gi, (x, y, s) in enumerate(zip(xs, ys, sizes_pix)):
        s = int(s)
        x0, y0 = int(round(x)) - s // 2, int(round(y)) - s // 2
        for band in bands:
            m = tile.bands[band]
            xa, xb, ya, yb = max(x0, 0), min(x0 + s, m.nx), max(y0, 0), min(y0 + s, m.ny)
            if xb > xa and yb > ya:
                st = m.offset + (ya * m.nx + xa) * 4
                en = m.offset + ((yb - 1) * m.nx + xb) * 4
                paths.append(m.path); starts.append(st); ends.append(en)
                plan.append((gi, band, xa, xb, ya, yb, x0, y0))
    blobs = fs.cat_ranges(paths, starts, ends) if paths else []
    out = [{b: np.full((int(s), int(s)), np.nan, np.float32) for b in bands} for s in sizes_pix]
    for (gi, band, xa, xb, ya, yb, x0, y0), blob in zip(plan, blobs):
        m = tile.bands[band]
        flat = np.frombuffer(blob, dtype=">f4")
        nrow, w = yb - ya, xb - xa
        # pad the span to whole rows so it reshapes to (nrow, nx) starting at column xa
        pad = np.empty(nrow * m.nx, dtype=">f4")
        pad[:len(flat)] = flat
        rows = pad.reshape(nrow, m.nx)[:, :w]
        out[gi][band][ya - y0:yb - y0, xa - x0:xb - x0] = rows * m.to_ujy
    return out


def download_band(afs, m: Mosaic, dest: str, chunk=64 * 2**20, workers=16):
    """Copy one band's data unit to local disk with parallel ranged reads; return a memmap
    (big-endian float32, raw units). ~1.5 GB per band."""
    nbytes = m.nx * m.ny * 4
    with open(dest, "wb") as f:
        f.truncate(nbytes)
    fd = os.open(dest, os.O_WRONLY)

    def get(start):
        n = min(chunk, nbytes - start)
        with afs.open_input_file(m.path) as src:
            os.pwrite(fd, src.read_at(n, m.offset + start), start)

    try:
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(get, range(0, nbytes, chunk)))
    finally:
        os.close(fd)
    return np.memmap(dest, dtype=">f4", mode="r", shape=(m.ny, m.nx))


def cutouts_local(tile: Tile, arrays: dict, ras, decs, sizes_pix, bands=BANDS):
    """Same output as `cutouts`, but from whole-tile arrays already on local disk."""
    xs, ys = tile.world_to_pixel(ras, decs)
    out = []
    for x, y, s in zip(xs, ys, sizes_pix):
        s = int(s)
        x0, y0 = int(round(x)) - s // 2, int(round(y)) - s // 2
        d = {}
        for band in bands:
            arr, m = arrays[band], tile.bands[band]
            o = np.full((s, s), np.nan, np.float32)
            xa, xb, ya, yb = max(x0, 0), min(x0 + s, m.nx), max(y0, 0), min(y0 + s, m.ny)
            if xb > xa and yb > ya:
                o[ya - y0:yb - y0, xa - x0:xb - x0] = arr[ya:yb, xa:xb] * m.to_ujy
            d[band] = o
        out.append(d)
    return out


def cutout_size_pix(semimajor_axis_pix, lo_arcsec=12.0, hi_arcsec=40.0, k=8.0):
    """Square cutout side: k x semi-major axis, clipped to [lo, hi] arcsec, even pixel count."""
    s = np.clip(k * np.asarray(semimajor_axis_pix, float) * PIX_ARCSEC, lo_arcsec, hi_arcsec)
    return (np.round(s / PIX_ARCSEC / 2) * 2).astype(int)


# --------------------------------------------------------------------------------------------
# Colour images
# --------------------------------------------------------------------------------------------

# Colour balance in uJy/pixel units (H and Y are scaled down so normal galaxies look
# white-gold rather than red). Change to taste; keep them fixed across a run.
BALANCE = {"VIS": 1.0, "NIR-Y": 0.55, "NIR-H": 0.40}


def colour_image(cut: dict, size=224, soft=0.0025, top=0.8, sat=1.4, smooth=1.5):
    """Euclid colour composite -> PIL RGB image (size x size).

    Brightness comes from VIS alone (0.1" sharp, asinh stretch: `soft` is the uJy/pix level where
    the stretch turns from linear to log, `top` the level that maps to white). Colour comes from
    the smoothed VIS / Y / H ratios, faded to grey where the signal is too low to trust, so NISP
    noise never shows up as coloured speckle. The same parameters for every galaxy keep colours
    comparable across the whole gallery.

    Orientation: North up, East left (MER tiles have RA increasing to -x and Dec to +y, so the
    rows are flipped to put North at the top of the image).
    """
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    cut = {k: np.flipud(v) for k, v in cut.items()}              # North up
    vis = np.nan_to_num(cut["VIS"])
    lum = np.clip(np.arcsinh(vis / soft) / np.arcsinh(top / soft), 0, 1)
    sm = {k: gaussian_filter(np.nan_to_num(v) * BALANCE[k], smooth) for k, v in cut.items()}
    b, g, r = sm["VIS"], sm["NIR-Y"], sm["NIR-H"]
    g = np.minimum(g, np.maximum(r, b))       # no green excess in real SEDs: removes NISP blips
    i = (r + g + b) / 3
    noise = 1.4826 * np.median(np.abs(i - np.median(i))) + 1e-9
    w = np.clip((i / noise - 3) / 12, 0, 1)                       # 0 below 3 sigma, 1 above 15
    with np.errstate(divide="ignore", invalid="ignore"):
        chroma = np.stack([r, g, b], -1) / np.where(i > 0, i, np.inf)[..., None]
    chroma = np.clip(1 + sat * (np.nan_to_num(chroma, nan=1.0) - 1), 0, 3)
    chroma = 1 + w[..., None] * (chroma - 1)
    rgb = lum[..., None] * chroma
    rgb = rgb / np.maximum(1, rgb.max(-1, keepdims=True))         # keep hue in bright cores
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    if img.size != (size, size):
        img = img.resize((size, size), Image.LANCZOS)
    return img


def png_bytes(img) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def jpeg_bytes(img, quality=88) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality)
    return buf.getvalue()


# --------------------------------------------------------------------------------------------
# One tile end to end
# --------------------------------------------------------------------------------------------

def process_tile(fs, tileid, gals, afs=None, mode="auto", bulk_min=80, tmp_dir="/tmp/euclid",
                 batch=24, size=224):
    """Cut out and colour every galaxy of one tile. Returns a DataFrame with an `image` column
    (PNG bytes) next to the catalog columns.

    mode: "ranges" reads only the needed row segments (best for few galaxies per tile);
          "bulk" downloads the three whole bands (~4.4 GB) to tmp_dir, cuts, then deletes them;
          "auto" uses bulk when the tile has at least `bulk_min` galaxies.
    """
    tile = open_tile(fs, int(tileid))
    gals = gals.reset_index(drop=True).copy()
    sizes = cutout_size_pix(gals["semimajor_axis"].values)
    use_bulk = mode == "bulk" or (mode == "auto" and len(gals) >= bulk_min)
    arrays, files = {}, []
    if use_bulk:
        if afs is None:
            afs = arrow_fs_anon()
        os.makedirs(tmp_dir, exist_ok=True)
        for band, m in tile.bands.items():
            files.append(f"{tmp_dir}/{tileid}_{band}.raw")
            arrays[band] = download_band(afs, m, files[-1])
    imgs = []
    try:
        for k in range(0, len(gals), batch):
            sl = slice(k, k + batch)
            ra, dec = gals["ra"].values[sl], gals["dec"].values[sl]
            cuts = (cutouts_local(tile, arrays, ra, dec, sizes[sl]) if use_bulk
                    else cutouts(fs, tile, ra, dec, sizes[sl]))
            for c in cuts:
                v = c["VIS"]                       # NaN = off the tile; exact 0 = masked
                nan_frac = float((np.isnan(v) | (v == 0)).mean())
                imgs.append((png_bytes(colour_image(c, size=size)), nan_frac))
    finally:
        arrays.clear()
        for f in files:
            if os.path.exists(f):
                os.remove(f)
    gals["cutout_arcsec"] = sizes * PIX_ARCSEC
    gals["image"] = [p for p, _ in imgs]
    gals["edge_nan_frac"] = [n for _, n in imgs]
    return gals


def process_tiles_parallel(fs, groups, out_dir, workers=4, **kw):
    """groups: iterable of (tileid, DataFrame). Writes one Parquet shard per tile into out_dir,
    skipping tiles already written (so a Colab disconnect only loses tiles in flight)."""
    os.makedirs(out_dir, exist_ok=True)
    todo = [(t, g) for t, g in groups if not os.path.exists(f"{out_dir}/tile={t}.parquet")]

    def run(item):
        t, g = item
        try:
            df = process_tile(fs, t, g, **kw)
            tmp = f"{out_dir}/tile={t}.parquet.tmp"
            df.to_parquet(tmp, index=False)
            os.replace(tmp, f"{out_dir}/tile={t}.parquet")
            return t, len(df), None
        except Exception as e:  # noqa: BLE001 - keep the batch going, report at the end
            return t, 0, repr(e)

    with ThreadPoolExecutor(workers) as ex:
        yield from ex.map(run, todo)
