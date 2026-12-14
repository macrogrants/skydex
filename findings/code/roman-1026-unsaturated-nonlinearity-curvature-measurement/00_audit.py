import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import numpy as np, pandas as pd, json, pathlib
OUT = pathlib.Path("work/muse_1026nonlin"); OUT.mkdir(parents=True, exist_ok=True)
lines = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); lines.append(s)

cat_p = "work/muse_1026brightflux/results/catalogue_1026.parquet"
gm_p = "work/muse_1026brightflux/results/gaia_matched.csv"
cone_p = "work/muse_1026brightflux/results/gaia_dr4_cone080.csv"
pm_p = "work/muse_gaiadr41026pm/match_real.parquet"
for name, path in [("catalogue", cat_p), ("gaia_matched", gm_p), ("gaia_cone", cone_p), ("pm_match", pm_p)]:
    p(name, path, "exists", os.path.exists(path), ("sizeMB %.1f" % (os.path.getsize(path)/1e6)) if os.path.exists(path) else "")

cat = pd.read_parquet(cat_p)
p("catalogue rows", len(cat), "cols", list(cat.columns))
for c in cat.columns:
    if cat[c].dtype == object:
        u = cat[c].dropna().unique()[:8]
        p(" col", c, cat[c].dtype, "nunique", cat[c].nunique(), "examples", list(u))
    else:
        p(" col", c, str(cat[c].dtype), "nunique", cat[c].nunique(),
          "min", float(np.nanmin(cat[c])) if len(cat) else None, "max", float(np.nanmax(cat[c])) if len(cat) else None)

gm = pd.read_csv(gm_p)
p("gaia_matched rows", len(gm), "cols", list(gm.columns))
for c in gm.columns:
    p(" gm col", c, str(gm[c].dtype), "nunique", gm[c].nunique(),
      ("examples %s" % list(gm[c].dropna().unique()[:6])) if gm[c].dtype == object else
      ("min %s max %s" % (float(np.nanmin(gm[c])) if len(gm) else None, float(np.nanmax(gm[c])) if len(gm) else None)))

cone = pd.read_csv(cone_p, low_memory=False)
p("gaia_cone rows", len(cone), "cols", list(cone.columns)[:40])

# catalogue measured-mag bin counts and flag fractions (counts only, no Gaia residual)
def mag_of(df):
    if "mag_psf" in df: return pd.to_numeric(df["mag_psf"], errors="coerce")
    if "psf_flux" in df: return 31.4 - 2.5*np.log10(pd.to_numeric(df["psf_flux"], errors="coerce").where(lambda x: x > 0))
    return pd.Series(np.nan, index=df.index)
cat["mag_chk"] = mag_of(cat)
bins = [10,13,14,15,16,17,18,19,20,21,22,25]
p("catalogue mag_chk bins")
for lo, hi in zip(bins[:-1], bins[1:]):
    m = (cat["mag_chk"] >= lo) & (cat["mag_chk"] < hi)
    sub = cat[m]
    msg = f" [{lo},{hi}) n={m.sum()}"
    if "image_flags" in cat:
        fl = pd.to_numeric(sub["image_flags"], errors="coerce")
        msg += f" bit2sat_frac={((fl & 2)!=0).mean():.3f} bit65536_nonlin_frac={((fl & 65536)!=0).mean():.3f} bit30_frac={((fl & (1<<30))!=0).mean():.3f}"
    if "psf_flags" in cat:
        msg += f" psf_flags0_frac={(pd.to_numeric(sub['psf_flags'],errors='coerce')==0).mean():.3f}"
    p(msg)
if "det" in cat:
    p("det counts", cat["det"].value_counts(dropna=False).sort_index().to_dict())
if "filt" in cat:
    p("filt counts", cat["filt"].value_counts(dropna=False).to_dict())
if "exp" in cat:
    p("exp counts", cat["exp"].value_counts(dropna=False).head(10).to_dict())

# gaia_matched G bins and columns useful for matching
for gn in ["G", "gaia_g", "phot_g_mean_mag", "gmag", "Gmag"]:
    if gn in gm:
        g = pd.to_numeric(gm[gn], errors="coerce")
        p(gn, "bins", {f"[{lo},{hi})": int(((g>=lo)&(g<hi)).sum()) for lo,hi in [(6,13),(13,15),(15,16),(16,17),(17,18),(18,19),(19,20),(20,21)]})
        break
for cn in ["bp_rp", "BP_RP", "phot_bp_rp_mean_mag"]:
    if cn in gm:
        v = pd.to_numeric(gm[cn], errors="coerce")
        p(cn, "finite", int(np.isfinite(v).sum()), "p1/p50/p99", [float(x) for x in np.nanpercentile(v, [1,50,99])])
        break
for sn in ["sep_arcsec", "sep", "d_arcsec", "sep_as"]:
    if sn in gm:
        v = pd.to_numeric(gm[sn], errors="coerce")
        p(sn, "quantiles", [float(x) for x in np.nanpercentile(v, [50,90,99])], "n<=0.10", int((v<=0.10).sum()), "n<=0.5", int((v<=0.5).sum()))
        break
if os.path.exists(pm_p):
    pm = pd.read_parquet(pm_p)
    p("pm_match rows", len(pm), "cols", list(pm.columns))
    p(pm.head(2).to_string())

ex = pd.read_csv("data/index/exposures_1026.csv")
p("exposures_1026 rows", len(ex)); p(ex.to_string())
info = {"catalogue_rows": int(len(cat)), "gaia_matched_rows": int(len(gm)), "gaia_cone_rows": int(len(cone)),
        "catalogue_cols": list(cat.columns), "gaia_matched_cols": list(gm.columns)}
(OUT/"audit.json").write_text(json.dumps(info, indent=2))
(OUT/"audit.txt").write_text("\n".join(lines)+"\n")
p("AUDIT DONE")
