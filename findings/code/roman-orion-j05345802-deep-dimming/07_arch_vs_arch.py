"""Control 3 (RULES section 8): the channel A/B/C rules applied between two archival surveys of the same field.
usage: 07_arch_vs_arch.py <field> <surveyX (older)> <surveyY (newer)>
Outputs: work/irvar/sel/<field>_<X>_vs_<Y>.parquet (every X row with Delta per common band), _cutflow.json (printed).
Beam = the larger of the two survey beams; Y fluxes inside the beam are summed; same thresholds as the Roman search.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, arch, cmp
from scipy.spatial import cKDTree

field, sx, sy = sys.argv[1:4]
X = arch.load(field, sx); Y = arch.load(field, sy)
rb = max(arch.RBEAM[sx], arch.RBEAM[sy]); bands = [b for b in arch.BANDS[sx] if b in arch.BANDS[sy]]
ra0, dec0 = float(X.ra.median()), float(X.dec.median())
def proj(ra, dec): return np.c_[(np.asarray(ra) - ra0) * np.cos(np.radians(np.asarray(dec))) * 3600.0, (np.asarray(dec) - dec0) * 3600.0]
px, py = proj(X.ra, X.dec), proj(Y.ra, Y.dec)
tx, ty = cKDTree(px), cKDTree(py)
S = tx.sparse_distance_matrix(ty, 2 * rb, output_type="coo_matrix"); i, j, d = S.row, S.col, S.data; inb = d <= rb
n = len(X); R = X.copy(); cut = dict(field=field, X=sx, Y=sy, rbeam=rb, nX=len(X), nY=len(Y), bands={})
footY = np.array([len(v) for v in ty.query_ball_point(px, 60.0)]) >= 5
footX = np.array([len(v) for v in tx.query_ball_point(py, 60.0)]) >= 5
R["nbeamY"] = np.bincount(i[inb], minlength=n)
prox_bad = (X.prox.values < 6.0) if "prox" in X else np.zeros(n, bool)
def local_limit(P, T, mags, at):
    cell = np.round(at / 60.0).astype(int); uc, inv = np.unique(cell, axis=0, return_inverse=True); lim = np.full(len(uc), np.nan)
    for k, cc in enumerate(uc):
        ii = T.query_ball_point(cc * 60.0, 180.0)
        if len(ii) >= 20: lim[k] = np.percentile(mags[ii], 90)
    return lim[inv.ravel()]
Bany = np.zeros(n, bool); Cany = np.zeros(len(Y), bool)
dx_, _ = tx.query(py, distance_upper_bound=rb + 0.5); y_unmatched = ~np.isfinite(dx_)
for b in bands:
    mx, ex, okx = X["m_" + b].values, X["e_" + b].values, X["ok_" + b].values
    my, ey, oky = Y["m_" + b].values, Y["e_" + b].values, Y["ok_" + b].values
    fl = np.where(np.isfinite(my), 10 ** (-0.4 * my), 0.0)
    bs = np.bincount(i[inb], weights=fl[j[inb]], minlength=n); ring = np.bincount(i[~inb], weights=fl[j[~inb]], minlength=n)
    nbad = np.bincount(i[inb], weights=(~oky[j[inb]] & np.isfinite(my[j[inb]])).astype(float), minlength=n)
    with np.errstate(all="ignore"):
        ms = -2.5 * np.log10(bs)
    hi = max(arch.SATLIM[sx][b], arch.SATLIM[sy][b]) + 0.5
    base = okx & (bs > 0) & (nbad == 0) & (mx >= hi) & (ms >= hi) & footY
    dlt = ms - mx
    cal = base & (ex < 0.05) & (ring == 0)
    off = float(np.median(dlt[cal])) if cal.sum() > 50 else 0.0
    dlt = dlt - off
    sig = np.full(n, np.nan); tab = []
    for lo in np.arange(8, 22, 0.5):
        s = base & (mx >= lo) & (mx < lo + 0.5)
        if s.sum() >= 30:
            sg = cmp.robust_sigma(dlt[s]); sig[s] = sg; tab.append((float(lo), int(s.sum()), float(sg)))
    elig = base & ~(ring > 0.2 * bs) & ~prox_bad & np.isfinite(sig)
    eyb = np.sqrt(np.bincount(i[inb], weights=np.nan_to_num(ey[j[inb]]) ** 2, minlength=n))
    hit = elig & (np.abs(dlt) >= np.maximum(1.5, 5 * sig)) & (np.abs(dlt) >= 5 * np.hypot(ex, eyb))
    R["d_" + b] = np.where(base, dlt, np.nan); R["elig_" + b] = elig; R["hit_" + b] = hit; R["mY_" + b] = ms
    # B-like: in X, nothing of Y in the beam, Y limit at least 1.5 mag deeper
    gy = np.isfinite(my) & (ey < 0.2); limY = local_limit(py[gy], cKDTree(py[gy]), my[gy], px)
    Bb = okx & footY & (R.nbeamY.values == 0) & (mx <= limY - 1.5) & (mx >= hi)
    R["B_" + b] = Bb; Bany |= Bb
    # C-like: in Y, nothing of X within beam + 0.5, X limit at least 1.5 mag fainter than the Y magnitude
    gx = np.isfinite(mx) & (ex < 0.2); limX = local_limit(px[gx], cKDTree(px[gx]), mx[gx], py)
    Cb = oky & footX & y_unmatched & (my <= limX - 1.5) & (my >= hi)
    Cany |= Cb
    cut["bands"][b] = dict(offset=off, eligible=int(elig.sum()), hits_brighter=int((hit & (dlt < 0)).sum()), hits_fainter=int((hit & (dlt > 0)).sum()),
                           B_like=int(Bb.sum()), B_tested=int((okx & footY & (mx <= limY - 1.5) & (mx >= hi)).sum()),
                           C_like=int(Cb.sum()), C_tested=int((oky & footX & (my <= limX - 1.5) & (my >= hi)).sum()), scatter=tab)
R["B_any"] = Bany
H = np.c_[[R["hit_" + b].values for b in bands]].T; R["A_any"] = H.any(1); R["A_nhit"] = H.sum(1)
cut["A_any"] = int(H.any(1).sum()); cut["A_two_band"] = int((H.sum(1) >= 2).sum()); cut["B_any"] = int(Bany.sum()); cut["C_any"] = int(Cany.sum())
R.to_parquet(os.path.join(W, "sel", "%s_%s_vs_%s.parquet" % (field, sx, sy)))
Yc = Y[Cany].copy(); Yc.to_parquet(os.path.join(W, "sel", "%s_%s_vs_%s_C.parquet" % (field, sx, sy)))
json.dump(cut, open(os.path.join(W, "sel", "%s_%s_vs_%s_cutflow.json" % (field, sx, sy)), "w"), indent=1)
for b in bands: cut["bands"][b].pop("scatter")
print(json.dumps(cut))
