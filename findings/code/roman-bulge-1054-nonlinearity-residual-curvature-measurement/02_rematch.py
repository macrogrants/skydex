import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_bulgenonlin")
from l4io import read_remote_parquet_columns
from scipy.spatial import cKDTree

W = "work/muse_bulgenonlin"; os.makedirs(W, exist_ok=True)
COLS = ["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "kron_flux",
        "aper01_flux", "aper02_flux", "aper04_flux", "aper08_flux", "image_flags", "psf_flags",
        "sharpness", "is_extended", "nn_distance"]

def robust_lsq(X, y, iters=3, nsig=4.0):
    keep = np.ones(len(y), bool); coef = np.full(X.shape[1], np.nan)
    for _ in range(iters):
        if keep.sum() <= X.shape[1] + 2:
            break
        coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        r = y - X @ coef
        s = 1.4826 * np.median(np.abs(r[keep] - np.median(r[keep])))
        if not np.isfinite(s) or s <= 0:
            break
        keep = np.abs(r - np.median(r[keep])) <= nsig * s
    return coef, keep, y - X @ coef

def fit_gamma(mpred, delta):
    m = np.isfinite(mpred) & np.isfinite(delta) & (mpred >= 13.0) & (mpred <= 22.0)
    x = mpred[m] - 18.0; y = np.asarray(delta)[m]
    if len(y) < 10:
        return dict(n=int(len(y)), gamma=np.nan, beta=np.nan, alpha=np.nan, rms=np.nan)
    X = np.column_stack([np.ones(len(y)), x, x * x])
    coef, keep, resid = robust_lsq(X, y)
    return dict(n=int(len(y)), alpha=float(coef[0]), beta=float(coef[1]), gamma=float(coef[2]),
                rms=float(np.sqrt(np.mean(resid[keep] ** 2))))

def gamma_from_rows(df):
    # df must carry G, bp_rp, psf_flux; reference fit on G>=15 subset of df itself.
    ref = df[df.G >= 15.0]
    if len(ref) < 200:
        return dict(n_ref=int(len(ref)), gamma=np.nan, note="n_ref<200")
    lo, hi = np.quantile(ref.bp_rp.values, [0.01, 0.99])
    X = np.column_stack([np.ones(len(ref)), ref.G.values, ref.bp_rp.values, ref.bp_rp.values ** 2])
    coef, keep, resid = robust_lsq(X, np.log10(ref.psf_flux.values))
    use = df[(df.bp_rp >= lo) & (df.bp_rp <= hi)].copy()
    Xall = np.column_stack([np.ones(len(use)), use.G.values, use.bp_rp.values, use.bp_rp.values ** 2])
    mpred = 31.4 - 2.5 * (Xall @ coef)
    delta = (31.4 - 2.5 * np.log10(use.psf_flux.values)) - mpred
    r = fit_gamma(mpred, delta)
    r.update(dict(n_ref=int(len(ref)), n_use=int(len(use)), rms_dex=float(np.sqrt(np.mean(resid[keep] ** 2)))))
    return r

def headline(df):
    df = df.copy()
    df["snr"] = df.psf_flux / df.psf_flux_err.where(df.psf_flux_err > 0)
    m = ((df.G >= 13.0) & (df.G < 17.5) & (df.sep_arcsec <= 0.5) & (~df.ambiguous) &
         (df.psf_flags == 0) & ((df.image_flags.astype(int) & 2) == 0) &
         (df.sharpness >= 0.4) & (df.sharpness <= 1.3) & (~df.is_extended.astype(bool)) &
         np.isfinite(df.bp_rp) & (df.psf_flux > 0) & (df.snr > 20) & (df.tier == "A"))
    return df[m].copy()

# --- frozen V1 exposures: first core F087 and first core F213 in the 23-exposure table ---
sel = pd.read_csv("work/muse_bulgebrightflux/exposures_selected.csv", dtype={"exp": str})
sel = sel.sort_values("start")
targets = []
for f in ("f087", "f213"):
    g = sel[(sel.filt == f) & (sel.kind_exp == "core")]
    if len(g):
        targets.append(g.iloc[0])
print("V1 exposures:", [(str(t.exp), str(t.filt)) for t in targets], flush=True)

exall = pd.read_csv("data/index/exposures_1054.csv", dtype={"exp": str}).set_index("exp")
sizes = {}
with open("data/index/keys.tsv") as fh:
    for line in fh:
        if line.startswith("roman/public/1054/L4/") and "_cat.parquet" in line:
            p = line.rstrip("\n").split("\t"); sizes[p[0]] = int(p[2])

gaia = pd.read_csv("work/muse_bulgebrightflux/gaia/gaia_DR4_bulge_Glt17p5_excerpt.csv",
                   usecols=["source_id", "ra", "dec", "pmra", "pmdec", "ref_epoch",
                            "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag"])
gaia["bp_rp"] = gaia.phot_bp_mean_mag - gaia.phot_rp_mean_mag
pool0 = gaia[np.isfinite(gaia.pmra) & np.isfinite(gaia.pmdec) & np.isfinite(gaia.bp_rp) &
             (gaia.phot_g_mean_mag >= 13.0) & (gaia.phot_g_mean_mag < 17.5)].copy()
print(f"gaia pool G>=13 finite-pm = {len(pool0)}", flush=True)

def propagate(df, mjd):
    ref = np.where(np.isfinite(df.ref_epoch.values), df.ref_epoch.values, 2017.5)
    ref_mjd = 57754.0 + (ref - 2017.0) * 365.25
    dt = (float(mjd) - ref_mjd) / 365.25
    pmra = np.where(np.isfinite(df.pmra.values), df.pmra.values, 0.0)
    pmdec = np.where(np.isfinite(df.pmdec.values), df.pmdec.values, 0.0)
    ra = df.ra.values + pmra * dt / (3.6e6 * np.cos(np.radians(df.dec.values)))
    dec = df.dec.values + pmdec * dt / 3.6e6
    return ra, dec

results = []
all_v1 = []
for t in targets:
    exp, filt = str(t.exp), str(t.filt)
    erow = exall.loc[exp]
    ra_ref, dec_ref, mjd = float(erow.ra_ref), float(erow.dec_ref), float(erow.mjd_mid)
    box = pool0[(np.abs((pool0.ra.values - ra_ref) * np.cos(np.radians(dec_ref))) <= 1.2) &
                (np.abs(pool0.dec.values - dec_ref) <= 1.2)].copy()
    cats = []
    for det in range(1, 19):
        key = f"roman/public/1054/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
        sz = sizes.get(key)
        if sz is None:
            print("NOKEY", key, flush=True); continue
        c, meta, nb = read_remote_parquet_columns(key, sz, COLS)
        df = pd.DataFrame({k: c[k] for k in COLS}); df["det"] = det
        cats.append(df)
    CAT = pd.concat(cats, ignore_index=True)
    ok = np.isfinite(CAT.ra_psf.values) & np.isfinite(CAT.dec_psf.values) & np.isfinite(CAT.x_psf.values) & np.isfinite(CAT.y_psf.values)
    CAT = CAT[ok].reset_index(drop=True)
    CAT["gidx"] = np.arange(len(CAT))
    dec0 = float(np.median(CAT.dec_psf.values)); cosd = np.cos(np.radians(dec0))
    xy = np.column_stack([CAT.ra_psf.values * cosd * 3600.0, CAT.dec_psf.values * 3600.0])
    tree = cKDTree(xy)
    ra_p, dec_p = propagate(box, mjd)
    q = np.column_stack([ra_p * cosd * 3600.0, dec_p * 3600.0])
    dist, idx = tree.query(q, k=2, distance_upper_bound=1.5)
    midx = np.where(np.isfinite(dist[:, 0]))[0]
    # per-detector trees for nn_sig (kNN in pixel coords)
    det_pos = {}
    for det in range(1, 19):
        sub = CAT[CAT.det == det]
        if len(sub):
            det_pos[det] = (cKDTree(np.column_stack([sub.x_psf.values, sub.y_psf.values])),
                            sub.gidx.values.astype(int), sub.psf_flux.values.astype(float),
                            sub.x_psf.values.astype(float), sub.y_psf.values.astype(float))
    rows = []
    for i in midx:
        j = int(idx[i, 0]); r = CAT.iloc[j]
        sep2fr = float(CAT.psf_flux.values[int(idx[i, 1])] / r.psf_flux) if (np.isfinite(dist[i, 1]) and float(r.psf_flux) > 0) else 0.0
        ambiguous = bool(np.isfinite(dist[i, 1]) and dist[i, 1] < 1.5 and sep2fr >= 0.25)
        # preliminary cuts identical in spirit to sibling cmask (margin 210 inherited here)
        if not (210 <= float(r.x_psf) <= 3878 and 210 <= float(r.y_psf) <= 3878):
            continue
        if int(r.image_flags) & 2:
            continue
        if not (np.isfinite(r.psf_flux) and float(r.psf_flux) > 0 and np.isfinite(r.psf_flux_err) and float(r.psf_flux_err) > 0
                and float(r.psf_flux) / float(r.psf_flux_err) > 20):
            continue
        if bool(r.is_extended):
            continue
        # nn_sig via per-detector kNN (skip self)
        tr, gidxs, fs, xs, ys = det_pos[int(r.det)]
        dd, ii = tr.query([float(r.x_psf), float(r.y_psf)], k=min(65, len(fs)))
        thr = 0.01 * float(r.psf_flux); nnsig = 9999.0
        for ddi, iii in zip(np.atleast_1d(dd), np.atleast_1d(ii)):
            if gidxs[iii] == j:
                continue
            if np.isfinite(fs[iii]) and fs[iii] >= thr:
                nnsig = float(ddi); break
        else:
            nnsig = float(np.atleast_1d(dd)[-1]) if len(np.atleast_1d(dd)) else 9999.0
        tier = "X" if ambiguous else ("C" if nnsig < 5 else ("B" if nnsig < 10 else "A"))
        rows.append(dict(exp=exp, filt=filt, source_id=int(box.source_id.values[i]),
                         G=float(box.phot_g_mean_mag.values[i]), bp_rp=float(box.bp_rp.values[i]),
                         sep_arcsec=float(dist[i, 0]), ambiguous=ambiguous, tier=tier, nn_sig_px=nnsig,
                         x_psf=float(r.x_psf), y_psf=float(r.y_psf), det=int(r.det),
                         psf_flux=float(r.psf_flux), psf_flux_err=float(r.psf_flux_err), kron_flux=float(r.kron_flux),
                         image_flags=int(r.image_flags) if np.isfinite(r.image_flags) else -1,
                         psf_flags=int(r.psf_flags) if np.isfinite(r.psf_flags) else -1,
                         sharpness=float(r.sharpness), is_extended=bool(r.is_extended)))
    mdf = pd.DataFrame(rows)
    h = headline(mdf) if len(mdf) else mdf
    gv = gamma_from_rows(h) if len(h) else dict(n_ref=0, gamma=np.nan, note="empty")
    # main-sample rows for the same exposure, refit on themselves
    main = pd.read_csv("work/muse_bulgebrightflux/controls_calib.csv",
                       usecols=["exp", "filt", "source_id", "G", "bp_rp", "sep_arcsec", "ambiguous", "tier",
                                "psf_flux", "psf_flux_err", "image_flags", "psf_flags", "sharpness", "is_extended"])
    main_e = main[main.exp == exp].copy()
    hm = headline(main_e) if len(main_e) else main_e
    gm = gamma_from_rows(hm) if len(hm) else dict(n_ref=0, gamma=np.nan, note="empty")
    common = set(h.source_id) & set(hm.source_id) if len(h) and len(hm) else set()
    frac_same = np.nan
    if common:
        a = h.set_index("source_id").loc[sorted(common)]; b = hm.set_index("source_id").loc[sorted(common)]
        frac_same = float(np.mean(np.isclose(a.psf_flux.values, b.psf_flux.values, rtol=1e-6, atol=0)))
    rec = dict(exp=exp, filt=filt, n_matched_prelim=int(len(mdf)), n_v1_headline=int(len(h)), n_main_headline=int(len(hm)),
               gamma_v1=gv.get("gamma", np.nan), gamma_main_sameexp=gm.get("gamma", np.nan),
               gamma_diff=(gv.get("gamma", np.nan) - gm.get("gamma", np.nan)),
               n_ref_v1=int(gv.get("n_ref", 0)), n_ref_main=int(gm.get("n_ref", 0)),
               n_common_src=int(len(common)), frac_same_psfflux=frac_same)
    results.append(rec)
    print(rec, flush=True)
    if len(h):
        hh = h.copy(); hh["v1"] = True; all_v1.append(hh)
res = pd.DataFrame(results); res.to_csv(f"{W}/v1_rematch.csv", index=False)
if all_v1:
    pd.concat(all_v1, ignore_index=True).to_csv(f"{W}/v1_rows.csv", index=False)
with open(f"{W}/v1_summary.txt", "w") as f:
    f.write(res.to_string(index=False) + "\n")
print("DONE 02_rematch")
