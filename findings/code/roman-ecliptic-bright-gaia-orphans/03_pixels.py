import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import pandas as pd, numpy as np, pyarrow.parquet as pq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code/muse_eclipticorphan")
from pixlib import fetch_cutout

OUT = "work/muse_eclipticorphan"
PIX = f"{OUT}/pixels"; os.makedirs(PIX, exist_ok=True)
log = open(f"{OUT}/pixel_log.txt", "w")
def logmsg(s):
    print(s, flush=True); log.write(str(s) + "\n"); log.flush()

F = pd.read_csv(f"{OUT}/finalists.csv")
logmsg(f"finalists={len(F)} fields={F.field.unique().tolist()}")

cache = {}
def get_det(field):
    if field in cache: return cache[field]
    if field.startswith("s1020"):
        det = pq.read_table(f"work/ucd/{field}/det.parquet").to_pandas()
        exps = pd.read_csv(f"work/ucd/{field}/exposures.csv")
        cache[field] = (det, exps, "lab")
    elif field == "1083_303":
        det = pq.read_table("work/muse_gaiadr4ecliptic/det303.parquet").to_pandas()
        exps = pd.read_csv("work/muse_gaiadr4ecliptic/exposures303_chosen.csv")
        cache[field] = (det, exps, "rid")
    elif field == "1083_orion":
        det = pq.read_table("work/irvar/master/orion_det.parquet").to_pandas()
        z = np.load("work/irvar/master/orion_wcsfit.npz", allow_pickle=True)
        exps = pd.DataFrame(dict(fi=np.arange(len(z["fname"])), fname=z["fname"].astype(str),
                                 filt=z["filt"].astype(str), mjd=z["mjd"]))
        cache[field] = (det, exps, "cid")
    else:
        cache[field] = (pd.DataFrame(), pd.DataFrame(), None)
    logmsg(f"det loaded {field}: {len(cache[field][0])} rows cols={list(cache[field][0].columns)[:15]}")
    return cache[field]

def best_det_row(field, rid):
    det, exps, labcol = get_det(field)
    if len(det) == 0 or labcol is None: return None
    g = det[det[labcol] == rid]
    if len(g) == 0: return None
    if "sn" in g: g = g.assign(_sn=g.sn.values)
    else: g = g.assign(_sn=(g.psf_flux.values / np.where(g.psf_flux_err.values > 0, g.psf_flux_err.values, np.nan)))
    r = g.sort_values("_sn", ascending=False).iloc[0]
    return r, det, exps, labcol

def l2_key(field, r, exps):
    if field.startswith("s1020"):
        er = exps[exps.ie == int(r.ie)]
        if len(er) == 0: return None, None, None
        er = er.iloc[0]; exp = str(er.exp); filt = str(er.filt).lower()
        return f"roman/public/1020/L2/{exp}_wfi{int(r.det):02d}_{filt}_cal.asdf", float(r.x_psf), float(r.y_psf)
    if field == "1083_303":
        return f"roman/public/1083/L2/{r.exp}_wfi{int(r.det):02d}_{str(r.filt).lower()}_cal.asdf", float(r.x_psf), float(r.y_psf)
    if field == "1083_orion":
        er = exps[exps.fi == int(r.fi)]
        if len(er) == 0: return None, None, None
        return f"roman/public/1083/L2/{str(er.iloc[0].fname)}_cal.asdf", float(r.x_psf), float(r.y_psf)
    return None, None, None

def latent_screen(field, r):
    """Catalogue-level predecessor screen (sibling 07b method): same detector+pixel in prior 1-2 exposures."""
    try:
        det, exps, labcol = get_det(field)
        est = 0.0; detail = ""
        if field.startswith("s1020"):
            exps_s = exps.sort_values("mjd").reset_index(drop=True)
            order = list(exps_s.ie.values); pos = order.index(int(r.ie))
            cand_flux = float(r.psf_flux); xc = float(r.x_psf); yc = float(r.y_psf); detnum = int(r.det)
            for back, fac in [(1, 1.0), (2, 0.19)]:
                if pos - back < 0: continue
                sub = det[(det.ie == order[pos - back]) & (det.det == detnum)]
                if len(sub) == 0: continue
                dd = np.hypot(sub.x_psf.values - xc, sub.y_psf.values - yc); j = int(np.argmin(dd))
                if dd[j] <= 6.0:
                    est += fac * 1.2e-4 * float(sub.psf_flux.values[j])
                    detail += f"back{back}:dist{dd[j]:.1f}px flux{sub.psf_flux.values[j]:.3g} "
            return (f"LATENT-SUSPECT est{est:.3g} vs flux{cand_flux:.3g} ({detail})" if cand_flux > 0 and est >= 0.20 * cand_flux
                    else f"pass est{est:.3g} vs flux{cand_flux:.3g} ({detail})")
        if field == "1083_303":
            exps_s = exps.sort_values("mjd") if "mjd" in exps else exps
            order = list(exps_s.exp.values); pos = order.index(str(r.exp))
            cand_flux = float(r.psf_flux); xc = float(r.x_psf); yc = float(r.y_psf); detnum = int(r.det)
            for back, fac in [(1, 1.0), (2, 0.19)]:
                if pos - back < 0: continue
                sub = det[(det.exp == order[pos - back]) & (det.det == detnum)]
                if len(sub) == 0: continue
                dd = np.hypot(sub.x_psf.values - xc, sub.y_psf.values - yc); j = int(np.argmin(dd))
                if dd[j] <= 6.0:
                    est += fac * 1.2e-4 * float(sub.psf_flux.values[j])
                    detail += f"back{back}:dist{dd[j]:.1f}px flux{sub.psf_flux.values[j]:.3g} "
            return (f"LATENT-SUSPECT est{est:.3g} vs flux{cand_flux:.3g} ({detail})" if cand_flux > 0 and est >= 0.20 * cand_flux
                    else f"pass est{est:.3g} vs flux{cand_flux:.3g} ({detail})")
        if field == "1083_orion":
            er = exps[exps.fi == int(r.fi)]
            if len(er) == 0: return "not checked: fi not in wcsfit"
            fname = str(er.iloc[0].fname); mjd0 = float(er.iloc[0].mjd)
            detname = fname.split("_wfi")[1][:2]
            ex2 = exps.copy(); ex2["detname"] = ex2.fname.str.split("_wfi").str[1].str[:2]
            cand = ex2[(ex2.detname == detname) & (ex2.mjd < mjd0)].sort_values("mjd")
            cand_flux = float(r.psf_flux); xc = float(r.x_psf); yc = float(r.y_psf)
            for back, (_, erow) in enumerate(cand.tail(2).iterrows(), start=1):
                fac = 1.0 if back == 1 else 0.19
                sub = det[det.fi == int(erow.fi)]
                if len(sub) == 0: continue
                dd = np.hypot(sub.x_psf.values - xc, sub.y_psf.values - yc); j = int(np.argmin(dd))
                if dd[j] <= 6.0:
                    est += fac * 1.2e-4 * float(sub.psf_flux.values[j])
                    detail += f"back{back}mjd{mjd0-float(erow.mjd):.2f}d dist{dd[j]:.1f}px flux{sub.psf_flux.values[j]:.3g} "
                else:
                    detail += f"back{back} nearest {dd[j]:.1f}px "
            return (f"LATENT-SUSPECT est{est:.3g} vs flux{cand_flux:.3g} ({detail})" if cand_flux > 0 and est >= 0.20 * cand_flux
                    else f"pass est{est:.3g} vs flux{cand_flux:.3g} ({detail})")
    except Exception as e:
        return f"not checked: {e!r}"
    return "not checked: field not handled"

rows = []
montage_data = []
for _, row in F.iterrows():
    field = str(row.field); rid = int(row.rid)
    rec = dict(field=field, rid=rid, ra=float(row.ra), dec=float(row.dec), best_ab=float(row.best_ab))
    got = best_det_row(field, rid)
    if got is None:
        rec.update(pixel="not checked: no det row (cid/lab mismatch?)", centroid_off_arcsec=np.nan, latent="not checked: no det row")
        rows.append(rec); logmsg(f"{field} rid{rid}: NO DET ROW"); continue
    r, det, exps, labcol = got
    key, xc, yc = l2_key(field, r, exps)
    rec["l2_key"] = key; rec["latent"] = latent_screen(field, r)
    rec["det_filt"] = str(r.filt) if "filt" in r else ""
    if key is None:
        rec.update(pixel="not checked: no L2 key"); rows.append(rec); continue
    try:
        cut = fetch_cutout(key, xc, yc, half=25, want_dq=False)
        data = cut["data"]
        finite = np.isfinite(data)
        if finite.sum() < 100:
            rec.update(pixel="FAIL: stamp mostly non-finite"); rows.append(rec); continue
        cen = data[20:31, 20:31]
        peak = np.nanmax(cen)
        thr = max(peak * 0.3, np.nanmedian(data) + 3 * np.nanstd(data) * 0.1)
        yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
        w = np.where((np.abs(xx - 25) <= 15) & (np.abs(yy - 25) <= 15) & (data > thr), data - thr, 0.0)
        if np.nansum(w) <= 0:
            rec.update(pixel="FAIL: no centred excess", centroid_off_arcsec=np.nan); rows.append(rec); continue
        cx = np.nansum(w * xx) / np.nansum(w); cy = np.nansum(w * yy) / np.nansum(w)
        off_px = float(np.hypot(cx - 25, cy - 25)); off_as = off_px * 0.11
        verdict = "PASS" if off_as < 0.33 else "FAIL: centroid offset"
        rec.update(pixel=verdict, centroid_off_arcsec=off_as, peak=float(peak),
                   peak_off_px=float(np.hypot(np.unravel_index(np.nanargmax(cen), cen.shape)[1] - 5,
                                               np.unravel_index(np.nanargmax(cen), cen.shape)[0] - 5)))
        fn = f"{PIX}/stamp_{field}_rid{rid}.png"
        fig, ax = plt.subplots(figsize=(2.6, 2.6))
        lo, hi = np.nanpercentile(data, [2, 99.5])
        ax.imshow(data, origin="lower", cmap="viridis", vmin=lo, vmax=hi if hi > lo else peak)
        ax.plot([25], [25], "r+", ms=8)
        ax.set_title(f"{field} rid{rid} off {off_as:.2f}as", fontsize=7)
        ax.set_xticks([]); ax.set_yticks([])
        fig.savefig(fn, dpi=110, bbox_inches="tight"); plt.close(fig)
        rec["stamp"] = os.path.basename(fn); rec["stamp_bytes"] = os.path.getsize(fn)
        montage_data.append((rid, data, off_as))
        logmsg(f"{field} rid{rid} {verdict} off={off_as:.2f}as latent={rec['latent'][:70]}")
    except Exception as e:
        rec.update(pixel=f"not checked: fetch failed {e!r}")
        logmsg(f"{field} rid{rid} pixel fetch failed {e!r}")
    rows.append(rec)

P = pd.DataFrame(rows)
P.to_csv(f"{OUT}/pixel_results.csv", index=False)
# montage (all stamps, viewed by agent)
if montage_data:
    n = len(montage_data); ncol = 8; nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(ncol * 1.7, nrow * 1.7))
    axes = np.atleast_2d(axes)
    for k, ax in enumerate(axes.flat):
        if k < n:
            rid, data, off = montage_data[k]
            lo, hi = np.nanpercentile(data, [2, 99.5])
            ax.imshow(data, origin="lower", cmap="viridis", vmin=lo, vmax=hi if hi > lo else np.nanmax(data))
            ax.plot([25], [25], "r+", ms=7)
            ax.set_title(f"#{k+1} rid{rid}\noff{off:.2f}as", fontsize=7)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(f"{OUT}/pixel_montage.png", dpi=100)
    plt.close(fig)
    logmsg(f"montage saved n={n} bytes={os.path.getsize(f'{OUT}/pixel_montage.png')}")
logmsg(f"PIXELS DONE pass={int(P.pixel.str.startswith('PASS').sum()) if len(P) else 0}/{len(P)}")
print(P.to_string() if len(P) else "empty", flush=True)
