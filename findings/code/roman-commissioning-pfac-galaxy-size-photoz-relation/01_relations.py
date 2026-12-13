import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# muse_galsizesz step 01: tiers, z x mag cells, medians+bootstraps, slopes, controls C1-C5,
# train/test split + migration matrix, pixel-subset selection. Frozen rules: work/muse_galsizesz/RULES.md (2026-12-13).
import json
import numpy as np, pandas as pd

SEED = 20261213
rng = np.random.RandomState(SEED)
OUT = "work/muse_galsizesz"
ZEDGES = np.array([0.05, 0.15, 0.25, 0.35, 0.50])
MEDGES = np.array([19.0, 20.0, 21.0, 22.0, 23.0, 24.0])
NB = 1000

S = pd.read_parquet("work/muse_photoz/sample_photoz.parquet")
print("sample_photoz rows", len(S), flush=True)
base_ok = (np.isfinite(S.r50_f158) & (S.r50_f158 > 0) & np.isfinite(S.z_phot)
           & S.m_f158.between(19.0, 24.0) & S.z_phot.between(0.05, 0.50))
ncol3 = S.ncol >= 3
notout = (~S.is_outlier.astype(bool)) & (~S.far_sparse.astype(bool))
tierP = base_ok & ncol3 & notout
tierClean = tierP & (~S.single_visit.astype(bool))
tierAll = base_ok
tierOut = base_ok & S.is_outlier.astype(bool)
tiers = {"P_primary": tierP, "CLEAN": tierClean, "ALL": tierAll, "OUT": tierOut}
cutflow = []
for name, m in tiers.items():
    cutflow.append(dict(tier=name, n=int(m.sum()),
                        n_single_visit=int((m & S.single_visit.astype(bool)).sum()),
                        med_z=float(S.z_phot[m].median()), med_m=float(S.m_f158[m].median()),
                        med_r50=float(S.r50_f158[m].median())))
cutflow.append(dict(tier="sample_all_rows", n=len(S), n_single_visit=int(S.single_visit.sum()),
                    med_z=float(S.z_phot.median()), med_m=float(S.m_f158.median()), med_r50=float(S.r50_f158.median())))
cut = pd.DataFrame(cutflow); cut.to_csv(f"{OUT}/tiers_cutflow.csv", index=False); print(cut.to_string(index=False), flush=True)

def zbin(z): return np.clip(np.digitize(z, ZEDGES) - 1, 0, 3)
def mbin(m): return np.clip(np.digitize(m, MEDGES) - 1, 0, 4)

def boot_median_se(v, rng, nb=NB):
    v = np.asarray(v, float); n = len(v)
    if n < 2: return np.nan
    idx = rng.randint(0, n, size=(nb, n))
    meds = np.median(v[idx], axis=1)
    return float(np.std(meds, ddof=1))

def cell_table(df, mask, merged_groups=None, label="P_primary"):
    """merged_groups: list per z-row of list of mag-bin groups; None = original 5 mag cells."""
    d = df[mask].copy(); d["zb"] = zbin(d.z_phot.to_numpy(float)); d["mb"] = mbin(d.m_f158.to_numpy(float))
    d["logr"] = np.log10(d.r50_f158.to_numpy(float))
    rows = []
    if merged_groups is None:
        groups = [[ [b] for b in range(5)] for _ in range(4)]
    else:
        groups = merged_groups
    for zb in range(4):
        for grp in groups[zb]:
            sel = (d.zb.to_numpy() == zb) & np.isin(d.mb.to_numpy(), grp)
            sub = d[sel]
            if len(sub) == 0: continue
            r50 = sub.r50_f158.to_numpy(float); logr = sub.logr.to_numpy(float)
            med = float(np.median(r50)); medl = float(np.median(logr))
            sg = float(1.4826*np.median(np.abs(logr-medl))) if len(sub) else np.nan
            r = dict(tier=label, z_bin=zb, z_lo=float(ZEDGES[zb]), z_hi=float(ZEDGES[zb+1]),
                     mag_bins=",".join(str(b) for b in grp),
                     mag_lo=float(MEDGES[min(grp)]), mag_hi=float(MEDGES[max(grp)+1]),
                     n=len(sub), med_z=float(sub.z_phot.median()), med_m=float(sub.m_f158.median()),
                     med_r50=med, med_logr=medl, scatter_logr_mad=sg,
                     p16_r50=float(np.percentile(r50, 16)), p84_r50=float(np.percentile(r50, 84)),
                     boot_se_med_r50=boot_median_se(r50, rng), boot_se_med_logr=boot_median_se(logr, rng))
            r["low_n"] = bool(len(sub) < 100)
            rows.append(r)
    return pd.DataFrame(rows)

def merge_groups(cell_counts):
    """Frozen low-n rule on a 4x5 count matrix (Tier P): merge mag cells within z-row until n>=100."""
    groups = []
    for zb in range(4):
        grp = [[b] for b in range(5)]
        def cnt(g): return int(sum(cell_counts[zb][b] for b in g))
        changed = True
        while changed and len(grp) > 1:
            changed = False
            for i, g in enumerate(grp):
                if cnt(g) < 100:
                    if i < len(grp)-1: grp[i] = g + grp[i+1]; del grp[i+1]
                    else: grp[i-1] = grp[i-1] + g; del grp[i]
                    changed = True; break
        groups.append(grp)
    return groups

dP = S[tierP].copy(); dP["zb"] = zbin(dP.z_phot.to_numpy(float)); dP["mb"] = mbin(dP.m_f158.to_numpy(float))
counts = np.zeros((4,5), int)
for zb in range(4):
    for mb in range(5): counts[zb, mb] = int(((dP.zb==zb)&(dP.mb==mb)).sum())
print("Tier P orig cell counts:\n", counts, flush=True)
groups = merge_groups(counts)
print("merged groups", groups, flush=True)
cellsP = cell_table(S, tierP, groups, "P_primary")
cellsP.to_csv(f"{OUT}/cells_primary.csv", index=False); print(cellsP.to_string(index=False), flush=True)
# sensitivity tiers on original cells (n>=100 filter applied in slope code) + merged for CLEAN
allcells = []
for name in ["CLEAN", "ALL", "OUT"]:
    allcells.append(cell_table(S, tiers[name], None, name))
pd.concat(allcells).to_csv(f"{OUT}/cells_tiers_orig.csv", index=False)

def magbin_of(m): return mbin(np.asarray(m, float))
def fixed_effect_slope(df, zcol="z_phot", rcol="logr"):
    """OLS logr = a_magbin + b*z (mag-bin fixed effects via within-bin demeaning)."""
    mb = magbin_of(df.m_f158.to_numpy(float)); z = df[zcol].to_numpy(float); y = df[rcol].to_numpy(float)
    ok = np.isfinite(z) & np.isfinite(y)
    mb, z, y = mb[ok], z[ok], y[ok]
    zd = z.copy(); yd = y.copy()
    for b in range(5):
        s = mb == b
        if s.sum() > 1: zd[s] -= z[s].mean(); yd[s] -= y[s].mean()
    denom = float((zd*zd).sum())
    if denom <= 0: return np.nan, np.nan, len(y)
    b = float((zd*yd).sum()/denom)
    resid = yd - b*zd
    dof = max(len(y) - 5 - 1, 1)
    se = float(np.sqrt((resid*resid).sum()/dof/denom))
    return b, se, len(y)

def prepare(df):
    d = df.copy()
    d["logr"] = np.log10(d.r50_f158.to_numpy(float))
    return d

def per_mag_slopes(cells):
    out = []
    for grp, sub in cells.groupby("mag_bins"):
        sub = sub[(~sub.low_n) & (sub.n >= 3)]
        if len(sub) < 3: continue
        x = sub.med_z.to_numpy(float); y = sub.med_logr.to_numpy(float); w = 1.0/np.where(sub.boot_se_med_logr>0, sub.boot_se_med_logr, np.nan)**2
        ok = np.isfinite(w); x, y, w = x[ok], y[ok], w[ok]
        if len(x) < 3: continue
        sw = w.sum(); xm = (w*x).sum()/sw; ym = (w*y).sum()/sw
        sxx = float((w*(x-xm)**2).sum()); slope = float((w*(x-xm)*(y-ym)).sum()/sxx) if sxx>0 else np.nan
        se = float(np.sqrt(1.0/sxx)) if sxx>0 else np.nan
        chi2 = float((w*(y-(ym+slope*(x-xm)))**2).sum())
        out.append(dict(mag_bins=grp, mag_lo=float(sub.mag_lo.iloc[0]), mag_hi=float(sub.mag_hi.iloc[-1]),
                        n_cells=len(x), slope=slope, slope_se_formal=se, chi2=chi2, dof=len(x)-2))
    return pd.DataFrame(out)

slopes = {}
SP = prepare(S[tierP]); SC = prepare(S[tierClean]); SA = prepare(S[tierAll]); SO = prepare(S[tierOut])
for nm, dd in [("P_primary", SP), ("CLEAN", SC), ("ALL", SA), ("OUT", SO)]:
    b, se, n = fixed_effect_slope(dd); slopes[nm] = dict(slope=b, se=se, n=n)
    print(nm, "mag-controlled slope", b, se, n, flush=True)
permagP = per_mag_slopes(cellsP); permagP.to_csv(f"{OUT}/slopes_per_mag_primary.csv", index=False)
print(permagP.to_string(index=False), flush=True)
# per-z-row slopes vs mag (median logr vs median mag)
zrows = []
for zb, sub in cellsP.groupby("z_bin"):
    sub = sub[(~sub.low_n)]
    x = sub.med_m.to_numpy(float); y = sub.med_logr.to_numpy(float); w = 1.0/sub.boot_se_med_logr.to_numpy(float)**2
    if len(x) < 3: continue
    sw = w.sum(); xm = (w*x).sum()/sw; ym = (w*y).sum()/sw; sxx = float((w*(x-xm)**2).sum())
    sl = float((w*(x-xm)*(y-ym)).sum()/sxx) if sxx>0 else np.nan
    zrows.append(dict(z_bin=int(zb), n_cells=len(x), slope_vs_mag=sl, slope_se=float(np.sqrt(1/sxx)) if sxx>0 else np.nan))
zrows = pd.DataFrame(zrows); zrows.to_csv(f"{OUT}/slopes_per_z_primary.csv", index=False)

# C1 permuted z within mag bins; C2 permuted r50 within mag bins (200 each)
mbP = magbin_of(SP.m_f158.to_numpy(float))
def permuted_slopes(mode, nperm=200):
    rngp = np.random.RandomState(SEED)
    vals = []
    base = SP.copy()
    for _ in range(nperm):
        d = base.copy()
        col = "z_phot"; src = SP.z_phot.to_numpy(float) if mode=="z" else SP.r50_f158.to_numpy(float)
        newv = src.copy()
        for b in range(5):
            ix = np.where(mbP == b)[0]
            newv[ix] = rngp.permutation(src[ix])
        if mode == "z": d["z_phot"] = newv
        else: d["r50_f158"] = newv; d = prepare(d)
        vals.append(fixed_effect_slope(d)[0])
    return np.array(vals)
for mode, key in [("z","C1"), ("r","C2")]:
    v = permuted_slopes(mode)
    slopes[key] = dict(slope_mean=float(np.nanmean(v)), slope_sd=float(np.nanstd(v, ddof=1)), nperm=len(v),
                       frac_abs_ge_real=float(np.mean(np.abs(v) >= abs(slopes["P_primary"]["slope"]))))
    np.save(f"{OUT}/control_{key}_slopes.npy", v)
    print(key, slopes[key], flush=True)

# C4 splits: single_visit, ncol 3 vs 4 (Tier P)
for nm, m in [("P_single", SP.single_visit.astype(bool)), ("P_multi", ~SP.single_visit.astype(bool)),
              ("P_ncol3", SP.ncol == 3), ("P_ncol4", SP.ncol == 4)]:
    dd = SP[m.to_numpy()]; b, se, n = fixed_effect_slope(dd); slopes[nm] = dict(slope=b, se=se, n=n)
# C5 bin-edge exclusions
zmin_edge = np.minimum.reduce([np.abs(SP.z_phot.to_numpy(float)-e) for e in (0.15,0.25,0.35)])
mmin_edge = np.minimum.reduce([np.abs(SP.m_f158.to_numpy(float)-e) for e in (20.,21.,22.,23.)])
for nm, keep in [("C5_zedge_excl", zmin_edge > 0.02), ("C5_magedge_excl", mmin_edge > 0.05)]:
    dd = SP[keep]; b, se, n = fixed_effect_slope(dd); slopes[nm] = dict(slope=b, se=se, n=n)

# C3: validation train/test
def nmad(v):
    v = np.asarray(v, float); med = np.median(v); return float(med), float(1.4826*np.median(np.abs(v-med)))
val_rows = []
testA = beta = Acal = np.nan
for split, fn in [("train", "work/muse_photoz/validation_train_photoz.csv"), ("test", "work/muse_photoz/validation_test_photoz.csv")]:
    V = pd.read_csv(fn)
    dz = V.z_phot.to_numpy(float) - V.z_spec.to_numpy(float)
    bias, nm = nmad(dz)
    beta_v = float(np.polyfit(V.z_spec, V.z_phot, 1)[0]); A_v = float(np.polyfit(V.z_phot, V.z_spec, 1)[0])
    corr = float(np.corrcoef(V.z_spec, V.z_phot)[0,1])
    if split == "test": beta, Acal, testA = beta_v, A_v, (bias, nm, corr)
    val_rows.append(dict(split=split, n=len(V), bias=bias, nmad=nm, corr=corr,
                         slope_zphot_on_zspec=beta_v, slope_zspec_on_zphot=A_v,
                         catfrac=float(np.mean(np.abs(dz)/(1+V.z_spec.to_numpy(float)) > 0.15))))
    for zsrc in ["z_spec", "z_phot"]:
        zbv = (V[zsrc].to_numpy(float) >= 0.25).astype(int); mbv = (V.m_f158.to_numpy(float) > 21).astype(int)
        for a in (0,1):
            for b_ in (0,1):
                sel = (zbv==a)&(mbv==b_)
                if sel.sum():
                    val_rows.append(dict(split=f"{split}_{zsrc}", n=int(sel.sum()), zbin=a, magbin_gt21=b_,
                                         med_r50=float(np.median(V.r50_f158.to_numpy(float)[sel])),
                                         med_logr=float(np.median(np.log10(V.r50_f158.to_numpy(float)[sel])))))
val = pd.DataFrame(val_rows); val.to_csv(f"{OUT}/validation_splits.csv", index=False); print(val.to_string(index=False), flush=True)
# migration matrix on test (and train for record): rows z_spec bin, cols z_phot bin
mig = {}
for split, fn in [("train", "work/muse_photoz/validation_train_photoz.csv"), ("test", "work/muse_photoz/validation_test_photoz.csv")]:
    V = pd.read_csv(fn)
    M = np.zeros((4,4), int)
    for _, r in V.iterrows(): M[zbin(np.array([r.z_spec]))[0], zbin(np.array([r.z_phot]))[0]] += 1
    mig[split] = M
    pd.DataFrame(M).to_csv(f"{OUT}/migration_{split}.csv", index=False)
    print(split, "migration rows=z_spec bins cols=z_phot bins\n", M, flush=True)
Mt = mig["test"]; rowfrac = Mt/np.where(Mt.sum(axis=1, keepdims=True)==0, np.nan, Mt.sum(axis=1, keepdims=True))
pd.DataFrame(rowfrac, columns=[f"zphot{c}" for c in range(4)], index=[f"zspec{r}" for r in range(4)]).to_csv(f"{OUT}/migration_test_rowfrac.csv")

# de-attenuated (illustrative only, frozen)
bP, seP, nP = slopes["P_primary"]["slope"], slopes["P_primary"]["se"], slopes["P_primary"]["n"]
summary = dict(tiers={k: int(v.sum()) for k,v in tiers.items()}, merged_groups=groups,
               slopes={k: {kk: (float(vv) if isinstance(vv,(int,float,np.floating)) else vv) for kk,vv in v.items()} for k,v in slopes.items()},
               test_photoz=dict(bias=float(testA[0]), nmad=float(testA[1]), corr=float(testA[2]), beta_slope_zphot_on_zspec=float(beta), A_slope_zspec_on_zphot=float(Acal)),
               deattenuated_illustrative=dict(slope=float(bP/Acal) if Acal else np.nan, se=float(seP/abs(Acal)) if Acal else np.nan,
                                              note="b_obs/A from 61 held-out DESI only; illustrative, NOT headline"))
with open(f"{OUT}/summary.json","w") as f: json.dump(summary, f, indent=1, default=str)
print(json.dumps(summary, indent=1, default=str), flush=True)

# Pixel subset (frozen section 8): per original cell n>=20, centre-closest + edge-closest
rows = []
for zb in range(4):
    for mb in range(5):
        sub = dP[(dP.zb==zb)&(dP.mb==mb)]
        if len(sub) < 20: continue
        cz, cm = float(sub.z_phot.median()), float(sub.m_f158.median())
        dc = np.hypot((sub.z_phot.to_numpy(float)-cz)/0.225, (sub.m_f158.to_numpy(float)-cm)/2.5)
        i1 = int(np.argmin(dc)); r1 = sub.iloc[i1]
        edges = [e for e in (0.15,0.25,0.35) if ZEDGES[zb] <= e <= ZEDGES[zb+1]]
        if not edges: edges = [ZEDGES[zb], ZEDGES[zb+1]]
        de = min(np.abs(sub.z_phot.to_numpy(float)-e).min() for e in edges)
        cand = sub[np.abs(np.minimum.reduce([np.abs(sub.z_phot.to_numpy(float)-e) for e in edges]) - de) < 1e-12]
        r2 = cand.sort_values("m_f158").iloc[0]
        for role, rr in [("centre", r1), ("zedge", r2)]:
            rows.append(dict(sid=int(rr.sid), role=role, z_bin=zb, mag_bin=mb, ra=float(rr.ra), dec=float(rr.dec),
                             cell=str(rr.cell), x=float(rr.x), y=float(rr.y), z_phot=float(rr.z_phot),
                             m_f158=float(rr.m_f158), r50_f158=float(rr.r50_f158), ncol=int(rr.ncol),
                             single_visit=bool(rr.single_visit), ncov_f158=float(rr.ncov_f158)))
pix = pd.DataFrame(rows).drop_duplicates("sid", keep="first").reset_index(drop=True)
pix.to_csv(f"{OUT}/pixel_subset.csv", index=False)
print("pixel subset", len(pix), "from", len(rows), "selections", flush=True); print(pix.to_string(index=False), flush=True)
print("DONE 01")
