import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, warnings, time
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_jellyfish")
import l3io

# usage: 02_measure.py <prog>
# Measures frozen tail statistic (RULES.md) for members + field galaxies in
# member cells, rotated/mirror controls, and stamp injections.
# Data fetched by range requests (header + data block only), released per cell.

prog = str(sys.argv[1])
OUT = "work/muse_jellyfish/results"
S = pd.read_csv(f"{OUT}/samples_withcell.csv", dtype={"prog": str})
cells = pd.read_csv(f"{OUT}/cells_{prog}.csv", dtype=str)
sub = S[S.prog == prog].copy()
memcells = sorted(set(sub.loc[sub.kind == "member", "cell"]))
meas = sub[(sub.kind == "member") | ((sub.kind == "field") & sub.cell.isin(memcells))].copy()
meas = meas.sort_values(["cell", "src_index"]).reset_index(drop=True)
print(prog, "measuring", len(meas), "members", int((meas.kind == "member").sum()),
      "field", int((meas.kind == "field").sum()), "cells", len(memcells), flush=True)

HALF = 182  # 10.01 arcsec at 0.055"/pix
yy, xx = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]
px = xx.ravel().astype(float); py = yy.ravel().astype(float)

import re
def parse_wcsinfo(y):
    # L3 WCS is a single TAN fitswcs step (pc = rotation_matrix in wcsinfo,
    # no distortion steps in any checked header). Analytic TAN verified
    # against GWCS to <1e-9 pix on a 1049 cell (2026-12-12, see log).
    i = y.find("\n    wcsinfo:")
    if i < 0:
        i = y.find("wcsinfo:")
    seg = y[i:i + 4000]
    def f(name):
        m = re.search(rf"\b{name}: ([-+0-9.eE]+)", seg); return float(m.group(1))
    m = re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]", seg)
    pc = np.array([[float(v) for v in m.group(1).split(",")], [float(v) for v in m.group(2).split(",")]])
    return f("ra_ref"), f("dec_ref"), f("x_ref"), f("y_ref"), f("pixel_scale_ref"), pc

def pix2world(x, yv, W):
    ra0, dec0, xr, yr, ps, pc = W; d0 = np.radians(dec0); cd = np.radians(ps)
    u = pc @ np.vstack([np.atleast_1d(x) - xr, np.atleast_1d(yv) - yr])
    xi, eta = cd * u[0], cd * u[1]; rho = np.hypot(xi, eta); c = np.arctan(rho)
    dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / np.maximum(rho, 1e-30), 0))
    ra = np.radians(ra0) + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    return np.degrees(ra) % 360, np.degrees(dec)

def world2pix(ra, dec, W):
    ra0, dec0, xr, yr, ps, pc = W; d0 = np.radians(dec0); cd = np.radians(ps)
    r = np.radians(np.atleast_1d(ra)); d = np.radians(np.atleast_1d(dec))
    dra = (r - np.radians(ra0) + np.pi) % (2 * np.pi) - np.pi
    den = np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(dra)
    xi = np.cos(d) * np.sin(dra) / den
    eta = (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(dra)) / den
    u = np.linalg.inv(pc) @ np.vstack([xi / cd, eta / cd])
    return u[0] + xr, u[1] + yr

def metrics_for_pa(pa_deg, vals_ann, pa_ann, r_ann, shift_vec, F_in, sigma_pix, coverage):
    sec = (np.floor(((pa_ann - pa_deg + 22.5) % 360.0) / 45.0)).astype(int) % 8
    sums = np.bincount(sec, weights=vals_ann, minlength=8)
    cnts = np.bincount(sec, minlength=8).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        A = np.where(cnts > 0, sums / np.maximum(cnts, 1), np.nan)
    sig_w = sigma_pix / np.sqrt(np.maximum(cnts, 1) / 4.0)
    A0 = A[0]; Aother = np.nanmax(A[1:]) if np.isfinite(A[1:]).any() else np.nan
    S_tail = (A0 - Aother) / (np.sqrt(2.0) * sig_w[0]) if np.isfinite(A0) and sig_w[0] > 0 else np.nan
    tail_frac = sums[0] / F_in if F_in > 0 else np.nan
    m_outer = (sec == 0) & (r_ann >= 4.0)
    n_out = int(m_outer.sum())
    A_outer = float(np.mean(vals_ann[m_outer])) if n_out else np.nan
    sig_outer = sigma_pix / np.sqrt(max(n_out, 1) / 4.0)
    u = np.array([np.sin(np.radians(pa_deg)), np.cos(np.radians(pa_deg))])
    shift_proj = float(np.dot(shift_vec, u))
    is_max = bool(np.isfinite(A0) and A0 >= np.nanmax(A))
    passed = bool(coverage >= 0.95 and F_in > 0 and np.isfinite(S_tail) and S_tail >= 6.0
                  and np.isfinite(A0) and A0 >= 6.0 * sig_w[0]
                  and np.isfinite(A_outer) and A_outer >= 4.0 * sig_outer
                  and np.isfinite(tail_frac) and tail_frac >= 0.08
                  and shift_proj >= 0.30 and is_max)
    return dict(S_tail=float(S_tail), A_anti=float(A0), A_other=float(Aother),
                tail_frac=float(tail_frac), shift_proj=shift_proj,
                A_outer=A_outer, sig_outer=float(sig_outer), anti_is_max=is_max, passed=passed)

rng_inj = np.random.default_rng(20261212)
rows = []; inj_rows = []
t0 = time.time()
for cell in memcells:
    crow = cells[cells.cell == cell]
    if len(crow) == 0 or not isinstance(crow.key.iloc[0], str):
        print("NOKEY", prog, cell, flush=True)
        g = meas[meas.cell == cell]
        for _, r in g.iterrows():
            rows.append(dict(src_index=r.src_index, prog=prog, kind=r.kind, cluster_id=r.cluster_id,
                             ra=r.ra, dec=r.dec, m158=r.m158, r_centre=r.r_centre, pa_anti=r.pa_anti,
                             companion=bool(r.companion), coverage=0.0, F_in=np.nan, passed=False,
                             rot_passed=False, mirror_passed=False, measured=False, cell=cell))
        continue
    key = crow.key.iloc[0]
    try:
        ytxt, offs, fb, size = l3io.header(key)
        W = parse_wcsinfo(ytxt)
        img = l3io.read_array(key, "data", hdr=(ytxt, offs, fb, size))
    except Exception as e:
        print("CELLFAIL", prog, cell, type(e).__name__, str(e)[:200], flush=True)
        g = meas[meas.cell == cell]
        for _, r in g.iterrows():
            rows.append(dict(src_index=r.src_index, prog=prog, kind=r.kind, cluster_id=r.cluster_id,
                             ra=r.ra, dec=r.dec, m158=r.m158, r_centre=r.r_centre, pa_anti=r.pa_anti,
                             companion=bool(r.companion), coverage=0.0, F_in=np.nan, passed=False,
                             rot_passed=False, mirror_passed=False, measured=False, cell=cell))
        continue
    g = meas[meas.cell == cell].reset_index(drop=True)
    xs, ys = world2pix(g.ra.values.astype(float), g.dec.values.astype(float), W)
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    # Jacobian at cell centre (arcsec per pixel), sky X=dRA*cosdec, Y=dDec
    x0, y0 = 2500.0, 2500.0
    ra00, dec00 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0], [y0], W)]
    ra10, dec10 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0 + 10], [y0], W)]
    ra01, dec01 = [float(np.atleast_1d(v)[0]) for v in pix2world([x0], [y0 + 10], W)]
    cd = np.cos(np.radians(dec00))
    J = np.array([[ (ra10 - ra00) * cd * 3600.0 / 10.0, (ra01 - ra00) * cd * 3600.0 / 10.0],
                  [ (dec10 - dec00) * 3600.0 / 10.0, (dec01 - dec00) * 3600.0 / 10.0]])
    X = J[0, 0] * px + J[0, 1] * py; Y = J[1, 0] * px + J[1, 1] * py
    R = np.hypot(X, Y); PA = (np.degrees(np.arctan2(X, Y)) + 360.0) % 360.0
    pix_area = abs(np.linalg.det(J))
    m_inner = R <= 2.0; m_cen = R <= 5.0; m_bg = (R >= 8.0) & (R < 10.0)
    m_ann = (R >= 2.5) & (R <= 7.0); m_disc = R < 7.0
    idx_inner = np.where(m_inner)[0]; idx_cen = np.where(m_cen)[0]
    idx_peak = np.where(R <= 1.0)[0]
    idx_bg = np.where(m_bg)[0]; idx_ann = np.where(m_ann)[0]; idx_disc = np.where(m_disc)[0]
    Xc, Yc = X[idx_cen], Y[idx_cen]; Xi_, Yi_ = X[idx_inner], Y[idx_inner]
    PAann, Rann = PA[idx_ann], R[idx_ann]
    H, W = img.shape
    for i, r in g.iterrows():
        cx = int(round(xs[i])); cy = int(round(ys[i]))
        base = dict(src_index=r.src_index, prog=prog, kind=r.kind, cluster_id=r.cluster_id,
                    cluster_name=r.cluster_name if "cluster_name" in g else "", ra=r.ra, dec=r.dec,
                    m158=r.m158, r_centre=r.r_centre, pa_anti=r.pa_anti, companion=bool(r.companion),
                    companion_broad=bool(r.companion_broad) if "companion_broad" in g else False,
                    cell=cell, cell_visit=r.cell_visit if "cell_visit" in g else "")
        if not (HALF <= cx < W - HALF and HALF <= cy < H - HALF):
            rows.append({**base, "coverage": 0.0, "F_in": np.nan, "passed": False,
                         "rot_passed": False, "mirror_passed": False, "measured": False})
            continue
        stamp = img[cy - HALF:cy + HALF + 1, cx - HALF:cx + HALF + 1].ravel().astype(float)
        fin_disc = np.isfinite(stamp[idx_disc]); coverage = float(fin_disc.mean())
        bgv = stamp[idx_bg]; bgv = bgv[np.isfinite(bgv)]
        if len(bgv) < 100 or coverage < 0.5:
            rows.append({**base, "coverage": coverage, "F_in": np.nan, "passed": False,
                         "rot_passed": False, "mirror_passed": False, "measured": False})
            continue
        bg = float(np.median(bgv)); sig = float(1.4826 * np.median(np.abs(bgv - bg)))
        vals = stamp - bg
        pk = vals[idx_peak]; pk = pk[np.isfinite(pk)]
        centre_peak_sig = float(pk.max() / sig) if len(pk) and sig > 0 else 0.0
        if centre_peak_sig < 8.0:
            rows.append({**base, "coverage": coverage, "F_in": np.nan, "passed": False,
                         "rot_passed": False, "mirror_passed": False, "measured": False,
                         "centre_fail": True, "centre_peak_sig": centre_peak_sig})
            continue
        F_in = float(np.nansum(vals[idx_inner][np.isfinite(vals[idx_inner])]))
        # centroid shift vector (outer r<=5 minus inner r<=2, positive weights)
        def cen(idx, XX, YY):
            v = vals[idx]; m = np.isfinite(v); w = np.clip(v[m], 0, None)
            if w.sum() <= 0:
                return np.array([np.nan, np.nan])
            return np.array([np.sum(w * XX[m]) / w.sum(), np.sum(w * YY[m]) / w.sum()])
        shift_vec = cen(idx_cen, Xc, Yc) - cen(idx_inner, Xi_, Yi_)
        vann = vals[idx_ann]; fin = np.isfinite(vann)
        pa_anti = float(r.pa_anti)
        met = metrics_for_pa(pa_anti, vann[fin], PAann[fin], Rann[fin], shift_vec, F_in, sig, coverage)
        met_rot = metrics_for_pa(pa_anti + 180.0, vann[fin], PAann[fin], Rann[fin], shift_vec, F_in, sig, coverage)
        # mirror: sector-level equivalent (A1) -> same wedge mapping as rotated
        rows.append({**base, "coverage": coverage, "F_in": F_in, "bg": bg, "sigma_pix": sig,
                     "S_tail": met["S_tail"], "A_anti": met["A_anti"], "A_other": met["A_other"],
                     "tail_frac": met["tail_frac"], "shift_anti": met["shift_proj"],
                     "shift_x": float(shift_vec[0]), "shift_y": float(shift_vec[1]),
                     "A_outer": met["A_outer"], "anti_is_max": met["anti_is_max"],
                     "S_tail_rot": met_rot["S_tail"], "tail_frac_rot": met_rot["tail_frac"],
                     "shift_rot": met_rot["shift_proj"],
                     "passed": met["passed"], "rot_passed": met_rot["passed"],
                     "mirror_passed": met_rot["passed"], "measured": True,
                     "centre_fail": False, "centre_peak_sig": centre_peak_sig})
        if bool(r.get("inject_target", False)) and F_in > 0:
            pa_inj = float(rng_inj.uniform(0, 360))
            u = X * np.sin(np.radians(pa_inj)) + Y * np.cos(np.radians(pa_inj))
            v = X * np.cos(np.radians(pa_inj)) - Y * np.sin(np.radians(pa_inj))
            tail = np.where(u >= 0, 0.15 * F_in * np.exp(-u / 2.0 - v ** 2 / 2.0) / (2.0 * np.sqrt(2 * np.pi) * 1.0), 0.0) * pix_area
            vals_inj = vals + tail  # NOTE: vals already bg-subtracted; bg annulus ~unchanged
            F_in_inj = float(np.nansum(vals_inj[idx_inner][np.isfinite(vals_inj[idx_inner])]))
            def cen2(idx, XX, YY, vv):
                z = vv[idx]; m = np.isfinite(z); w = np.clip(z[m], 0, None)
                if w.sum() <= 0: return np.array([np.nan, np.nan])
                return np.array([np.sum(w * XX[m]) / w.sum(), np.sum(w * YY[m]) / w.sum()])
            shift_inj = cen2(idx_cen, Xc, Yc, vals_inj) - cen2(idx_inner, Xi_, Yi_, vals_inj)
            vann_inj = vals_inj[idx_ann]; fin2 = np.isfinite(vann_inj)
            met_inj = metrics_for_pa(pa_inj, vann_inj[fin2], PAann[fin2], Rann[fin2], shift_inj, F_in_inj, sig, coverage)
            inj_rows.append({**base, "pa_inj": pa_inj, "F_in_inj": F_in_inj, "S_tail_inj": met_inj["S_tail"],
                             "tail_frac_inj": met_inj["tail_frac"], "shift_inj": met_inj["shift_proj"],
                             "passed_inj": met_inj["passed"]})
    del img
    print(prog, cell, "done meas", len(g), "elapsed", round(time.time() - t0, 1), flush=True)

R = pd.DataFrame(rows)
R.to_csv(f"{OUT}/measure_{prog}.csv", index=False)
I = pd.DataFrame(inj_rows)
I.to_csv(f"{OUT}/inject_{prog}.csv", index=False)
print(prog, "rows", len(R), "measured", int(R.measured.sum()) if "measured" in R else "?",
      "passed", int(R.passed.sum()), "rot", int(R.rot_passed.sum()),
      "inj", len(I), "inj_pass", int(I.passed_inj.sum()) if len(I) else 0,
      "elapsed", round(time.time() - t0, 1), flush=True)
