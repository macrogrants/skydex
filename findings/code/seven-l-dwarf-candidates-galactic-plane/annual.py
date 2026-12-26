#!/usr/bin/env python3
"""Yearly unWISE image slices around one position, for confirming a candidate's motion.
The cumulative full-depth coadds neo1 ... neo11 are fetched as small cutouts (unwise.me cutout service, image + inverse variance)
and differenced with their inverse-variance weights:  slice_k = (V_k I_k - V_{k-1} I_{k-1}) / (V_k - V_{k-1}).
Slice 0 is neo1 (2010-2011 and 2014, mean about 2012.4); slices 1..8 are the single years 2015 ... 2022;
slice 9 is 2023 + 2024 together (neo10 is not served)."""
import io, gzip, tarfile, time, requests, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
S = requests.Session()
VERS = [f"neo{k}" for k in range(1, 10)] + ["neo11"]     # neo10 is not on unwise.me
YEARS = [2012.4] + [2013.42 + k for k in range(2, 10)] + [2023.92]

def cut(ver, ra, dec, size=41, bands="12", tries=6):
    err = None
    for i in range(tries):
        try:
            r = S.get(f"https://unwise.me/cutout_fits?version={ver}&ra={ra:.6f}&dec={dec:.6f}&size={size}&bands={bands}&file_img_m=on&file_invvar_m=on", timeout=(8, 90))
            if r.status_code == 200:
                t = tarfile.open(fileobj=io.BytesIO(r.content)); o = {}
                for m in t.getmembers():
                    if not m.isfile(): continue
                    raw = t.extractfile(m).read(); n = m.name.split("/")[-1]
                    if n.endswith(".gz"): raw = gzip.decompress(raw)
                    h = fits.open(io.BytesIO(raw))[0]
                    b = "w1" if "-w1-" in n else "w2"; k = "inv" if "invvar" in n else "img"
                    tile = n.split("-")[1]
                    o.setdefault(tile, {})[(b, k)] = (h.data.astype(float), h.header)
                return o
            err = r.status_code
        except Exception as e: err = repr(e)[:100]
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"cutout {ver}: {err}")

FULL = "https://unwise.me/data/{v}/unwise-coadds/fulldepth/{t3}/{t}/unwise-{t}-{b}-{k}"

def hdr_of(url):
    raw = b""; n = 0
    while n < 60000:
        raw += S.get(url, headers={"Range": f"bytes={n}-{n+5759}"}, timeout=(8, 90)).content; n += 5760
        for i in range(0, len(raw), 80):
            if raw[i:i + 8] == b"END     ": return fits.Header.fromstring(raw[:i + 80].decode("ascii")), ((i + 80 + 2879) // 2880) * 2880
    raise RuntimeError("no END card")

def stamp_full(ver, tile, b, xi, yi, size, tries=5):
    """stamp with lower-left pixel (xi, yi) read from the full coadd files (range read of img-m, whole invvar-m.fits.gz).
    Used for neo8-neo10, which the cutout service does not serve; verified identical to the cutout service on neo7."""
    for i in range(tries):
        try:
            u = FULL.format(v=ver, t3=tile[:3], t=tile, b=b, k="img-m.fits"); h, off = hdr_of(u); nx = h["NAXIS1"]
            r = S.get(u, headers={"Range": f"bytes={off+yi*nx*4}-{off+(yi+size)*nx*4-1}"}, timeout=(8, 120)); r.raise_for_status()
            img = np.frombuffer(r.content, dtype=">f4").reshape(size, nx)[:, xi:xi + size].astype(float)
            g = S.get(FULL.format(v=ver, t3=tile[:3], t=tile, b=b, k="invvar-m.fits.gz"), timeout=(8, 180)); g.raise_for_status()
            inv = fits.open(io.BytesIO(gzip.decompress(g.content)))[0].data[yi:yi + size, xi:xi + size].astype(float)
            return img, inv
        except Exception as e: err = e; time.sleep(3 * (i + 1))
    raise RuntimeError(f"stamp_full {ver} {tile} {b}: {err!r}")

def annual(ra, dec, size=41):
    """returns dict band -> (list of 10 slice images, list of 10 slice inverse-variance maps), WCS, tile name"""
    C = {v: cut(v, ra, dec, size) for v in VERS if v not in ("neo8", "neo9")}
    tiles = set(C["neo1"]); [tiles.intersection_update(c) for c in C.values()]
    full = [t for t in sorted(tiles) if all(c[t][("w2", "img")][0].shape == (size, size) for c in C.values())]   # skip tiles that cut the stamp at an edge
    if not full: raise RuntimeError("no tile holds the whole stamp")
    tile = full[0]; out = {}
    hc = C["neo11"][tile][("w2", "img")][1]; hf, _ = hdr_of(FULL.format(v="neo11", t3=tile[:3], t=tile, b="w2", k="img-m.fits"))
    xi = int(round(hf["CRPIX1"] - hc["CRPIX1"])); yi = int(round(hf["CRPIX2"] - hc["CRPIX2"]))
    for v in ("neo8", "neo9"):
        C[v] = {tile: {}}
        for b in ("w1", "w2"):
            img, inv = stamp_full(v, tile, b, xi, yi, size); C[v][tile][(b, "img")] = (img, hc); C[v][tile][(b, "inv")] = (inv, hc)
    C = [C[v] for v in VERS]
    for b in ("w1", "w2"):
        I = [c[tile][(b, "img")][0] for c in C]; V = [c[tile][(b, "inv")][0] for c in C]
        sl = [I[0]]; sv = [V[0]]
        for k in range(1, len(VERS)):
            dv = V[k] - V[k - 1]; ok = dv > 0.2 * np.nanmedian(V[0]) / 4
            sl.append(np.where(ok, (V[k] * I[k] - V[k - 1] * I[k - 1]) / np.where(ok, dv, 1), np.nan)); sv.append(np.where(ok, dv, 0))
        out[b] = (sl, sv)
    out["deep"] = {b: C[-1][tile][(b, "img")][0] for b in ("w1", "w2")}
    return out, WCS(C[-1][tile][("w2", "img")][1]), tile
