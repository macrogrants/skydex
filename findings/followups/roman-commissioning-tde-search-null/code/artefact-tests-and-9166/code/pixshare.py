"""Pixel-share measurements used by 23_pixtest.py (difference frames) and 23b_starshares.py (direct images of stars)."""
import tdelib as L
from tdelib import np
H = L.HALF; yy, xx = np.mgrid[-H:H + 1, -H:H + 1]
def apw(dx, dy, r):   # 5x5 sub-sampled circular aperture weights on the stamp grid, centre offset (dx, dy) px from the central pixel
    s = (np.arange(5) + 0.5) / 5 - 0.5; w = np.zeros(xx.shape)
    for a in s:
        for b in s: w += (np.hypot(xx + a - dx, yy + b - dy) <= r)
    return w / 25.0
def sky_sub(st, fl_):
    rr = np.hypot(xx, yy); ring = (rr >= 1.0 / L.PIX) & (rr <= 1.4 / L.PIX) & ((fl_ & L.BAD) == 0) & np.isfinite(st); return st - np.median(st[ring])
def shares(d, dx, dy, sg=None):
    """d: difference frame; (dx, dy): object position relative to the central pixel; sg: expected sign of the change in this frame (None: sign of
    the sum at the object).  The brightest pixel (in the sense sg) of the 5x5 box at the object is found, the light centroid is taken in the 3x3 pixels
    around it, and S is the sum of d in a 0.2-arcsec aperture on that centroid.  Returns S*sg, the shares of S carried by the brightest 1, 2, 3 pixels
    of the 5x5 box around the brightest pixel, the rms radius (px) of the light, the offset (px) of the centroid from the object, and the brightest
    pixel's array index."""
    if sg is None: sg = 1.0 if (d * apw(dx, dy, 0.2 / L.PIX)).sum() >= 0 else -1.0
    b = sg * d; cx, cy = H + int(np.rint(dx)), H + int(np.rint(dy)); box = b[cy - 2:cy + 3, cx - 2:cx + 3]; pk = np.unravel_index(np.argmax(box), box.shape); py, px = cy - 2 + pk[0], cx - 2 + pk[1]
    c3 = np.clip(b[py - 1:py + 2, px - 1:px + 2], 0, None); gy, gx = np.mgrid[-1:2, -1:2]; t = c3.sum(); mx, my = ((c3 * gx).sum() / t, (c3 * gy).sum() / t) if t > 0 else (0.0, 0.0)
    ox, oy = px - H + mx, py - H + my; S = float((b * apw(ox, oy, 0.2 / L.PIX)).sum()); b5 = b[py - 2:py + 3, px - 2:px + 3]; v = np.sort(b5.ravel())[::-1]
    bp = np.clip(b5, 0, None); by, bx = np.mgrid[-2:3, -2:3]; t5 = bp.sum(); m5x, m5y = (bp * bx).sum() / t5, (bp * by).sum() / t5; rms = float(np.sqrt((bp * ((bx - m5x) ** 2 + (by - m5y) ** 2)).sum() / t5))
    return S, [float(v[:k].sum() / S) if S > 0 else np.nan for k in (1, 2, 3)], rms, float(np.hypot(ox - dx, oy - dy)), (py, px), (ox, oy)
