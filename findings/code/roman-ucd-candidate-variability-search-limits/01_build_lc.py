"""Build target list + per-exposure L4 light curves for muse_ucdvar.
Thread limits FIRST, before numpy. Read-only reuse of work/ucd and work/pm.
Outputs: work/muse_ucdvar/results/targets.csv, lightcurves.parquet, build_log.txt
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, glob, json, math
import numpy as np
import pandas as pd
import pyarrow as pa
pa.set_cpu_count(1); pa.set_io_thread_count(1)
from scipy.spatial import cKDTree

ROOT = "."
OUT = f"{ROOT}/work/muse_ucdvar/results"
os.makedirs(OUT, exist_ok=True)
log = []
def say(s):
    print(s, flush=True); log.append(str(s))

ARC = 3600.0
def sep_arcsec(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = [np.radians(np.asarray(v, float)) for v in (ra1, dec1, ra2, dec2)]
    h = np.sin((d2-d1)/2)**2 + np.cos(d1)*np.cos(d2)*np.sin((a2-a1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h, 0, 1))))*ARC

def tan_project(ra, dec, ra0, dec0):
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float))
    a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0)*np.sin(dec) + np.cos(d0)*np.cos(dec)*np.cos(ra-a0)
    xi = np.cos(dec)*np.sin(ra-a0)/c
    eta = (np.cos(d0)*np.sin(dec) - np.sin(d0)*np.cos(dec)*(ra-a0))/c if False else (np.cos(d0)*np.sin(dec) - np.sin(d0)*np.cos(dec)*np.cos(ra-a0))/c
    return np.degrees(xi)*ARC, np.degrees(eta)*ARC

# ---------- verification (a): known pair, arcsec units ----------
t7row_ra, t7row_dec = 58.133359, -49.182981
wisea_ra = (3 + 52/60 + 31.80/3600)*15.0
wisea_dec = -(49 + 10/60 + 59.4/3600)
d_known = float(sep_arcsec(t7row_ra, t7row_dec, wisea_ra, wisea_dec))
say(f"KNOWN_PAIR sep(T7 candidate row, WISEA J035231.80-491059.4 catalogue) = {d_known:.2f} arcsec "
    f"(allowed <5 arcsec for this check: ~10yr epoch diff at ~131 mas/yr)")

# ---------- targets ----------
targets = []
def add(tid, source, tier, name, ra, dec, field="", role="target", extra=""):
    targets.append(dict(target_id=tid, source=source, tier=tier, name=str(name), ra=float(ra), dec=float(dec),
                        field=field, role=role, extra=str(extra)))

ucd = pd.read_csv(f"{ROOT}/work/ucd/final/candidates_b1.csv")
fields = pd.read_csv(f"{ROOT}/work/ucd/final/fields.csv").set_index("field")
tier_of = {"edfs1062": "A1", "s1020_p04": "A2", "nep_p00": "A3", "nep_p01": "A3"}
for _, r in ucd.iterrows():
    f = r["field"]; tier = tier_of.get(f, "B1" if f.startswith("s1020_p") and f not in ("s1020_p04",) else "EXCLUDE")
    if tier == "EXCLUDE":
        continue
    known = "known_control_T7" if "WISEA J035231" in str(r.get("note", "")) else ""
    add(f"ucd_{r['name']}", "ucd", tier, r["name"], r["ra"], r["dec"], field=f, extra=known)

kep = pd.read_csv(f"{ROOT}/work/pm/kepler1087/products/kepler_candidates.csv")
for _, r in kep.iterrows():
    if r["class"] == "ultracool dwarf candidate":
        add(f"kep_{r['name']}", "pm_kepler", "A4", r["name"], r["rra"], r["rdec"], field="kepler1087")
    elif r["class"] == "disc dwarf":
        add(f"kepctl_{r['name']}", "pm_kepler", "CTL_KEP_DISC", r["name"], r["rra"], r["rdec"],
            field="kepler1087", role="control")

cos = pd.read_csv(f"{ROOT}/work/pm/cosmos/products/cosmos_candidates_final.csv")
for _, r in cos.iterrows():
    if r["cls"] == "UCD" or str(r["cls"]).startswith("T dwarf"):
        add(f"cos_{r['name']}", "pm_cosmos", "A5", r["name"], r["ra"], r["dec"], field="cosmos1049",
            extra=f"cls={r['cls']};rid={r.get('rid','')}")
    else:
        add(f"cosctl_{r['name']}", "pm_cosmos", "CTL_COS", r["name"], r["ra"], r["dec"], field="cosmos1049",
            role="control", extra=f"cls={r['cls']};rid={r.get('rid','')}")

edf = pd.read_csv(f"{ROOT}/work/pm/edfs1062/products/edfs_candidates.csv")
for _, r in edf.iterrows():
    add(f"edf_{r['name']}", "pm_edfs", "A6", r["name"], r["ra_roman"], r["dec_roman"], field="edfs1062")

tg = pd.DataFrame(targets)
say(f"TARGET rows total (incl controls) = {len(tg)}")
say(tg.groupby(["tier", "role"]).size().to_string())

# A3 position dedup (nep overlap): merge rows within 1 arcsec across nep fields
nep_idx = tg[tg.tier == "A3"].index.tolist()
merged_away = []
for i in range(len(nep_idx)):
    for j in range(i+1, len(nep_idx)):
        a, b = tg.loc[nep_idx[i]], tg.loc[nep_idx[j]]
        if a.field != b.field:
            d = float(sep_arcsec(a.ra, a.dec, b.ra, b.dec))
            if d < 1.0:
                merged_away.append((b.target_id, a.target_id, round(d, 3)))
say(f"A3 cross-field position merges (<1 arcsec, later row dropped, points unioned via extra): {merged_away}")
drop_ids = {m[0] for m in merged_away}
keep_map = {m[0]: m[1] for m in merged_away}
tg.loc[tg.target_id.isin(keep_map.keys()), "extra"] = tg.loc[tg.target_id.isin(keep_map.keys()), "extra"]
# mark dropped A3 rows as merged (keep in table, role=merged_dup, excluded from tests)
tg.loc[tg.target_id.isin(drop_ids), "role"] = "merged_dup"
for dup, keep in keep_map.items():
    tg.loc[tg.target_id == keep, "extra"] += f";merged_dup={dup}"

# cross-tier position overlaps (record only)
ov = []
tt = tg[tg.role == "target"]
for i in range(len(tt)):
    a = tt.iloc[i]
    for j in range(i+1, len(tt)):
        b = tt.iloc[j]
        if a.tier == b.tier: continue
        if abs(a.ra-b.ra) > 5/3600 or abs(a.dec-b.dec) > 5/3600: continue
        d = float(sep_arcsec(a.ra, a.dec, b.ra, b.dec))
        if d < 1.0: ov.append((a.target_id, a.tier, b.target_id, b.tier, round(d, 3)))
say(f"Cross-tier <1arcsec position overlaps (kept separate): {ov}")
tg.to_csv(f"{OUT}/targets.csv", index=False)

rows = []  # light-curve long rows
def emit(target_id, tier, source, field, filt, epoch, mjd, exp, det, flux, err, sep, iflag, pflag):
    rows.append(dict(target_id=target_id, tier=tier, source=source, field=field, filt=str(filt).lower(),
                     epoch=int(epoch), mjd=float(mjd), exp=str(exp), det=int(det) if pd.notna(det) else -1,
                     flux=float(flux), err=float(err), sep=float(sep),
                     image_flags=int(iflag) if pd.notna(iflag) else -1,
                     psf_flags=int(pflag) if pd.notna(pflag) else -1))

MATCH_R = 1.0

# ---------- UCD fields via det.parquet (xi/eta) ----------
ucd_fields = sorted(set(tg[tg.source == "ucd"].field))
for f in ucd_fields:
    sub = tg[(tg.source == "ucd") & (tg.field == f)]
    # include merged_dup A3 partner points under keeper id
    extra_sub = None
    if f == "nep_p01":
        extra_sub = tg[tg.target_id.isin(drop_ids) & (tg.field == f)] if drop_ids else None
    expdf = pd.read_csv(f"{ROOT}/work/ucd/{f}/exposures.csv")
    cols = ["lab", "ie", "det", "filt", "epoch", "xi", "eta", "psf_flux", "psf_flux_err", "sn", "image_flags", "psf_flags"]
    det = pd.read_parquet(f"{ROOT}/work/ucd/{f}/det.parquet", columns=cols)
    # projection centre = median detection position stored in master ra0/dec0
    # (code/ucd/10_master.py line 82; NOT fields.csv ra/dec -- centre-check caught this)
    mast = pd.read_parquet(f"{ROOT}/work/ucd/{f}/master.parquet", columns=["rid", "xi", "eta", "ra", "dec", "ra0", "dec0"])
    ra0, dec0 = float(mast.ra0.iloc[0]), float(mast.dec0.iloc[0])
    xi_c, eta_c = tan_project(mast.ra.values[:5000], mast.dec.values[:5000], ra0, dec0)
    medoff = float(np.median(np.hypot(xi_c - mast.xi.values[:5000], eta_c - mast.eta.values[:5000])))
    say(f"UCD {f}: det rows={len(det)} exposures={len(expdf)} centre-check median |xi,eta-projected - master| = {medoff:.3f} arcsec")
    tgt_list = [(r.target_id, r.tier, r.ra, r.dec) for r in sub.itertuples()]
    if extra_sub is not None and len(extra_sub):
        kmap = {v: k for k, v in keep_map.items()}  # dup -> keep ; invert below
        inv = {dup: keep for dup, keep in keep_map.items()}
        for r in extra_sub.itertuples():
            tgt_list.append((inv.get(r.target_id, r.target_id), r.tier, r.ra, r.dec))
    tx = np.array([tan_project(t[2], t[3], ra0, dec0)[0] for t in tgt_list])
    ty = np.array([tan_project(t[2], t[3], ra0, dec0)[1] for t in tgt_list])
    tx = np.atleast_1d(tx); ty = np.atleast_1d(ty)
    pts = np.c_[tx, ty]
    for ie, grp in det.groupby("ie", sort=True):
        if ie >= len(expdf): continue
        e = expdf.iloc[int(ie)]
        tree = cKDTree(np.c_[grp.xi.values, grp.eta.values])
        dist, idx = tree.query(pts, k=1)
        for k, (tid, tier, _, _) in enumerate(tgt_list):
            if dist[k] < MATCH_R:
                g = grp.iloc[int(idx[k])]
                emit(tid, tier, "ucd", f, g.filt, e.epoch, e.mjd, e.exp, g.det,
                     g.psf_flux, g.psf_flux_err, dist[k], g.image_flags, g.psf_flags)
    del det, mast
    say(f"UCD {f}: cumulative LC rows = {len(rows)}")

# ---------- PM COSMOS + EDFS via roman_det lab linkage (verified vs master) ----------
def pm_det_lc(source, tier_target, det_path, master_path, cand_df, pos_ra, pos_dec, idcol, exp_path):
    """cand_df rows already in tg; returns LC rows via lab==rid linkage."""
    det = pd.read_parquet(det_path)
    mast = pd.read_parquet(master_path, columns=["rid", "ra", "dec", "xi", "eta"])
    expdf = pd.read_csv(exp_path)
    say(f"{source}: det rows={len(det)} cols={list(det.columns)}")
    # map target -> rid by nearest master position
    mra, mdec = mast.ra.values, mast.dec.values
    out = []
    sub = tg[tg.source == source]
    for r in sub.itertuples():
        dra = (mra - r.ra) * np.cos(np.radians(r.dec)) * 3600
        ddec = (mdec - r.dec) * 3600
        d2 = dra**2 + ddec**2
        k = int(np.argmin(d2)); sep = float(np.sqrt(d2[k]))
        rid = mast.rid.values[k]
        g = det[det.lab == rid] if "lab" in det.columns else det.iloc[0:0]
        if len(g) == 0:
            say(f"  {source} {r.target_id}: master nearest sep={sep:.2f} rid={rid} NO det rows")
            continue
        for _, drow in g.iterrows():
            ie = int(drow.ie); e = expdf.iloc[ie] if ie < len(expdf) else None
            if "psf_flux" in det.columns:
                flux, err = float(drow.psf_flux), float(drow.psf_flux_err)
            else:  # mag + sn
                flux = 10**((31.4 - float(drow.mag))/2.5)
                err = flux/float(drow.sn) if float(drow.sn) else np.nan
            # separation: det xi/eta vs master xi/eta (arcsec), plus master-to-target sep added in quadrature approx recorded separately
            dxi = float(drow.xi) - float(mast.xi.values[k]); deta = float(drow.eta) - float(mast.eta.values[k])
            dsep = float(np.hypot(dxi, deta))
            emit(r.target_id, r.tier, source, r.field, drow.filt,
                 e.epoch if e is not None and "epoch" in expdf.columns else drow.epoch,
                 e.mjd if e is not None and "mjd" in expdf.columns else np.nan,
                 e.exp if e is not None else f"ie{ie}", drow.det if "det" in det.columns else -1,
                 flux, err, dsep, drow.image_flags if "image_flags" in det.columns else -1,
                 drow.psf_flags if "psf_flags" in det.columns else -1)
            out.append((r.target_id, sep, len(g)))
        say(f"  {source} {r.target_id} tier={r.tier}: master sep={sep:.2f} arcsec rid={rid} det rows={len(g)}")
    return out

cos_cand = tg[tg.source == "pm_cosmos"]
pm_det_lc("pm_cosmos", "A5", f"{ROOT}/work/pm/cosmos/roman_det.parquet", f"{ROOT}/work/pm/cosmos/roman_master.parquet",
          cos_cand, "ra", "dec", "target_id", f"{ROOT}/work/pm/cosmos/exposures.csv")
say(f"After COSMOS: LC rows={len(rows)}")

edf_cand = tg[tg.source == "pm_edfs"]
# edfs exposures: reuse ucd edfs1062 exposures.csv (same 96)
pm_det_lc("pm_edfs", "A6", f"{ROOT}/work/pm/edfs1062/roman_det.parquet", f"{ROOT}/work/pm/edfs1062/roman_master.parquet",
          edf_cand, "ra", "dec", "target_id", f"{ROOT}/work/ucd/edfs1062/exposures.csv")
say(f"After PM-EDFS: LC rows={len(rows)}")

# ---------- Kepler via per-exposure parquets + footprint ----------
foot = pd.read_csv(f"{ROOT}/work/pm/kepler1087/footprint_det.csv")
mjds = np.sort(foot.mjd.unique())
# epoch clusters: gap >2 d
epoch_of_mjd = {}
ep = 0; prev = None; clusters = []
for m in mjds:
    if prev is not None and m - prev > 2.0:
        ep += 1; clusters.append([])
    if len(clusters) <= ep: clusters.append([])
    clusters[ep].append(m); epoch_of_mjd[m] = ep; prev = m
say(f"KEPLER distinct MJDs={len(mjds)} epoch clusters (gap>2d) = {[ (len(c), round(float(c[0]),3), round(float(c[-1]),3)) for c in clusters]}")

kep_tg = tg[(tg.source == "pm_kepler")].reset_index(drop=True)
def point_in_quad(ra, dec, ras, decs):
    # convex quad, winding may vary; ray casting on (ra*cosdec, dec) local approx
    x = ra*np.cos(np.radians(dec)); y = dec
    xs = np.array(ras)*np.cos(np.radians(dec)); ys = np.array(decs)
    inside = False
    n = len(xs)
    for i in range(n):
        j = (i-1) % n
        if ((ys[i] > y) != (ys[j] > y)) and (x < (xs[j]-xs[i])*(y-ys[i])/(ys[j]-ys[i]+1e-30) + xs[i]):
            inside = not inside
    return inside

exp_to_targets = {}
for ti, r in kep_tg.iterrows():
    # only exposures whose any-det quad contains target: prefilter by bbox of quad
    hit_exps = set()
    ras = foot[["ra1", "ra2", "ra3", "ra4"]].values; decs = foot[["dec1", "dec2", "dec3", "dec4"]].values
    for k in range(len(foot)):
        if ras[k].min()-0.05 <= r.ra <= ras[k].max()+0.05 and decs[k].min()-0.05 <= r.dec <= decs[k].max()+0.05:
            if point_in_quad(r.ra, r.dec, ras[k], decs[k]):
                hit_exps.add(foot.exp.values[k])
    for e in hit_exps:
        exp_to_targets.setdefault(e, []).append(ti)
say(f"KEPLER unique exposures covering >=1 target/control = {len(exp_to_targets)}")

mjd_of_exp = foot.groupby("exp").mjd.first().to_dict()
for ei, (exp, tis) in enumerate(sorted(exp_to_targets.items())):
    path = f"{ROOT}/work/pm/kepler1087/roman/{exp}_f146.parquet"
    if not os.path.exists(path):
        say(f"KEPLER missing parquet {path}"); continue
    t = pd.read_parquet(path, columns=["ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "det", "image_flags", "psf_flags"])
    # Kepler parquets contain rows with NaN ra/dec/flux; argmin over NaN poisons matches -> drop first
    t = t[np.isfinite(t.ra_psf.values) & np.isfinite(t.dec_psf.values) &
          np.isfinite(t.psf_flux.values) & np.isfinite(t.psf_flux_err.values)].reset_index(drop=True)
    ras = kep_tg.ra.values[tis]; decs = kep_tg.dec.values[tis]
    # local tangent coords about mean
    ra0 = float(np.mean(ras)); dec0 = float(np.mean(decs))
    # simple: convert both to arcsec offsets
    dra = (t.ra_psf.values[:, None] - ras[None, :]) * np.cos(np.radians(decs))[None, :] * 3600
    ddec = (t.dec_psf.values[:, None] - decs[None, :]) * 3600
    d2 = dra**2 + ddec**2
    kk = np.argmin(d2, axis=0); dd = np.sqrt(d2[kk, np.arange(len(tis))])
    mjd = float(mjd_of_exp[exp]); epoch = epoch_of_mjd[mjd]
    for j, ti in enumerate(tis):
        if dd[j] < MATCH_R:
            row = t.iloc[int(kk[j])]
            r = kep_tg.iloc[ti]
            emit(r.target_id, r.tier, "pm_kepler", "kepler1087", "f146", epoch, mjd, exp, row.det,
                 row.psf_flux, row.psf_flux_err, dd[j], row.image_flags, row.psf_flags)
    if (ei+1) % 200 == 0:
        say(f"KEPLER processed {ei+1}/{len(exp_to_targets)} exposures, LC rows={len(rows)}")
say(f"KEPLER done. LC rows total = {len(rows)}")

lc = pd.DataFrame(rows)
lc["sn"] = lc.flux / lc.err
lc.to_parquet(f"{OUT}/lightcurves.parquet", index=False)
# coverage summary
summ = lc.groupby(["target_id", "tier", "source", "filt"]).agg(n=("flux", "size"), n_ep=("epoch", "nunique"),
                                                                med_flux=("flux", "median")).reset_index()
summ.to_csv(f"{OUT}/lc_coverage.csv", index=False)
# OTHER_BAD_PIXEL / DO_NOT_USE fractions (measured, not cut)
for name, bit in [("OTHER_BAD_PIXEL_bit30", 1 << 30), ("DO_NOT_USE_bit0", 1)]:
    frac_all = float(((lc.image_flags.values & bit) != 0).mean()) if len(lc) else np.nan
    m = lc.sn.values >= 10
    frac_s10 = float(((lc.image_flags.values[m] & bit) != 0).mean()) if m.sum() else np.nan
    say(f"FLAG {name}: fraction of matched LC points = {frac_all:.4f}; of sn>=10 points ({int(m.sum())}) = {frac_s10:.4f}")
say(f"LC rows={len(lc)} targets with >=1 row={lc.target_id.nunique()}")
# T7 flux check (c)
t7 = lc[(lc.target_id.str.contains("J035232")) & (lc.filt == "f129")]
if len(t7):
    med = float(np.median(t7.flux)); mag = 31.4 - 2.5*np.log10(med)
    say(f"T7_CONTROL F129 median flux={med:.1f} nJy mag={mag:.2f} (candidates_b1 m_f129=19.9, tol 0.3) n={len(t7)}")
with open(f"{OUT}/build_log.txt", "w") as f:
    f.write("\n".join(log) + "\n")
say("DONE01")
