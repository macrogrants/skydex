import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, "code/muse_prism"); import speclib as L
# Prism search statistic over PRISM stacks (RULES P5). usage: 03_search.py <objects.csv> <out.csv> [kind_filter_csv]
objs = pd.read_csv(sys.argv[1]).set_index("cid")
H = pd.read_csv("work/muse_prism/spec/hiermodel_summary.csv")
_u = H[(H.element == "PRISM") & (H.usable)]; mad_t = _u.set_index([_u.program, _u.detector]).t_loo_mad.to_dict()
lam_t, D, P = L.prism_table()
def tol_of(z, lam):
    mads = []
    for e in z["exposures"]:
        e = str(e); prog = int(e[1:6]); det = int(e.split("_wfi")[1][:2])
        if (prog, det) in mad_t: mads.append(mad_t[(prog, det)])
    mad = max(mads) if mads else 8.0
    return float(np.interp(lam, lam_t, D)) * np.sqrt(mad ** 2 + (2 * float(z["sig_px"])) ** 2)
rows = []
for f in sorted(glob.glob("work/muse_prism/spec/stack/PRISM_*.npz")):
    cid = f.split("PRISM_")[1][:-4]
    if cid not in objs.index: continue
    z = np.load(f, allow_pickle=False); lam = z["lam"]
    if "flux" not in z.files: continue
    with np.errstate(all="ignore"):
        sn = np.where(z["sigma"] > 0, z["flux"] / z["sigma"], np.nan)
    k = (lam >= 800) & (lam <= 1800) & np.isfinite(sn)
    if k.sum() < 10: continue
    j = np.where(k)[0][np.nanargmax(sn[k])]; lamj = float(lam[j]); tol = tol_of(z, lamj)
    def half_sn(arr, sg):
        with np.errstate(all="ignore"):
            q = np.where(sg > 0, arr / sg, np.nan)
        kk = (np.abs(lam - lamj) <= tol) & np.isfinite(q)
        return float(np.nanmax(q[kk])) if kk.sum() else np.nan
    with np.errstate(all="ignore"):
        bsn = np.where(z["sigma"] > 0, z["blank"] / z["sigma"], np.nan)
    o = objs.loc[cid]
    cat = L.fnu_njy(dict(m_f106=o.m_f106, m_f129=o.m_f129, m_f158=o.m_f158, m_f184=o.m_f184), lam)
    kk = (lam >= 1050) & (lam <= 1850) & np.isfinite(z["fnu"]) & (cat > 0)
    rows.append(dict(cid=cid, kind=str(o.kind), ra=float(o.ra), dec=float(o.dec), m_f158=float(o.m_f158),
        n_frames=int(z["n_frames"]), max_sn=float(sn[j]), lam_max=lamj, tol_nm=tol,
        line_flux_1e17=float(z["flux"][j] * 1e17), sigma_1e17_at=float(z["sigma"][j] * 1e17),
        min_sn=float(np.nanmin(sn[k])),
        h1_sn=half_sn(z["h1"], z["h1_sigma"]) if "h1" in z.files else np.nan,
        h2_sn=half_sn(z["h2"], z["h2_sigma"]) if "h2" in z.files else np.nan,
        blank_max_med=float(np.nanmedian(np.nanmax(bsn[:, k], axis=1))), blank_max_max=float(np.nanmax(bsn[:, k])),
        cmag_at=float(z["cmag"][j]), fnu_ratio_med=float(np.nanmedian((z["fnu"] / cat)[kk])) if kk.sum() > 10 else np.nan,
        exposures=";".join(str(e) for e in z["exposures"])))
R = pd.DataFrame(rows); R.to_csv(sys.argv[2], index=False)
print("stacked:", len(R))
if len(R):
    p = R[(R.max_sn >= 6.0) & (R.cmag_at > 21.0) & (R.fnu_ratio_med.between(0.6, 1.7)) & (R.h1_sn >= 2.5) & (R.h2_sn >= 2.5) & (R.n_frames >= 3) & (R.max_sn > R.blank_max_max)]
    print("P5 pass before pixel/catalogue vetting:", len(p))
    print(p.sort_values("max_sn", ascending=False).head(40).to_string(index=False))
    print("anti-line (min_sn<=-6):", int((R.min_sn <= -6).sum()))
