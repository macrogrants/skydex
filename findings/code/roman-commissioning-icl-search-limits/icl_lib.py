import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import re, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import sys
sys.path.insert(0, "code/muse_icl")
import l3io

PS_ARCSEC = 0.055
SB_FACTOR = 1e15 / (206265.0 ** 2)  # MJy/sr -> nJy/arcsec^2
SP = 10  # superpixel side in native pixels

BINS_OTHER = [0, 15, 30, 50, 75, 105, 140, 180, 230, 290]
BINS_ABELL = [0, 30, 60, 100, 150, 210, 280, 360, 450]
ANN_OTHER = (320.0, 450.0)
ANN_ABELL = (550.0, 700.0)

def bins_ann(is_abell):
    return (BINS_ABELL, ANN_ABELL) if is_abell else (BINS_OTHER, ANN_OTHER)

def parse_wcsinfo(y):
    i = y.find("\n    wcsinfo:")
    if i < 0:
        i = y.find("wcsinfo:")
    seg = y[i:i + 4000]
    def f(name):
        return float(re.search(rf"\b{name}: ([-+0-9.eE]+)", seg).group(1))
    m = re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]", seg)
    pc = np.array([[float(v) for v in m.group(1).split(",")], [float(v) for v in m.group(2).split(",")]])
    return (f("ra_ref"), f("dec_ref"), f("x_ref"), f("y_ref"), f("pixel_scale_ref"),
            float(pc[0, 0]), float(pc[0, 1]), float(pc[1, 0]), float(pc[1, 1]))

def pix2world(x, yv, W):
    ra0, dec0, xr, yr, ps, a, b, c, d = W
    pc = np.array([[a, b], [c, d]])
    d0 = np.radians(dec0); cd = np.radians(ps)
    u = pc @ np.vstack([np.atleast_1d(np.asarray(x, float).ravel()) - xr,
                        np.atleast_1d(np.asarray(yv, float).ravel()) - yr])
    xi, eta = cd * u[0], cd * u[1]
    rho = np.hypot(xi, eta); cc = np.arctan(rho)
    dec = np.arcsin(np.cos(cc) * np.sin(d0) + np.where(rho > 0, eta * np.sin(cc) * np.cos(d0) / np.maximum(rho, 1e-30), 0))
    ra = np.radians(ra0) + np.arctan2(xi * np.sin(cc), rho * np.cos(d0) * np.cos(cc) - eta * np.sin(d0) * np.sin(cc))
    return (np.degrees(ra) % 360).reshape(np.shape(x)), np.degrees(dec).reshape(np.shape(x))

def world2pix(ra, dec, W):
    ra0, dec0, xr, yr, ps, a, b, c, d = W
    pc = np.array([[a, b], [c, d]])
    d0 = np.radians(dec0); cd = np.radians(ps)
    r = np.radians(np.atleast_1d(np.asarray(ra, float))); dd = np.radians(np.atleast_1d(np.asarray(dec, float)))
    dra = (r - np.radians(ra0) + np.pi) % (2 * np.pi) - np.pi
    den = np.sin(dd) * np.sin(d0) + np.cos(dd) * np.cos(d0) * np.cos(dra)
    xi = np.cos(dd) * np.sin(dra) / den
    eta = (np.sin(dd) * np.cos(d0) - np.cos(dd) * np.sin(d0) * np.cos(dra)) / den
    u = np.linalg.inv(pc) @ np.vstack([xi / cd, eta / cd])
    return u[0] + xr, u[1] + yr

def mask_radius(m):
    # A4 table (A3 bright radii slightly reduced, faint radii much smaller)
    if m < 17: return 20.0
    if m < 18: return 12.0
    if m < 19: return 8.0
    if m < 20: return 5.0
    if m < 21: return 3.0
    if m < 22: return 2.0
    if m < 24: return 1.2
    return 0.8

def build_tile(key, W, merged, ra0, dec0, cache_path=None):
    """Fetch data block, build mask, bin to superpixels. Returns dict with
    sp arrays (500x500): sb (nJy/arcsec^2), fin, maskf, ra, dec."""
    y, offs, fb, size = l3io.header(key)
    W = parse_wcsinfo(y)  # WCS of THIS key (second-filter tiles differ from F158)
    img = l3io.read_array(key, "data", hdr=(y, offs, fb, size)).astype(np.float32)
    H, Wd = img.shape
    assert (H, Wd) == (5000, 5000), img.shape
    # --- mask from catalogue sourcespreselected near tile centre
    ra_c, dec_c = float(pix2world([2499.5], [2499.5], W)[0][0]), float(pix2world([2499.5], [2499.5], W)[1][0])
    dra = (merged.ra.values - ra_c + 180) % 360 - 180
    sel = (np.abs(dra * np.cos(np.radians(dec_c))) < 0.35) & (np.abs(merged.dec.values - dec_c) < 0.35) & (merged.fl158.values > 0)
    src = merged[sel]
    xs, ys = world2pix(src.ra.values, src.dec.values, W)
    mask = np.zeros((H, Wd), dtype=bool)
    for x0, y0, m in zip(xs, ys, src.m158.values):
        if not np.isfinite(x0):
            continue
        rad = mask_radius(float(m)) / PS_ARCSEC
        xi, yi = int(round(x0)), int(round(y0))
        xlo, xhi = max(0, int(xi - rad - 1)), min(Wd, int(xi + rad + 2))
        ylo, yhi = max(0, int(yi - rad - 1)), min(H, int(yi + rad + 2))
        if xlo >= xhi or ylo >= yhi:
            continue
        yy, xx = np.mgrid[ylo:yhi, xlo:xhi]
        mask[ylo:yhi, xlo:xhi] |= (xx - x0) ** 2 + (yy - y0) ** 2 <= rad ** 2
    # --- bin 10x10 (A3: SB over finite AND unmasked pixels only)
    fin = np.isfinite(img)
    unm = fin & (~mask)
    ssum = np.where(unm, img, 0.0).reshape(500, SP, 500, SP).sum(axis=(1, 3))
    ucnt = unm.reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
    fcnt = fin.reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
    mcnt = (mask & fin).reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
    with np.errstate(invalid="ignore", divide="ignore"):
        sp_mean = np.where(ucnt > 0, ssum / np.maximum(ucnt, 1), np.nan)
    sp_sb = (sp_mean * SB_FACTOR).astype(np.float32)
    sp_fin = (fcnt / 100.0).astype(np.float32)
    sp_mask = (mcnt / 100.0).astype(np.float32)  # masked-and-finite fraction
    del img, mask, fin, unm
    # --- superpixel centres on sky
    cx = (np.arange(500) * SP + 4.5).astype(float)
    XX, YY = np.meshgrid(cx, cx)
    ra_sp, dec_sp = pix2world(XX.ravel(), YY.ravel(), W)
    out = dict(sb=sp_sb, fin=sp_fin, maskf=sp_mask,
               ra=ra_sp.reshape(500, 500).astype(np.float32),
               dec=dec_sp.reshape(500, 500).astype(np.float32), ra_c=ra_c, dec_c=dec_c)
    if cache_path:
        np.savez_compressed(cache_path, sb=out["sb"], fin=out["fin"], maskf=out["maskf"],
                            ra=out["ra"], dec=out["dec"])
    return out

def tangent(ra, dec, ra0, dec0):
    dra = (np.asarray(ra, float) - ra0 + 180) % 360 - 180
    return dra * np.cos(np.radians(dec0)) * 3600.0, (np.asarray(dec, float) - dec0) * 3600.0

def centre_list(cf_prog):
    """Cluster centres + 8 controls each. Returns list of dicts."""
    out = []
    for _, c in cf_prog.iterrows():
        ab = (c.cluster_id == "Abell3128")
        out.append(dict(cid=c.cluster_id, kind="cluster", ra=float(c.ra), dec=float(c.dec),
                        is_abell=ab, angle=np.nan))
        Rc = 560.0 if ab else 360.0
        for k in range(8):
            ang = np.radians(45 * k)
            ra = c.ra + (Rc * np.sin(ang)) / (3600.0 * np.cos(np.radians(c.dec)))
            dec = c.dec + (Rc * np.cos(ang)) / 3600.0
            out.append(dict(cid=c.cluster_id, kind="control", ra=float(ra), dec=float(dec),
                            is_abell=ab, angle=float(45 * k)))
    return out

class Accum:
    def __init__(self, is_abell):
        edges, ann = bins_ann(is_abell)
        self.edges = np.array(edges, float)
        self.ann = ann
        self.nb = len(edges) - 1
        n = self.nb + 1  # last = annulus
        self.sum_w = np.zeros(n); self.sum_wsb = np.zeros(n)
        self.n_fin_sp = np.zeros(n); self.n_tot_sp = np.zeros(n)
        self.sum_fin_pix = np.zeros(n); self.sum_mask_pix = np.zeros(n)
        # annulus usable SB values are NOT stored here (weighted median needs
        # them); stored separately by caller via ann_vals list if requested
        self.ann_vals = []   # usable annulus SBs (for weighted median approx: plain median of usable)
        self.ann_w = []
        # quadrants for cluster centres: 4 x nb
        self.q_sum_w = np.zeros((4, self.nb)); self.q_sum_wsb = np.zeros((4, self.nb))
        self.q_fin_pix = np.zeros((4, self.nb)); self.q_mask_pix = np.zeros((4, self.nb))
        self.q_n_fin_sp = np.zeros((4, self.nb))

    def add(self, dx, dy, sb, fin, maskf, want_quad=False):
        r = np.hypot(dx, dy)
        nb = self.nb
        idx = np.full(r.shape, -1, dtype=int)
        m_in = r < self.edges[-1]
        idx[m_in] = np.searchsorted(self.edges, r[m_in], side="right") - 1
        m_ann = (r >= self.ann[0]) & (r < self.ann[1])
        idx[m_ann] = nb
        sel = idx >= 0
        if not sel.any():
            return
        idx = idx[sel]; sbv = sb[sel]; finv = fin[sel]; mkv = maskf[sel]
        dxv = dx[sel]; dyv = dy[sel]
        self.n_tot_sp += np.bincount(idx, minlength=nb + 1)
        fin_sp = finv >= 0.5
        self.n_fin_sp += np.bincount(idx[fin_sp], minlength=nb + 1)
        self.sum_fin_pix += np.bincount(idx, weights=finv * 100.0, minlength=nb + 1)
        self.sum_mask_pix += np.bincount(idx, weights=mkv * 100.0, minlength=nb + 1)
        use = fin_sp & (finv > 0) & (mkv <= 0.9 * finv) & (mkv < finv)
        if use.any():
            w = (finv[use] - mkv[use])
            self.sum_w += np.bincount(idx[use], weights=w, minlength=nb + 1)
            self.sum_wsb += np.bincount(idx[use], weights=w * sbv[use], minlength=nb + 1)
            # annulus values (usable only)
            ann_sel = np.where(use)[0][idx[use] == nb]
            if len(ann_sel):
                self.ann_vals.append(sbv[ann_sel].astype(np.float32))
                self.ann_w.append((finv[ann_sel] - mkv[ann_sel]).astype(np.float32))
        if want_quad:
            pa = (np.degrees(np.arctan2(dxv, dyv)) + 360.0) % 360.0
            q = np.minimum((pa // 90).astype(int), 3)
            inb = idx < nb
            if inb.any():
                key = q[inb] * nb + idx[inb]
                self.q_fin_pix += np.bincount(key, weights=finv[inb] * 100.0, minlength=4 * nb).reshape(4, nb)
                self.q_mask_pix += np.bincount(key, weights=mkv[inb] * 100.0, minlength=4 * nb).reshape(4, nb)
                f2 = fin_sp[inb]
                self.q_n_fin_sp += np.bincount(key[f2], minlength=4 * nb).reshape(4, nb)
                u2 = use[inb]
                if u2.any():
                    kk = key[u2]; w = (finv[inb][u2] - mkv[inb][u2])
                    self.q_sum_w += np.bincount(kk, weights=w, minlength=4 * nb).reshape(4, nb)
                    self.q_sum_wsb += np.bincount(kk, weights=w * sbv[inb][u2], minlength=4 * nb).reshape(4, nb)

def centre_profile(a):
    """From an Accum: returns dict of per-bin arrays + bg info."""
    nb = a.nb
    edges = a.edges
    areas = np.pi * (edges[1:] ** 2 - edges[:-1] ** 2)
    ann_area = np.pi * (a.ann[1] ** 2 - a.ann[0] ** 2)
    sp_area = (PS_ARCSEC * SP) ** 2
    exp_bin = areas / sp_area
    exp_ann = ann_area / sp_area
    with np.errstate(invalid="ignore", divide="ignore"):
        sb = np.where(a.sum_w[:nb] > 0, a.sum_wsb[:nb] / np.maximum(a.sum_w[:nb], 1e-30), np.nan)
    cov = a.n_fin_sp[:nb] / exp_bin
    cov_ann = a.n_fin_sp[nb] / exp_ann if exp_ann > 0 else 0.0
    masked = np.where(a.sum_fin_pix[:nb] > 0, a.sum_mask_pix[:nb] / np.maximum(a.sum_fin_pix[:nb], 1), np.nan)
    # background
    bg_fallback = 0
    if len(a.ann_vals) and cov_ann >= 0.5:
        vals = np.concatenate(a.ann_vals); wts = np.concatenate(a.ann_w)
        bg = weighted_median(vals, wts)
        sigma_sp = 1.4826 * np.median(np.abs(vals - np.median(vals)))
    else:
        bg_fallback = 1
        valid = np.where(cov >= 0.5)[0]
        if len(valid):
            bg = float(sb[valid[-1]]) if np.isfinite(sb[valid[-1]]) else np.nan
        else:
            bg = np.nan
        if len(a.ann_vals):
            vals = np.concatenate(a.ann_vals)
            sigma_sp = 1.4826 * np.median(np.abs(vals - np.median(vals)))
        else:
            sigma_sp = np.nan
    # quadrant SBs
    with np.errstate(invalid="ignore", divide="ignore"):
        q_sb = np.where(a.q_sum_w > 0, a.q_sum_wsb / np.maximum(a.q_sum_w, 1e-30), np.nan)
    q_cov = a.q_n_fin_sp / np.maximum(exp_bin[None, :] / 4.0, 1e-30)
    q_masked = np.where(a.q_fin_pix > 0, a.q_mask_pix / np.maximum(a.q_fin_pix, 1), np.nan)
    return dict(sb=sb, bg=float(bg), bg_fallback=bg_fallback, cov=cov, cov_ann=float(cov_ann),
                masked=masked, areas=areas, edges=edges, sigma_sp=float(sigma_sp),
                q_sb=q_sb, q_cov=q_cov, q_masked=q_masked,
                n_fin_sp=a.n_fin_sp[:nb].copy(), sum_w=a.sum_w[:nb].copy())

def weighted_median(vals, wts):
    if len(vals) == 0:
        return np.nan
    o = np.argsort(vals)
    v = np.asarray(vals)[o]; w = np.asarray(wts)[o]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, 0.5 * cw[-1])])
