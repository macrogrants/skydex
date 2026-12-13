#!/usr/bin/env python
"""Pixel verification + latent test for real Stage-B passers (RULES sec.5).
Usage: 03_pixel_latent.py [pairs_csv ...]  (default: all results/*_pairs.csv, mode=real, stageB=True)
Uses code/flare/pix.py read-only (nthreads=1)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, glob, json
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "flare"))
sys.path.insert(0, os.path.join(ROOT, "code", "lmc"))
import pix as PIX
import importlib.util as _ilu
_cl = _ilu.spec_from_file_location("lmc_common", os.path.join(ROOT, "code", "lmc", "common.py"))
_lc = _ilu.module_from_spec(_cl); _cl.loader.exec_module(_lc)
read_remote_parquet_columns = _lc.read_remote_parquet_columns
load_sizes = _lc.load_sizes
def cat_key(exp, det):
    return "roman/public/1018/L4/%s_%s_f146_cat.parquet" % (exp, det)
RES = os.path.join(ROOT, "work", "muse_lmcflares", "results")
FIGS = os.path.join(ROOT, "work", "muse_lmcflares", "figs")
os.makedirs(FIGS, exist_ok=True)

def latent_check(det, date, cand, sizes, Xpred_cache, prow=None):
    """Predecessor same-pixel test. cand: row dict with j (first pair index), x,y ref."""
    out = dict(lat_status="", lat_est_frac=np.nan, lat_back1_flux=np.nan, lat_back1_dist=np.nan,
               lat_back2_flux=np.nan, lat_back2_dist=np.nan)
    try:
        X, Y, ref, inf = Xpred_cache
        j = int(cand["j"]); row = int(cand["row"]) if prow is None else int(prow)
        excess = float(cand["med"]) * float(max(cand["r_j"], cand["r_j1"]))
        est = 0.0
        for back, idx in ((1, j - 1), (2, j - 2)):
            if idx < 0: out[f"lat_back{back}_flux"] = 0.0; continue
            exp = str(inf.exp.values[idx]); key = cat_key(exp, det)
            cols = ["x_psf", "y_psf", "psf_flux"]
            d, meta, nb = read_remote_parquet_columns(key, sizes[key], cols)
            xs = d["x_psf"]; ys = d["y_psf"]; fs = d["psf_flux"]
            cx, cy = float(X[row, idx]), float(Y[row, idx])
            dist = np.hypot(xs - cx, ys - cy)
            m6 = dist <= 6.0
            fmax = float(np.nanmax(fs[m6])) if m6.any() else 0.0
            dmin = float(np.nanmin(dist)) if len(dist) else np.nan
            out[f"lat_back{back}_flux"] = fmax; out[f"lat_back{back}_dist"] = dmin
            est += 1.2e-4 * (fmax if back == 1 else 0.19 * fmax)
        out["lat_est_frac"] = float(est / excess) if excess > 0 else np.nan
        out["lat_status"] = "ok"
    except Exception as e:
        out["lat_status"] = "not checked: " + repr(e)[:200]
    return out

def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(RES, "*_pairs.csv")))
    dfs = []
    for f in files:
        try:
            d = pd.read_csv(f)
        except Exception:
            continue
        if len(d) and "mode" in d: dfs.append(d[(d["mode"] == "real") & (d["stageB"] == True)])
    cand = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    print("real stageB passers:", len(cand), flush=True)
    if not len(cand):
        json.dump(dict(n=0), open(os.path.join(RES, "pixel_summary.json"), "w"))
        pd.DataFrame().to_csv(os.path.join(RES, "pixel_check.csv"), index=False)
        return
    sizes = load_sizes()
    rows = []
    # group by (det,date) to reuse positions
    for (det, date), g in cand.groupby(["det", "date"]):
        grow = [int(v) for v in g["row"].unique()]
        X, Y, ref, inf = PIX.positions("lmc", det, int(date), grow)
        pos_of = {r: k for k, r in enumerate(grow)}
        # neighbours within 30 px of each candidate (ref frame)
        rx = ref.x_psf.values; ry = ref.y_psf.values
        for _, c in g.iterrows():
            k = pos_of[int(c["row"])]
            j, j1 = int(c["j"]), int(c["j1"])
            base_j = int(c["pre_j"]) if int(c.get("pre_j", -1)) >= 0 else int(c.get("post_j", -1))
            exps = [j, j1] + ([base_j] if base_j >= 0 else [])
            data, dq, px, py, errs = PIX.fetch("lmc", det, inf, exps, X, Y, half=16, nthreads=1)
            # data shape (nstar_in_X, nexp, S, S): X rows = grow; take k
            dd = data[k]; qq = dq[k]; pxk = px[k]; pyk = py[k]
            meas = [PIX.measure(dd[t], qq[t], float(pxk[t]), float(pyk[t])) for t in range(len(exps))]
            base = meas[-1] if base_j >= 0 else meas[0]
            rec = dict(det=det, date=int(date), row=int(c["row"]), sid=int(c["sid"]), ra=float(c["ra"]), dec=float(c["dec"]),
                       j=j, j1=j1, base_j=base_j, exp_j=str(c.get("exp_j", "")), exp_j1=str(c.get("exp_j1", "")),
                       exp_base=(str(inf.exp.values[base_j]) if base_j >= 0 else ""), r_j=float(c["r_j"]), r_j1=float(c["r_j1"]),
                       z_j=float(c["z_j"]), z_j1=float(c["z_j1"]), fetch_errs=";".join([e for e in errs if e]))
            ok = True; reasons = []
            for t, lab, rcat in ((0, "j", float(c["r_j"])), (1, "j1", float(c["r_j1"]))):
                m, b = meas[t], base
                if not np.isfinite(m.get("f3", np.nan)) or not np.isfinite(b.get("f3", np.nan)) or b.get("f3", 0) <= 0:
                    ok = False; reasons.append(lab + ":noflux"); continue
                frac = (m["f3"] - b["f3"]) / b["f3"]
                rec[f"pix_frac_{lab}"] = float(frac); rec[f"pix_ratio_{lab}"] = float(frac / rcat) if rcat != 0 else np.nan
                rec[f"peakshare_{lab}"] = float(m.get("peak_share", np.nan))
                # excess centroid offset via first moments (r_mom=3 weights)
                if np.isfinite(m.get("m0", np.nan)) and m["m0"] > 0 and (m["f3"] - b["f3"]) > 0:
                    ex = (m["f3"] * 0 + (m["mx"] - 0))  # placeholder replaced below
                    # centroid of total light (weighted): cx_off = mx/m0 ; excess offset formula:
                    ce = np.array([m["mx"] / m["m0"], m["my"] / m["m0"]])
                    cb = np.array([b["mx"] / b["m0"], b["my"] / b["m0"]]) if np.isfinite(b.get("m0", np.nan)) and b["m0"] > 0 else np.array([0.0, 0.0])
                    exc_frac = (m["f3"] - b["f3"]) / m["f3"] if m["f3"] > 0 else np.nan
                    off = (ce - cb) / max(exc_frac, 1e-9) if np.isfinite(exc_frac) and exc_frac > 0.05 else np.array([np.nan, np.nan])
                    rec[f"excess_centoff_{lab}"] = float(np.hypot(off[0], off[1])) if np.isfinite(off).all() else np.nan
                else:
                    rec[f"excess_centoff_{lab}"] = np.nan
                try:
                    from scipy import ndimage as _ndi
                    _bimg = dd[-1] if base_j >= 0 else dd[t]
                    _dy = float(pyk[t] - pyk[-1]) if base_j >= 0 else 0.0
                    _dx = float(pxk[t] - pxk[-1]) if base_j >= 0 else 0.0
                    _bs = _ndi.shift(np.where(np.isfinite(_bimg), _bimg, np.nanmedian(_bimg)), shift=(_dy, _dx), order=1, mode="nearest")
                    _diff = dd[t] - _bs
                    _diff = _diff - np.nanmedian(_diff)
                    _S = _diff.shape[0]; _yy, _xx = np.mgrid[0:_S, 0:_S]
                    _rr = np.hypot(_xx - float(pxk[t]), _yy - float(pyk[t]))
                    _pos = np.where((_rr <= 2.5) & np.isfinite(_diff), np.clip(_diff, 0, None), 0.0)
                    _tot = float(_pos.sum())
                    if _tot > 0:
                        rec[f"peakshare_{lab}"] = float(_pos.max() / _tot)
                        _cx = float((_pos * (_xx - float(pxk[t]))).sum() / _tot); _cy = float((_pos * (_yy - float(pyk[t]))).sum() / _tot)
                        rec[f"excess_centoff_{lab}"] = float(np.hypot(_cx, _cy))
                except Exception:
                    rec[f"excess_centoff_{lab}"] = np.nan
                if not (0.5 <= rec[f"pix_ratio_{lab}"] <= 2.0): ok = False; reasons.append(lab + ":frac")
                if not (np.isfinite(rec[f"peakshare_{lab}"]) and rec[f"peakshare_{lab}"] < 0.70): ok = False; reasons.append(lab + ":peakshare")
                if not (np.isfinite(rec[f"excess_centoff_{lab}"]) and rec[f"excess_centoff_{lab}"] < 0.5): ok = False; reasons.append(lab + ":centroid")
            # P5 neighbours: nearest other ref stars within 14 px in ref frame
            dref = np.hypot(rx - float(c["x"]), ry - float(c["y"])); dref[int(c["row"])] = 1e9
            nb = np.argsort(dref)[:3]; nb = [int(v) for v in nb if 8.0 <= dref[v] < 14]
            p5 = "pass"
            if nb and base_j >= 0:
                Xn, Yn, _, _ = PIX.positions("lmc", det, int(date), nb)
                dn, dqn, pxn, pyn, _ = PIX.fetch("lmc", det, inf, exps, Xn, Yn, half=8, nthreads=1)
                worst = 0.0
                for t in range(len(nb)):
                    mm = [PIX.measure(dn[t, u], dqn[t, u], float(pxn[t, u]), float(pyn[t, u])) for u in range(len(exps))]
                    if np.isfinite(mm[0].get("f3", np.nan)) and mm[0]["f3"] > 0 and np.isfinite(mm[-1].get("f3", np.nan)) and mm[-1]["f3"] > 0:
                        for u in (0, 1):
                            if np.isfinite(mm[u].get("f3", np.nan)):
                                worst = max(worst, abs((mm[u]["f3"] - mm[-1]["f3"]) / mm[-1]["f3"]))
                rec["neigh_max_frac"] = float(worst)
                if worst >= 0.5 * max(rec.get("pix_frac_j", 0), rec.get("pix_frac_j1", 0)): p5 = "fail"; ok = False; reasons.append("P5")
            rec["P5"] = p5
            lat = latent_check(det, int(date), c, sizes, (X, Y, ref, inf), prow=k)
            rec.update(lat)
            if lat["lat_status"] == "ok" and np.isfinite(lat["lat_est_frac"]) and lat["lat_est_frac"] >= 0.20:
                ok = False; reasons.append("latent")
            rec["pixel_pass"] = bool(ok and lat["lat_status"] == "ok")
            rec["fail_reasons"] = ",".join(reasons)
            rows.append(rec)
            print(rec["det"], rec["sid"], "pass" if rec["pixel_pass"] else "FAIL " + rec["fail_reasons"],
                  "latfrac", lat.get("lat_est_frac"), flush=True)
            # stamp figure
            try:
                import matplotlib
                matplotlib.use("Agg")
                import matplotlib.pyplot as plt
                fig, axes = plt.subplots(1, 3, figsize=(7.5, 2.6))
                for ax, t, lab in zip(axes, range(min(3, len(exps))), ["pair exp1", "pair exp2", "baseline"]):
                    im = dd[t] - np.nanmedian(dd[t]); v = np.nanpercentile(np.abs(im), 99.5) or 1
                    ax.imshow(im, cmap="RdBu_r", vmin=-v, vmax=v); ax.set_title(lab); ax.set_xticks([]); ax.set_yticks([])
                fig.suptitle("sid %d %s d%d j=%d" % (rec["sid"], det, int(date), j))
                fig.tight_layout(); fig.savefig(os.path.join(FIGS, "stamp_sid%d_%s_d%d_j%d.png" % (rec["sid"], det, int(date), j)), dpi=110)
                plt.close(fig)
            except Exception as e:
                print("stamp fail", e, flush=True)
    out = pd.DataFrame(rows); out.to_csv(os.path.join(RES, "pixel_check.csv"), index=False)
    json.dump(dict(n=len(out), npass=int(out["pixel_pass"].sum()) if len(out) else 0),
              open(os.path.join(RES, "pixel_summary.json"), "w"), indent=1)
    print("pixel done", len(out), flush=True)

if __name__ == "__main__":
    main()
