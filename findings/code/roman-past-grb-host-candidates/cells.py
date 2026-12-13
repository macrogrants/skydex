"""Roman L3 sky cells: which cell holds a position, its pixel coordinates there, and the coadd files on that cell.

Geometry (from the association files' skycell_wcs_info, code_version 1.2.0, vparity -1): a projection region has a
tangent point (ra_projection_center, dec_projection_center) and a 0.055 arcsec grid; cell x<i>y<j> is 5000 x 5000
pixels and the tangent point lies at pixel x0 = 2499.5 + 4800 (50 - i), y0 = 2499.5 - 4800 (j - 50) of the cell;
pixel x = x0 - xi / s, y = y0 + eta / s with (xi, eta) the gnomonic offsets east and north and s = 0.055 arcsec.
The index rule is not trusted blindly: for every coadd used, its own asn.json must give the same x0, y0 and
vparity -1 (the release also holds an older build with mirrored cells, which is skipped), and each stack is tied to
Gaia afterwards (12_measure.py).
Inputs : work/grb/l3_coadds_<prog>.txt (coadd keys from data/index/keys.tsv), asn.json files (public bucket)
Outputs: none (library); asn files cached in work/grb/asn/
"""
import os, re, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
import requests
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}; S = 0.055 / 3600.0
ASN = os.path.join(W, "asn"); os.makedirs(ASN, exist_ok=True)
_keys = {}; _sess = requests.Session(); _sess.headers.update(UA)
PAT = re.compile(r"_(\d{3}[mp]\d{2})x(\d+)y(\d+)_(f\d{3})_coadd")


def keys(prog):
    if prog not in _keys:
        f = os.path.join(W, "l3_coadds_%s.txt" % prog); _keys[prog] = [l.strip() for l in open(f)] if os.path.exists(f) else []
    return _keys[prog]


def asn(key):
    k = key.replace("_coadd.asdf", "_asn.json"); f = os.path.join(ASN, os.path.basename(k))
    if not os.path.exists(f):
        r = _sess.get(B + k, timeout=60); r.raise_for_status(); open(f, "w").write(r.text)
    return json.load(open(f))


def region_center(name):
    return float(name[:3]), (1 if name[3] == "p" else -1) * float(name[4:6])


def locate(prog, ra, dec):
    """List of dict(cell, x, y, keys) for the cells of program `prog` that contain (ra, dec)."""
    reg = {}
    for k in keys(prog):
        m = PAT.search(k)
        if m: reg.setdefault(m.group(1), {}).setdefault((int(m.group(2)), int(m.group(3))), []).append(k)
    out = []
    for name, cells in reg.items():
        a0, d0 = region_center(name)
        if sep_deg(ra, dec, a0, d0) > 8.0: continue
        w = asn(next(iter(cells.values()))[0])["skycell_wcs_info"]
        xi, eta = tan_forward(ra, dec, (w["ra_projection_center"], w["dec_projection_center"]))
        if not np.isfinite(xi): continue
        X = -float(xi) / S; Y = float(eta) / S                # pixel offsets from the tangent point
        for i in (int(np.floor(50 + (X + 2499.5) / 4800)) + d for d in (-1, 0, 1)):
            for j in (int(np.floor(50 + (Y + 2499.5) / 4800)) + d for d in (-1, 0, 1)):
                x = 2499.5 + 4800 * (50 - i) + X; y = 2499.5 - 4800 * (j - 50) + Y
                if 0 <= x < 5000 and 0 <= y < 5000 and (i, j) in cells:
                    out.append(dict(prog=prog, region=name, cell="%sx%02dy%02d" % (name, i, j), x=x, y=y, x0=2499.5 + 4800 * (50 - i), y0=2499.5 - 4800 * (j - 50),
                                    rac=w["ra_projection_center"], decc=w["dec_projection_center"], keys=sorted(cells[(i, j)])))
    return out


def pix2sky(c, x, y):
    xi = -(np.asarray(x, float) - c["x0"]) * S; eta = (np.asarray(y, float) - c["y0"]) * S
    return tan_inverse(xi, eta, (c["rac"], c["decc"]))


def sky2pix(c, ra, dec):
    xi, eta = tan_forward(ra, dec, (c["rac"], c["decc"]))
    return c["x0"] - xi / S, c["y0"] + eta / S


if __name__ == "__main__":
    # self-test: the asn of the located cell must agree with the predicted x0, y0 and hold the position near its centre
    for prog, ra, dec in ((1089, 55.342875, -47.583417), (1020, 156.501875, 9.66225), (1083, 84.69283, -5.436983), (1087, 285.924083, 45.71375)):
        for c in locate(prog, ra, dec):
            w = asn(c["keys"][0])["skycell_wcs_info"]
            print(prog, c["cell"], "x %.1f y %.1f" % (c["x"], c["y"]), "n coadds", len(c["keys"]), "| asn x0 %.1f y0 %.1f vs predicted %.1f %.1f; vparity %s; cell centre sep %.1f arcsec (half-diagonal 194)" % (
                w["x0_projection"], w["y0_projection"], c["x0"], c["y0"], w["vparity"], 3600 * sep_deg(ra, dec, w["ra_center"], w["dec_center"])))
            a, d = pix2sky(c, 2499.5, 2499.5); print("    predicted cell centre vs asn: %.3f arcsec" % (3600 * sep_deg(a, d, w["ra_center"], w["dec_center"])))
