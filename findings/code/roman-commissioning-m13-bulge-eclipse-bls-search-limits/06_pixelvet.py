"""Pixel verification of catalogue passers (RULES s5, adapted from
code/muse_occulters/05_pixelvet.py). Cutouts via ranged reads, not retained.
Usage: 06_pixelvet.py [--cap 60]
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse
import numpy as np
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import calcut as CC  # noqa

_cache = {}


def exposures_for(src, det, date):
    key = (src, det, int(date))
    if key in _cache:
        return _cache[key]
    if src == "bulge1054":
        d = np.load(os.path.join(ROOT, "work", "bulge", "lc", det + ".npz"))
        out = dict(exp=[str(e) for e in d["exp"]], mjd=np.asarray(d["mjd"], "f8"),
                   dx=np.asarray(d["dx"]), dy=np.asarray(d["dy"]),
                   x=np.asarray(d["x"]), y=np.asarray(d["y"]))
    else:
        inf = pd.read_csv(os.path.join(ROOT, "work/m13/lc", f"{det}_d{date}_exposures.csv"))
        ref = pd.read_parquet(os.path.join(ROOT, "work/m13/lc", f"{det}_d{date}_ref.parquet"))
        out = dict(exp=[str(e) for e in inf.exp.values], mjd=inf.mjd_mid.values.astype("f8"),
                   affine_inf=inf, ref=ref)
    _cache[key] = out
    return out


def predict_xy(src, det, date, sid_row, i_exp):
    E = exposures_for(src, det, date)
    if src == "bulge1054":
        dxv = float(E["dx"][sid_row, i_exp]); dyv = float(E["dy"][sid_row, i_exp])
        if not (np.isfinite(dxv) and np.isfinite(dyv)):
            return float(E["x"][sid_row]), float(E["y"][sid_row])
        return float(E["x"][sid_row] + dxv), float(E["y"][sid_row] + dyv)
    ref, inf = E["ref"], E["affine_inf"]
    xr = float(ref.x_psf.values[sid_row]); yr = float(ref.y_psf.values[sid_row])
    X = (inf.sx.values[i_exp] + 2044) + inf.axx.values[i_exp] * (xr - 2044) + inf.axy.values[i_exp] * (yr - 2044)
    Y = (inf.sy.values[i_exp] + 2044) + inf.ayx.values[i_exp] * (yr - 2044) + inf.ayy.values[i_exp] * (yr - 2044)
    return float(X), float(Y)


def ap_sum(data, px, py, rad):
    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
    m = (xx - px) ** 2 + (yy - py) ** 2 <= rad ** 2
    v = data[m]; v = v[np.isfinite(v)]
    return float(v.sum()) if v.size else np.nan


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", type=int, default=60)
    args = ap.parse_args()
    vet = pd.read_csv(os.path.join(ROOT, "work/muse_eclipse/results/passers_dedup.csv"))
    if len(vet) == 0:
        print("no passers"); return
    vet = vet.sort_values("snr", ascending=False)
    todo, rest = vet.head(args.cap), vet.iloc[args.cap:]
    rows = []
    for k, (_, r) in enumerate(todo.iterrows()):
        if k % 10 == 0:
            print(f"vetting {k}/{len(todo)}", flush=True)
        src = str(r["src"]); det = str(r["det"]); date = int(r["date"]); sid_row = int(r["sid"])
        prog = "1054" if src == "bulge1054" else "1055"
        detname = det.split("_")[-1] if src == "bulge1054" else det
        E = exposures_for(src, det, date); ne = len(E["exp"])
        in_idx_all = [int(x) for x in str(r["in_idx_str"]).split(";") if x.strip() != ""]
        inset = set(in_idx_all)
        # choose up to 3 in-eclipse exposures from distinct cycles (first of each cycle)
        P = float(r["bls_period"]); t0m = float(r["bls_t0"])
        chosen = []
        seen_cyc = set()
        for i in in_idx_all:
            cyc = int(np.floor((E["mjd"][i] - t0m) / P + 0.5))
            if cyc not in seen_cyc:
                seen_cyc.add(cyc); chosen.append(i)
            if len(chosen) >= 3:
                break
        base_idx = []
        for i in chosen:
            for j in (i - 2, i + 2, i - 1, i + 1):
                if 0 <= j < ne and j not in inset and j not in base_idx:
                    base_idx.append(j)
        base_idx = base_idx[:6]
        prev_idx = min(in_idx_all) - 1 if in_idx_all and min(in_idx_all) > 0 else None
        need = sorted(set(chosen + base_idx + ([prev_idx] if prev_idx is not None else [])))
        meas = {}; sat_prev = False; prev_bright = np.nan
        try:
            for i in need:
                X, Y = predict_xy(src, det, date, sid_row, i)
                exp = E["exp"][i]
                key = f"roman/public/{prog}/L2/{exp}_{detname}_f146_cal.asdf"
                cut = CC.fetch_cutout(exp, detname, int(round(X)), int(round(Y)), half=12,
                                      want_dq=(i == prev_idx), key=key)
                if cut.get("dq") is None:
                    cut["dq"] = np.zeros_like(cut["data"], dtype="u4")
                data = cut["data"].astype("f8") * cut["njy_per_dn"]
                px = X - cut["x0"]; py = Y - cut["y0"]
                yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
                satmask = (cut["dq"] & 2) != 0
                near = (xx - px) ** 2 + (yy - py) ** 2 <= 9
                if i == prev_idx and (satmask & near).any():
                    sat_prev = True
                if i == prev_idx:
                    prev_bright = float(np.nanmax(np.where(near, data, np.nan))) if near.any() else np.nan
                meas[i] = dict(ap25=ap_sum(data, px, py, 2.5), ap6=ap_sum(data, px, py, 6.0),
                               img=data, px=px, py=py)
        except Exception as e:
            rows.append(dict(**r.to_dict(), pix_status=f"fetch_failed: {e}"))
            continue
        def fracdepth(key):
            ain = np.nanmean([meas[i][key] for i in chosen]); ab = np.nanmean([meas[i][key] for i in base_idx])
            return float(-(ain - ab) / ab) if ab else np.nan
        d25 = fracdepth("ap25"); d6 = fracdepth("ap6")
        half = 12
        def centred(i):
            m = meas[i]; img = m["img"]
            cx, cy = int(round(m["px"])), int(round(m["py"]))
            out = np.full((2 * half + 1, 2 * half + 1), np.nan)
            y0 = max(0, half - cy); y1 = min(2 * half + 1, half - cy + img.shape[0])
            x0 = max(0, half - cx); x1 = min(2 * half + 1, half - cx + img.shape[1])
            out[y0:y1, x0:x1] = img[cy + y0 - half:cy + y1 - half, cx + x0 - half:cx + x1 - half]
            return out
        base_img = np.nanmean([centred(i) for i in base_idx], axis=0)
        in_img = np.nanmean([centred(i) for i in chosen], axis=0)
        deficit = base_img - in_img
        tot = np.nansum(np.where(np.isfinite(deficit), deficit, 0))
        share1 = float(np.nanmax(deficit) / tot) if tot > 0 else np.nan
        yy, xx = np.mgrid[0:deficit.shape[0], 0:deficit.shape[1]]
        wts = np.where(np.isfinite(deficit) & (deficit > 0), deficit, 0)
        cen_off = float(np.hypot((wts * xx).sum() / wts.sum() - half, (wts * yy).sum() / wts.sum() - half)) if wts.sum() > 0 else np.nan
        cat_depth = float(r["depth"])
        p1 = bool(np.isfinite(d6) and d6 >= 0.5 * cat_depth and np.isfinite(d25) and 0.4 <= (d25 / d6 if d6 else np.nan) <= 2.5)
        p2 = bool(np.isfinite(share1) and share1 < 0.6)
        p3 = bool(np.isfinite(cen_off) and cen_off <= 1.0)
        rows.append(dict(**r.to_dict(), pix_status="ok", pix_depth25=d25, pix_depth6=d6,
                         pix_ratio25_6=(d25 / d6 if d6 else np.nan), pix_share1=share1, pix_cen_off=cen_off,
                         pix_sat_prev=int(sat_prev), pix_prev_bright_njy=prev_bright,
                         pix_chosen_idx=";".join(map(str, chosen)), pix_base_idx=";".join(map(str, base_idx)),
                         P1=int(p1), P2=int(p2), P3=int(p3), P5_undetermined_latent=int(sat_prev),
                         pix_pass=int(p1 and p2 and p3 and not sat_prev)))
    for _, r in rest.iterrows():
        rows.append(dict(**r.to_dict(), pix_status="not_vetted_cap", pix_pass=0))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(ROOT, "work/muse_eclipse/results/pixel_vet.csv"), index=False)
    ok = out[out.get("pix_pass", 0) == 1] if "pix_pass" in out else out.iloc[0:0]
    print(f"vetted {len(todo)}; pixel-pass {len(ok)}; not vetted (cap) {len(rest)}")
    if len(ok):
        print(ok[["src", "det", "date", "sid", "ra", "dec", "bls_period", "depth", "snr", "pix_depth6", "pix_share1", "pix_cen_off"]].to_string())


if __name__ == "__main__":
    main()
