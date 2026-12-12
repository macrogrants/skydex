"""Per-exposure and per-filter Roman photometry of every sample white dwarf (rules P1-P3), neighbours (V1, R), shape (V2), local source
density (S4) and the offset-position control (N2). Reads the extraction shards; applies the flag bits fixed by 12_calib.py and the
per-catalogue zero-point corrections (amendments A6-A8).
The match to the predicted position (rule P1) is redone here from the 'local' shards (every catalogue source within 60 arcsec of the predicted
position), because the nearest-source pick stored by the first version of 09_fetch.py was wrong in catalogues that contain sources without
a PSF position (np.argmin over distances with NaN): here sources without a finite position are dropped first.
-> work/wd/phot_exposure.parquet (one row per white dwarf x exposure), work/wd/phot_filter.parquet (one row per white dwarf x filter),
   work/wd/neighbours.parquet (every catalogue source within 3 arcsec of a white dwarf other than its match, per exposure),
   work/wd/local_density.parquet, work/wd/offset_control.parquet, work/wd/phot_yield_by_program.csv"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, glob, json, warnings, pyarrow as pa; warnings.simplefilter("ignore")
pa.set_cpu_count(1); pa.set_io_thread_count(1)
def rsd(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan
BAD = json.load(open(W + "/calib_flags.json"))["bad_bits"]
def good(df):
    ok = np.ones(len(df), bool)
    for col in ("image_flags", "psf_flags"):
        v = df[col].fillna(0).astype(np.int64).values
        for b in BAD[col]: ok &= ((v >> b) & 1) == 0
    return ok
KEEP = ["key", "prog", "visit", "exp", "det", "filt", "iwd", "wd", "ra_ep", "dec_ep", "jyear", "inside5", "x_pred", "y_pred", "nfit"]
M = pd.concat([pd.read_parquet(f, columns=KEEP) for f in sorted(glob.glob(W + "/phot/*.match.parquet"))], ignore_index=True).drop_duplicates(["key", "iwd"])
meta = pd.concat([pd.read_parquet(f) for f in glob.glob(W + "/phot/*.meta.parquet")], ignore_index=True); meta = meta[meta.status == "OK"].drop_duplicates("key").set_index("key")
M["exptime"] = meta.exptime.reindex(M.key.values).values; M["start"] = meta.start.reindex(M.key.values).values; M["ma"] = meta.ma_table.reindex(M.key.values).values
ZC = pd.read_parquet(W + "/calib_zp_cat.parquet").drop_duplicates("key").set_index("key")
M["zp_corr"] = ZC["corr"].reindex(M.key.values).fillna(0.0).values; M["zp_source"] = ZC["level"].reindex(M.key.values).fillna("none").values; M["zp_err"] = ZC["zp_err"].reindex(M.key.values).values; M["zp_n"] = ZC["n"].reindex(M.key.values).fillna(0).values
kfac = (10 ** (0.4 * ZC["corr"])).to_dict()
# ---- local sources: match, neighbours, density, offset control
REM = []; NB = []; DEN = []; OFF = []; seen = set()
ang = np.radians(np.arange(0, 360, 60)); offs = [(r * np.sin(a), r * np.cos(a)) for r in (15.0, 25.0) for a in ang]; FC = ["psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux", "aper08_flux"]
for f in sorted(glob.glob(W + "/phot/*.local.parquet")):
    L = pd.read_parquet(f); L["d"] = np.hypot(L.dxi, L.deta); L = L[np.isfinite(L.d)].copy(); fk = L.key.map(kfac).fillna(1.0).values
    for c in FC: L[c] = L[c] * fk
    for (key, iwd), t in L.groupby(["key", "iwd"]):
        if (key, iwd) in seen: continue
        seen.add((key, iwd)); d = t.d.values; fl = t.psf_flux.values; j0 = int(np.argmin(d)) if (len(d) and d.min() < 0.3) else -1
        row = dict(key=key, iwd=iwd, n03=int((d < 0.3).sum()), n1=int((d < 1.0).sum()), n3=int((d < 3.0).sum()))
        if j0 >= 0:
            r = t.iloc[j0]; row.update(sep=float(d[j0]), **{c: r[c] for c in t.columns if c not in ("key", "iwd", "d")})
        REM.append(row); fw = float(fl[j0]) if j0 >= 0 else np.nan
        nb = t[(d < 3.0) & (np.arange(len(t)) != j0)]
        if len(nb): NB.append(nb.assign(wd_flux=fw))
        ann = (d > 3.0); area = np.pi * (60.0 ** 2 - 3.0 ** 2)
        DEN.append(dict(key=key, iwd=iwd, n_ann=int(ann.sum()), area=area, fluxes=np.sort(fl[ann & np.isfinite(fl)])[::-1].astype("float32")))
        for k, (ox, oy) in enumerate(offs):
            dd = np.hypot(t.dxi.values - ox, t.deta.values - oy); m = (dd < 1.0) & np.isfinite(fl)
            OFF.append(dict(key=key, iwd=iwd, k=k, n1=int(m.sum()), fmax=float(fl[m].max()) if m.any() else 0.0, dmin=float(dd.min())))
REM = pd.DataFrame(REM); M = M.merge(REM, on=["key", "iwd"], how="left"); M["n03"] = M.n03.fillna(0).astype(int)
NB = pd.concat(NB, ignore_index=True) if NB else pd.DataFrame(); NB.to_parquet(W + "/neighbours.parquet")
DEN = pd.DataFrame(DEN); DEN.to_parquet(W + "/local_density.parquet"); OFF = pd.DataFrame(OFF); OFF.to_parquet(W + "/offset_control.parquet")
M["matched"] = M.n03 > 0; M["onchip"] = M.x_pred.between(20, 4068) & M.y_pred.between(20, 4068)
M["flag_ok"] = False; mm = M.matched.values; M.loc[mm, "flag_ok"] = good(M[mm])
M["zp_ok"] = (M.zp_source != "none") & (np.abs(M.zp_corr) <= 0.15) & (M.prog != 1087)      # amendments A7, A8
M["valid"] = M.matched & M.onchip & M.flag_ok & np.isfinite(M.psf_flux) & (M.psf_flux_err > 0) & M.zp_ok
M["q04"] = M.aper04_flux / M.psf_flux; M["q08"] = M.aper08_flux / M.psf_flux
loc = pd.read_parquet(W + "/calib_starlocus.parquet").drop_duplicates("key").set_index("key")
for c in ("q04", "q04_rsd", "sharp", "sharp_rsd"): M["star_" + c] = loc[c].reindex(M.key.values).values
# amendment A9: PSF quality of a catalogue from its field stars. dq = stellar median aper04/psf - the filter's reference (median over catalogues, program 1087 left out);
# measured on >= 8 stars of the catalogue, else the median over the catalogues of the same exposure that have >= 8 stars; a catalogue with |dq| > 0.03 or no measurement is not used
loc["filt"] = ZC.filt.reindex(loc.index); loc["prog"] = ZC.prog.reindex(loc.index); loc["exp"] = [k.rsplit("_wfi", 1)[0] for k in loc.index]; QREF = loc[(loc.prog != 1087) & (loc.n >= 8)].groupby("filt").q04.median().to_dict()
loc["dq"] = np.where(loc.n >= 8, loc.q04 - loc.filt.map(QREF), np.nan); dq_exp = loc[loc.n >= 8].groupby("exp").dq.median()
M["psf_dq"] = loc.dq.reindex(M.key.values).values; M["psf_dq_source"] = np.where(np.isfinite(M.psf_dq), "catalogue", "exposure"); m_ = ~np.isfinite(M.psf_dq); M.loc[m_, "psf_dq"] = dq_exp.reindex(M.exp[m_].values).values; M.loc[~np.isfinite(M.psf_dq), "psf_dq_source"] = "none"
M["psf_ok"] = np.abs(M.psf_dq) <= 0.03; M["valid_before_a9"] = M.valid; M["valid"] = M.valid & M.psf_ok; json.dump(dict(q04_reference=QREF, tolerance=0.03, min_stars=8), open(W + "/calib_psfq.json", "w"), indent=1)
print("rows (wd x exposure x detector):", len(M), "on chip:", int(M.onchip.sum()), "matched:", int((M.onchip & M.matched).sum()), "matched with good flags:", int((M.onchip & M.matched & M.flag_ok).sum()), "valid:", int(M.valid.sum()))
if len(NB):
    NB["rel"] = NB.psf_flux / NB.wd_flux
    n1 = NB[NB.d < 1.0].groupby(["key", "iwd"]).agg(nb1_n=("d", "size"), nb1_relmax=("rel", "max"), nb1_fmax=("psf_flux", "max"), nb1_dmin=("d", "min")).reset_index(); M = M.merge(n1, on=["key", "iwd"], how="left")
else: M["nb1_n"] = 0; M["nb1_relmax"] = np.nan; M["nb1_fmax"] = np.nan; M["nb1_dmin"] = np.nan
M["nb1_n"] = M.nb1_n.fillna(0).astype(int); M.to_parquet(W + "/phot_exposure.parquet")
# ---- per filter (rule P3)
rows = []
for (iwd, filt), t in M.groupby(["iwd", "filt"]):
    oc = t.onchip & t.matched
    r = dict(iwd=iwd, wd=t.wd.iloc[0], filt=filt, progs=" ".join(map(str, sorted(t.prog.unique()))), n_cov=int(t.onchip.sum()), n_match=int(oc.sum()), n_valid=int(t.valid.sum()), n_visit_valid=int(t[t.valid].visit.nunique()),
             n_zp_none=int((oc & (t.zp_source == "none")).sum()), n_zp_anomalous=int((oc & (np.abs(t.zp_corr) > 0.15)).sum()), n_flag_bad=int((oc & ~t.flag_ok).sum()), n_psf_bad=int((oc & ~t.psf_ok).sum()))
    v = t[t.valid]
    if len(v):
        fl = v.psf_flux.values.astype(float); er = v.psf_flux_err.values.astype(float); keep = np.ones(len(v), bool)
        if len(v) >= 3:
            s = max(rsd(fl), np.median(er)); keep = np.abs(fl - np.median(fl)) <= 5 * s
        w = 1 / er[keep] ** 2; mean = float((w * fl[keep]).sum() / w.sum()); formal = float(1 / np.sqrt(w.sum())); n = int(keep.sum()); emp = float(rsd(fl[keep]) / np.sqrt(n)) if n >= 3 else 0.0
        r.update(flux=mean, err=max(formal, emp), err_formal=formal, err_emp=emp, n_used=n, n_clipped=int((~keep).sum()), chi2=float((((fl[keep] - mean) / er[keep]) ** 2).sum()), flux_med=float(np.median(fl)),
                 sep_med=float(v.sep.median()), dxi_med=float(v.dxi.median()), deta_med=float(v.deta.median()), frac_ext=float(v.is_extended.fillna(False).astype(bool).mean()),
                 q04=float(v.q04.median()), star_q04=float(v.star_q04.median()), star_q04_rsd=float(v.star_q04_rsd.median()), q04_err=float(1.5 * np.median(v.psf_flux_err / v.psf_flux) / np.sqrt(len(v))),      # the aperture error is not in the local table; 1.5 x the PSF-flux fractional error is used for the ratio
                 sharp=float(v.sharpness.median()), star_sharp=float(v.star_sharp.median()), star_sharp_rsd=float(v.star_sharp_rsd.median()), fwhm=float(v.fwhm.median()),
                 exptime_med=float(v.exptime.median()), ma=" ".join(sorted(set(v.ma.astype(str)))), zp_corr=float(v.zp_corr.median()), zp_corr_max=float(v.zp_corr.abs().max()), zp_source=" ".join(sorted(set(v.zp_source))),
                 zp_err=float(np.sqrt(np.nanmean(v.zp_err.values ** 2))) if v.zp_err.notna().any() else np.nan, jyear=float(v.jyear.mean()), n_det_distinct=int(v.det.nunique()))
    r.update(nb1_any=int((t.nb1_n > 0).sum()), nb1_relmax=float(t.nb1_relmax.max()) if t.nb1_relmax.notna().any() else 0.0, nb1_dmin=float(t.nb1_dmin.min()) if t.nb1_dmin.notna().any() else np.nan, n03_max=int(t.n03.max()))
    rows.append(r)
F = pd.DataFrame(rows); F.to_parquet(W + "/phot_filter.parquet")
print("white dwarfs with >=1 valid filter:", F[F.n_valid > 0].iwd.nunique()); print(F[F.n_valid > 0].groupby("filt").agg(n_wd=("iwd", "nunique"), med_nexp=("n_used", "median"), med_sn=("flux", lambda x: np.median(x / F.loc[x.index, "err"]))).to_string())
g = M[M.onchip].groupby("prog").agg(n_wd=("iwd", "nunique"), rows=("key", "size"), matched=("matched", "sum"), flag_bad=("flag_ok", lambda x: int((~x).sum())), zp_none=("zp_source", lambda x: int((x == "none").sum())), zp_anomalous=("zp_corr", lambda x: int((x.abs() > 0.15).sum())), psf_bad=("psf_ok", lambda x: int((~x).sum())), valid=("valid", "sum"))
g["flag_bad"] = g.flag_bad - (g.rows - g.matched); g["n_wd_valid"] = M[M.valid].groupby("prog").iwd.nunique(); g = g.fillna(0).astype(int); g.to_csv(W + "/phot_yield_by_program.csv"); print(g.to_string())
