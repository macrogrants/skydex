import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ.setdefault(v, '1')
"""Multi-pixel track/cluster detector for muse_1043tracks (RULES.md frozen
2026-12-14), copied verbatim from muse_deepcosmictracks/trackdetect.py.
Distinct from the PR923/1043cosmic single-pixel seed: candidate pixels
sigB>=8, 8-connected clusters, headline pool npix 2-6 with peak sigB>=12,
second-moment elongation/perp_rms/orientation, PAIR/TRACK/COMPACT classes,
sign-flipped inverted control from the same maps."""
import numpy as np
from scipy import ndimage

PARAMS = dict(sig_pix=8.0, sig_peak=12.0, border=2, block=128,
              elong_min=1.8, perp_max=0.65, max_cluster_pix=6)


def block_median(a, bs=128):
    h, w = a.shape
    ph = ((h + bs - 1) // bs) * bs
    pw = ((w + bs - 1) // bs) * bs
    ap = np.pad(a, ((0, ph - h), (0, pw - w)), mode='edge')
    r = ap.reshape(ph // bs, bs, pw // bs, bs)
    med = np.nanmedian(r, axis=(1, 3))
    return np.repeat(np.repeat(med, bs, axis=0), bs, axis=1)[:h, :w]


def _morph(ys, xs, w):
    x = xs.astype(np.float64); y = ys.astype(np.float64)
    ws = w.sum()
    if ws <= 0:
        return 1.0, 99.0, 0.0, 0.0
    xb = (w * x).sum() / ws; yb = (w * y).sum() / ws
    dx = x - xb; dy = y - yb
    cxx = float((w * dx * dx).sum() / ws); cyy = float((w * dy * dy).sum() / ws)
    cxy = float((w * dx * dy).sum() / ws)
    tr = cxx + cyy; det = cxx * cyy - cxy * cxy
    disc = np.sqrt(max(tr * tr / 4.0 - det, 0.0))
    l1 = tr / 2.0 + disc; l2 = max(tr / 2.0 - disc, 0.0)
    elong = float(np.sqrt(l1 / l2)) if l2 > 1e-12 else 99.0
    pa = float(np.degrees(0.5 * np.arctan2(2.0 * cxy, cxx - cyy)) % 180.0)
    return float(np.sqrt(max(l2, 0.0))), elong, pa, float(xb)


def detect_tracks(sci, err, dq, params=PARAMS):
    a = sci.astype(np.float32)
    e = err.astype(np.float32)
    valid = np.isfinite(a) & np.isfinite(e) & (e > 0)
    bg = block_median(a, params['block'])
    af = np.where(np.isfinite(a), a, bg)
    excB = (af - bg).astype(np.float32)
    with np.errstate(invalid='ignore', divide='ignore'):
        sigB = np.where(valid, excB / np.where(e > 0, e, 1.0), 0.0).astype(np.float32)
    b = params['border']
    dq64 = dq.astype(np.uint64)
    out = dict(valid_count=int(valid.sum()))
    for sign, tag in ((+1, 'r'), (-1, 'i')):
        s = sign * sigB
        cand = valid & (s >= params['sig_pix'])
        cand[:b, :] = False; cand[-b:, :] = False; cand[:, :b] = False; cand[:, -b:] = False
        lab, n = ndimage.label(cand, structure=np.ones((3, 3), int))
        clusters = []
        tally = dict(single=0, extended=0, multi_lowpeak=0)
        if n:
            objs = ndimage.find_objects(lab)
            wexc = sign * excB
            for ci, sl in enumerate(objs, 1):
                if sl is None:
                    continue
                m = (lab[sl] == ci)
                ys0, xs0 = np.nonzero(m)
                npix = len(ys0)
                if npix == 1:
                    tally['single'] += 1
                    continue
                ys = ys0 + sl[0].start; xs = xs0 + sl[1].start
                sigi = s[ys, xs]
                peak = float(sigi.max())
                if npix > params['max_cluster_pix']:
                    tally['extended'] += 1
                    continue
                if peak < params['sig_peak']:
                    tally['multi_lowpeak'] += 1
                    continue
                w = np.maximum(wexc[ys, xs].astype(np.float64), 0.0)
                perp, elong, pa, _xb = _morph(ys, xs, w)
                if npix == 2:
                    pa = float(np.degrees(np.arctan2(ys[1] - ys[0], xs[1] - xs[0])) % 180.0)
                    cls = 'PAIR'
                elif elong >= params['elong_min'] and perp <= params['perp_max']:
                    cls = 'TRACK'
                else:
                    cls = 'COMPACT'
                pk = int(np.argmax(sigi)); py = int(ys[pk]); px = int(xs[pk])
                dqv = dq64[ys, xs]
                sigsort = np.sort(sigi)
                clusters.append(dict(
                    y=py, x=px, npix=int(npix), cls=cls,
                    peak_sig=float(peak), second_sig=float(sigsort[-2]),
                    sum_sig=float(sigi.sum()), elong=float(elong), perp=float(perp),
                    pa=float(pa),
                    sat_any=int(bool(((dqv & 2) != 0).any())),
                    jump_any=int(bool(((dqv & 4) != 0).any())),
                    jump_peak=int(bool((dq64[py, px] & 4) != 0)),
                    dnu_peak=int(bool((dq64[py, px] & 1) != 0)),
                    persist_peak=int(bool((dq64[py, px] & 32) != 0)),
                    outlier_peak=int(bool((dq64[py, px] & 128) != 0)),
                    dq_peak=int(dq[py, px]),
                    ys=ys.tolist(), xs=xs.tolist()))
        sy, sx = np.nonzero(cand)
        out[tag] = clusters
        out[tag + '_tally'] = tally
        out[tag + '_cand_y'] = sy.astype(np.int32)
        out[tag + '_cand_x'] = sx.astype(np.int32)
        out[tag + '_bg'] = None
    out['sigB'] = sigB
    out['excB'] = excB
    return out
