"""Is there a star at a given place on a scanned Harvard photograph, where exactly, and how bright?

The program fetches one cut-out of a photograph (20 x 20 arcminutes) from the Harvard archive DASCH, data release 7, and the Gaia
stars around the place from VizieR. It ties the photograph to the Gaia stars, adds up the light in a small circle at the place, and
compares it with the light of stars of known brightness on the same photograph.

  python3 measure_plate.py RA DEC PLATE YEAR [SOLUTION]

RA and DEC in degrees (J2000), PLATE as in the tables (a25115), YEAR of the photograph with a decimal (1945.7), SOLUTION is mostly 0.
Example, the brightest of the eleven novae:  python3 measure_plate.py 81.637095 -65.723399 a25115 1945.71

It needs Python 3.8 or later with numpy, scipy and astropy, the program curl, and a network connection. Downloads are kept in the
folder "downloads".
This is program 2 of the note: right within about 0.1 magnitudes where the strength is 10 or more, but up to 0.9 magnitudes too
bright near the limit of a photograph. Images brighter than all comparison stars give a lower limit of the brightness.

Danielius Stasiulis with Claude (Anthropic), December 2026.
"""
import base64, json, os, re, subprocess, sys, time, urllib.parse, warnings
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage as ndi

warnings.filterwarnings("ignore")
API = "https://api.starglass.cfa.harvard.edu/public/dasch/dr7/cutout"
VIZIER = ["https://vizier.cfa.harvard.edu", "https://vizier.cds.unistra.fr", "https://vizier.idia.ac.za"]      # mirrors, asked in turn
PIXEL = 1.44                                                   # arcseconds


def curl(*what):
    """One request with curl, the way the archive's own guide shows it."""
    return subprocess.run(["curl", "-sS", "-m", "300", *what], check=True, capture_output=True).stdout


def fetch_plate(ra, dec, plate, solution, folder="downloads"):
    """One cut-out as a FITS file; stars are bright, x runs to the west, y to the north."""
    path = f"{folder}/{plate}_{solution}_{ra:.5f}_{dec:+.5f}.fits.gz"
    if not os.path.exists(path):
        os.makedirs(folder, exist_ok=True)
        series, number = re.match(r"([a-z]+)(\d+)", plate).groups()
        body = {"plate_id": f"{series}{int(number):05d}", "solution_number": solution, "center_ra_deg": ra, "center_dec_deg": dec}
        answer = json.loads(curl("-X", "POST", API, "-H", "Content-Type: application/json", "-d", json.dumps(body)))
        if not isinstance(answer, str):
            sys.exit(f"the archive has no such cut-out: {str(answer)[:200]}")
        data = base64.b64decode(answer)
        with open(path, "wb") as f:
            f.write(data)
    return path


def gaia_stars(ra, dec, folder="downloads"):
    """Gaia DR3 stars around the place: position, proper motion and blue magnitude (Johnson B from the Gaia colours)."""
    path = f"{folder}/gaia_{ra:.5f}_{dec:+.5f}.tsv"
    if not os.path.exists(path):
        os.makedirs(folder, exist_ok=True)
        q = {"-source": "I/355/gaiadr3", "-c": f"{ra:.6f} {dec:+.6f}", "-c.bm": "12.5x12.5", "Gmag": "<18.6", "-out.max": "300000",
             "-out": "RA_ICRS,DE_ICRS,Gmag,BPmag,RPmag,pmRA,pmDE"}
        for attempt in range(6):
            data = curl(VIZIER[attempt % 3] + "/viz-bin/asu-tsv?" + urllib.parse.urlencode(q))
            if b"#Name: I/355/gaiadr3" in data:                                 # without this line the server had no access to its list
                break
            time.sleep(5)
        else:
            sys.exit("VizieR did not answer with the Gaia list; try again later")
        with open(path, "wb") as f:
            f.write(data)
    rows = []
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        try:
            rows.append([float(x) if x.strip() else np.nan for x in line.rstrip("\n").split("\t")[:7]])
        except ValueError:
            continue
    r, d, G, bp, rp, pr, pd = np.array(rows).T
    x = bp - rp
    B = G - (0.01448 - 0.6874 * x - 0.3604 * x**2 + 0.06718 * x**3 - 0.006061 * x**4)      # Riello et al. 2021
    return dict(ra=r, dec=d, G=G, B=B, pmra=np.nan_to_num(pr), pmdec=np.nan_to_num(pd))


def read_picture(path):
    """Picture without its sky background, and the noise of one pixel."""
    h = fits.open(path)[0]
    d, w = h.data.astype(float), WCS(h.header)
    bad = (d <= 0) | ~np.isfinite(d)
    d[bad] = np.nanmedian(d[~bad])
    ny, nx = d.shape
    b = 48
    gy, gx = np.arange(b // 2, ny, b), np.arange(b // 2, nx, b)
    m = np.array([[np.median(d[max(0, y - b // 2):y + b // 2, max(0, x - b // 2):x + b // 2]) for x in gx] for y in gy])
    yy, xx = np.mgrid[0:ny, 0:nx]
    sky = ndi.map_coordinates(ndi.median_filter(m, 3), [(yy - gy[0]) / b, (xx - gx[0]) / b], order=1, mode="nearest")
    s = d - sky
    return s, w, 1.4826 * np.median(np.abs(s - np.median(s)))


def spots(s):
    """Every star-like spot of the picture, strongest first."""
    f = ndi.gaussian_filter(s, 1.5)
    r = 1.4826 * np.median(np.abs(f - np.median(f)))
    y, x = np.where((f == ndi.maximum_filter(f, 7)) & (f > 5 * r))
    k = (x > 4) & (y > 4) & (x < s.shape[1] - 5) & (y < s.shape[0] - 5)
    x, y = x[k], y[k]
    o = np.argsort(-f[y, x])
    return x[o].astype(float), y[o].astype(float)


def centre(s, x, y, r=4.0, sig=2.0):
    """Centre of the light near x, y (weighted with a bell curve)."""
    x0, y0 = x, y
    R = int(np.ceil(r)) + 1
    for _ in range(8):
        ix, iy = int(round(x)), int(round(y))
        if ix - R < 0 or iy - R < 0 or ix + R >= s.shape[1] or iy + R >= s.shape[0]:
            return np.nan, np.nan
        yy, xx = np.mgrid[iy - R:iy + R + 1, ix - R:ix + R + 1]
        w = np.exp(-((xx - x)**2 + (yy - y)**2) / (2 * sig**2)) * np.clip(s[iy - R:iy + R + 1, ix - R:ix + R + 1], 0, None)
        if w.sum() <= 0:
            return np.nan, np.nan
        nx, ny = (w * xx).sum() / w.sum(), (w * yy).sum() / w.sum()
        nx = x + 2 * (nx - x) if abs(nx - x) < 1 else nx
        ny = y + 2 * (ny - y) if abs(ny - y) < 1 else ny
        step = np.hypot(nx - x, ny - y)
        x, y = nx, ny
        if step < 0.01:
            break
        if np.hypot(x - x0, y - y0) > 5:
            return np.nan, np.nan
    return x, y


def tie(s, w, g, year, far=90):
    """The archive's sky positions can be off by up to 90 pixels: find the shift from the brightest stars, then a linear correction."""
    dt = year - 2016.0
    ra = g["ra"] + g["pmra"] * dt / 3.6e6 / np.cos(np.radians(g["dec"]))
    px, py = w.all_world2pix(ra, g["dec"] + g["pmdec"] * dt / 3.6e6, 0)
    x, y = spots(s)
    B, (ny, nx) = g["B"], s.shape
    best = None
    for n, faint in ((60, 13.5), (120, 14.5), (250, 15.5), (400, 16.3)):
        k = np.where(np.isfinite(B) & (B < faint) & (px > -far) & (py > -far) & (px < nx + far) & (py < ny + far))[0]
        k = k[np.argsort(B[k])][:n]
        q = min(n, len(x))
        if q < 4 or len(k) < 4:
            continue
        dx, dy = (x[:q, None] - px[k][None]).ravel(), (y[:q, None] - py[k][None]).ravel()
        near = (abs(dx) < far) & (abs(dy) < far)
        H, ex, ey = np.histogram2d(dx[near], dy[near], bins=[np.arange(-far, far + 1, 2)] * 2)
        H = ndi.uniform_filter(H, 3) * 9
        i = np.unravel_index(H.argmax(), H.shape)
        z = (H.max() - H.mean()) / max(H.std(), 1e-9)
        if best is None or z > best[0]:
            best = (z, ex[i[0]] + 1, ey[i[1]] + 1)
    if best is None:
        return None
    cx, cy = nx / 2, ny / 2
    A = np.array([[best[1], 0, 0], [best[2], 0, 0]], float)
    sel = np.where(np.isfinite(B) & (B < 16.5) & (px > -20) & (py > -20) & (px < nx + 20) & (py < ny + 20))[0]
    X = np.c_[np.ones(len(sel)), (px[sel] - cx) / 400, (py[sel] - cy) / 400]
    tol, matched = 5.0, None
    for _ in range(8):
        d = np.hypot(x[:, None] - (px[sel] + X @ A[0])[None], y[:, None] - (py[sel] + X @ A[1])[None])
        j = d.argmin(0)
        u = {}
        for t in np.where(d[j, np.arange(len(sel))] < tol)[0]:                  # one star for one spot
            if j[t] not in u or B[sel[t]] < B[sel[u[j[t]]]]:
                u[j[t]] = t
        o = np.array(sorted(u.values()), int)
        if len(o) < 6:
            return None
        rx, ry, k = x[j[o]] - px[sel[o]], y[j[o]] - py[sel[o]], np.ones(len(o), bool)
        for _ in range(5):
            sx = np.linalg.lstsq(X[o][k], rx[k], rcond=None)[0]
            sy = np.linalg.lstsq(X[o][k], ry[k], rcond=None)[0]
            res = np.hypot(rx - X[o] @ sx, ry - X[o] @ sy)
            sg = 1.4826 * np.median(res[k]) / 1.177 + 0.05
            k = res < 3 * sg
            if k.sum() < 6:
                return None
        A, tol, matched = np.array([sx, sy]), max(2.0, min(tol, 4 * sg)), sel[o[k]]

    def move(a, b):
        v = np.array([1, (a - cx) / 400, (b - cy) / 400])
        return a + v @ A[0], b + v @ A[1]
    return dict(px=px, py=py, move=move, stars=matched)


def light(s, x, y, r):
    """Sum of the light in a circle of radius r."""
    ix, iy, R = int(round(x)), int(round(y)), int(r + 1.5)
    y0, y1, x0, x1 = max(0, iy - R), min(s.shape[0], iy + R + 1), max(0, ix - R), min(s.shape[1], ix + R + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    return (np.clip(r + 0.5 - np.hypot(xx - x, yy - y), 0, 1) * s[y0:y1, x0:x1]).sum()


def width(s, x, y, R=9):
    """Width of a star image at half its height, in pixels."""
    ix, iy = int(round(x)), int(round(y))
    if ix - R < 0 or iy - R < 0 or ix + R >= s.shape[1] or iy + R >= s.shape[0]:
        return np.nan
    c = s[iy - R:iy + R + 1, ix - R:ix + R + 1]
    peak = ndi.gaussian_filter(c, 0.8)[R - 2:R + 3, R - 2:R + 3].max()
    lab, _ = ndi.label(c > max(0.5 * peak, 0))
    l = lab[R, R] or lab[R - 1:R + 2, R - 1:R + 2].max()
    return 2 * np.sqrt((lab == l).sum() / np.pi) if l else np.nan


def measure(ra, dec, plate, year, solution=0, folder="downloads"):
    s, w, rms = read_picture(fetch_plate(ra, dec, plate, solution, folder))
    g = gaia_stars(ra, dec, folder)
    t = tie(s, w, g, year)
    if t is None:
        return dict(plate=plate, problem="the picture cannot be tied to the Gaia stars")
    px, py = t["px"], t["py"]
    tx, ty = (float(v) for v in w.all_world2pix(ra, dec, 0))
    qx, qy = t["move"](tx, ty)                                                  # where the star must be on this picture
    P = [(i, *centre(s, *t["move"](px[i], py[i]))) for i in t["stars"]]
    P = np.array([p for p in P if np.isfinite(p[1])])
    n = P[:, 0].astype(int)
    fw = np.nanmedian([width(s, p[1], p[2]) for p in P])
    r = max(3.0, min(9.0, 1.1 * fw))
    seen = np.where(g["G"] < 18.5)[0]
    alone = np.array([not np.any(g["B"][seen[(np.hypot(px[seen] - px[i], py[seen] - py[i]) < r + 0.8 * fw + 1) & (seen != i)]] < g["B"][i] + 2) for i in n])
    rng = np.random.default_rng(1)
    xs, ys = rng.uniform(20, s.shape[1] - 20, 1500), rng.uniform(20, s.shape[0] - 20, 1500)
    empty = np.array([light(s, a, b, r) for a, b in zip(xs, ys)])
    zero = np.median(empty)
    noise = zero - np.percentile(empty, 16)
    x, y = centre(s, qx, qy)
    found = np.isfinite(x) and np.hypot(x - qx, y - qy) <= 4
    if not found:
        x, y = qx, qy
    flux = light(s, x, y, r) - zero
    F, B = np.array([light(s, p[1], p[2], r) for p in P]) - zero, g["B"][n]
    k = alone & (F > 3 * noise) & np.isfinite(B)
    out = dict(plate=plate, strength=float(flux / noise), stars_used=int(k.sum()))
    if k.sum() >= 5:
        L, BB = np.log10(F[k]), B[k]

        def blue(v):
            """Blue magnitude of a light sum: smooth curve through the neighbour stars, those of similar brightness count most."""
            x0 = np.log10(max(v, 1e-3))
            wd = max(0.25, np.sort(abs(L - x0))[min(len(L) - 1, 24)])
            ww = np.exp(-0.5 * ((L - x0) / wd)**2) + 1e-3
            kk = np.ones(len(L), bool)
            for _ in range(6):
                p = np.polyfit(L[kk] - x0, BB[kk], 1 if len(L) < 15 else 2, w=np.sqrt(ww[kk]))
                rs = BB - np.polyval(p, L - x0)
                sc = 1.4826 * np.median(abs(rs[kk]))
                kk = abs(rs) < 3 * max(sc, 0.1)
                if kk.sum() < 5:
                    break
            near = kk & (abs(L - x0) < 1.5 * wd)
            sc = np.sqrt(np.average(rs[near]**2)) if near.sum() > 3 else sc
            return float(np.polyval(p, 0)), float(sc), bool(x0 > L.max() + 0.05)
        if flux > 3 * noise:
            out["B"], out["B_error"], out["brighter_than_all_comparison_stars"] = blue(flux)
        out["limit"] = blue(5 * noise)[0]
    if found and flux > 3 * noise:                                              # place on the sky from the nearest neighbours
        d = np.hypot(P[:, 1] - qx, P[:, 2] - qy)
        o = np.where(alone & (F > 6 * noise) & (d > 4))[0]
        o = o[np.argsort(d[o])][:40]
        if len(o) >= 10:
            M = np.c_[np.ones(len(o)), (px[n[o]] - tx) / 400, (py[n[o]] - ty) / 400]
            ex, ey, kk = P[o, 1] - px[n[o]], P[o, 2] - py[n[o]], np.ones(len(o), bool)
            for _ in range(6):
                a = np.linalg.lstsq(M[kk], ex[kk], rcond=None)[0]
                b = np.linalg.lstsq(M[kk], ey[kk], rcond=None)[0]
                rs = np.hypot(ex - M @ a, ey - M @ b)
                nk = rs < 3 * (1.4826 * np.median(rs[kk]) / 1.177 + 0.02)
                if nk.sum() < 8 or (nk == kk).all():
                    break
                kk = nk
            v = np.array([1, (x - a[0] - tx) / 400, (y - b[0] - ty) / 400])
            r1, d1 = (float(z) for z in w.all_pix2world(x - v @ a, y - v @ b, 0))
            out.update(ra=r1, dec=d1, east=float((r1 - ra) * 3600 * np.cos(np.radians(dec))), north=(d1 - dec) * 3600)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    m = measure(float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 0)
    if "problem" in m:
        sys.exit(m["problem"])
    print(f"{m['plate']}: light at the place {m['strength']:.1f} times the noise")
    if "B" in m:
        print(f"  blue magnitude {m['B']:.2f} +- {m['B_error']:.2f}" + (", or brighter (no comparison star is as bright)" if m["brighter_than_all_comparison_stars"] else ""))
    if "limit" in m:
        print(f"  faintest star the photograph would show here (5 times the noise): {m['limit']:.1f}")
    if "ra" in m:
        print(f"  place {m['ra']:.6f} {m['dec']:+.6f}: {m['east']:+.2f} arcseconds east, {m['north']:+.2f} north of the place given")
