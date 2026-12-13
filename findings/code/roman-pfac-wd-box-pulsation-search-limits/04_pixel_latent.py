"""04: pixel spot-check + latent-predecessor test for PRIMARY passers (RULES sec.6).
calio.py copied read-only from muse_wdseq. Ranged L2 reads only; L4 latent
catalogues downloaded, read, deleted. Deviant points = pixel-checked deviant
exposures (subset of the <=8 most deviant; stated in outputs)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
sys.path.insert(0, "code/muse_wdpuls"); sys.path.insert(0, "code")
import numpy as np, pandas as pd
import calio, s3util

OUT = "work/muse_wdpuls/results"; SCR = "work/muse_wdpuls/scratch_pix"; os.makedirs(SCR, exist_ok=True)
log = []
def say(s): print(s, flush=True); log.append(str(s))

lc = pd.read_parquet(f"{OUT}/lightcurves_prepared.parquet")
vet = pd.read_csv(f"{OUT}/vet_passers.csv")
# pixel jobs: primary-passer (rid,date) rows only
jobs = vet[vet.primary_pass_pooled == 1][["rid", "date"]].drop_duplicates()
say(f"pixel jobs (primary passers): {jobs.values.tolist()}")

fullexp = pd.read_csv("data/index/exposures_1084.csv").sort_values("mjd_mid").reset_index(drop=True)
fullexp["ie_full"] = np.arange(len(fullexp))
exp_to_full = {str(e): i for i, e in enumerate(fullexp.exp.values)}

def base_exp(exp):
    parts = str(exp).rsplit("_", 1)
    return parts[0] if len(parts) == 2 and parts[-1].lower() in ("f062", "f087", "f106", "f129", "f158", "f184", "f146", "f213") else str(exp)

def aperture(exp, detn, filt, x, y):
    key = f"roman/public/1084/L2/{base_exp(exp)}_wfi{int(detn):02d}_{str(filt).lower()}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    img = arr["data"].astype(np.float64) * meta["njy_per_pix"]
    xi, yi = int(round(x)), int(round(y)); r = 4
    if xi - 13 < 0 or yi - 13 < 0 or xi + 13 >= img.shape[1] or yi + 13 >= img.shape[0]:
        return np.nan, np.nan, np.nan, np.nan, np.nan
    big = img[yi - 12:yi + 13, xi - 12:xi + 13]
    border = np.concatenate([big[:3].ravel(), big[-3:].ravel(), big[:, :3].ravel(), big[:, -3:].ravel()])
    bg = float(np.nanmedian(border))
    box = img[yi - r:yi + r + 1, xi - r:xi + r + 1] - bg
    w = np.clip(np.nan_to_num(box), 0, None)
    if w.sum() > 0:
        yy, xx = np.mgrid[yi - r:yi + r + 1, xi - r:xi + r + 1]
        cx = float((w * xx).sum() / w.sum()); cy = float((w * yy).sum() / w.sum())
    else:
        cx, cy = np.nan, np.nan
    flux = float(np.nansum(box)); peak = float(np.nanmax(box))
    # brightest pixel outside central 9x9 in 25x25 box (neighbour gauge)
    big2 = big.copy(); big2[8:17, 8:17] = np.nan
    second = float(np.nanmax(big2 - bg)) if np.isfinite(big2).any() else np.nan
    return flux, peak, cx, cy, second

def latent_for(exp, detn, filt, x, y, dev_flux):
    rows = []; est = 0.0
    k0 = exp_to_full.get(str(exp), None)
    if k0 is None:
        return [dict(prev_exp="", prev_filt="", back=0, bright6=np.nan, est_latent=np.nan,
                     latent_frac_of_dev=np.nan, status="exp not in full index")], np.nan
    for back in (1, 2):
        if k0 - back < 0: continue
        pr = fullexp.iloc[k0 - back]; pexp = str(pr.exp); pfilt = str(pr.filt).lower()
        dest = f"{SCR}/latcat.parquet"; bf = np.nan; status = "ok"
        try:
            s3util.get(f"roman/public/1084/L4/{base_exp(pexp)}_wfi{int(detn):02d}_{pfilt}_cat.parquet", dest)
            pc = pd.read_parquet(dest)
            d = np.hypot(pc.x_psf.values - x, pc.y_psf.values - y)
            sel = (d < 6) & np.isfinite(pc.psf_flux.values)
            if sel.any(): bf = float(np.max(pc.psf_flux.values[sel]))
        except Exception as e:
            status = f"FAILED {type(e).__name__}: {e}"
        finally:
            if os.path.exists(dest): os.remove(dest)
        if np.isfinite(bf): est += (1.2e-4 * bf) * (1.0 if back == 1 else 0.19)
        rows.append(dict(prev_exp=pexp, prev_filt=pfilt, back=back, bright6=bf,
                         est_latent=est, latent_frac_of_dev=(est / abs(dev_flux) if dev_flux and np.isfinite(dev_flux) and dev_flux != 0 else np.nan),
                         status=status))
    return rows, est

pix_rows, lat_rows, sum_rows = [], [], []
for _, job in jobs.iterrows():
    rid, date = int(job.rid), str(job.date)
    g = lc[(lc.rid == rid) & (lc.date == date)].sort_values("mjd").reset_index(drop=True)
    w = 1 / g.dyt.values ** 2; wm = np.sum(w * g.y.values) / np.sum(w)
    dev = (g.y.values - wm) / g.dyt.values
    top_i = int(np.argmax(np.abs(dev))); sgn = np.sign(dev[top_i]) or 1
    same = [i for i in range(len(g)) if np.sign(dev[i]) == sgn]
    same.sort(key=lambda i: -abs(dev[i]))
    dev_idx = same[:3]
    quiet_idx = [i for i in np.argsort(np.abs(dev)) if i not in dev_idx][:3]
    med_flux = float(np.median(g.fluxc.values))
    say(f"PIXEL rid={rid} {date} n={len(g)} deviant_idx={dev_idx} quiet_idx={quiet_idx}")
    recs = []
    for lab, idxs in [("deviant", dev_idx), ("quiet", quiet_idx)]:
        for i in idxs:
            r = g.iloc[i]
            try:
                ap, pk, cx, cy, sec = aperture(r.exp, int(r.det), str(r.filt), float(r.x_psf), float(r.y_psf))
            except Exception as e:
                ap = pk = cx = cy = sec = np.nan; say(f"  FAILED {r.exp} {type(e).__name__}: {e}")
            rec = dict(rid=rid, date=date, kind=lab, exp=str(r.exp), filt=str(r.filt), det=int(r.det),
                       mjd=float(r.mjd), x=float(r.x_psf), y=float(r.y_psf), cat_fluxc=float(r.fluxc),
                       cat_y=float(r.y), pixel_aper=ap, pixel_peak=pk, cent_x=cx, cent_y=cy, second_peak=sec,
                       dev_sigma=float(dev[i]))
            pix_rows.append(rec); recs.append(rec)
            say(f"  {lab} {r.exp} {r.filt} det{int(r.det)} x={float(r.x_psf):.1f} y={float(r.y_psf):.1f} cat={float(r.fluxc):.0f} aper={ap if not np.isfinite(ap) else round(ap)}")
    dev_recs = [r for r in recs if r["kind"] == "deviant"]; qui_recs = [r for r in recs if r["kind"] == "quiet"]
    def med_of(rs, k): 
        v = [r[k] for r in rs if np.isfinite(r[k])]; return float(np.median(v)) if v else np.nan
    cat_frac = (med_of(dev_recs, "cat_fluxc") - med_of(qui_recs, "cat_fluxc")) / med_of(qui_recs, "cat_fluxc")
    pix_frac = (med_of(dev_recs, "pixel_aper") - med_of(qui_recs, "pixel_aper")) / med_of(qui_recs, "pixel_aper") if med_of(qui_recs, "pixel_aper") else np.nan
    ratio = pix_frac / cat_frac if np.isfinite(pix_frac) and np.isfinite(cat_frac) and cat_frac != 0 else np.nan
    cent_off_px = float(np.hypot(np.nanmedian([r["cent_x"] for r in dev_recs]) - np.nanmedian([r["cent_x"] for r in qui_recs]),
                                  np.nanmedian([r["cent_y"] for r in dev_recs]) - np.nanmedian([r["cent_y"] for r in qui_recs]))) if dev_recs and qui_recs else np.nan
    pix_pass = bool(np.isfinite(ratio) and 0.5 <= ratio <= 1.5 and np.sign(pix_frac) == np.sign(cat_frac) and np.isfinite(cent_off_px) and cent_off_px * 0.11 < 0.3)
    sum_rows.append(dict(rid=rid, date=date, cat_frac_dev_vs_quiet=cat_frac, pix_frac_dev_vs_quiet=pix_frac,
                         pix_cat_ratio=ratio, cent_off_arcsec=cent_off_px * 0.11 if np.isfinite(cent_off_px) else np.nan,
                         pixel_pass=int(pix_pass)))
    say(f"  SUMMARY rid={rid}: cat_frac={cat_frac:.3f} pix_frac={pix_frac:.3f} ratio={ratio:.3f} cent_off={cent_off_px*0.11:.3f}as pass={pix_pass}")
    # latent on deviant pixel points
    for r in dev_recs:
        devf = r["cat_fluxc"] - med_flux
        lrows, est = latent_for(r["exp"], r["det"], r["filt"], r["x"], r["y"], devf)
        for lo in lrows:
            lo.update(rid=rid, date=date, exp=r["exp"]); lat_rows.append(lo)
            say(f"  latent rid={rid} back={lo['back']} prev={lo['prev_exp']} {lo['prev_filt']} bright6={lo['bright6']} frac={lo['latent_frac_of_dev']} {lo['status']}")

pd.DataFrame(pix_rows).to_csv(f"{OUT}/vet_pixel.csv", index=False)
pd.DataFrame(lat_rows).to_csv(f"{OUT}/vet_latent.csv", index=False)
pd.DataFrame(sum_rows).to_csv(f"{OUT}/vet_pixel_summary.csv", index=False)
with open(f"{OUT}/pixel_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say("DONE04")
