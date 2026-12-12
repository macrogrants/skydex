"""Which exposures / detectors cover a sky position (predicted detector outlines; same geometry as 04_targets.py)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
_E = None; _polys = None


def _load():
    global _E, _polys
    if _E is None:
        _E = pd.read_csv(WORK + "/exposures.csv")
        geo = {k: np.array(v) for k, v in json.load(open(WORK + "/fp_geometry.json")).items()}
        _polys = {d: (np.degrees(c[:, 1] / c[:, 0]) * 3600, np.degrees(c[:, 2] / c[:, 0]) * 3600) for d, c in geo.items()}
    return _E, _polys


def edge_dist(px, py, x, y):
    n = len(px); dmin = np.full(np.shape(x), 1e9)
    for i in range(n):
        ax, ay, bx, by = px[i], py[i], px[(i + 1) % n], py[(i + 1) % n]
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        dmin = np.minimum(dmin, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return np.where(in_poly(x, y, px, py), dmin, -dmin)


def coverage(ids, ra, dec, fields=None, margin=55 * 0.11):
    """Rows (id, field, prog, exp, det, filt, start, exptime, edge) for every exposure covering each position."""
    E, polys = _load()
    ids = np.asarray(ids); ra = np.asarray(ra, float); dec = np.asarray(dec, float)
    U = unit(ra, dec); out = []
    for e in E.itertuples():
        if fields is not None and e.field not in fields:
            continue
        A = attitude(e.ra_ref, e.dec_ref, e.roll_ref); v = U @ A
        ok = v[:, 0] > 0.9998
        if not ok.any():
            continue
        x = np.degrees(v[:, 1] / v[:, 0]) * 3600; y = np.degrees(v[:, 2] / v[:, 0]) * 3600
        for det, (px, py) in polys.items():
            d = edge_dist(px, py, x, y); m = ok & (d >= margin)
            if m.any():
                out.append(pd.DataFrame(dict(pid=ids[m], field=e.field, prog=e.prog, exp=e.exp, det=det, filt=e.filt, start=e.start, exptime=e.exptime, edge=d[m])))
    C = pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["pid", "field", "prog", "exp", "det", "filt", "start", "exptime", "edge"])
    C["date"] = C.start.str[:10]
    return C
