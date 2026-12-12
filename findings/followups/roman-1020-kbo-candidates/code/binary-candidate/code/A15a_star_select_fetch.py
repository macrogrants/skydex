"""Star test of amendments 12 and 12a, step 1: choose point sources of the target's brightness in the same exposures (all detectors) and
cut them out together with PSF reference stars of the same rows. Selection uses the catalogue only, and its shape/flag columns only in
the exposures that are NOT tested (see RULES_A, amendments 12 and 12a).
usage: A15a_star_select_fetch.py [threads, default 4] -> work/satellite/A15_stars.csv, work/satellite/cut_stars/<name>.npz"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slib
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
W = "work/satellite"; SID = "1020_1024_r156_S5_003"; NTH = int(sys.argv[1]) if len(sys.argv) > 1 else 4; H = 30; NMAX = 60
T = pd.read_csv(W + "/targets.csv"); g = T[T.sid == SID].sort_values("mjd").reset_index(drop=True); test = set(pd.read_csv("%s/A10_%s_exposures.csv" % (W, SID)).exp)
g["is_test"] = g.exp.isin(test); print("exposures: %d test, %d selection" % (g.is_test.sum(), (~g.is_test).sum()))
def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
TOL = 2 * np.sin(np.radians(0.2 / 3600) / 2); R3 = 2 * np.sin(np.radians(3.0 / 3600) / 2)
cats = []; mra = np.zeros(0); mdec = np.zeros(0)
for k, r in g.iterrows():
    c = pd.read_parquet("%s/%s_%s.parquet" % (r.catdir, r.exp, r.filt)); c = c[np.isfinite(c.ra) & np.isfinite(c.dec) & np.isfinite(c.x_psf) & np.isfinite(c.y_psf) & np.isfinite(c.psf_flux)].reset_index(drop=True)
    c6 = c[c.det == r.det]; d = np.hypot(c6.x_psf - r.x, c6.y_psf - r.y); jt = d.idxmin(); tflux = float(c.psf_flux[jt]) if d[jt] < 2.0 else np.nan
    if len(mra):
        dd, ii = cKDTree(unit(mra, mdec)).query(unit(c.ra.values, c.dec.values)); new = dd > TOL; mid = np.where(new, -1, ii)
    else: new = np.ones(len(c), bool); mid = np.full(len(c), -1)
    mid[new] = len(mra) + np.arange(new.sum()); mra = np.r_[mra, c.ra.values[new]]; mdec = np.r_[mdec, c.dec.values[new]]
    c["mid"] = mid; c["k"] = k; c["tflux"] = tflux; c["istarget"] = c.index == jt; c["sn"] = c.psf_flux / c.psf_flux_err
    c["psfref"] = (c.sn > 20) & (~c.is_extended) & (c.image_flags == 0) & (c.psf_flags == 0) & (c.nn_distance > 1.5)                  # reference stars: the rule of A2_fetch
    c["onchip"] = (c.x_psf.round() >= H + 3) & (c.x_psf.round() < 4088 - H - 3) & (c.y_psf.round() >= H + 3) & (c.y_psf.round() < 4088 - H - 3)
    cats.append(c[["mid", "k", "det", "x_psf", "y_psf", "ra", "dec", "psf_flux", "sn", "is_extended", "psf_flags", "psfref", "onchip", "tflux", "istarget"]])
C = pd.concat(cats, ignore_index=True); C = C.drop_duplicates(["mid", "k"]); C["is_test"] = g.is_test.values[C.k.values]; C["ratio"] = C.psf_flux / C.tflux
nexp = C.groupby("mid").size(); solid = nexp.index[nexp >= 3].values                                   # matched sources seen in at least 3 exposures
tr = cKDTree(unit(mra[solid], mdec[solid])); nn = np.array([len(x) for x in tr.query_ball_point(unit(mra[solid], mdec[solid]), R3)]) - 1; iso = pd.Series(nn == 0, index=solid)
tgt = set(C.mid[C.istarget]); ok = C[C.onchip]; tt = ok[ok.is_test]; ss = C[~C.is_test]
a = pd.DataFrame(dict(n_test=tt.groupby("mid").size(), ratio_test=tt.groupby("mid").ratio.median(), only06=tt.groupby("mid").det.agg(lambda v: bool((v == 6).all())))).join(
    pd.DataFrame(dict(n_sel=ss.groupby("mid").size(), ext_sel=ss.groupby("mid").is_extended.mean(), psfflag_sel=ss.groupby("mid").psf_flags.agg(lambda v: (v != 0).mean()))), how="inner")
a["iso"] = iso.reindex(a.index).fillna(False).values; a["ra"] = mra[a.index.values]; a["dec"] = mdec[a.index.values]; a["is_target"] = a.index.isin(tgt)
q = a[(a.n_test >= 8) & (a.n_sel >= 6) & ~a.is_target]; print("matched sources %d; on a detector in >= 8 test exposures and detected in >= 6 selection exposures: %d (WFI06 only: %d)" % (len(mra), len(q), q.only06.sum()))
for lab, m in (("not extended in >= 90% of selection exposures", q.ext_sel <= 0.1), ("psf_flags = 0 in >= 90% of selection exposures", q.psfflag_sel <= 0.1), ("isolated (3 arcsec)", q.iso), ("flux within a factor 2 of the target", (q.ratio_test >= 0.5) & (q.ratio_test <= 2.0))):
    q = q[m]; print("  %s: %d (WFI06 only: %d)" % (lab, len(q), q.only06.sum()))
q = q.assign(dlog=np.abs(np.log(q.ratio_test))).sort_values(["only06", "dlog"], ascending=[False, True]).head(NMAX).drop(columns="dlog"); q.index.name = "mid"; q.to_csv(W + "/A15_stars.csv")
print("kept %d test sources (%d on WFI06 throughout); flux ratio to the target %.2f-%.2f" % (len(q), q.only06.sum(), q.ratio_test.min(), q.ratio_test.max()))
os.makedirs(W + "/cut_stars", exist_ok=True); jobs = [(k, det, s) for (k, det), s in C[C.is_test & C.onchip & C.mid.isin(q.index)].groupby(["k", "det"])]; print(len(jobs), "exposure-detector files to read", flush=True)
def jac(c, x, y):
    """local plate Jacobian [[dE/dx, dE/dy], [dN/dx, dN/dy]] in arcsec/px from the catalogue positions within 600 px"""
    m = (np.hypot(c.x_psf - x, c.y_psf - y) < 600).values; ra0 = c.ra.values[m].mean(); de0 = c.dec.values[m].mean()
    e = (c.ra.values[m] - ra0) * np.cos(np.radians(de0)) * 3600; n = (c.dec.values[m] - de0) * 3600; A_ = np.c_[np.ones(m.sum()), c.x_psf.values[m] - x, c.y_psf.values[m] - y]
    ce = np.linalg.lstsq(A_, e, rcond=None)[0]; cn = np.linalg.lstsq(A_, n, rcond=None)[0]; return [ce[1], ce[2], cn[1], cn[2]], int(m.sum())
def work(job):
    k, det, s = job; r = g.loc[k]; name = "%s_wfi%02d_%s" % (r.exp, det, r.filt); out = "%s/cut_stars/%s.npz" % (W, name)
    if os.path.exists(out): return 0
    t0 = time.time(); c = slib.open_cal(str(r.prog), name); rr = [(int(round(y)) - H - 1, int(round(y)) + H + 2) for y in s.y_psf]
    img, nb = slib.read_sparse(c, "data", rr); img = img * np.float32(c["scale"]); dq = slib.read_block(c, "dq", np.uint32, (4088, 4088))
    rowok = np.isfinite(img[:, 2000]) | np.isfinite(img[:, 100]) | np.isfinite(img[:, 3900]); cat = C[(C.k == k) & (C.det == det)]
    ref = cat[cat.psfref & cat.onchip & ~cat.mid.isin(q.index)]; ref = ref[[bool(rowok[int(round(y)) - H:int(round(y)) + H + 1].all()) for y in ref.y_psf]].sort_values("psf_flux", ascending=False).head(24)
    K = [(3, x.mid, x.x_psf, x.y_psf, x.psf_flux, x.ratio) for x in s.itertuples()] + [(1, x.mid, x.x_psf, x.y_psf, x.psf_flux, x.ratio) for x in ref.itertuples()]
    x0 = np.array([int(round(v[2])) for v in K]); y0 = np.array([int(round(v[3])) for v in K]); J = [jac(cat, v[2], v[3]) for v in K]
    np.savez_compressed(out, kind=np.array([v[0] for v in K], np.int8), mid=np.array([v[1] for v in K]), x=np.array([v[2] for v in K]), y=np.array([v[3] for v in K]), x0=x0, y0=y0, flux=np.array([v[4] for v in K]), ratio=np.array([v[5] for v in K]),
                        J=np.array([j[0] for j in J]), nJ=np.array([j[1] for j in J]), cut=np.array([img[b - H:b + H + 1, a_ - H:a_ + H + 1] for a_, b in zip(x0, y0)], np.float32), dq=np.array([dq[b - H:b + H + 1, a_ - H:a_ + H + 1] for a_, b in zip(x0, y0)], np.uint32))
    print("%s: %d test sources, %d reference stars, %.0f MB read, %.1fs" % (name, len(s), len(ref), nb / 1e6, time.time() - t0), flush=True); return nb
def safe(job):
    try: return work(job)
    except Exception as e: print("FAILED", job[0], job[1], repr(e)[:200], flush=True); return 0
with ThreadPoolExecutor(NTH) as ex: tot = sum(ex.map(safe, jobs))
print("done; %.2f GB read" % (tot / 1e9))
