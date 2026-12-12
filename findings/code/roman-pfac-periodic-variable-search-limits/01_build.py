"""Build frozen sample + per-exposure light curves for muse_deepvar (RULES sec.2-3).
Thread vars FIRST. Read-only reuse of work/ucd/p1084_p00 + work/highz/master.
Outputs: results/sample.csv, results/lightcurves.parquet, results/build_log.txt,
results/ensemble_offsets.csv, results/epoch_inventory.csv
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
pa.set_cpu_count(1); pa.set_io_thread_count(1)
from scipy.spatial import cKDTree

ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"; os.makedirs(OUT, exist_ok=True)
log = []
def say(s): print(s, flush=True); log.append(str(s))

UCD = f"{ROOT}/work/ucd/p1084_p00"
expdf = pd.read_csv(f"{UCD}/exposures.csv")
expdf["date"] = pd.to_datetime(expdf["t0"]).dt.strftime("%Y-%m-%d")
expdf.to_csv(f"{OUT}/epoch_inventory.csv", index=False)
say(f"EXPOSURES n={len(expdf)} filters={expdf.filt.value_counts().to_dict()}")
say("per (date,filt):\n" + expdf.groupby(["date", "filt"]).size().unstack(fill_value=0).to_string())
say(f"MJD span {expdf.mjd.min():.3f}-{expdf.mjd.max():.3f} T={expdf.mjd.max()-expdf.mjd.min():.2f} d; distinct dates={sorted(expdf.date.unique())}")

mcols = ["rid", "ra", "dec", "xi", "eta", "nn", "edge_min", "f_f087", "f_f106", "f_f129", "f_f158", "f_f184",
         "ext_f158", "nrow_f087", "nrow_f106", "nrow_f129", "nrow_f158", "nrow_f184"]
m = pq.read_table(f"{UCD}/master.parquet", columns=mcols).to_pandas()
say(f"MASTER rows={len(m)}")
f22 = 10**((31.4-22.0)/2.5); f17 = 10**((31.4-17.0)/2.5)
say(f"flux(AB22)={f22:.1f} nJy flux(AB17)={f17:.1f} nJy")
nrow_tot = m[["nrow_f087", "nrow_f106", "nrow_f129", "nrow_f158", "nrow_f184"]].fillna(0).sum(axis=1)
nfilt5 = ((m[["nrow_f087", "nrow_f106", "nrow_f129", "nrow_f158", "nrow_f184"]] >= 5).sum(axis=1))
sel = (m.f_f158 >= f22) & (m.f_f158 <= f17) & (m.ext_f158 <= 0.2) & (m.nn >= 1.5) & (m.edge_min >= 10) \
      & (m.nrow_f158 >= 20) & (nrow_tot >= 40) & (nfilt5 >= 3)
samp = m[sel].copy(); samp["nrow_tot"] = nrow_tot[sel]
say(f"SAMPLE (RULES sec.2) N={len(samp)}")
say(f"  rejected by bright/faint flux cut: {int(((m.f_f158 < f22) | (m.f_f158 > f17)).sum())}; "
    f"point-like ext<=0.2 among flux-passing: {int(((m.f_f158>=f22)&(m.f_f158<=f17)&(m.ext_f158<=0.2)).sum())}")
samp.to_csv(f"{OUT}/sample.csv", index=False)
rids = set(samp.rid.astype(int).tolist())
mast = samp.set_index("rid")

# --- light curves from det.parquet (lab == rid) ---
dcols = ["lab", "ie", "det", "filt", "epoch", "xi", "eta", "x_psf", "y_psf", "psf_flux", "psf_flux_err",
         "aper02_flux", "aper02_flux_err", "sn", "image_flags", "psf_flags"]
say("reading det.parquet with lab filter ...")
import pyarrow.dataset as ds
scanner = ds.dataset(f"{UCD}/det.parquet").scanner(columns=dcols, filter=ds.field("lab").isin(sorted(rids)))
tab = scanner.to_table()
det = tab.to_pandas()
say(f"DET rows for sample labs = {len(det)}")
det = det[np.isfinite(det.psf_flux.values) & np.isfinite(det.psf_flux_err.values) & (det.psf_flux_err.values > 0) & (det.sn.values >= 3)]
say(f"after finite/err/sn>=3: {len(det)}")
det["mxi"] = det.lab.map(mast.xi); det["meta"] = det.lab.map(mast.eta)
det["sep"] = np.hypot(det.xi.values-det.mxi.values, det.eta.values-det.meta.values)
say(f"match sanity (a): median det-to-master offset = {det.sep.median():.4f} arcsec (require <0.2); "
    f"p95={det.sep.quantile(0.95):.3f}")
det = det[det.sep < 1.0].copy()
say(f"after sep<1.0 arcsec: {len(det)} rows, stars={det.lab.nunique()}")
e = expdf.set_index(np.arange(len(expdf)))
det["mjd"] = det.ie.map(e.mjd); det["exp"] = det.ie.map(e.exp); det["date"] = det.ie.map(e["date"])
for bit, nm in [(1 << 30, "bit30_OTHER_BAD_PIXEL"), (1, "bit0_DO_NOT_USE")]:
    frac = float(((det.image_flags.values.astype(np.int64) & bit) != 0).mean())
    m10 = det.sn.values >= 10
    frac10 = float(((det.image_flags.values[m10].astype(np.int64) & bit) != 0).mean()) if m10.sum() else np.nan
    say(f"FLAG {nm}: fraction all points={frac:.4f}; sn>=10 ({int(m10.sum())} pts)={frac10:.4f} (measured, not cut)")
det["ra"] = det.lab.map(mast.ra); det["dec"] = det.lab.map(mast.dec)
lc = det[["lab", "ra", "dec", "ie", "exp", "date", "mjd", "filt", "epoch", "det", "x_psf", "y_psf",
         "psf_flux", "psf_flux_err", "sn", "aper02_flux", "aper02_flux_err", "image_flags", "psf_flags", "sep"]].copy()
lc.columns = ["rid", "ra", "dec", "ie", "exp", "date", "mjd", "filt", "epoch", "det", "x_psf", "y_psf",
              "flux", "err", "sn", "aper02", "aper02_err", "image_flags", "psf_flags", "sep"]
lc.to_parquet(f"{OUT}/lightcurves.parquet", index=False)
cov = lc.groupby("rid").agg(n=("flux", "size"), ndate=("date", "nunique"), n_filt=("filt", "nunique"),
                            med_sn=("sn", "median")).reset_index()
say(f"LC coverage: stars with rows={len(cov)}; median points/star={cov.n.median():.0f}; "
    f"median per-point rel err={float(np.median(lc.err.values/np.abs(lc.flux.values))):.4f}; "
    f"stars meeting RULES sec.4 coverage (>=40pts,>=6 dates,>=3 filts>=5pts): computing")
nf = lc.groupby(["rid", "filt"]).size().unstack(fill_value=0)
ok = cov.set_index("rid")
nfilt5lc = (nf >= 5).sum(axis=1)
good = (ok.n >= 40) & (ok.ndate >= 6) & (nfilt5lc >= 3)
say(f"  -> {int(good.sum())} of {len(ok)} stars meet sec.4 coverage")
cov["searchable"] = good.reindex(cov.rid).values if len(good) else False
cov.to_csv(f"{OUT}/lc_coverage.csv", index=False)

# --- match sanity (b): highz master position cross-check (arcsec units) ---
rng = np.random.default_rng(20261212)
sub = samp.sample(n=min(500, len(samp)), random_state=20261212)
def unit(ra, dec):
    a, d = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)]
hits = 0; seps = []
for fn in range(4):
    hz = pq.read_table(f"{ROOT}/work/highz/master/1084_{fn}.parquet", columns=["ra", "dec"]).to_pandas()
    hz = hz[np.isfinite(hz.ra.values) & np.isfinite(hz.dec.values)]
    tree = cKDTree(unit(hz.ra.values, hz.dec.values))
    chord, _ = tree.query(unit(sub.ra.values, sub.dec.values), k=1)
    s = np.degrees(2*np.arcsin(np.clip(chord/2, 0, 1)))*3600
    seps.append(s); hits += int((s < 1.0).sum())
    say(f"highz master 1084_{fn}: rows={len(hz)} subset hits<1arcsec={int((s<1.0).sum())}")
seps = np.concatenate(seps) if seps else np.array([])
say(f"match sanity (b): subset {len(sub)} stars, hits<1arcsec total={hits} ({hits/max(len(sub),1):.3f}); "
    f"median best sep={np.median(seps) if len(seps) else np.nan:.3f} arcsec (require >=95% <1)")

# --- per-(date,filter) ensemble offsets (RULES sec.3, before search) ---
med = lc.groupby(["rid", "filt"])["flux"].transform("median")
lc2 = lc.assign(ratio=lc.flux.values/med.values)
g = lc2.groupby(["date", "filt"])["ratio"].agg(["median", "count"]).reset_index()
g["offset"] = g["median"] - 1.0
g.to_csv(f"{OUT}/ensemble_offsets.csv", index=False)
say("ENSEMBLE OFFSETS (median flux/med - 1 per date-filter):")
say(g.sort_values("offset", key=lambda s: s.abs(), ascending=False).head(20).to_string(index=False))
say(f"max |offset| = {g.offset.abs().max():.4f}; n date-filter cells |off|>=0.02: {int((g.offset.abs()>=0.02).sum())}; "
    f">=0.10: {int((g.offset.abs()>=0.10).sum())} of {len(g)}")
# per-star constant chi2 (on normalised, uncorrected) for control-subset choice later
lc2["y"] = lc2.ratio.values - 1.0; lc2["dy"] = lc2.err.values/med.values
stat = lc2.groupby("rid").apply(lambda d: pd.Series(dict(
    chi2=np.sum((d.y.values/d.dy.values)**2), n=len(d))), include_groups=False)
stat["chi2dof"] = stat.chi2/np.maximum(stat.n-1, 1)
stat.to_csv(f"{OUT}/const_chi2.csv")
say(f"const chi2/dof: median={stat.chi2dof.median():.2f} frac<2={float((stat.chi2dof<2).mean()):.3f}")
with open(f"{OUT}/build_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say("DONE01")
