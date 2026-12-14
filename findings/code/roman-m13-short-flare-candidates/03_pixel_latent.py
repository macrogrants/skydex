#!/usr/bin/env python
"""Pixel PSF-growth vetting (capped 24) + latent test for real StageB passers (RULES sec.5)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, glob, json
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "flare"))
sys.path.insert(0, os.path.join(ROOT, "code", "m13"))
import pix as PIX
from common import read_remote_parquet_columns, load_sizes, cat_key
RES = os.path.join(ROOT, "work", "muse_m13flare", "results")
FIGS = os.path.join(ROOT, "work", "muse_m13flare", "figs")
os.makedirs(FIGS, exist_ok=True)
CAP = 24

def latent_check(det, cand_jmin, X, Y, k, inf, sizes, excess):
    out = dict(lat_status="", lat_est_frac=np.nan, lat_back1_flux=np.nan, lat_back1_dist=np.nan,
               lat_back2_flux=np.nan, lat_back2_dist=np.nan, lat_est_nJy=np.nan)
    try:
        est = 0.0; ok = True
        for back, idx in ((1, cand_jmin - 1), (2, cand_jmin - 2)):
            if idx < 0:
                out[f"lat_back{back}_flux"] = np.nan; ok = False; continue
            exp = str(inf.exp.values[idx]); key = cat_key(exp, det)
            d, meta, nb = read_remote_parquet_columns(key, sizes[key], ["x_psf", "y_psf", "psf_flux"])
            xs = d["x_psf"].astype(float); ys = d["y_psf"].astype(float); fs = d["psf_flux"].astype(float)
            cx, cy = float(X[k, idx]), float(Y[k, idx])
            dist = np.hypot(xs - cx, ys - cy)
            m6 = dist <= 6.0
            fmax = float(np.nanmax(fs[m6])) if m6.any() else 0.0
            out[f"lat_back{back}_flux"] = fmax; out[f"lat_back{back}_dist"] = float(np.nanmin(dist)) if len(dist) else np.nan
            est += 1.2e-4 * (fmax if back == 1 else 0.19 * fmax)
        out["lat_est_nJy"] = float(est)
        out["lat_est_frac"] = float(est / excess) if excess > 0 else np.nan
        out["lat_status"] = "ok" if ok else "not checked: predecessor outside set"
    except Exception as e:
        out["lat_status"] = "not checked: " + repr(e)[:200]
    return out

def main():
    files = sorted(glob.glob(os.path.join(RES, "*_events.csv")))
    dfs = []
    for f in files:
        try: d = pd.read_csv(f)
        except Exception: continue
        if len(d) and "mode" in d: dfs.append(d[(d["mode"] == "real") & (d["stageB"] == True)])
    cand = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    if len(cand):
        cand["maxz"] = np.maximum(cand["z_j"], cand["z_j1"])
        cand = cand.sort_values(["maxz", "det", "date", "sid"], ascending=[False, True, True, True]).reset_index(drop=True)
    cand.to_csv(os.path.join(RES, "stageB_ranked.csv"), index=False)
    print("real stageB passers:", len(cand), "cap", CAP, flush=True)
    vetted = cand.head(CAP) if len(cand) else cand
    truncated = int(max(0, len(cand) - len(vetted)))
    if not len(vetted):
        json.dump(dict(n=0, cap=CAP, truncated=truncated), open(os.path.join(RES, "pixel_summary.json"), "w"))
        pd.DataFrame().to_csv(os.path.join(RES, "pixel_check.csv"), index=False); return
    sizes = load_sizes()
    from scipy import ndimage as _ndi
    rows = []
    for (det, date), g in vetted.groupby(["det", "date"]):
        grow = [int(v) for v in g["row"].unique()]
        X, Y, ref, inf = PIX.positions("m13", det, int(date), grow)
        pos_of = {r: k for k, r in enumerate(grow)}
        rx = ref.x_psf.values; ry = ref.y_psf.values
        for _, c in g.iterrows():
            k = pos_of[int(c["row"])]
            j = int(c["j"]); j1 = int(c["j1"]); run_len = int(c["run_len"])
            ev_idx = [j] if run_len == 1 else [j, j1]
            base_j = int(c["pre_j"]) if int(c.get("pre_j", -1)) >= 0 else int(c.get("post_j", -1))
            exps = ev_idx + ([base_j] if base_j >= 0 else [])
            rec = dict(det=det, date=int(date), row=int(c["row"]), sid=int(c["sid"]), ra=float(c["ra"]), dec=float(c["dec"]),
                       run_len=run_len, j=j, j1=j1, base_j=base_j,
                       exp_j=str(c.get("exp_j", "")), exp_j1=str(c.get("exp_j1", "")),
                       exp_base=(str(inf.exp.values[base_j]) if base_j >= 0 else ""),
                       r_j=float(c["r_j"]), r_j1=float(c["r_j1"]), z_j=float(c["z_j"]), z_j1=float(c["z_j1"]),
                       fz_j=float(c.get("fz_j", np.nan)), fz_j1=float(c.get("fz_j1", np.nan)),
                       mag=float(c["mag"]), med=float(c["med"]))
            reasons = []
            try:
                data, dq, px, py, errs = PIX.fetch("m13", det, inf, exps, X, Y, half=16, nthreads=1)
                rec["fetch_errs"] = ";".join([e for e in errs if e])
                dd = data[k]; qq = dq[k]; pxk = px[k]; pyk = py[k]
                meas = [PIX.measure(dd[t], qq[t], float(pxk[t]), float(pyk[t])) for t in range(len(exps))]
                bi = len(exps) - 1 if base_j >= 0 else 0
                base = meas[bi]
                ev_fracs = []
                for ti, t in enumerate(ev_idx):
                    lab = "j" if ti == 0 else "j1"
                    rcat = float(c["r_j"] if ti == 0 else c["r_j1"])
                    m = meas[ti]
                    if not np.isfinite(m.get("f3", np.nan)) or not np.isfinite(base.get("f3", np.nan)) or base.get("f3", 0) <= 0:
                        reasons.append(lab + ":noflux"); continue
                    frac = (m["f3"] - base["f3"]) / base["f3"]; ev_fracs.append(frac)
                    rec[f"pix_frac_{lab}"] = float(frac)
                    rec[f"pix_ratio_{lab}"] = float(frac / rcat) if rcat != 0 else np.nan
                    rec[f"dq_jump_core_{lab}"] = int(m.get("n_jump_core", -1)); rec[f"dq_sat_core_{lab}"] = int(m.get("n_sat_core", -1))
                    rec["dq_jump_core_base"] = int(base.get("n_jump_core", -1)); rec["dq_sat_core_base"] = int(base.get("n_sat_core", -1))
                    _bimg = dd[bi]
                    _dy = float(pyk[ti] - pyk[bi]); _dx = float(pxk[ti] - pxk[bi])
                    _bs = _ndi.shift(np.where(np.isfinite(_bimg), _bimg, np.nanmedian(_bimg)), shift=(_dy, _dx), order=1, mode="nearest")
                    _diff = dd[ti] - _bs; _diff = _diff - np.nanmedian(_diff)
                    _S = _diff.shape[0]; _yy, _xx = np.mgrid[0:_S, 0:_S]
                    _rr = np.hypot(_xx - float(pxk[ti]), _yy - float(pyk[ti]))
                    _pos = np.where(np.isfinite(_diff), np.clip(_diff, 0, None), 0.0)
                    def Esum(rmax): return float(_pos[_rr <= rmax].sum())
                    e1, e25, e3 = Esum(1.0), Esum(2.5), Esum(3.0)
                    rec[f"peakshare_{lab}"] = float(_pos[_rr <= 2.5].max() / e25) if e25 > 0 else np.nan
                    rec[f"growth_{lab}"] = float(e3 / e1) if e1 > 0 else np.nan
                    rec[f"excess_e1_{lab}"] = e1; rec[f"excess_e3_{lab}"] = e3
                    if e25 > 0:
                        _cx = float((_pos[_rr <= 2.5] * (_xx[_rr <= 2.5] - float(pxk[ti]))).sum() / e25)
                        _cy = float((_pos[_rr <= 2.5] * (_yy[_rr <= 2.5] - float(pyk[ti]))).sum() / e25)
                        rec[f"excess_centoff_{lab}"] = float(np.hypot(_cx, _cy))
                    else: rec[f"excess_centoff_{lab}"] = np.nan
                    rec[f"diff_{lab}"] = _diff
                    if not (0.5 <= rec[f"pix_ratio_{lab}"] <= 2.0): reasons.append(lab + ":frac")
                    if not (np.isfinite(rec[f"peakshare_{lab}"]) and rec[f"peakshare_{lab}"] < 0.70): reasons.append(lab + ":peakshare")
                    if not (np.isfinite(rec[f"growth_{lab}"]) and rec[f"growth_{lab}"] >= 1.20): reasons.append(lab + ":growth")
                    if not (np.isfinite(rec[f"excess_centoff_{lab}"]) and rec[f"excess_centoff_{lab}"] < 0.5): reasons.append(lab + ":centroid")
                # P5 neighbours >=8px
                dref = np.hypot(rx - float(c["x"]), ry - float(c["y"])); dref[int(c["row"])] = 1e9
                nb = [int(v) for v in np.argsort(dref)[:3] if 8.0 <= dref[v] < 14]
                p5 = "pass"; worst = 0.0
                if nb and base_j >= 0:
                    Xn, Yn, _, _ = PIX.positions("m13", det, int(date), nb)
                    dn, dqn, pxn, pyn, _ = PIX.fetch("m13", det, inf, exps, Xn, Yn, half=8, nthreads=1)
                    for t in range(len(nb)):
                        mm = [PIX.measure(dn[t, u], dqn[t, u], float(pxn[t, u]), float(pyn[t, u])) for u in range(len(exps))]
                        if np.isfinite(mm[bi].get("f3", np.nan)) and mm[bi]["f3"] > 0:
                            for ti in range(len(ev_idx)):
                                if np.isfinite(mm[ti].get("f3", np.nan)):
                                    worst = max(worst, abs((mm[ti]["f3"] - mm[bi]["f3"]) / mm[bi]["f3"]))
                    rec["neigh_max_frac"] = float(worst)
                    if ev_fracs and worst >= 0.5 * max(ev_fracs): p5 = "fail"; reasons.append("P5")
                rec["P5"] = p5
                # stamp
                try:
                    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
                    npan = len(ev_idx) + 2
                    fig, axes = plt.subplots(1, npan, figsize=(2.6 * npan, 2.6))
                    panels = []
                    for ti, t in enumerate(ev_idx): panels.append((dd[ti], "event %d" % (ti + 1)))
                    panels.append((dd[bi], "baseline"))
                    panels.append((rec.get("diff_j", dd[0]), "excess e1-base"))
                    for ax, (im, lab2) in zip(axes, panels):
                        im2 = im - np.nanmedian(im); v = np.nanpercentile(np.abs(im2), 99.5) or 1
                        ax.imshow(im2, cmap="RdBu_r", vmin=-v, vmax=v); ax.set_title(lab2, fontsize=8); ax.set_xticks([]); ax.set_yticks([])
                    fig.suptitle("sid %d %s d%d j=%d L=%d" % (rec["sid"], det, int(date), j, run_len))
                    fig.tight_layout(); fig.savefig(os.path.join(FIGS, "stamp_sid%d_%s_d%d_j%d.png" % (rec["sid"], det, int(date), j)), dpi=100)
                    plt.close(fig)
                except Exception as e: print("stamp fail", e, flush=True)
                for kk in list(rec.keys()):
                    if kk.startswith("diff_"): del rec[kk]
            except Exception as e:
                reasons.append("fetch:" + repr(e)[:120])
            excess_cat = float(c["med"]) * float(max(c["r_j"], c["r_j1"]))
            rec["excess_cat_nJy"] = excess_cat
            lat = latent_check(det, j, X, Y, k, inf, sizes, excess_cat)
            rec.update(lat)
            if lat["lat_status"] == "ok" and np.isfinite(lat["lat_est_frac"]) and lat["lat_est_frac"] >= 0.20:
                reasons.append("latent")
            rec["pixel_pass"] = bool(not reasons and lat["lat_status"] == "ok")
            rec["fail_reasons"] = ",".join(reasons)
            rows.append(rec)
            print(rec["det"], rec["sid"], "L%d" % run_len, "PASS" if rec["pixel_pass"] else "FAIL " + rec["fail_reasons"],
                  "latfrac", lat.get("lat_est_frac"), flush=True)
    out = pd.DataFrame(rows); out.to_csv(os.path.join(RES, "pixel_check.csv"), index=False)
    json.dump(dict(n=int(len(out)), npass=int(out["pixel_pass"].sum()) if len(out) else 0, cap=CAP, truncated=truncated, n_stageB=int(len(cand))),
              open(os.path.join(RES, "pixel_summary.json"), "w"), indent=1)
    print("pixel done", len(out), flush=True)

if __name__ == "__main__":
    main()
