"""Point-source ALL and COLOUR samples per RULES.md section 2.
usage: 02_samples.py <prog>
outputs: work/muse_streams/samples/<prog>_all.parquet, <prog>_colourpool.parquet,
         <prog>_mask.parquet (all linked sources xy, for occupancy mask),
         work/muse_streams/samples/summary_<prog>.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
prog = sys.argv[1]
os.makedirs("work/muse_streams/samples", exist_ok=True)
D = pd.read_parquet("work/muse_streams/linked/%s.parquet" % prog)
rows = []
def col(c): return D[c].to_numpy("f8") if c in D else np.full(len(D), np.nan)
# reference filter: first of f158,f106,f129,f184,f146 with combined aper02 S/N>=8
ref = np.full(len(D), "", dtype=object)
sn = {}; mag = {}
for f in ["f158", "f106", "f129", "f184", "f146"]:
    if "f2_" + f not in D: continue
    flux = col("f2_" + f); err = col("e2_" + f)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = flux / err; m = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
    sn[f] = s; mag[f] = m
    take = (ref == "") & np.isfinite(s) & (s >= 8)
    ref[take] = f
maglim = 25.5 if prog == "1049" else 26.5
def get(prefix, f, arr):
    out = np.full(len(D), np.nan)
    sel = ref == f
    if prefix + f in D: out[sel] = col(prefix + f)[sel]
    return out
r50 = np.full(len(D), np.nan); fw = np.full(len(D), np.nan); ext = np.full(len(D), np.nan)
sharp = np.full(len(D), np.nan); mref = np.full(len(D), np.nan); snref = np.full(len(D), np.nan); snmaxref = np.full(len(D), np.nan)
for f in sn:
    sel = ref == f
    for arr, pref in [(r50, "r50_"), (fw, "fwhm_"), (ext, "ext_"), (sharp, "sharp_")]:
        if pref + f in D: arr[sel] = col(pref + f)[sel]
    mref[sel] = mag[f][sel]; snref[sel] = sn[f][sel]
    if "snmax_" + f in D: snmaxref[sel] = col("snmax_" + f)[sel]
pt = (ref != "") & (ext < 0.5) & (r50 >= 0.03) & (r50 <= 0.30) & (fw >= 0.08) & (fw <= 0.45) \
     & (sharp >= 0.0) & (sharp <= 1.2) & (snref >= 8) & (snmaxref >= 8) & (mref >= 18.0) & (mref <= maglim)
rows.append(("linked total", len(D)))
rows.append(("has reference filter S/N>=8", int((ref != "").sum())))
rows.append(("point-like ALL", int(pt.sum())))
P = D[pt].copy()
P["ref_filt"] = ref[pt]; P["m_ref"] = mref[pt]; P["sn_ref"] = snref[pt]
for c, arr in [("r50_ref", r50), ("fwhm_ref", fw), ("ext_ref", ext), ("sharp_ref", sharp)]:
    P[c] = arr[pt]
ndets = [c for c in P.columns if c.startswith("ndet_")]
P["ndet_total"] = P[ndets].fillna(0).sum(axis=1) if ndets else 0
P["nfilt_det"] = sum((P[c].fillna(0) > 0).astype(int) for c in ndets) if ndets else 0
# tangent plane arcmin about median of point sources
ra0 = float(np.median(P.ra)); dec0 = float(np.median(P.dec))
def xy(ra, dec):
    return (ra - ra0) * np.cos(np.radians(dec0)) * 60.0, (dec - dec0) * 60.0
P["x"], P["y"] = xy(P.ra.to_numpy(), P.dec.to_numpy())
P["id"] = np.arange(len(P))
keep = ["id", "prog", "cell", "x_pix", "y_pix", "ra", "dec", "x", "y", "ref_filt", "m_ref", "sn_ref",
        "r50_ref", "fwhm_ref", "ext_ref", "sharp_ref", "ndet_total", "nfilt_det"]
P = P.rename(columns={"x_centroid": "x_pix"}) if "x_centroid" in P else P
# builder used columns x,y for pixel coords; they were overwritten above by tangent coords:
# recover: linked file has x,y pixel columns -> in D they are 'x','y'; in P, P.x/P.y now tangent.
# Pixel coords were stored before overwrite? No: rename from D columns 'x','y' (pixel) is in P as x,y originally.
# To keep both, reload pixel coords from D loc alignment:
pix = D.loc[pt, ["x", "y"]].to_numpy()
P["x_pix"] = pix[:, 0]; P["y_pix"] = pix[:, 1]
P[keep].to_parquet("work/muse_streams/samples/%s_all.parquet" % prog, index=False)
# mask: all linked sources tangent xy
mx, my = xy(D.ra.to_numpy(), D.dec.to_numpy())
pd.DataFrame(dict(x=mx, y=my)).to_parquet("work/muse_streams/samples/%s_mask.parquet" % prog, index=False)
# colour pool
pool = P.copy()
if prog in ("1049", "1062"):
    fa, fb, clo, chi = "f062", "f158", -0.2, 1.2
else:
    fa, fb, clo, chi = "f106", "f158", -0.2, 0.8
def sn_of(f):
    if "f2_" + f not in D: return np.full(len(D), np.nan)
    return col("f2_" + f) / col("e2_" + f)
def mag_of(f):
    flux = col("f2_" + f)
    with np.errstate(invalid="ignore"):
        return 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
sa_all, sb_all = sn_of(fa), sn_of(fb)
ca_all = mag_of(fa) - mag_of(fb)
pool = pool[(sa_all[pt] >= 5) & (sb_all[pt] >= 5) & np.isfinite(ca_all[pt])].copy()
pool["colour"] = ca_all[pt][(sa_all[pt] >= 5) & (sb_all[pt] >= 5) & np.isfinite(ca_all[pt])]
pool["ca_lo"] = clo; pool["ca_hi"] = chi; pool["fa"] = fa; pool["fb"] = fb
pool[keep + ["colour", "ca_lo", "ca_hi", "fa", "fb"]].to_parquet(
    "work/muse_streams/samples/%s_colourpool.parquet" % prog, index=False)
ncol = int(((pool.colour >= clo) & (pool.colour <= chi)).sum())
rows.append(("colour pool (both S/N>=5)", len(pool)))
rows.append(("COLOUR sample in frozen range", ncol))
rows.append(("ra0", ra0)); rows.append(("dec0", dec0))
rows.append(("x range arcmin", float(P.x.min()))); rows.append(("x max", float(P.x.max())))
rows.append(("y range arcmin", float(P.y.min()))); rows.append(("y max", float(P.y.max())))
pd.DataFrame(rows, columns=["step", "value"]).to_csv("work/muse_streams/samples/summary_%s.csv" % prog, index=False)
print(prog, rows, flush=True)
