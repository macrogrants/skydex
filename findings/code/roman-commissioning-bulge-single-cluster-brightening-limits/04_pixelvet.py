"""Pixel vetting of deduped C1-C6 passers (RULES sec.5, cap 20 by S_c).
Adapted from muse_eclipse 06_pixelvet (bulge predict_xy / calcut pattern),
sign flipped to brightening, plus shifted-position controls (P4) and
latent estimate (P5). Cutouts via ranged reads, not retained."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse
import numpy as np
import pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import calcut as CC

_cache = {}
def unit_data(det):
    if det not in _cache:
        d = np.load(os.path.join(ROOT, "work/bulge/lc", det + ".npz"))
        _cache[det] = dict(exp=[str(e) for e in d["exp"]], mjd=np.asarray(d["mjd"], "f8"),
                           dx=np.asarray(d["dx"]), dy=np.asarray(d["dy"]),
                           x=np.asarray(d["x"]), y=np.asarray(d["y"]))
    return _cache[det]

def predict(det, sid, i):
    E = unit_data(det)
    dxv = float(E["dx"][sid, i]); dyv = float(E["dy"][sid, i])
    if not (np.isfinite(dxv) and np.isfinite(dyv)):
        return float(E["x"][sid]), float(E["y"][sid])
    return float(E["x"][sid] + dxv), float(E["y"][sid] + dyv)

def ap_sum(data, px, py, rad):
    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
    m = (xx - px) ** 2 + (yy - py) ** 2 <= rad ** 2
    v = data[m]; v = v[np.isfinite(v)]
    return float(v.sum()) if v.size else np.nan

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", type=int, default=20)
    args = ap.parse_args()
    src = os.path.join(ROOT, "work/muse_bulgesn/results/passers_dedup.csv")
    vet = pd.read_csv(src) if os.path.exists(src) else pd.DataFrame()
    # vetting set: C1-C6 passers (deduped). pass_allcat flag carried through.
    todo = vet.sort_values("S_c", ascending=False).head(args.cap) if len(vet) else vet
    rest = vet.sort_values("S_c", ascending=False).iloc[args.cap:] if len(vet) else vet
    rows = []
    for _, r in todo.iterrows():
        det = str(r["unit"]); sid = int(r["sid"]); cluster = int(r["cluster"])
        detname = det.split("_")[-1]
        E = unit_data(det); ne = len(E["exp"])
        in_idx = [int(x) for x in str(r["cluster_exp_idx"]).split(";")]
        chosen = in_idx[:2]
        base_idx = []
        for j in (in_idx[0] - 1, in_idx[0] - 2, in_idx[-1] + 1, in_idx[-1] + 2):
            if 0 <= j < ne and j not in in_idx and j not in base_idx:
                base_idx.append(j)
        base_idx = base_idx[:4]
        prev_idx = in_idx[0] - 1 if in_idx[0] > 0 else None
        need = sorted(set(chosen + base_idx + ([prev_idx] if prev_idx is not None else [])))
        meas = {}; sat_prev = False; prev_peak = np.nan; prev_ap6 = np.nan
        half = 100
        try:
            for i in need:
                X, Y = predict(det, sid, i)
                exp = E["exp"][i]
                key = f"roman/public/1054/L2/{exp}_{detname}_f146_cal.asdf"
                cut = CC.fetch_cutout(exp, detname, int(round(X)), int(round(Y)), half=half,
                                      want_dq=(i == prev_idx), key=key)
                if cut.get("dq") is None:
                    cut["dq"] = np.zeros_like(cut["data"], dtype="u4")
                data = cut["data"].astype("f8") * cut["njy_per_dn"]
                px = X - cut["x0"]; py = Y - cut["y0"]
                meas[i] = dict(ap25=ap_sum(data, px, py, 2.5), ap6=ap_sum(data, px, py, 6.0),
                               img=data, px=px, py=py, dq=cut["dq"])
                if abs(px - half) > 50 or abs(py - half) > 50:
                    pass
                # shifted centres (+10 arcsec ~ 91 px in x; +91 px in y), within cutout if inside
                for nm, (ox, oy) in dict(ra=(px + 91, py), dec=(px, py + 91)).items():
                    meas.setdefault(i, {})
                    meas[i]["ap6_" + nm] = ap_sum(data, ox, oy, 6.0)
                if i == prev_idx:
                    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
                    near = (xx - px) ** 2 + (yy - py) ** 2 <= 9
                    satmask = (cut["dq"] & 2) != 0
                    if (satmask & near).any(): sat_prev = True
                    vals = np.where(near, data, np.nan)
                    prev_peak = float(np.nanmax(vals)) if np.isfinite(vals).any() else np.nan
                    prev_ap6 = meas[i]["ap6"]
        except Exception as e:
            rows.append(dict(**r.to_dict(), pix_status=f"fetch_failed: {e}")); continue
        def excess(key):
            ain = np.nanmean([meas[i][key] for i in chosen]); ab = np.nanmean([meas[i][key] for i in base_idx])
            return float((ain - ab) / ab) if ab else np.nan, float(ain - ab)
        e6, dflux6 = excess("ap6"); e25, _ = excess("ap25")
        era, _ = excess("ap6_ra"); edec, _ = excess("ap6_dec")
        def centred(i):
            m = meas[i]; img = m["img"]; cx, cy = int(round(m["px"])), int(round(m["py"]))
            out = np.full((2 * half + 1, 2 * half + 1), np.nan)
            y0 = max(0, half - cy); y1 = min(2 * half + 1, half - cy + img.shape[0])
            x0 = max(0, half - cx); x1 = min(2 * half + 1, half - cx + img.shape[1])
            out[y0:y1, x0:x1] = img[cy + y0 - half:cy + y1 - half, cx + x0 - half:cx + x1 - half]
            return out
        base_img = np.nanmean([centred(i) for i in base_idx], axis=0)
        in_img = np.nanmean([centred(i) for i in chosen], axis=0)
        surplus = in_img - base_img
        tot = np.nansum(np.where(np.isfinite(surplus), surplus, 0))
        share1 = float(np.nanmax(surplus) / tot) if tot > 0 else np.nan
        yy, xx = np.mgrid[0:surplus.shape[0], 0:surplus.shape[1]]
        wts = np.where(np.isfinite(surplus) & (surplus > 0), surplus, 0)
        cen_off = float(np.hypot((wts * xx).sum() / wts.sum() - half, (wts * yy).sum() / wts.sum() - half)) if wts.sum() > 0 else np.nan
        # restrict centroid/share to 7-px radius around centre
        rr2 = (xx - half) ** 2 + (yy - half) ** 2
        w7 = np.where(rr2 <= 49, wts, 0)
        tot7 = w7.sum()
        share1_7 = float(w7.max() / tot7) if tot7 > 0 else np.nan
        cen_off7 = float(np.hypot((w7 * xx).sum() / tot7 - half, (w7 * yy).sum() / tot7 - half)) if tot7 > 0 else np.nan
        cat_m = float(r["m_c"])
        p1 = bool(np.isfinite(e6) and e6 >= 0.5 * cat_m and np.isfinite(e25) and e6 > 0 and 0.4 <= e25 / e6 <= 2.5)
        p2 = bool(np.isfinite(share1_7) and share1_7 < 0.6)
        p3 = bool(np.isfinite(cen_off7) and cen_off7 <= 1.0)
        p4 = bool(np.isfinite(era) and np.isfinite(edec) and e6 > 0 and era < 0.35 * e6 and edec < 0.35 * e6)
        latent = float(1.2e-4 * prev_peak) if np.isfinite(prev_peak) else np.nan
        p5 = bool(not sat_prev and np.isfinite(latent) and np.isfinite(dflux6) and dflux6 > 0 and latent < 0.20 * dflux6)
        rows.append(dict(**r.to_dict(), pix_status="ok", pix_excess6=e6, pix_excess25=e25,
                         pix_ratio25_6=(e25 / e6 if e6 else np.nan), pix_share1=share1_7,
                         pix_cen_off=cen_off7, pix_shift_ra_excess=era, pix_shift_dec_excess=edec,
                         pix_sat_prev=int(sat_prev), pix_prev_peak_njy=prev_peak,
                         pix_latent_est_njy=latent, pix_in_minus_out_ap6_njy=dflux6,
                         pix_chosen_idx=";".join(map(str, chosen)), pix_base_idx=";".join(map(str, base_idx)),
                         P1=int(p1), P2=int(p2), P3=int(p3), P4=int(p4), P5=int(p5),
                         pix_pass=int(p1 and p2 and p3 and p4 and p5)))
    for _, r in rest.iterrows():
        rows.append(dict(**r.to_dict(), pix_status="not_vetted_cap", pix_pass=0))
    out = pd.DataFrame(rows)
    if len(out) == 0 and len(vet):
        out = pd.DataFrame(columns=list(vet.columns) + ["pix_status", "pix_pass"])
    elif len(out) == 0:
        # no passers at all: write header-only file with the passer columns if available
        cols = list(vet.columns) if len(vet) else []
        out = pd.DataFrame(columns=cols + ["pix_status", "pix_pass"])
    os.makedirs(os.path.join(ROOT, "work/muse_bulgesn/results"), exist_ok=True)
    out.to_csv(os.path.join(ROOT, "work/muse_bulgesn/results/pixel_vet.csv"), index=False)
    npass = int(out["pix_pass"].sum()) if len(out) and "pix_pass" in out else 0
    print("vetted", len(todo), "pixel-pass", npass, "not vetted", len(rest))

if __name__ == "__main__":
    main()
