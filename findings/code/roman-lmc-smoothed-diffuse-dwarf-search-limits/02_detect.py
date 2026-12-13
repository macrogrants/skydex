import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Frozen detection (RULES.md): real + K1 inverted + K2 rot180 on every
included muse_snr tile, Tier-1 classification of every deduped S/N>=6
survivor. Per-tile parts in work/muse_lmcsmooth/parts/, resumable."""
import sys, time
sys.path.insert(0, "code/muse_lmcsmooth")
import numpy as np, pandas as pd
from scipy import ndimage
from lmclib import (build_tile, detect, dedup, ring_means_window, near_sources,
                    sector_gradient, effective_radius, BIN_AS, SIGMAS, TH, loadgate)

OUT = "work/muse_lmcsmooth"
os.makedirs(f"{OUT}/parts", exist_ok=True)
if loadgate() >= 35:
    print("LOAD GATE >=35, aborting", loadgate()); sys.exit(2)
inv = pd.read_csv(f"{OUT}/tiles_inventory.csv")
inc = inv[inv.included].sort_values("cell").reset_index(drop=True)
print(f"included tiles {len(inc)} load1 {loadgate():.2f}", flush=True)

for ti, row in inc.iterrows():
    cell = row.cell
    p_surv = f"{OUT}/parts/survivors_{cell}.csv"
    p_cnt = f"{OUT}/parts/counts_{cell}.csv"
    p_stat = f"{OUT}/parts/tilestat_{cell}.csv"
    if os.path.exists(p_surv) and os.path.exists(p_cnt) and os.path.exists(p_stat):
        continue
    if loadgate() >= 40:
        print("LOAD >=40 mid-run, stopping at", cell, flush=True); break
    t0 = time.time()
    try:
        T = build_tile(row.tile_file)
        meta = T["meta"]; w = T["w"]; resid = T["resid"]; resid_nan = T["resid_nan"]
        counts = []
        kernels_real = None; peaks_real = None
        modes = {"real": (resid, w),
                 "invert": (-resid, w),
                 "rot180": (np.rot90(resid, 2).copy(), np.rot90(w, 2).copy())}
        for mode, (r_, w_) in modes.items():
            kernels, peaks = detect(r_, w_)
            for sig in SIGMAS:
                for t in TH:
                    counts.append(dict(cell=cell, mode=mode, kernel=str(sig), thresh=t,
                                       n=int(sum(1 for p in peaks if p["sigma"] == sig and p["sn"] >= t))))
            for t in TH:
                counts.append(dict(cell=cell, mode=mode, kernel="dedup", thresh=t, n=len(dedup(peaks, t))))
            if mode == "real":
                kernels_real, peaks_real = kernels, peaks
        # connected S/N>=3 components (sigma=3 kernel)
        sn3map = kernels_real[3.0]["sn"]
        lab, nlab = ndimage.label(sn3map >= 3.0)
        bsizes = np.bincount(lab.ravel()) if nlab else np.array([0])
        surv = dedup(peaks_real, 6.0)
        rows = []
        for p in surv:
            x, y = p["x"], p["y"]; xi, yi = int(round(x)), int(round(y))
            ra, dec = T["wcs"].pixel_to_world_values(x * 20 + 10, y * 20 + 10)
            ra = float(np.atleast_1d(ra)[0]); dec = float(np.atleast_1d(dec)[0])
            edge_ok = (x >= 15) and (y >= 15) and (x < 250 - 15) and (y < 250 - 15)
            # D5 edge is >=15 arcsec from edge = 13.6 bins; use bins>=14 in seeds:
            edge_ok = bool(x >= 14 and y >= 14 and x < 250 - 14 and y < 250 - 14)
            w3 = float(kernels_real[3.0]["den"][yi, xi])
            s15 = float(kernels_real[1.5]["sn"][yi, xi]); s3 = float(kernels_real[3.0]["sn"][yi, xi]); s6 = float(kernels_real[6.0]["sn"][yi, xi])
            rings = ring_means_window(resid_nan, x, y)
            li = lab[yi, xi]
            conn_r = float(np.sqrt(bsizes[li] * BIN_AS ** 2 / np.pi)) if li > 0 else 0.0
            near = near_sources(ra, dec, 30.0)
            near20 = [n for n in near if n[1] < 20.0]
            gt = go = np.nan
            wing = False
            if near20:
                s0 = near20[0]
                r_eff = float(effective_radius(np.array([s0[1]]))[0])
                wing_near = bool(s0[0] < r_eff + 5.0) or bool(s0[0] < 3.0)
                gt, go = sector_gradient(resid_nan, x, y, s0[2], s0[3], T["wcs"])
                wing_grad = bool(np.isfinite(gt) and np.isfinite(go) and go > 0 and gt / go > 2 and s0[0] < 20.0)
                wing = bool(wing_near or wing_grad)
            C1 = bool(max(s15, s3, s6) >= 7 and sum(v >= 5 for v in (s15, s3, s6)) >= 2 and edge_ok and w3 >= 0.5 and float(w[yi, xi]) >= 0.3)
            rec = dict(cell=cell, visit=meta["visit"], key=meta["key"], x_bin=x, y_bin=y, ra=ra, dec=dec,
                       sn_dedup=float(p["sn"]), best_kernel=float(p["sigma"]), sn15=s15, sn3=s3, sn6=s6,
                       edge_ok=edge_ok, w3=w3, w_peak=float(w[yi, xi]), conn_r3=conn_r,
                       nearest_sep=near[0][0] if near else np.nan, nearest_mag=near[0][1] if near else np.nan,
                       n_src_30as=len(near),
                       nearest20_sep=near20[0][0] if near20 else np.nan, nearest20_mag=near20[0][1] if near20 else np.nan,
                       grad_toward=gt, grad_opp=go, wing_flag=wing, C1_pass=C1, **rings)
            # Tier-1 operational classification, precedence A>H>G>D>U (RULES)
            cls = "U"
            if (not edge_ok) or rec["w_peak"] < 0.3 or w3 < 0.5 or (np.isfinite(rings["usable_frac12"]) and rings["usable_frac12"] < 0.5):
                cls = "A"
            elif wing:
                cls = "H"
            elif (np.isfinite(rings["r0_165"]) and np.isfinite(rings["r3_6"]) and rings["r3_6"] > 0
                  and rings["r0_165"] / rings["r3_6"] > 6 and near and near[0][0] < 2.2):
                cls = "G"
            elif C1 and np.isfinite(rings["r0_3"]) and np.isfinite(rings["r6_12"]) and rings["r0_3"] > rings["r6_12"] and conn_r >= 2.0:
                cls = "D"
            rec["class_tier1"] = cls
            rec["pid"] = f"{cell}__x{xi}_y{yi}"
            rows.append(rec)
        stat = dict(cell=cell, visit=meta["visit"], key=meta["key"], status="ok",
                    n_asn_members=meta["n_asn_members"], exptime=meta["exptime"], tfirst=meta["tfirst"],
                    ra_c=meta["ra_c"], dec_c=meta["dec_c"],
                    snr_valid_frac=float(T["valid"].mean()),
                    catmasked_frac_of_valid=float((T["catmask"] & T["valid"]).sum() / max(T["valid"].sum(), 1)),
                    usable_frac=float(w.mean()),
                    usable_area_deg2=float(w.sum() * BIN_AS ** 2 / 3600 ** 2),
                    gross_area_deg2=float(250 * 250 * BIN_AS ** 2 / 3600 ** 2),
                    nsrc_cat_lt20=int(T["nsrc_cat"]),
                    sigmaSN_1p5=float(kernels_real[1.5]["sigma_sn"]),
                    sigmaSN_3=float(kernels_real[3.0]["sigma_sn"]),
                    sigmaSN_6=float(kernels_real[6.0]["sigma_sn"]),
                    n_survivors=len(rows))
        def wcsv(df, path):
            df.to_csv(path + ".tmp", index=False); os.replace(path + ".tmp", path)
        wcsv(pd.DataFrame(rows), p_surv)
        wcsv(pd.DataFrame(counts), p_cnt)
        wcsv(pd.DataFrame([stat]), p_stat)
        print(f"[{ti}] {cell} nsurv={len(rows)} usable={w.mean():.3f} {time.time()-t0:.1f}s load={loadgate():.1f}", flush=True)
    except Exception as e:
        import traceback; traceback.print_exc()
        pd.DataFrame([dict(cell=cell, status=f"FAIL {type(e).__name__}: {str(e)[:200]}")]).to_csv(p_stat + ".tmp", index=False)
        os.replace(p_stat + ".tmp", p_stat)
        pd.DataFrame().to_csv(p_surv + ".tmp", index=False); os.replace(p_surv + ".tmp", p_surv)
        pd.DataFrame(columns=["cell", "mode", "kernel", "thresh", "n"]).to_csv(p_cnt + ".tmp", index=False); os.replace(p_cnt + ".tmp", p_cnt)
        print(cell, "FAIL", e, flush=True)

# aggregate
import glob as _g
def agg(pat, out):
    fs = sorted(_g.glob(pat))
    dfs = []
    for f in fs:
        try:
            d = pd.read_csv(f)
        except Exception:
            continue  # empty part (tile with 0 survivors): no rows
        if len(d.columns):
            dfs.append(d)
    df = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    df.to_csv(out, index=False)
    return df
surv = agg(f"{OUT}/parts/survivors_*.csv", f"{OUT}/survivors.csv")
cnt = agg(f"{OUT}/parts/counts_*.csv", f"{OUT}/counts.csv")
stat = agg(f"{OUT}/parts/tilestat_*.csv", f"{OUT}/tile_stats.csv")
print("AGG survivors", len(surv))
if len(surv): print(surv.groupby("class_tier1").size())
print("AGG tiles", len(stat), "ok", int((stat.get("status") == "ok").sum()) if "status" in stat else "?")
if len(cnt):
    print(cnt.groupby(["mode", "kernel", "thresh"])["n"].sum().unstack(0).to_string())
