"""Rebuild the four image tables used by measure.py from public archive frames.

Run:  uv run --with astropy --with numpy --with scipy --with photutils python build.py --work WORKDIR [--fetch]

Steps
  1. Fetch the frames in inputs.csv (VLT/ISAAC from ESO, CTIO 4 m/NEWFIRM from NOIRLab) and verify MD5 checksums.
  2. Stack the ISAAC Ks frames of 2004-01-13 and 2013-01-02. Sky comes from the dithered frames.
  3. Calibrate the raw NEWFIRM J frames with darks and lamp-on minus lamp-off dome flats. The Ks and 2.168 um
     frames are the observatory pipeline's sky-subtracted products.
  4. Register every frame to reference stars and resample to a 0.2 arcsec grid centred on the target (east right, north up).
  5. Combine and write ks2004.csv, ks2013.csv, ks2011.csv and j2011.csv.
"""
import argparse, csv, hashlib, os, subprocess, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
from pathlib import Path
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
from photutils.detection import DAOStarFinder
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter, zoom
from scipy.spatial import cKDTree

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
TARGET = SkyCoord(169.553735, -32.828286, unit="deg")
PX, HALF = 0.2, 300                    # output grid, arcsec per pixel and half size in pixels
IPX = 0.148                            # ISAAC pixel scale
yy, xx = np.mgrid[:601, :601]
R = np.hypot(xx - HALF, yy - HALF) * PX
mad = lambda a: 1.4826 * np.nanmedian(abs(a - np.nanmedian(a)))


def offsets(s):
    a, b = TARGET.spherical_offsets_to(SkyCoord(s.ra.deg, s.dec.deg, unit="deg"))
    return np.c_[a.arcsec, b.arcsec]


def fetch(row, raw):
    p = raw / row["file"]
    if not p.exists():
        tmp = p.with_suffix(".part")
        subprocess.run(["curl", "-s", "-f", "-L", "-m", "300", "-o", str(tmp), row["url"]], check=True)
        if row["group"].startswith("isaac"):      # ESO serves Unix-compressed files
            tmp.write_bytes(subprocess.run(["gzip", "-dc"], stdin=open(tmp, "rb"), capture_output=True, check=True).stdout)
        tmp.rename(p)
    if hashlib.md5(p.read_bytes()).hexdigest() != row["md5"]:
        raise SystemExit(f"checksum mismatch: {p.name}")


def match(p, q, ref, tols, nmin):
    """Refine an affine map from sky offsets to pixels by repeated nearest-neighbour matching."""
    tree = cKDTree(ref)
    for tol in tols:
        d, i = tree.query(q)
        m = d < tol
        if m.sum() < nmin:
            return None, 0, 0.0
        A = np.linalg.lstsq(np.c_[np.ones(m.sum()), ref[i[m]]], p[m], rcond=None)[0]
        q = (p - A[0]) @ np.linalg.inv(A[1:])
    return A, int(m.sum()), float(np.sqrt(np.mean(d[m] ** 2)))


def peak_shift(ref, q, rad, nbin, smooth):
    D = (ref[None] - q[:, None]).reshape(-1, 2)
    D = D[np.max(abs(D), 1) < rad]
    h, xe, ye = np.histogram2d(*D.T, bins=nbin, range=[[-rad, rad]] * 2)
    k = np.unravel_index(gaussian_filter(h, smooth).argmax(), h.shape)
    return np.array([(xe[k[0]] + xe[k[0] + 1]) / 2, (ye[k[1]] + ye[k[1] + 1]) / 2])


def isaac_stack(files, ref):
    D = [(fits.getheader(f), fits.getdata(f).astype(float)) for f in files]
    sky = np.median([d / np.median(d) for _, d in D], 0)
    out = []
    for H, d in D:
        im = (d / np.median(d) / sky - 1) * np.median(d)
        im -= np.median(im, 1)[:, None]
        im[~np.isfinite(im)] = 0
        z = im - median_filter(im[::4, ::4], 15).repeat(4, 0).repeat(4, 1)
        t = DAOStarFinder(threshold=4 * mad(z), fwhm=3.2)(gaussian_filter(z, 0.8))
        t.sort("flux"); t.reverse(); t = t[:250]
        p = np.c_[t["xcentroid"], t["ycentroid"]]
        q = (p - 512) * [IPX, -IPX] + offsets(SkyCoord(H["RA"], H["DEC"], unit="deg"))[0]
        A, n, rms = match(p, q + peak_shift(ref, q, 20, 100, 0.7), ref, (0.8, 0.5, 0.3, 0.2, 0.2), 8)
        if A is None or not (15 < A[0][0] < 1008 and 15 < A[0][1] < 1008):
            continue
        g = np.arange(-500, 501) * IPX
        E, N = np.meshgrid(g, g)
        X, Y = A[0][0] + A[1][0] * E + A[2][0] * N, A[0][1] + A[1][1] * E + A[2][1] * N
        o = map_coordinates(z, [Y, X], order=3, cval=np.nan)
        o[(X < 12) | (X > 1011) | (Y < 12) | (Y > 1011)] = np.nan
        out.append(o / H["HIERARCH ESO DET DIT"])
    S = np.array(out)
    S[abs(S - np.nanmedian(S, 0)) > 4 * (1.4826 * np.nanmedian(abs(S - np.nanmedian(S, 0)), 0) + 1e-9)] = np.nan
    print("ISAAC frames stacked:", len(S))
    return np.nanmean(S, 0)


def isaac_stars(stack, n=900):
    z = gaussian_filter(np.nan_to_num(stack), 0.8)
    t = DAOStarFinder(threshold=6 * mad(z), fwhm=3.0)(z)
    t.sort("flux"); t.reverse(); t = t[:n]
    return np.c_[(t["xcentroid"] - 500) * IPX, (t["ycentroid"] - 500) * IPX]


def to_grid(stack):
    g = (np.arange(601) - HALF) * PX / IPX + 500
    Y, X = np.meshgrid(g, g, indexing="ij")
    return map_coordinates(gaussian_filter(np.nan_to_num(stack), 0.7), [Y, X], order=3) * (PX / IPX) ** 2


def j_calibration(flats, darks):
    level = {f: float(np.median(fits.open(f)[1].data[300:-300, 300:-300])) for f in flats}
    mid = (max(level.values()) + min(level.values())) / 2
    med = lambda L, i: np.median(np.array([fits.open(f)[i].data.astype("f4") for f in L]), 0)
    cal = {}
    for i in (1, 2, 3, 4):
        F = med([f for f in flats if level[f] > mid], i) - med([f for f in flats if level[f] <= mid], i)
        F /= np.median(F[200:-200, 200:-200])
        F[(F < 0.5) | (F > 1.6) | ~np.isfinite(F)] = np.nan
        cal[i] = (med(darks, i), F)
    return cal


def register(f, ref, cal, search, smooth, nsig, fwhm):
    """Return (image on the target grid per second of exposure, log line) for one NEWFIRM frame."""
    H = fits.open(f)
    for k, e in enumerate(H):
        if e.data is None or e.data.ndim != 2 or "CRVAL1" not in e.header:
            continue
        h = e.header
        w = WCS(naxis=2)
        w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        w.wcs.crval = [h["CRVAL1"], h["CRVAL2"]]
        w.wcs.crpix = [h["CRPIX1"], h["CRPIX2"]]
        w.wcs.cd = [[h["CD1_1"], h["CD1_2"]], [h["CD2_1"], h["CD2_2"]]]
        px = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
        x0, y0 = [float(v) for v in w.world_to_pixel(TARGET)]
        ny, nx = e.data.shape
        m, r = 70 / px, int(150 / px)
        if not (-m < x0 < nx + m and -m < y0 < ny + m):
            continue
        full = e.data.astype("f4")
        if cal:
            dark, flat = cal[k]
            full = (full - dark) / flat
            full[full < np.nanmedian(full) - 10 * mad(full)] = np.nan
        x1, x2, y1, y2 = max(0, int(x0) - r), min(nx, int(x0) + r), max(0, int(y0) - r), min(ny, int(y0) + r)
        d = full[y1:y2, x1:x2].astype(float)
        if min(d.shape) < 60:
            continue
        bad = ~np.isfinite(d)
        d[bad] = np.nanmedian(d)
        st = max(1, int(round(1 / px)))
        bg = median_filter(d[::st, ::st], 11)
        z = d - zoom(bg, (d.shape[0] / bg.shape[0], d.shape[1] / bg.shape[1]), order=1)
        zs = gaussian_filter(z, smooth / px)
        t = DAOStarFinder(threshold=nsig * mad(zs if cal else z), fwhm=fwhm / px)(zs)
        if t is None or len(t) < 10:
            continue
        t.sort("flux"); t.reverse(); t = t[:350]
        p = np.c_[t["xcentroid"], t["ycentroid"]]
        q = offsets(w.pixel_to_world(p[:, 0] + x1, p[:, 1] + y1))
        A, n, rms = match(p, q + peak_shift(ref, q, search, 4 * search, 0.8), ref, (1.0, 0.7, 0.45, 0.3, 0.3), 9)
        if A is None or not (3 / px < A[0][0] < d.shape[1] - 3 / px and 3 / px < A[0][1] < d.shape[0] - 3 / px):
            continue
        E, N = (xx - HALF) * PX, (yy - HALF) * PX
        X, Y = A[0][0] + A[1][0] * E + A[2][0] * N, A[0][1] + A[1][1] * E + A[2][1] * N
        o = map_coordinates(z, [Y, X], order=3, cval=np.nan)
        o[map_coordinates(bad.astype(float), [Y, X], order=1, cval=1) > 0.05] = np.nan
        o[(X < 2) | (X > d.shape[1] - 3) | (Y < 2) | (Y > d.shape[0] - 3)] = np.nan
        return o.astype("f4") / float(H[0].header["EXPTIME"]), (f.name, k, n, round(rms, 3))
    return None, (f.name, "", 0, "")


def flatten(z):
    b = median_filter(np.nan_to_num(z)[::5, ::5], 11)
    return z - zoom(b, 601 / b.shape[0], order=1)[:601, :601]


def bright_scale(a, b):
    """Scale of b that matches the bright structure in a."""
    g = np.isfinite(a) & np.isfinite(b) & (R < 45)
    x, y = gaussian_filter(np.nan_to_num(b), 2.0)[g], gaussian_filter(np.nan_to_num(a), 2.0)[g]
    t = y > np.percentile(y, 90)
    return np.sum(x[t] * y[t]) / np.sum(x[t] ** 2)


def combine(I):
    ref = np.nanmedian(I, 0)
    J = np.array([q * bright_scale(ref, q) for q in I])
    m = np.nanmedian(J, 0)
    J[abs(J - m) > 4 * (1.4826 * np.nanmedian(abs(J - m), 0) + 1e-12)] = np.nan
    return flatten(np.nanmean(J, 0))


def write(name, z, half=120):
    c = z[HALF - half:HALF + half + 1, HALF - half:HALF + half + 1]
    s = 2000 / np.nanpercentile(abs(c), 99.9)
    with open(name, "w") as f:
        for row in c * s:
            f.write(",".join("" if not np.isfinite(v) else str(int(round(v))) for v in row) + "\n")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--work", required=True)
    a.add_argument("--fetch", action="store_true")
    a.add_argument("--jobs", type=int, default=6)
    a = a.parse_args()
    raw = Path(a.work) / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(HERE / "inputs.csv")))
    if a.fetch:
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(partial(fetch, raw=raw), rows))
    G = {}
    for r in rows:
        G.setdefault(r["group"], []).append(raw / r["file"])
    load = lambda n: np.loadtxt(HERE / n, delimiter=",", skiprows=1)
    s13 = isaac_stack(G["isaac_2013"], load("stars_hubble.csv"))
    s04 = isaac_stack(G["isaac_2004"], isaac_stars(s13))
    vhs = load("stars_vhs.csv")
    cal = j_calibration(G["newfirm_flat"], G["newfirm_dark"])
    I, log = {}, []
    with ProcessPoolExecutor(a.jobs) as ex:
        for g, c, args in (("newfirm_ks", None, (25, 0.3, 4.0, 0.8)), ("newfirm_2168", None, (25, 0.3, 4.0, 0.8)),
                           ("newfirm_j", cal, (70, 0.4, 3.5, 1.2))):
            res = list(ex.map(partial(register, ref=vhs, cal=c, search=args[0], smooth=args[1], nsig=args[2], fwhm=args[3]), G[g]))
            I[g] = np.array([o for o, _ in res if o is not None], float)
            log += [(g, *l, "yes" if o is not None else "no") for o, l in res]
            print(g, "frames used:", len(I[g]), "of", len(G[g]))
    ks, nb = combine(I["newfirm_ks"]), combine(I["newfirm_2168"])
    nb = nb * bright_scale(ks, nb)
    wk, wn = [1 / (1.4826 * np.nanmedian(abs(q[R < 20]))) ** 2 for q in (ks, nb)]
    out = Path(a.work)
    write(out / "ks2011.csv", (ks * wk + nb * wn) / (wk + wn))
    write(out / "j2011.csv", combine(I["newfirm_j"]))
    t04, t13 = flatten(to_grid(s04)), flatten(to_grid(s13))
    s = 2000 / np.nanpercentile(abs(t13[HALF - 120:HALF + 121, HALF - 120:HALF + 121]), 99.9)
    for n, t in (("ks2004.csv", t04), ("ks2013.csv", t13)):       # one common scale keeps 2004 and 2013 comparable
        np.savetxt(out / n, np.rint(10 * s * t[HALF - 120:HALF + 121, HALF - 120:HALF + 121]).astype(int), fmt="%d", delimiter=",")
    with open(out / "frames.csv", "w") as f:
        f.write("group,file,detector,stars_matched,rms_arcsec,used\n")
        f.writelines(",".join(map(str, l)) + "\n" for l in log)


if __name__ == "__main__":
    main()
