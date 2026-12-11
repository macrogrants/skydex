#!/usr/bin/env python
"""Follow-up step 14 (tasks 2 and 3): forced pixel-level photometry of the follow-up targets in every exposure
of every OTHER Roman program / filter that covers them.

Coverage: the L3 sky cells containing the position (work/lmc/followup/skycell_{name}_keys.csv, written by
code/transients/27_skycell_coverage.py, which is not modified) -> association files -> member exposures.
For each member exposure: footer of the per-exposure L4 catalogue (footprint, times), catalogue columns for
the stars within 45 arcsec, local affine registration of the 1018 date-B reference positions onto that
exposure's pixels, 91x91 pixel cutout of the L2 image by HTTP range requests, aperture photometry (r = 2 pix)
at the registered positions of the target, of control stars of similar F146 magnitude, of 8 'empty' positions
and of calibration stars (aperture / catalogue PSF flux -> encircled-energy fraction of the aperture).

Outputs (work/lmc/followup/): forced_{name}_exposures.csv, forced_{name}_objects.csv (long format: one row per
exposure and object), forced_{name}_cut.npz (cutouts, for stacks), forced_{name}_members.csv
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys, re, json, argparse, warnings, datetime
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from calcut import fetch_cutout
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
from astropy.time import Time

FU = os.path.join(WORK, "followup"); SEARCH = os.path.join(WORK, "search")
RULES = json.load(open(os.path.join(os.path.dirname(__file__), "followup_rules.json")))
HALF = 45; R_AP = 2.0; R_REG = 45.0
COLS = ["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "psf_flags", "image_flags", "nn_distance"]
BADDQ = 1 | (1 << 1) | (1 << 10) | (1 << 30)


def sizes_other():
    cache = os.path.join(FU, "sizes_other.tsv")
    if not os.path.exists(cache):
        pat = re.compile(r"^roman/public/(1006|1008|1028|1029|1041|1047)/(L2/\S+_cal\.asdf|L4/r\d{19}_\d{4}_wfi\d\d_f\d{3}_cat\.parquet)\t")
        with open(os.path.join(INDEX, "keys.tsv")) as f, open(cache, "w") as g:
            for line in f:
                if pat.match(line):
                    k, _, s = line.rstrip("\n").split("\t"); g.write(f"{k}\t{s}\n")
    d = {}
    for line in open(cache):
        k, s = line.rstrip("\n").split("\t"); d[k] = int(s)
    return d


def members(name, nthreads=8):
    out = os.path.join(FU, f"forced_{name}_members.csv")
    if os.path.exists(out): return pd.read_csv(out, dtype=str)
    K = pd.read_csv(os.path.join(FU, f"skycell_{name}_keys.csv"), dtype=str)
    K = K[K.key.str.endswith("_asn.json") & (K.program != "1018")]
    def one(k):
        try:
            import json as _j
            j = _j.loads(http_range(k, 0, 4000000))
            return [m["expname"] for p in j["products"] for m in p["members"]]
        except Exception as e:
            return ["ERROR " + repr(e)]
    with ThreadPoolExecutor(nthreads) as ex: res = list(ex.map(one, K.key.values))
    rows = set(); nerr = 0
    for prog, r in zip(K.program.values, res):
        for m in r:
            if m.startswith("ERROR"): nerr += 1; continue
            rows.add((prog, m))
    M = pd.DataFrame(sorted(rows), columns=["program", "expname"]); M["filt"] = M.expname.str.extract(r"_(f\d{3})_cal")[0]
    M.attrs["nerr"] = nerr; M.to_csv(out, index=False)
    print(f"{name}: {len(K)} association files, {nerr} unreadable, {len(M)} distinct member exposures", flush=True)
    return M


def poly_margin(s, ra, dec):
    v = [float(x) for x in re.findall(r"[-+]?\d+\.\d+", s)]
    if len(v) < 6: return None
    P = np.array(v).reshape(-1, 2); c = np.cos(np.radians(dec)); xy = np.c_[(P[:, 0] - ra) * c, P[:, 1] - dec] * 3600
    n = len(xy); d = []
    for i in range(n):
        a, b = xy[i], xy[(i + 1) % n]; e = b - a
        d.append((e[0] * (-a[1]) - e[1] * (-a[0])) / np.hypot(*e))
    d = np.array(d)
    return float(d.min()) if (d > 0).all() else (float((-d).min()) if (d < 0).all() else -1.0)


def read_cat(key, size, ra, dec):
    """Footer first (footprint test), then the needed columns.  Returns (meta dict, columns dict or None)."""
    import pyarrow.parquet as pq
    tail = http_range(key, suffix=min(200000, size)); flen = int.from_bytes(tail[-8:-4], "little")
    if flen + 8 > len(tail): tail = http_range(key, suffix=flen + 8)
    f = SparseFile(key, size); f.add(size - len(tail), tail)
    pf = pq.ParquetFile(f); md = pf.schema_arrow.metadata or {}
    g = lambda k: md.get(("roman.meta." + k).encode(), b"").decode(errors="replace")
    meta = dict(s_region=g("wcsinfo.s_region"), start_time=g("exposure.start_time"), end_time=g("exposure.end_time"), exptime=g("exposure.exposure_time"),
                filt=g("instrument.optical_element"), visit=g("observation.visit_id"), pa=g("pointing.pa_aperture"),
                conv=g("photometry.conversion_megajanskys"), parea=g("photometry.pixel_area"))
    m = poly_margin(meta["s_region"], ra, dec); meta["margin"] = m
    if m is None or m < 3.0: return meta, None
    rg = pf.metadata.row_group(0); rngs = []
    names = set(pf.schema_arrow.names); cols = [c for c in COLS if c in names]
    for i in range(rg.num_columns):
        c = rg.column(i)
        if c.path_in_schema in cols:
            s = c.dictionary_page_offset if c.dictionary_page_offset is not None else c.data_page_offset
            s = min(s, c.data_page_offset); rngs.append([s, s + c.total_compressed_size])
    rngs.sort(); mg = []
    for s, e in rngs:
        if mg and s - mg[-1][1] <= 300000: mg[-1][1] = max(e, mg[-1][1])
        else: mg.append([s, e])
    for s, e in mg: f.fetch(s, e - 1)
    t = pf.read(columns=cols)
    return meta, {n: t.column(n).to_numpy(zero_copy_only=False) for n in cols}


def ap_sum(im, cx, cy, r, sub=5):
    ix, iy = int(round(cx)), int(round(cy)); h = int(np.ceil(r)) + 1
    if ix - h < 0 or iy - h < 0 or ix + h + 1 > im.shape[1] or iy + h + 1 > im.shape[0]: return np.nan, np.nan
    yy, xx = np.mgrid[iy - h:iy + h + 1, ix - h:ix + h + 1]; o = (np.arange(sub) + 0.5) / sub - 0.5; w = np.zeros(xx.shape)
    for dy in o:
        for dx in o: w += ((xx + dx - cx) ** 2 + (yy + dy - cy) ** 2) <= r * r
    w /= sub ** 2
    return float((im[iy - h:iy + h + 1, ix - h:ix + h + 1] * w).sum()), float(w.sum())


def local_bkg(im, mask, cx, cy, r1=6.0, r2=12.0):
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]; rr = np.hypot(xx - cx, yy - cy)
    v = im[(rr > r1) & (rr < r2) & ~mask & np.isfinite(im)]
    if len(v) < 30: v = im[(rr > r1) & (rr < r2) & np.isfinite(im)]
    if len(v) < 10: return np.nan, np.nan
    med = np.median(v); s = 1.4826 * np.median(np.abs(v - med)); v = v[np.abs(v - med) < 3 * s] if s > 0 else v
    return float(np.median(v)), float(1.4826 * np.median(np.abs(v - np.median(v))))


def objects_for(name):
    """Target, control stars, empty positions: offsets (arcsec, tangent plane E/N) from the target in the 1018 date-B frame."""
    T = RULES["targets"][name]
    st = pd.read_parquet(os.path.join(SEARCH, f"{T['det']}_d1_stars.parquet"))
    c = np.cos(np.radians(T["dec"])); xi = (st.ra.values - T["ra"]) * c * 3600; eta = (st.dec.values - T["dec"]) * 3600
    st = st.assign(xi=xi, eta=eta, r=np.hypot(xi, eta)); reg = st[st.r < R_REG].reset_index(drop=True)
    tmag = float(st[st.sid == T["sid"]].mag.iloc[0])
    inner = reg[(reg.r > 15 * 0.11) & (np.maximum(reg.xi.abs(), reg.eta.abs()) < 36 * 0.11) & (reg.nn >= 0.5) & reg.qual]
    for width in (0.5, 1.0, 1.5, 2.5):       # declared rule: 0.5, widened to 1.0; wider still only if fewer than 3 stars exist (recorded)
        ctl = inner[(inner.mag - tmag).abs() <= width]
        if len(ctl) >= 3: break
    ctl = ctl.assign(dm=(ctl.mag - tmag).abs()).sort_values("dm").head(8)
    objs = [dict(obj="target", sid=T["sid"], xi=0.0, eta=0.0, mag=tmag)]
    objs += [dict(obj=f"control{i + 1}", sid=int(r.sid), xi=float(r.xi), eta=float(r.eta), mag=float(r.mag)) for i, (_, r) in enumerate(ctl.iterrows())]
    tree = cKDTree(np.c_[reg.xi, reg.eta]); rng = np.random.default_rng(int(T["sid"])); emp = []
    for mind in (0.8, 0.65, 0.5):
        for _ in range(4000):
            if len(emp) >= 8: break
            p = rng.uniform(-3.6, 3.6, 2)
            if np.hypot(*p) < 1.2: continue
            if tree.query(p)[0] < mind: continue
            if any(np.hypot(p[0] - e[0], p[1] - e[1]) < 0.8 for e in emp): continue
            emp.append((p[0], p[1], mind))
    objs += [dict(obj=f"empty{i + 1}", sid=-1, xi=float(e[0]), eta=float(e[1]), mag=np.nan, min_dist_to_cat=e[2]) for i, e in enumerate(emp)]
    return T, reg, pd.DataFrame(objs), width


def one_exposure(args):
    prog, expname, T, reg, objs, sizes, nocut = args
    row = dict(program=prog, expname=expname, status="")
    ckey = f"roman/public/{prog}/L4/" + expname.replace("_cal.asdf", "_cat.parquet"); lkey = f"roman/public/{prog}/L2/" + expname
    try:
        if ckey not in sizes: row["status"] = "no catalogue"; return row, [], None
        meta, cat = read_cat(ckey, sizes[ckey], T["ra"], T["dec"])
        row.update({k: meta[k] for k in ("start_time", "end_time", "exptime", "filt", "visit", "pa", "margin")})
        if cat is None: row["status"] = "position outside footprint (margin < 3 arcsec)"; return row, [], None
        c = np.cos(np.radians(T["dec"])); xi = (cat["ra_psf"] - T["ra"]) * c * 3600; eta = (cat["dec_psf"] - T["dec"]) * 3600
        m = np.isfinite(xi) & np.isfinite(eta) & (np.hypot(xi, eta) < R_REG + 2) & np.isfinite(cat["x_psf"]) & np.isfinite(cat["psf_flux"])
        if m.sum() < 15: row["status"] = f"only {int(m.sum())} catalogue stars within 45 arcsec"; return row, [], None
        cx, cy = cat["x_psf"][m].astype(float), cat["y_psf"][m].astype(float); cxi, ceta = xi[m], eta[m]
        tr = cKDTree(np.c_[cxi, ceta]); d, j = tr.query(np.c_[reg.xi, reg.eta])
        g = d < 0.5
        off = np.median(cxi[j[g]] - reg.xi.values[g]), np.median(ceta[j[g]] - reg.eta.values[g])
        d, j = tr.query(np.c_[reg.xi + off[0], reg.eta + off[1]]); g = d < 0.12
        if g.sum() < 12: row["status"] = f"only {int(g.sum())} registration stars"; return row, [], None
        A = np.c_[np.ones(g.sum()), reg.xi.values[g], reg.eta.values[g]]; bx, by = cx[j[g]], cy[j[g]]
        for _ in range(2):
            px_ = np.linalg.lstsq(A, bx, rcond=None)[0]; py_ = np.linalg.lstsq(A, by, rcond=None)[0]
            res = np.hypot(A @ px_ - bx, A @ py_ - by); s = 1.4826 * np.median(res); keep = res < max(3 * s, 0.05)
            A, bx, by = A[keep], bx[keep], by[keep]
        px_ = np.linalg.lstsq(A, bx, rcond=None)[0]; py_ = np.linalg.lstsq(A, by, rcond=None)[0]
        res = np.hypot(A @ px_ - bx, A @ py_ - by)
        row.update(n_reg=int(len(bx)), reg_rms_pix=float(np.sqrt(np.mean(res ** 2))), wcs_off_xi_mas=float(off[0] * 1000), wcs_off_eta_mas=float(off[1] * 1000),
                   x_t=float(px_[0]), y_t=float(py_[0]))
        # astrometric residual (catalogue PSF position minus registered reference position) of every matched star within 30 arcsec
        Aall = np.c_[np.ones(len(reg)), reg.xi.values, reg.eta.values]; M2 = np.array([[px_[1], px_[2]], [py_[1], py_[2]]])
        rx = cx[j] - Aall @ px_; ry = cy[j] - Aall @ py_; dsky = np.linalg.solve(M2, np.vstack([rx, ry]))
        ga = g & (reg.r.values < 30.0) & (np.hypot(rx, ry) < 1.5)
        astrom = pd.DataFrame(dict(expname=expname, sid=reg.sid.values[ga], dxi_mas=(dsky[0][ga] * 1000).astype("f4"), deta_mas=(dsky[1][ga] * 1000).astype("f4"),
                                   flux=cat["psf_flux"][m][j[ga]].astype("f4"), x=cx[j[ga]].astype("f4"), y=cy[j[ga]].astype("f4")))
        row["_astrom"] = astrom
        if nocut: row["status"] = "ok (astrometry only)"; return row, [], None
        if not (16 < px_[0] < 4088 - 16 and 16 < py_[0] < 4088 - 16): row["status"] = "too close to detector edge"; return row, [], None
        C = fetch_cutout(None, None, px_[0], py_[0], half=HALF, key=lkey)
        im = C["data"].astype(float); dq = C["dq"]; zp = C["njy_per_dn"]; row["njy_per_dn"] = zp
        ox, oy = C["x0"], C["y0"]
        # mask of catalogued sources for the background estimate
        inside = (cx - ox > -3) & (cx - ox < 2 * HALF + 4) & (cy - oy > -3) & (cy - oy < 2 * HALF + 4)
        yy, xx = np.mgrid[0:2 * HALF + 1, 0:2 * HALF + 1]; mask = np.zeros(im.shape, bool)
        for x_, y_ in zip(cx[inside] - ox, cy[inside] - oy): mask |= (xx - x_) ** 2 + (yy - y_) ** 2 < 3.5 ** 2
        row["sky_dn"] = float(np.median(im[~mask & np.isfinite(im)])) if (~mask & np.isfinite(im)).sum() > 50 else np.nan
        # calibration stars: aperture / catalogue PSF flux
        pf = cat["psf_flux"][m]; pe = cat["psf_flux_err"][m]; nn = cat["nn_distance"][m] if "nn_distance" in cat else np.full(m.sum(), 9.0)
        fl = cat["image_flags"][m] if "image_flags" in cat else np.zeros(m.sum())
        calm = inside & (cx - ox > 10) & (cx - ox < 2 * HALF - 10) & (cy - oy > 10) & (cy - oy < 2 * HALF - 10) & (pf / pe > 30) & (nn > 0.6)
        ks = []
        for x_, y_, f_ in zip(cx[calm] - ox, cy[calm] - oy, pf[calm]):
            ixx, iyy = int(round(x_)), int(round(y_))
            if (dq[iyy - 2:iyy + 3, ixx - 2:ixx + 3] & BADDQ).any(): continue
            b, _ = local_bkg(im, mask, x_, y_); s_, a_ = ap_sum(im, x_, y_, R_AP)
            if np.isfinite(b) and np.isfinite(s_): ks.append((s_ - b * a_) * zp / f_)
        row["n_cal"] = len(ks); row["ee_exposure"] = float(np.median(ks)) if len(ks) >= 3 else np.nan
        orows = []
        for _, o in objs.iterrows():
            x_ = px_[0] + px_[1] * o.xi + px_[2] * o.eta - ox; y_ = py_[0] + py_[1] * o.xi + py_[2] * o.eta - oy
            b, sb = local_bkg(im, mask, x_, y_); s_, a_ = ap_sum(im, x_, y_, R_AP)
            ixx, iyy = int(round(x_)), int(round(y_))
            bad = bool((dq[max(0, iyy - 2):iyy + 3, max(0, ixx - 2):ixx + 3] & BADDQ).any()); dqor = int(np.bitwise_or.reduce(dq[max(0, iyy - 2):iyy + 3, max(0, ixx - 2):ixx + 3].ravel()))
            r_ = dict(program=prog, expname=expname, obj=o.obj, x=float(x_), y=float(y_), ap_dn=(s_ - b * a_) if np.isfinite(s_) and np.isfinite(b) else np.nan,
                      bkg_dn=b, bkg_sig_dn=sb, e_ap_dn_bkg=float(sb * np.sqrt(a_)) if np.isfinite(sb) and np.isfinite(a_) else np.nan, dq_bad=bad, dq_or=dqor)
            # catalogue detection at this position (PSF-fit position residual in the registered frame)
            dd = np.hypot(cx - ox - x_, cy - oy - y_); k = int(np.argmin(dd))
            if dd[k] < 1.5:
                M2 = np.array([[px_[1], px_[2]], [py_[1], py_[2]]]); dxi, deta = np.linalg.solve(M2, [cx[k] - ox - x_, cy[k] - oy - y_])
                r_.update(cat_psf_flux=float(pf[k]), cat_psf_err=float(pe[k]), cat_dxi_mas=float(dxi * 1000), cat_deta_mas=float(deta * 1000),
                          cat_psf_flags=int(cat["psf_flags"][m][k]) if "psf_flags" in cat else -1, cat_image_flags=int(fl[k]))
            orows.append(r_)
        row["status"] = "ok"
        return row, orows, (im.astype("f4"), dq, ox, oy)
    except Exception as e:
        row["status"] = "FAILED " + repr(e)[:200]
        return row, [], None


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--names", default="c46793,c8186,c11128"); ap.add_argument("--threads", type=int, default=8)
    a = ap.parse_args(); sizes = sizes_other()
    for name in a.names.split(","):
        out = os.path.join(FU, f"forced_{name}_exposures.csv")
        if os.path.exists(out): print(name, "already done"); continue
        M = members(name, a.threads); T, reg, objs, width = objects_for(name)
        objs.to_csv(os.path.join(FU, f"forced_{name}_objlist.csv"), index=False)
        print(f"{name}: {len(M)} member exposures in programs {sorted(M.program.unique())}; registration stars {len(reg)}; controls {int(objs.obj.str.startswith('control').sum())} (|dmag| <= {width}); empties {int(objs.obj.str.startswith('empty').sum())}", flush=True)
        jobs = [(r.program, r.expname, T, reg, objs, sizes, False) for r in M.itertuples()]
        # program 1018 itself: a sample of exposures of each date for the astrometry only (its photometry comes from the big cutouts)
        cov = pd.read_csv(os.path.join(FU, "coverage_1018.csv")); cov = cov[(cov.name == name) & cov.covered]
        ex18 = load_exposures(); s18 = load_sizes(); sizes.update(s18)
        for c_ in cov.itertuples():
            dnum = "AB".index(c_.date); ee = ex18[ex18.date == dnum].exp.values; step = 5 if dnum == 0 else 12
            jobs += [("1018", f"{e_}_{c_.det}_f146_cal.asdf", T, reg, objs, sizes, True) for e_ in ee[::step]]
        E, O, cuts, dqs, idx, oxs, oys, AST = [], [], [], [], [], [], [], []
        with ThreadPoolExecutor(a.threads) as ex:
            for k, (row, orows, cut) in enumerate(ex.map(one_exposure, jobs)):
                if "_astrom" in row: AST.append(row.pop("_astrom"))
                E.append(row); O += orows
                if cut is not None: cuts.append(cut[0]); dqs.append(cut[1]); idx.append(row["expname"]); oxs.append(cut[2]); oys.append(cut[3])
                if (k + 1) % 200 == 0: print(f"  {k + 1}/{len(jobs)}", flush=True)
        E = pd.DataFrame(E)
        ok = E.status.str.startswith("ok")
        if AST: pd.concat(AST, ignore_index=True).to_parquet(os.path.join(FU, f"forced_{name}_astrom.parquet"))
        t0 = pd.to_datetime(E.start_time[ok]); E.loc[ok, "mjd_mid"] = Time(list(t0.dt.strftime("%Y-%m-%dT%H:%M:%S.%f")), scale="utc").mjd + pd.to_numeric(E.exptime[ok]).values / 2 / 86400
        E.to_csv(out, index=False); pd.DataFrame(O).to_csv(os.path.join(FU, f"forced_{name}_objects.csv"), index=False)
        np.savez_compressed(os.path.join(FU, f"forced_{name}_cut.npz"), data=np.array(cuts, "f4"), dq=np.array(dqs, "u4"), expname=np.array(idx), x0=np.array(oxs), y0=np.array(oys))
        print(E.status.str.slice(0, 40).value_counts().to_string()); print(E[ok].groupby(["program", "filt"]).size().to_string(), flush=True)
