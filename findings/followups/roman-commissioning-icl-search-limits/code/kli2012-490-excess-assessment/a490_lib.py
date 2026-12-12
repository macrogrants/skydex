import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import re, warnings, hashlib
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import sys
sys.path.insert(0, "code/muse_490")
import l3io

PS_ARCSEC = 0.055
SB_FACTOR = 1e15 / (206265.0 ** 2)
SP = 10
RA0, DEC0 = 149.9705, 2.4658
EDGES = np.array([0, 15, 30, 50, 75, 105, 140, 180, 230, 290], float)
AREAS = np.pi * (EDGES[1:] ** 2 - EDGES[:-1] ** 2)
SP_AREA = (PS_ARCSEC * SP) ** 2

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

def tangent(ra, dec, ra0=RA0, dec0=DEC0):
    dra = (np.asarray(ra, float) - ra0 + 180) % 360 - 180
    return dra * np.cos(np.radians(dec0)) * 3600.0, (np.asarray(dec, float) - dec0) * 3600.0

def mask_radius_base(m):
    if m < 17: return 20.0
    if m < 18: return 12.0
    if m < 19: return 8.0
    if m < 20: return 5.0
    if m < 21: return 3.0
    if m < 22: return 2.0
    if m < 24: return 1.2
    return 0.8

# variant indices: 0 base, 1 small(0.6x), 2 large(1.5x), 3 bright2x (m<19 x2)
def variant_radii(m):
    r = mask_radius_base(float(m))
    return (r, 0.6 * r, 1.5 * r, 2.0 * r if m < 19 else r)

def key_tag(key):
    return hashlib.sha1(key.encode()).hexdigest()[:16]

def build_tile_multi(key, merged):
    """Fetch one L3 tile; return superpixel arrays for 4 mask variants + WCS centre + exp_time."""
    y, offs, fb, size = l3io.header(key)
    W = parse_wcsinfo(y)
    mb = l3io.meta_bits(y)
    img = l3io.read_array(key, "data", hdr=(y, offs, fb, size)).astype(np.float32)
    H, Wd = img.shape
    assert (H, Wd) == (5000, 5000), img.shape
    ra_c = float(pix2world([2499.5], [2499.5], W)[0][0]); dec_c = float(pix2world([2499.5], [2499.5], W)[1][0])
    dra = (merged.ra.values - ra_c + 180) % 360 - 180
    sel = (np.abs(dra * np.cos(np.radians(dec_c))) < 0.35) & (np.abs(merged.dec.values - dec_c) < 0.35) & (merged.fl158.values > 0)
    src = merged[sel]
    xs, ys = world2pix(src.ra.values, src.dec.values, W)
    ms = src.m158.values
    masks = [np.zeros((H, Wd), dtype=bool) for _ in range(4)]
    for x0, y0, m in zip(xs, ys, ms):
        if not np.isfinite(x0):
            continue
        radii = variant_radii(float(m))
        rmax = max(radii) / PS_ARCSEC
        xi, yi = int(round(x0)), int(round(y0))
        xlo, xhi = max(0, int(xi - rmax - 1)), min(Wd, int(xi + rmax + 2))
        ylo, yhi = max(0, int(yi - rmax - 1)), min(H, int(yi + rmax + 2))
        if xlo >= xhi or ylo >= yhi:
            continue
        yy, xx = np.mgrid[ylo:yhi, xlo:xhi]
        d2 = (xx - x0) ** 2 + (yy - y0) ** 2
        for vi, rr in enumerate(radii):
            rp = rr / PS_ARCSEC
            masks[vi][ylo:yhi, xlo:xhi] |= d2 <= rp * rp
    fin = np.isfinite(img)
    fcnt = fin.reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
    sbs, mks = [], []
    for vi in range(4):
        unm = fin & (~masks[vi])
        ssum = np.where(unm, img, 0.0).reshape(500, SP, 500, SP).sum(axis=(1, 3))
        ucnt = unm.reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
        mcnt = (masks[vi] & fin).reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
        with np.errstate(invalid="ignore", divide="ignore"):
            sp_mean = np.where(ucnt > 0, ssum / np.maximum(ucnt, 1), np.nan)
        sbs.append((sp_mean * SB_FACTOR).astype(np.float32))
        mks.append((mcnt / 100.0).astype(np.float32))
    del img, masks, fin
    cx = (np.arange(500) * SP + 4.5).astype(float)
    XX, YY = np.meshgrid(cx, cx)
    ra_sp, dec_sp = pix2world(XX.ravel(), YY.ravel(), W)
    out = dict(sb=np.stack(sbs), fin=(fcnt / 100.0).astype(np.float32), mask=np.stack(mks),
               ra=ra_sp.reshape(500, 500).astype(np.float32), dec=dec_sp.reshape(500, 500).astype(np.float32),
               ra_c=ra_c, dec_c=dec_c, exp_time=mb.get("exposure_time"))
    return out

def load_merged_1049():
    sample2 = pd.read_parquet("work/muse_clusters/cat/sample2_1049.parquet")
    merged_all = pd.read_parquet("work/muse_clusters/cat/merged_1049.parquet")
    bright = merged_all[(merged_all.m158 < 17) & (merged_all.fl158 > 0)]
    return pd.concat([sample2, bright], ignore_index=True), merged_all

def weighted_median(vals, wts):
    if len(vals) == 0:
        return np.nan
    o = np.argsort(vals)
    v = np.asarray(vals)[o]; w = np.asarray(wts)[o]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, 0.5 * cw[-1])])

class Pooled:
    """Assigned superpixels for one mosaic. Arrays are flat; grid index for local queries."""
    def __init__(self, tile_rows, radius=1350.0):
        # tile_rows: DataFrame with key, tag, ra_c, dec_c ; caches in work/muse_490/cache/<tag>.npz
        from scipy.spatial import cKDTree
        centres_xy = []
        for _, t in tile_rows.iterrows():
            Xc, Yc = tangent(t.ra_c, t.dec_c)
            centres_xy.append((float(Xc[0]) if np.ndim(Xc) else float(Xc), float(Yc[0]) if np.ndim(Yc) else float(Yc)))
        centres_xy = np.array(centres_xy)
        tree = cKDTree(centres_xy)
        Xs, Ys, FINs, SIs, SXs, SYs, TIDs, MKs = [], [], [], [], [], [], [], []
        self.tile_keys = list(tile_rows.key.values)
        self.tile_centres_xy = centres_xy
        for ti, (_, t) in enumerate(tile_rows.iterrows()):
            z = np.load(f"work/muse_490/cache/{t.tag}.npz")
            X, Y = tangent(z["ra"].ravel().astype(float), z["dec"].ravel().astype(float))
            r490 = np.hypot(X, Y)
            keep0 = r490 < radius
            if not keep0.any():
                continue
            idx_all = np.where(keep0)[0]
            _, nearest = tree.query(np.column_stack([X[idx_all], Y[idx_all]]), k=1, workers=1)
            mine = idx_all[nearest == ti]
            if len(mine) == 0:
                continue
            Xs.append(X[mine].astype(np.float32)); Ys.append(Y[mine].astype(np.float32))
            FINs.append(z["fin"].ravel()[mine])
            SB = z["sb"][:, :, :].reshape(4, -1)[:, mine]  # 4 x n
            SIs.append(SB)
            MK = z["mask"].reshape(4, -1)[:, mine]
            MKs.append(MK)
            sx = np.tile(np.arange(500), 500)[mine].astype(np.int16)
            sy = np.repeat(np.arange(500), 500)[mine].astype(np.int16)
            SXs.append(sx); SYs.append(sy)
            TIDs.append(np.full(len(mine), ti, dtype=np.int16))
        self.X = np.concatenate(Xs); self.Y = np.concatenate(Ys)
        self.fin = np.concatenate(FINs)
        self.sb = np.concatenate(SIs, axis=1)   # 4 x n
        self.mask = np.concatenate(MKs, axis=1)
        self.sx = np.concatenate(SXs); self.sy = np.concatenate(SYs)
        self.tid = np.concatenate(TIDs)
        self.n = len(self.X)
        # coarse grid index (200 arcsec cells)
        self.cell = 200.0
        gx = np.floor((self.X + 4000) / self.cell).astype(int)
        gy = np.floor((self.Y + 4000) / self.cell).astype(int)
        self.gx = gx; self.gy = gy
        order = np.lexsort((gy, gx))
        self.order = order
        keys = gx[order] * 1000 + gy[order]
        self.bucket_keys, self.bucket_starts = np.unique(keys, return_index=True)
        self.bucket_dict = {int(k): (int(self.bucket_starts[i]), int(self.bucket_starts[i+1]) if i+1 < len(self.bucket_starts) else self.n)
                            for i, k in enumerate(self.bucket_keys)}
        # bright-exclusion flag (m<17 within 60") for points within 900" of 490; computed lazily
        self._bright_excl = None

    def local_idx(self, cx, cy, rmax):
        gx0 = int(np.floor((cx - rmax + 4000) / self.cell)); gx1 = int(np.floor((cx + rmax + 4000) / self.cell))
        gy0 = int(np.floor((cy - rmax + 4000) / self.cell)); gy1 = int(np.floor((cy + rmax + 4000) / self.cell))
        parts = []
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                b = self.bucket_dict.get(gx * 1000 + gy)
                if b:
                    parts.append(self.order[b[0]:b[1]])
        if not parts:
            return np.empty(0, dtype=int)
        return np.concatenate(parts)

    def bright_excl_mask(self, merged_all):
        if self._bright_excl is not None:
            return self._bright_excl
        from scipy.spatial import cKDTree
        bright = merged_all[(merged_all.m158 < 17) & (merged_all.fl158 > 0)]
        bx, by = tangent(bright.ra.values, bright.dec.values)
        tree = cKDTree(np.column_stack([bx, by]))
        d, _ = tree.query(np.column_stack([self.X, self.Y]), k=1, workers=1)
        self._bright_excl = (d < 60.0)
        return self._bright_excl

    def profile(self, cx=0.0, cy=0.0, variant=0, bg_ann=(320.0, 450.0), excl=None):
        """Return dict: sb, bg, cov, masked, n_fin_sp, cov_ann, excess, plus quadrant sb (4 x nb)."""
        rmax = max(bg_ann[1], EDGES[-1]) + 5.0
        idx = self.local_idx(cx, cy, rmax)
        if len(idx) == 0:
            return None
        dx = self.X[idx].astype(float) - cx; dy = self.Y[idx].astype(float) - cy
        r = np.hypot(dx, dy)
        fin = self.fin[idx]; sb = self.sb[variant][idx]; mk = self.mask[variant][idx]
        if excl is not None:
            keep_ex = ~excl[idx]
            # excluded points are treated as neither finite nor usable
            fin = np.where(keep_ex, fin, 0.0)
            mk = np.where(keep_ex, mk, 0.0)
        bin_idx = np.full(len(idx), -1, dtype=int)
        m_in = r < EDGES[-1]
        bin_idx[m_in] = np.searchsorted(EDGES, r[m_in], side="right") - 1
        m_ann = (r >= bg_ann[0]) & (r < bg_ann[1])
        bin_idx[m_ann] = len(EDGES) - 1
        sel = bin_idx >= 0
        nb = len(EDGES) - 1
        exp_bin = AREAS / SP_AREA
        exp_ann = np.pi * (bg_ann[1] ** 2 - bg_ann[0] ** 2) / SP_AREA
        n_fin = np.bincount(bin_idx[sel], minlength=nb + 1)
        # n_fin_sp: superpixels with fin>=0.5 (after exclusion fin=0 for excluded)
        fin_sp = fin >= 0.5
        n_fin_sp = np.bincount(bin_idx[sel & fin_sp], minlength=nb + 1) if (sel & fin_sp).any() else np.zeros(nb + 1)
        sum_fin = np.bincount(bin_idx[sel], weights=fin[sel] * 100.0, minlength=nb + 1)
        sum_mask = np.bincount(bin_idx[sel], weights=mk[sel] * 100.0, minlength=nb + 1)
        use = sel & fin_sp & (fin > 0) & (mk <= 0.9 * fin) & (mk < fin)
        w = (fin - mk)
        sum_w = np.bincount(bin_idx[use], weights=w[use], minlength=nb + 1) if use.any() else np.zeros(nb + 1)
        sum_wsb = np.bincount(bin_idx[use], weights=w[use] * sb[use], minlength=nb + 1) if use.any() else np.zeros(nb + 1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sb_bin = np.where(sum_w[:nb] > 0, sum_wsb[:nb] / np.maximum(sum_w[:nb], 1e-30), np.nan)
        cov = n_fin_sp[:nb] / exp_bin
        cov_ann = float(n_fin_sp[nb] / exp_ann) if exp_ann > 0 else 0.0
        masked = np.where(sum_fin[:nb] > 0, sum_mask[:nb] / np.maximum(sum_fin[:nb], 1), np.nan)
        # NOTE: when excl is applied, masked fractions use the modified fin (excluded=0):
        # bins heavily excluded show low sum_fin; cov captures the loss and validity cuts apply.
        ann_use = use & (bin_idx == nb)
        if ann_use.any():
            bg = weighted_median(sb[ann_use], w[ann_use])
        else:
            bg = np.nan
        # quadrants / sectors
        pa = (np.degrees(np.arctan2(dx, dy)) + 360.0) % 360.0
        q4 = np.minimum((pa // 90).astype(int), 3)
        s8 = np.minimum((pa // 45).astype(int), 7)
        out_q = {}
        for name, qq, nq in (("q4", q4, 4), ("s8", s8, 8)):
            q_sb = np.full((nq, nb), np.nan); q_cov = np.zeros((nq, nb)); q_masked = np.full((nq, nb), np.nan)
            for q in range(nq):
                mqq = sel & (qq == q) & (bin_idx < nb)
                if not mqq.any():
                    continue
                sf = np.bincount(bin_idx[mqq & fin_sp], minlength=nb) if (mqq & fin_sp).any() else np.zeros(nb)
                q_cov[q] = sf / (exp_bin / nq)
                sfin = np.bincount(bin_idx[mqq], weights=fin[mqq] * 100.0, minlength=nb)
                smk = np.bincount(bin_idx[mqq], weights=mk[mqq] * 100.0, minlength=nb)
                q_masked[q] = np.where(sfin > 0, smk / np.maximum(sfin, 1), np.nan)
                uu = mqq & use
                if uu.any():
                    sw = np.bincount(bin_idx[uu], weights=w[uu], minlength=nb)
                    swsb = np.bincount(bin_idx[uu], weights=w[uu] * sb[uu], minlength=nb)
                    q_sb[q] = np.where(sw > 0, swsb / np.maximum(sw, 1e-30), np.nan)
            out_q[name] = (q_sb, q_cov, q_masked)
        return dict(sb=sb_bin, bg=float(bg), cov=cov, cov_ann=cov_ann, masked=masked,
                    excess=sb_bin - bg, n_fin_sp=n_fin_sp[:nb].copy(),
                    q4=out_q["q4"], s8=out_q["s8"])

def integrate(prof, sigma_bin=None, valid_override=None):
    """Integrated excess to 290 over valid bins (contiguous from bin0, allowing bin0 skip as A5)."""
    nb = len(EDGES) - 1
    valid = (prof["cov"] >= 0.6) & (prof["masked"] <= 0.7) & np.isfinite(prof["sb"])
    if valid_override is not None:
        valid = np.asarray(valid_override, bool) & np.isfinite(prof["sb"])
    start = 0
    if nb > 1 and not valid[0] and valid[1]:
        start = 1
    nvalid = 0
    for i in range(start, nb):
        if valid[i]:
            nvalid += 1
        else:
            break
    if nvalid == 0:
        return dict(Fexc=np.nan, sigma=np.nan, Rvalid=0.0, Rstart=0.0, nvalid=0, valid=valid)
    sl = slice(start, start + nvalid)
    corr = 1.0 / np.maximum(1.0 - prof["masked"][sl], 0.05)
    F = float(np.nansum(prof["excess"][sl] * AREAS[sl] * corr))
    sig = np.nan
    if sigma_bin is not None:
        sig = float(np.sqrt(np.nansum((sigma_bin[sl] * AREAS[sl] * corr) ** 2)))
    return dict(Fexc=F, sigma=sig, Rvalid=float(EDGES[start + nvalid]), Rstart=float(EDGES[start]),
                nvalid=nvalid, valid=valid, start=start)

def ring_sigma(pooled, variant=0, bg_ann=(320.0, 450.0), excl=None, centre=(0.0, 0.0), radius=360.0):
    """Profiles of 8 ring controls around centre; return sigma_bin, ctrl profiles, nvalid per bin."""
    ctrls = []
    for k in range(8):
        ang = np.radians(45 * k)
        cx = centre[0] + radius * np.sin(ang); cy = centre[1] + radius * np.cos(ang)
        p = pooled.profile(cx, cy, variant=variant, bg_ann=bg_ann, excl=excl)
        ctrls.append(p)
    nb = len(EDGES) - 1
    sigma = np.full(nb, np.nan); nvalid = np.zeros(nb, int)
    for i in range(nb):
        vals = [c["excess"][i] for c in ctrls if c is not None and c["cov"][i] >= 0.6 and np.isfinite(c["excess"][i])]
        nvalid[i] = len(vals)
        if len(vals) >= 2:
            sigma[i] = float(np.std(vals, ddof=1))
    return sigma, ctrls, nvalid

def quadrant_fluxes(prof, bg_ann=(320.0, 450.0), which="q4"):
    q_sb, q_cov, q_masked = prof[which]
    nq, nb = q_sb.shape
    out = []
    for q in range(nq):
        tot = 0.0; area_ok = 0.0
        for i in range(nb):
            if q_cov[q, i] >= 0.6 and np.isfinite(q_sb[q, i]):
                mk = q_masked[q, i]; mk = 0.0 if not np.isfinite(mk) else mk
                tot += (q_sb[q, i] - prof["bg"]) * (AREAS[i] / nq) / max(1.0 - mk, 0.05)
                area_ok += AREAS[i] / nq
        frac_ok = area_ok / (np.sum(AREAS) / nq) if np.sum(AREAS) else 0.0
        out.append((float(tot), float(frac_ok)))
    return out
