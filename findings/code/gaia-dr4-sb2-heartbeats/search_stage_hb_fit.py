"""Batch heartbeat-model fits on cached TESS light curves; compare TESS-only e, omega, T_periastron with the Gaia DR4 orbit.
Usage: hb_fit.py CANDS.csv TODO.csv OUT.csv     (CANDS: source_id, tic; TODO: Gaia orbit columns from data/sblane/pull.py)
Model (Kumar et al. 1995): dF/F = S [1 - 3 sin^2 i sin^2(nu + omega)] / (r/a)^3, plus per-sector offset/slope/scale.
Validated on TYC 5927-537-1 (TIC 424993817): e 0.2607, omega 86.9 (mod 180), dTp 1.5 min vs Gaia.
Also fits an eclipse-free check: fraction of variance explained, and the deepest narrow residual (eclipse flag)."""
import sys, glob, numpy as np, pandas as pd, warnings, concurrent.futures as cf
from astropy.io import fits
from scipy.optimize import least_squares
warnings.filterwarnings("ignore")
CACHE = "/Volumes/basildisk/skydex-data/sblane"

def load_all(tic):
    secs = []
    for fn in sorted(glob.glob(f"{CACHE}/tic{tic}_s*_*.fits")):
        kind = "spoc" if fn.endswith("_spoc.fits") else "qlp"
        try:
            with fits.open(fn) as h:
                d = h[1].data; t = np.array(d["TIME"], float); q = np.array(d["QUALITY"])
                f = np.array(d["PDCSAP_FLUX" if kind == "spoc" else "SAP_FLUX"], float)
        except Exception: continue
        ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
        if ok.sum() < 200: continue
        t, f = t[ok], f[ok]
        if len(t) > 6000:                                    # bin 200-s data to ~10 min for speed
            k = len(t) // 3 * 3; t, f = t[:k].reshape(-1, 3).mean(1), f[:k].reshape(-1, 3).mean(1)
        secs.append(dict(t=t, f=f / np.median(f), name=fn.split("_s")[1][:3] + kind[0]))
    return secs

def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(40): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def hb(t, P, Tp, e, w, S, si2):
    M = 2 * np.pi * (((t - Tp) / P) % 1); E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    R = (1 - e * e) / (1 + e * np.cos(nu))
    return S * (1 - 3 * si2 * np.sin(nu + np.radians(w)) ** 2) / R ** 3

def fit_one(row):
    secs = load_all(int(row.tic))
    if len(secs) < 2: return dict(source_id=row.source_id, status="few_sectors")
    ns = len(secs); T = np.concatenate([s["t"] for s in secs]); F = np.concatenate([s["f"] for s in secs])
    I = np.concatenate([[k] * len(s["t"]) for k, s in enumerate(secs)]); tm = np.array([np.median(s["t"]) for s in secs])
    sig = np.concatenate([[1.4826 * np.median(np.abs(np.diff(s["f"]))) / np.sqrt(2)] * len(s["t"]) for s in secs])
    Pg, Tpg = row.period, 936.875 + row.t_periastron
    def model(p):
        P, Tp, e, w, S, si2 = p[:6]; off = p[6:6 + ns]; sl = p[6 + ns:6 + 2 * ns]; sc = np.r_[1.0, p[6 + 2 * ns:]]
        return sc[I] * hb(T, P, Tp, e, w, S, si2) + off[I] + sl[I] * (T - tm[I])
    res = lambda p: (F - 1 - model(p)) / sig
    dP = max(5 * (row.period_error if np.isfinite(row.period_error) else 1e-4), 2e-4 * Pg)
    lo = [Pg - dP, Tpg - 0.5 * Pg, 0, -360, -0.2, 0] + [-0.2] * ns + [-0.02] * ns + [0.2] * (ns - 1)
    hi = [Pg + dP, Tpg + 0.5 * Pg, 0.9, 360, 0.2, 1] + [0.2] * ns + [0.02] * ns + [3] * (ns - 1)
    best = None
    for e0 in (0.15, 0.35, 0.6):
        for w0 in (0, 60, 120):
            for tp0 in (Tpg - 0.1 * Pg, Tpg, Tpg + 0.1 * Pg):
                p0 = [Pg, tp0, e0, w0, 0.002, 0.5] + [0] * ns + [0] * ns + [1] * (ns - 1)
                try: g = least_squares(res, p0, bounds=(lo, hi), loss="soft_l1", f_scale=3, x_scale="jac", max_nfev=400)
                except Exception: continue
                if best is None or g.cost < best.cost: best = g
    if best is None: return dict(source_id=row.source_id, status="fit_failed")
    p = best.x; r = res(p); chi2 = float(np.sum(r ** 2)); dof = len(F) - len(p)
    cov = np.linalg.pinv(best.jac.T @ best.jac) * chi2 / dof; err = np.sqrt(np.clip(np.diag(cov), 0, None))
    # null: offsets/slopes only
    chi0 = 0.0
    for k in range(ns):
        m = I == k; A = np.vstack([np.ones(m.sum()), T[m] - tm[k]]).T / sig[m][:, None]
        c, *_ = np.linalg.lstsq(A, (F[m] - 1) / sig[m], rcond=None); chi0 += float(np.sum(((F[m] - 1) / sig[m] - A @ c) ** 2))
    n = np.round((p[1] - Tpg) / Pg)
    dTp = (p[1] - (Tpg + n * Pg))
    dw = ((p[3] % 180) - (row.arg_periastron % 180) + 90) % 180 - 90
    ew = row.eccentricity_error if np.isfinite(row.eccentricity_error) else np.nan
    # narrow-dip flag: deepest 1-h binned residual (eclipses leave narrow negative residuals)
    rr = F - 1 - model(p); ph = ((T - p[1]) / p[0]) % 1; nb = max(20, int(p[0] * 24))
    idx = (ph * nb).astype(int); prof = np.array([np.median(rr[idx == k]) if (idx == k).sum() > 3 else 0 for k in range(nb)])
    return dict(source_id=row.source_id, tic=int(row.tic), status="ok", n_sec=ns, sectors=";".join(s["name"] for s in secs),
                P_tess=p[0], e_tess=p[2], e_err=err[2], w_tess_mod180=p[3] % 180, w_err=err[3], S=p[4], sin2i=p[5],
                e_gaia=row.eccentricity, e_gaia_err=ew, w_gaia_mod180=row.arg_periastron % 180, w_gaia_err=row.arg_periastron_error,
                de_sig=abs(p[2] - row.eccentricity) / np.hypot(ew, err[2]) if np.isfinite(ew) else np.nan,
                dw_deg=dw, dw_sig=abs(dw) / np.hypot(row.arg_periastron_error, err[3]) if np.isfinite(row.arg_periastron_error) else np.nan,
                dTp_min=dTp * 1440, Tp_gaia_err_min=row.t_periastron_error * 1440 if np.isfinite(row.t_periastron_error) else np.nan,
                dchi2=chi0 - chi2, redchi2=chi2 / dof, amp_ppt=float(np.ptp(hb(np.linspace(0, p[0], 2000), p[0], 0, p[2], p[3], p[4], p[5]))) * 1000,
                deepest_resid_ppt=float(prof.min()) * 1000, resid_rms_ppt=float(np.std(prof)) * 1000)

if __name__ == "__main__":
    c = pd.read_csv(sys.argv[1]); todo = pd.read_csv(sys.argv[2])
    keep = ["source_id", "period", "period_error", "t_periastron", "t_periastron_error", "eccentricity", "eccentricity_error", "arg_periastron", "arg_periastron_error"]
    rows = c[["source_id", "tic"]].merge(todo[keep], on="source_id")
    with cf.ProcessPoolExecutor(6) as ex:
        out = list(ex.map(fit_one, [pd.Series(r._asdict()) for r in rows.itertuples(index=False)]))
    o = pd.DataFrame(out); o.to_csv(sys.argv[3], index=False)
    pd.set_option("display.width", 250)
    cols = ["source_id", "tic", "n_sec", "e_tess", "e_gaia", "de_sig", "w_tess_mod180", "w_gaia_mod180", "dw_sig", "dTp_min", "Tp_gaia_err_min", "dchi2", "redchi2", "amp_ppt", "deepest_resid_ppt", "resid_rms_ppt"]
    print(o[[x for x in cols if x in o]].round(3).to_string())
