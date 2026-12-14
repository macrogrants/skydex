import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Own catalogue<->Gaia matching + frozen cuts (work/muse_1026nonlin/RULES.md).
No Gaia-predicted residual here (mag_obs is the measured catalogue mag only)."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

W = "work/muse_1026nonlin"
log = []
def say(s):
    log.append(str(s)); print(s, flush=True)

RA0, DEC0 = 282.25, 38.33
COSD = np.cos(np.radians(DEC0))
def xy_arcsec(ra, dec):
    return np.column_stack([(np.asarray(ra) - RA0) * COSD, np.asarray(dec) - DEC0]) * 3600.0

C = pd.read_parquet("work/muse_1026brightflux/results/catalogue_1026.parquet")
say(f"catalogue rows {len(C)}")
# own catalogue nearest-neighbour distance (arcsec), finite-position rows only
fin = np.isfinite(C.ra_psf.values.astype(float)) & np.isfinite(C.dec_psf.values.astype(float))
say(f"catalogue finite ra/dec {int(fin.sum())} of {len(C)}")
cxy_all = xy_arcsec(C.ra_psf.values.astype(float), C.dec_psf.values.astype(float))
cxy = cxy_all[fin]
ctree = cKDTree(cxy)
dd, _ = ctree.query(cxy, k=2)
C["nn_cat"] = np.nan
C.loc[fin, "nn_cat"] = dd[:, 1]
fin_idx = np.where(fin)[0]

G = pd.read_csv("work/muse_1026brightflux/results/gaia_matched.csv",
                usecols=["source_id", "phot_g_mean_mag", "bp_rp", "phot_variable_flag", "ra_p", "dec_p"])
say(f"gaia cone rows {len(G)} finite ra_p/dec_p {np.isfinite(G.ra_p.values).sum()}")
# isolation: no other finite-bp_rp Gaia source within 2.5 arcsec of ra_p/dec_p
pool = G[np.isfinite(G.bp_rp.values) & np.isfinite(G.ra_p.values) & np.isfinite(G.dec_p.values)].reset_index(drop=True)
pxy = xy_arcsec(pool.ra_p.values, pool.dec_p.values)
ptree = cKDTree(pxy)
cnt = ptree.query_ball_point(pxy, r=2.5, return_length=True)
pool["isolated"] = (np.asarray(cnt) - 1 == 0)
iso = dict(zip(pool.source_id.values, pool.isolated.values))
G["isolated"] = G.source_id.map(iso).fillna(False).astype(bool)
say(f"gaia isolated {int(G.isolated.sum())} of {len(G)}")

gf = G[np.isfinite(G.ra_p.values) & np.isfinite(G.dec_p.values)].reset_index(drop=True)
gxy = xy_arcsec(gf.ra_p.values, gf.dec_p.values)
sep, cidx = ctree.query(gxy, k=1)
gf["sep"] = sep; gf["cat_row"] = cidx
# duplicate catalogue rows matched to >1 Gaia source within 0.5: keep nearest Gaia per row
keep_mask = np.ones(len(gf), bool)
near = gf[gf.sep.values <= 0.5]
if len(near):
    # keep only sep<=0.5 rows, one (nearest Gaia) per catalogue row
    keep_mask[:] = False
    best = near.groupby("cat_row")["sep"].idxmin()
    keep_mask[best.values] = True
say(f"gaia with cat row sep<=0.5: {len(near)}; rows not kept (sep>0.5 or duplicate catalogue row) {int((~keep_mask).sum())}")
gf = gf[keep_mask].copy()
crow = C.iloc[fin_idx[gf.cat_row.values.astype(int)]].reset_index(drop=True)
U = pd.DataFrame({
    "source_id": gf.source_id.values.astype(np.int64),
    "sep": gf.sep.values.astype(float),
    "gaia_g": gf.phot_g_mean_mag.values.astype(float),
    "bp_rp": gf.bp_rp.values.astype(float),
    "vari": gf.phot_variable_flag.astype(str).values,
    "isolated": gf.isolated.values.astype(bool),
    "det": crow.det.values.astype(int),
    "x_psf": crow.x_psf.values.astype(float), "y_psf": crow.y_psf.values.astype(float),
    "psf_flux": crow.psf_flux.values.astype(float), "psf_flux_err": crow.psf_flux_err.values.astype(float),
    "aper08_flux": crow.aper08_flux.values.astype(float), "aper16_flux": crow.aper16_flux.values.astype(float),
    "sharpness": crow.sharpness.values.astype(float),
    "image_flags": crow.image_flags.values.astype(np.int64),
    "warning_flags": crow.warning_flags.values.astype(np.int64),
    "is_extended": crow.is_extended.values.astype(bool),
    "nn_cat": crow.nn_cat.values.astype(float),
})
U["snr"] = U.psf_flux.values / np.where(U.psf_flux_err.values > 0, U.psf_flux_err.values, np.nan)
U["mag_obs"] = 31.4 - 2.5 * np.log10(np.where(U.psf_flux.values > 0, U.psf_flux.values, np.nan))
U["satbit"] = ((U.image_flags.values & 2) != 0).astype(int)
U["nonlinbit"] = ((U.image_flags.values & 65536) != 0).astype(int)
say(f"matched units sep<=0.5: {len(U)}")

def cut(mask, label):
    global U
    n0 = len(U); U = U[mask].copy()
    say(f"{label}: {len(U)} (cut {n0-len(U)})")
cut(np.isfinite(U.psf_flux.values) & (U.psf_flux.values > 0), "psf_flux>0 finite")
cut(np.isfinite(U.nn_cat.values), "finite ra/dec (nn_cat defined)")
cut(U.snr.values > 20, "snr>20")
cut(~U.is_extended.values, "is_extended==False")
cut((U.sharpness.values >= 0.4) & (U.sharpness.values <= 1.3), "sharpness [0.4,1.3]")
cut((U.x_psf.values >= 20) & (U.x_psf.values <= 4060) & (U.y_psf.values >= 20) & (U.y_psf.values <= 4060), "x/y [20,4060]")
cut(U.nn_cat.values > 1.0, "nn_cat>1")
cut(np.isfinite(U.gaia_g.values) & np.isfinite(U.bp_rp.values) & (U.bp_rp.values >= -0.5) & (U.bp_rp.values <= 3.5), "finite G/bp_rp window")
say("warning_flags!=0 fraction %.4f (not cut)" % float((U.warning_flags.values != 0).mean()))
say("bit30 OTHER_BAD_PIXEL fraction %.4f (not cut)" % float(((U.image_flags.values & (1 << 30)) != 0).mean()))
say("VARIABLE rows %d (headline-excluded later, counted)" % int((U.vari.values == "VARIABLE").sum()))
say("satbit==1 fraction %.4f; nonlinbit==1 fraction %.4f" % (U.satbit.mean(), U.nonlinbit.mean()))
say("sep<=0.10: %d ; sep in (0.10,0.50]: %d" % (int((U.sep.values <= 0.10).sum()), int(((U.sep.values > 0.10) & (U.sep.values <= 0.5)).sum())))
say("by det (sep<=0.5): " + str(U.groupby('det').size().to_dict()))
U.to_parquet(f"{W}/units_all.parquet", index=False)
open(f"{W}/build_log.txt", "w").write("\n".join(log) + "\n")
print("done build")
