import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_490")
from a490_lib import (Pooled, integrate, ring_sigma, quadrant_fluxes, tangent, EDGES, AREAS,
                      load_merged_1049, RA0, DEC0)

os.makedirs("work/muse_490/results", exist_ok=True)
prim = pd.read_csv("work/muse_490/results/primary_tiles.csv", dtype={"visit": str})
perv = pd.read_csv("work/muse_490/results/pervisit_tiles.csv", dtype={"visit": str})
merged, merged_all = load_merged_1049()
bright_excl_cache = {}

def get_pooled(rows, radius=1350.0):
    rows = rows.sort_values("key").reset_index(drop=True)
    return Pooled(rows, radius=radius), rows

def variant_result(pooled, label, filt, variant=0, bg_ann=(320.0, 450.0), excl=None, centre=(0.0, 0.0)):
    prof = pooled.profile(centre[0], centre[1], variant=variant, bg_ann=bg_ann, excl=excl)
    sigma, ctrls, nctrl = ring_sigma(pooled, variant=variant, bg_ann=bg_ann, excl=excl, centre=centre)
    valid_extra = (nctrl >= 2)
    integ = integrate(prof, sigma_bin=sigma, valid_override=(prof["cov"] >= 0.6) & (prof["masked"] <= 0.7) & valid_extra)
    disk_cov_area = float(np.sum(AREAS[prof["cov"] >= 0.6]) / np.sum(AREAS)) if prof else 0.0
    return dict(label=label, filt=filt, variant=variant, bg_lo=bg_ann[0], bg_hi=bg_ann[1],
                bg=prof["bg"], cov_ann=prof["cov_ann"], Fexc=integ["Fexc"], sigma_Fexc=integ["sigma"],
                sig=(integ["Fexc"] / integ["sigma"] if integ["sigma"] and np.isfinite(integ["sigma"]) else np.nan),
                Rvalid=integ["Rvalid"], nvalid=integ["nvalid"], disk_cov06=disk_cov_area), prof, sigma, ctrls

variant_rows = []
profiles_out = {}

print("=== PRIMARY F158 ===", flush=True)
p158_rows = prim[prim.filt == "f158"]
P158, p158_rows = get_pooled(p158_rows, radius=1350.0)
print("pooled superpixels", P158.n, "tiles", len(p158_rows), flush=True)
base, prof_base, sig_base, ctrls_base = variant_result(P158, "f158_primary_base", "f158", variant=0)
variant_rows.append(base); profiles_out["f158_base"] = (prof_base, sig_base)
print(base, flush=True)
excl60 = P158.bright_excl_mask(merged_all)
for lab, var, bg, ex in [
    ("f158_mask_small0.6", 1, (320., 450.), None),
    ("f158_mask_large1.5", 2, (320., 450.), None),
    ("f158_mask_bright2x", 3, (320., 450.), None),
    ("f158_bg320-600", 0, (320., 600.), None),
    ("f158_bg400-600", 0, (400., 600.), None),
    ("f158_bg450-650", 0, (450., 650.), None),
]:
    r, p, s, _ = variant_result(P158, lab, "f158", variant=var, bg_ann=bg, excl=ex)
    variant_rows.append(r); profiles_out[lab] = (p, s)
    print(r["label"], "F=%.4g sig=%.3f bg=%.1f" % (r["Fexc"], r["sig"], r["bg"]), flush=True)

# bright_excl60 all-bin integral (RULES amendment A1): coverage validity cut would truncate
# the integral at 15 arcsec; the comparable variant integral is over all nine bins.
def all_bin_integral(p):
    mk = np.where(np.isfinite(p["masked"]), p["masked"], 0.0)
    corr = 1.0 / np.maximum(1.0 - mk, 0.05)
    ex = np.where(np.isfinite(p["excess"]), p["excess"], 0.0)
    return float(np.sum(ex * AREAS * corr))
prof_ex = P158.profile(0.0, 0.0, variant=0, bg_ann=(320., 450.), excl=excl60)
sig_ex_perbin, _, _ = ring_sigma(P158, variant=0, bg_ann=(320., 450.), excl=excl60)
F_ex = all_bin_integral(prof_ex)
ring_Fs = []
for k in range(8):
    ang = np.radians(45 * k)
    pk = P158.profile(360.0 * np.sin(ang), 360.0 * np.cos(ang), variant=0, bg_ann=(320., 450.), excl=excl60)
    ring_Fs.append(all_bin_integral(pk) if pk is not None else np.nan)
sig_ex = float(np.nanstd(ring_Fs, ddof=1)) if np.isfinite(ring_Fs).sum() >= 2 else np.nan
r_ex = dict(label="f158_bright_excl60", filt="f158", variant=0, bg_lo=320.0, bg_hi=450.0,
            bg=prof_ex["bg"], cov_ann=prof_ex["cov_ann"], Fexc=F_ex, sigma_Fexc=sig_ex,
            sig=(F_ex / sig_ex if sig_ex and np.isfinite(sig_ex) else np.nan),
            Rvalid=290.0, nvalid=int(np.isfinite(prof_ex["sb"]).sum()),
            disk_cov06=float(np.sum(AREAS[prof_ex["cov"] >= 0.6]) / np.sum(AREAS)))
variant_rows.append(r_ex); profiles_out["f158_bright_excl60"] = (prof_ex, sig_ex_perbin)
print("f158_bright_excl60 (all-bin, A1) F=%.4g sig=%.3f ringFs=%s" % (F_ex, r_ex["sig"], ["%.3g" % x for x in ring_Fs]), flush=True)

print("=== PRIMARY F062 ===", flush=True)
p062_rows = prim[prim.filt == "f062"]
P062, p062_rows = get_pooled(p062_rows, radius=1350.0)
print("pooled superpixels", P062.n, "tiles", len(p062_rows), flush=True)
for lab, var in [("f062_primary_base", 0), ("f062_mask_large1.5", 2)]:
    r, p, s, _ = variant_result(P062, lab, "f062", variant=var)
    variant_rows.append(r); profiles_out[lab] = (p, s)
    print(r["label"], "F=%.4g sig=%.3f bg=%.1f" % (r["Fexc"], r["sig"], r["bg"]), flush=True)

# profiles csv
prows = []
for lab, (p, s) in profiles_out.items():
    for i in range(len(EDGES) - 1):
        prows.append(dict(variant=lab, bin=i, r_in=float(EDGES[i]), r_out=float(EDGES[i+1]),
                          sb=float(p["sb"][i]), bg=float(p["bg"]), excess=float(p["excess"][i]),
                          sigma_bin=float(s[i]) if np.isfinite(s[i]) else np.nan,
                          cov=float(p["cov"][i]), masked_frac=float(p["masked"][i])))
pd.DataFrame(prows).to_csv("work/muse_490/results/profiles.csv", index=False)

# T2 quadrants/sectors (baseline F158)
qrows = []
for which in ("q4", "s8"):
    fl = quadrant_fluxes(prof_base, which=which)
    tot_pos = sum(max(t, 0) for t, f in fl)
    for qi, (t, f) in enumerate(fl):
        qrows.append(dict(which=which, sector=qi, flux=t, valid_frac=f,
                          share_positive=(t / tot_pos if tot_pos > 0 else np.nan)))
pd.DataFrame(qrows).to_csv("work/muse_490/results/quadrants.csv", index=False)
print(pd.DataFrame(qrows).to_string(index=False), flush=True)

# T1 many offsets (primary F158 baseline)
print("=== T1 OFFSETS ===", flush=True)
F490 = base["Fexc"]; S490 = base["sigma_Fexc"]
off_rows = []
centres = []
for R in (650.0, 800.0):
    for k in range(12):
        ang = np.radians(30 * k); centres.append((R, 30 * k, R * np.sin(ang), R * np.cos(ang)))
for k in range(24):
    ang = np.radians(15 * k); centres.append((720.0, 15 * k, 720.0 * np.sin(ang), 720.0 * np.cos(ang)))
# original 8 ring controls at 360, for reference
for k in range(8):
    ang = np.radians(45 * k); centres.append((360.0, 45 * k, 360.0 * np.sin(ang), 360.0 * np.cos(ang)))
for (R, pa, cx, cy) in centres:
    p = P158.profile(cx, cy, variant=0, bg_ann=(320., 450.))
    if p is None:
        continue
    integ = integrate(p)
    disk_cov = float(np.sum(AREAS[p["cov"] >= 0.6]) / np.sum(AREAS))
    corr_all = 1.0 / np.maximum(1.0 - np.where(np.isfinite(p["masked"]), p["masked"], 0.0), 0.05)
    F_all = float(np.nansum(np.where(np.isfinite(p["excess"]), p["excess"], 0.0) * AREAS * corr_all))
    off_rows.append(dict(R=float(R), pa=float(pa), cx=float(cx), cy=float(cy), Fexc=integ["Fexc"],
                         Fexc_all290=F_all, Rvalid=integ["Rvalid"], nvalid=integ["nvalid"], disk_cov06=disk_cov,
                         cov_ann=p["cov_ann"], bg=p["bg"]))
OFF = pd.DataFrame(off_rows)
OFF.to_csv("work/muse_490/results/offsets.csv", index=False)
far = OFF[OFF.R >= 650]
valid_far = far[(far.disk_cov06 >= 0.6) & np.isfinite(far.Fexc)]
t1 = dict(n_far_total=len(far), n_far_valid=len(valid_far),
          n_ge_F490=int((valid_far.Fexc >= F490).sum()),
          n_ge_6sig=int((valid_far.Fexc >= 6 * S490).sum()),
          n_ge_3sig=int((valid_far.Fexc >= 3 * S490).sum()),
          frac_ge_F490=float((valid_far.Fexc >= F490).mean()) if len(valid_far) else np.nan,
          pct_rank=float((valid_far.Fexc < F490).mean() * 100) if len(valid_far) else np.nan,
          median_F=float(valid_far.Fexc.median()) if len(valid_far) else np.nan,
          p95_F=float(valid_far.Fexc.quantile(0.95)) if len(valid_far) else np.nan,
          max_F=float(valid_far.Fexc.max()) if len(valid_far) else np.nan)
print("T1", t1, flush=True)
ring = OFF[OFF.R == 360.0]
print("ring360 Fexc:", ring.Fexc.values, flush=True)

# T5a per-visit
print("=== T5 PER-VISIT ===", flush=True)
visit_rows = []
visit_profiles = {}
for filt in ("f158", "f062"):
    toks = sorted(perv[perv.filt == filt].visit.unique())
    for tok in toks:
        rows = perv[(perv.filt == filt) & (perv.visit == tok)]
        try:
            Pv, rows2 = get_pooled(rows, radius=1000.0)
        except Exception as e:
            print("pervisit pooled fail", filt, tok, type(e).__name__, flush=True); continue
        lab = f"{filt}_visit_{tok}"
        r, p, s, _ = variant_result(Pv, lab, filt, variant=0)
        r["ntile"] = len(rows2); r["pooled_n"] = Pv.n
        variant_rows.append(r)
        profiles_out[lab] = (p, s)
        visit_profiles[(filt, str(tok))] = (p, r)
        print(lab, "tiles", len(rows2), "F=%.4g sig=%.3f Rvalid=%.0f diskcov=%.2f bg=%.1f" %
              (r["Fexc"], r["sig"], r["Rvalid"], r["disk_cov06"], r["bg"]), flush=True)
        # inadequate if disk_cov06 < 0.7 (frozen adequate definition uses valid-bin area>=70%)
        r["adequate"] = bool(r["disk_cov06"] >= 0.70 and r["nvalid"] >= 7)
# epoch-pooled F158 (mean of token Fexc within epoch prefix)
epoch_rows = []
for filt in ("f158", "f062"):
    for prefix in ("0100100", "0200200"):
        Fs = [r["Fexc"] for (f2, tok), (p, r) in visit_profiles.items()
              if f2 == filt and tok.startswith(prefix) and np.isfinite(r["Fexc"])]
        if Fs:
            epoch_rows.append(dict(filt=filt, epoch=prefix, n_tokens=len(Fs), mean_Fexc=float(np.mean(Fs)), Fs=";".join("%.4g" % x for x in Fs)))
print(epoch_rows, flush=True)

# rewrite profiles.csv including per-visit profiles
prows = []
for lab, (p, s) in profiles_out.items():
    if p is None:
        continue
    for i in range(len(EDGES) - 1):
        prows.append(dict(variant=lab, bin=i, r_in=float(EDGES[i]), r_out=float(EDGES[i+1]),
                          sb=float(p["sb"][i]), bg=float(p["bg"]), excess=float(p["excess"][i]),
                          sigma_bin=float(s[i]) if np.isfinite(s[i]) else np.nan,
                          cov=float(p["cov"][i]), masked_frac=float(p["masked"][i])))
pd.DataFrame(prows).to_csv("work/muse_490/results/profiles.csv", index=False)

pd.DataFrame(variant_rows).to_csv("work/muse_490/results/variant_table.csv", index=False)

# T5b per-tile decomposition (primary mosaics)
def per_tile(P, rows, filt):
    out = []
    X, Y = P.X, P.Y
    r490 = np.hypot(X, Y)
    fin = P.fin; sb = P.sb[0]
    use = (fin >= 0.5) & (fin > 0) & np.isfinite(sb)
    for ti, (_, t) in enumerate(rows.iterrows()):
        m = (P.tid == ti)
        mi = m & (r490 < 290) & use
        ma = m & (r490 >= 320) & (r490 < 450) & use
        out.append(dict(filt=filt, tile_idx=ti, key=t.key, cell=t.get("cell", ""), visit=str(t.get("visit", "")),
                        n_inner=int(mi.sum()), n_ann=int(ma.sum()),
                        med_inner=float(np.median(sb[mi])) if mi.any() else np.nan,
                        med_ann=float(np.median(sb[ma])) if ma.any() else np.nan,
                        mean_inner=float(np.average(sb[mi], weights=(fin - P.mask[0])[mi])) if mi.any() else np.nan,
                        mean_ann=float(np.average(sb[ma], weights=(fin - P.mask[0])[ma])) if ma.any() else np.nan,
                        ra_c=float(t.ra_c), dec_c=float(t.dec_c)))
    return out

pt = per_tile(P158, p158_rows, "f158") + per_tile(P062, p062_rows, "f062")
PT = pd.DataFrame(pt); PT["excess_med"] = PT.med_inner - PT.med_ann; PT["excess_mean"] = PT.mean_inner - PT.mean_ann
PT.to_csv("work/muse_490/results/per_tile.csv", index=False)
print(PT.sort_values("excess_mean", ascending=False).head(12).to_string(index=False), flush=True)

# T6 colour
def get_var(lab):
    for r in variant_rows:
        if r["label"] == lab:
            return r
    return None
c158 = get_var("f158_primary_base"); c62 = get_var("f062_primary_base")
c158L = get_var("f158_mask_large1.5"); c62L = get_var("f062_mask_large1.5")
def colour(a, b):  # a=F062, b=F158
    if a["Fexc"] > 0 and b["Fexc"] > 0:
        C = -2.5 * np.log10(a["Fexc"] / b["Fexc"])
        sC = (2.5 / np.log(10)) * np.sqrt((a["sigma_Fexc"]/a["Fexc"])**2 + (b["sigma_Fexc"]/b["Fexc"])**2)
    else:
        C, sC = np.nan, np.nan
    return float(C), float(sC)
C_base, sC_base = colour(c62, c158)
C_large, sC_large = colour(c62L, c158L)
print("COLOUR base C=%.3f +- %.3f ; large C=%.3f +- %.3f" % (C_base, sC_base, C_large, sC_large), flush=True)

# T7 profile fits (baseline F158 excess bins, sigma from ring)
y = prof_base["excess"].copy(); sb_sig = sig_base.copy()
rmid = 0.5 * (EDGES[1:] + EDGES[:-1])
vb = np.isfinite(y) & np.isfinite(sb_sig) & (sb_sig > 0)
w = 1.0 / sb_sig[vb] ** 2; yv = y[vb]; rv = rmid[vb]
def fit_model(x):
    # A>=0 weighted LS for y = A*x
    den = np.sum(w * x * x)
    A = float(np.sum(w * x * yv) / den) if den > 0 else 0.0
    A = max(A, 0.0)
    chi2 = float(np.sum(w * (yv - A * x) ** 2))
    return A, chi2
A_flat, chi_flat = fit_model(np.ones_like(rv))
best_h, best_A, best_chi = None, None, np.inf
for h in np.concatenate([np.arange(10, 401, 5.0)]):
    Ah, ch = fit_model(np.exp(-rv / h))
    if ch < best_chi:
        best_h, best_A, best_chi = float(h), Ah, ch
dchi2 = chi_flat - best_chi
dBIC = dchi2 - np.log(len(yv))
inner = float(np.mean(y[rmid < 50])); outer = float(np.mean(y[rmid > 180]))
ratio_io = inner / outer if outer != 0 else np.nan
print("PROFILE flat A=%.1f chi2=%.2f | exp h=%.0f A=%.1f chi2=%.2f dChi2=%.2f dBIC=%.2f inner=%.1f outer=%.1f ratio=%.2f nbins=%d" %
      (A_flat, chi_flat, best_h, best_A, best_chi, dchi2, dBIC, inner, outer, ratio_io, len(yv)), flush=True)

# T8 detector coordinates (primary F158)
print("=== T8 DETECTOR ===", flush=True)
det_rows = []
sb0 = P158.sb[0]; fin0 = P158.fin; mk0 = P158.mask[0]
use0 = (fin0 >= 0.5) & (fin0 > 0) & (mk0 <= 0.9 * fin0) & (mk0 < fin0)
stack_sum = np.zeros((5, 5)); stack_w = np.zeros((5, 5))
inner_det_sum = np.zeros((5, 5)); inner_det_w = np.zeros((5, 5)); inner_det_n = np.zeros((5, 5))
r490 = np.hypot(P158.X, P158.Y)
by_bin_tb = np.minimum(P158.sx // 100, 4); by_bin_lr = np.minimum(P158.sy // 100, 4)
for ti in range(len(p158_rows)):
    m = (P158.tid == ti) & use0
    if m.sum() < 100:
        continue
    med = float(np.median(sb0[m]))
    resid = sb0[m] - med
    bx = by_bin_tb[m]; byy = by_bin_lr[m]
    for i in range(5):
        for j in range(5):
            mm = (bx == i) & (byy == j)
            if mm.any():
                stack_sum[i, j] += float(np.sum(resid[mm])); stack_w[i, j] += float(mm.sum())
    mi = m & (r490 < 290)
    if mi.any():
        resid_i = sb0[mi] - base["bg"]
        bx = by_bin_tb[mi]; byy = by_bin_lr[mi]
        for i in range(5):
            for j in range(5):
                mm = (bx == i) & (byy == j)
                if mm.any():
                    inner_det_sum[i, j] += float(np.sum(resid_i[mm])); inner_det_w[i, j] += float(mm.sum()); inner_det_n[i, j] += float(mm.sum())
stack = np.where(stack_w > 0, stack_sum / np.maximum(stack_w, 1), np.nan)
inner_det = np.where(inner_det_w > 0, inner_det_sum / np.maximum(inner_det_w, 1), np.nan)
flat_stack = float(np.nanmean(stack))
chi_stack = float(np.nansum(((stack - flat_stack) ** 2) * stack_w / np.nanmedian(stack_w)))  # descriptive only; scale set below via bootstrap-free scatter
# top detector quintile share of inner excess flux: rank detector bins by inner mean, top 5 of 25 bins
vals = []
for i in range(5):
    for j in range(5):
        vals.append((i, j, inner_det[i, j], inner_det_sum[i, j], inner_det_n[i, j]))
vals_sorted = sorted([v for v in vals if np.isfinite(v[2])], key=lambda v: -v[3])
top5_flux = sum(v[3] for v in vals_sorted[:5]); tot_flux = sum(v[3] for v in vals)
top5_area_frac = sum(v[4] for v in vals_sorted[:5]) / max(sum(v[4] for v in vals), 1)
mfin = np.isfinite(stack) & np.isfinite(inner_det)
corr_det = float(np.corrcoef(stack[mfin], inner_det[mfin])[0, 1]) if mfin.sum() > 3 else np.nan
print("stack min/max/contrast:", float(np.nanmin(stack)), float(np.nanmax(stack)), float(np.nanmax(stack) - np.nanmin(stack)), flush=True)
print("inner top5 flux share=%.3f area frac=%.3f corr(stack,inner)=%.3f" % (top5_flux / tot_flux if tot_flux else np.nan, top5_area_frac, corr_det), flush=True)
for i in range(5):
    det_rows.append(dict(bin_x=i, stack_row=";".join("%.1f" % v for v in stack[i]), inner_row=";".join("%.1f" % v for v in inner_det[i])))
pd.DataFrame(det_rows).to_csv("work/muse_490/results/detector.csv", index=False)

# T9 bright sources catalogue
dra = (merged_all.ra.values - RA0 + 180) % 360 - 180
dist_all = np.hypot(dra * np.cos(np.radians(DEC0)), merged_all.dec.values - DEC0) * 3600.0
pa_all = (np.degrees(np.arctan2(dra * np.cos(np.radians(DEC0)), merged_all.dec.values - DEC0)) + 360) % 360
selb = (dist_all < 600) & (merged_all.m158.values < 19) & (merged_all.fl158.values > 0)
B = merged_all[selb].copy()
B["dist_arcsec"] = dist_all[selb]; B["pa_deg"] = pa_all[selb]
B = B.sort_values("dist_arcsec")
B[["ra", "dec", "m158", "fl158", "dist_arcsec", "pa_deg"]].to_csv("work/muse_490/results/bright_sources.csv", index=False)
print(B[["ra", "dec", "m158", "fl158", "dist_arcsec", "pa_deg"]].head(20).to_string(index=False), flush=True)
bright17 = B[B.m158 < 17]
nearest17 = float(bright17.dist_arcsec.min()) if len(bright17) else np.nan

# quadrant summary values
q4 = [r for r in qrows if r["which"] == "q4"]
nqpos = sum(1 for r in q4 if r["flux"] > 0 and r["valid_frac"] >= 0.5)

# ---------- VERDICT (frozen RULES) ----------
def find(lab):
    return get_var(lab)
major_labels = ["f158_mask_small0.6", "f158_mask_large1.5", "f158_mask_bright2x", "f158_bright_excl60",
                "f158_bg320-600", "f158_bg400-600", "f158_bg450-650"]
major = [find(l) for l in major_labels]
n_major_le0 = sum(1 for r in major if r is not None and not (r["Fexc"] > 0))
n_major_lt25 = sum(1 for r in major if r is not None and not (r["sig"] > 2.5))
colour_pass = bool(np.isfinite(C_base) and C_base >= 0.2)
colour_fail = bool(np.isfinite(C_base) and C_base < 0.2)
prof_pass = bool(dBIC > 6 and best_h < 150 and ratio_io > 2.0)
prof_fail = bool(dBIC < -6 or best_h >= 250 or ratio_io < 1.5)
adequate_f158_visits = [r for r in variant_rows if r["label"].startswith("f158_visit_") and r.get("adequate")]
visit_ok = bool(len(adequate_f158_visits) >= 2 and all(r["Fexc"] > 0 and r["sig"] > 2.0 for r in adequate_f158_visits))
visit_le0 = bool(any(r["Fexc"] <= 0 for r in adequate_f158_visits))
t1_frac = t1["frac_ge_F490"] if np.isfinite(t1["frac_ge_F490"]) else np.nan
confirmed = bool(base["sig"] > 3 and n_major_le0 == 0 and n_major_lt25 == 0 and visit_ok and
                 np.isfinite(t1_frac) and t1_frac < 0.025 and colour_pass and prof_pass and nqpos >= 3)
systematic = bool(n_major_le0 >= 1 or n_major_lt25 >= 2 or visit_le0 or colour_fail or prof_fail or
                  (np.isfinite(t1_frac) and t1_frac >= 0.10))
verdict = "CONFIRMED" if confirmed else ("SYSTEMATIC" if systematic else "INDETERMINATE")
summary = dict(
    base_Fexc=base["Fexc"], base_sigma=base["sigma_Fexc"], base_sig=base["sig"], base_bg=base["bg"],
    base_Rvalid=base["Rvalid"], base_nvalid=base["nvalid"],
    major={r["label"]: dict(Fexc=r["Fexc"], sig=r["sig"]) for r in major if r},
    n_major_le0=int(n_major_le0), n_major_lt25=int(n_major_lt25),
    colour_base=C_base, colour_base_err=sC_base, colour_large=C_large, colour_large_err=sC_large,
    F062_base=c62["Fexc"], F062_sig=c62["sig"], F158_base=c158["Fexc"], F158_sig=c158["sig"],
    colour_pass=colour_pass, colour_fail=colour_fail,
    profile=dict(h_best=best_h, A_exp=best_A, chi_flat=chi_flat, chi_exp=best_chi, dChi2=dchi2, dBIC=dBIC,
                 inner=inner, outer=outer, ratio_io=ratio_io, prof_pass=prof_pass, prof_fail=prof_fail),
    t1=t1, t1_frac_ge_F490=t1_frac,
    visits=[dict(label=r["label"], Fexc=r["Fexc"], sig=r["sig"], Rvalid=r["Rvalid"], disk_cov06=r["disk_cov06"],
                 adequate=bool(r.get("adequate")), ntile=int(r.get("ntile", 0))) for r in variant_rows if "_visit_" in r["label"]],
    visit_ok=visit_ok, visit_le0=visit_le0, n_adequate_f158=len(adequate_f158_visits),
    epoch=epoch_rows,
    quadrants=q4, nqpos=int(nqpos),
    detector=dict(stack_min=float(np.nanmin(stack)), stack_max=float(np.nanmax(stack)),
                  stack_contrast=float(np.nanmax(stack) - np.nanmin(stack)),
                  inner_top5_flux_share=float(top5_flux / tot_flux) if tot_flux else np.nan,
                  inner_top5_area_frac=float(top5_area_frac), corr_stack_inner=corr_det),
    nearest_m17_arcsec=nearest17,
    verdict=verdict, confirmed=confirmed, systematic=systematic,
)
with open("work/muse_490/results/summary.json", "w") as f:
    json.dump(summary, f, indent=1, default=str)
print(json.dumps(summary, indent=1, default=str)[:6000], flush=True)
print("VERDICT:", verdict, flush=True)
