import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, time, traceback
sys.path.insert(0, "code/muse_490")
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq
import l3io

SB = 1e15 / 206264.806**2   # MJy/sr -> nJy/arcsec^2
ARCSEC_PER_PIX = 0.1092
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session(); _s.headers["User-Agent"] = "python-requests"

def radius_arcsec(mag):
    if not np.isfinite(mag): return 0.8
    if mag < 17: return 20.0
    if mag < 18: return 12.0
    if mag < 19: return 8.0
    if mag < 20: return 5.0
    if mag < 21: return 3.0
    if mag < 22: return 2.0
    if mag < 24: return 1.2
    return 0.8

def catalogue_mask(shape, cat, use_discs=True):
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    if cat is None or cat.num_rows == 0:
        return mask
    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)
    x = col("x_psf").astype(float); y = col("y_psf").astype(float)
    pf = col("psf_flux").astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5*np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    xmin = col("bbox_xmin").astype(float); xmax = col("bbox_xmax").astype(float)
    ymin = col("bbox_ymin").astype(float); ymax = col("bbox_ymax").astype(float)
    for i in range(len(x)):
        # bounding box, expanded by 2 px
        if np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - 2); x1 = min(W, int(xmax[i]) + 3)
            y0 = max(0, int(ymin[i]) - 2); y1 = min(H, int(ymax[i]) + 3)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
        if not use_discs or not (np.isfinite(x[i]) and np.isfinite(y[i])):
            continue
        rad = radius_arcsec(float(mag[i])) / ARCSEC_PER_PIX
        xi = int(round(x[i])); yi = int(round(y[i]))
        x0 = max(0, int(np.floor(x[i] - rad))); x1 = min(W, int(np.ceil(x[i] + rad)) + 1)
        y0 = max(0, int(np.floor(y[i] - rad))); y1 = min(H, int(np.ceil(y[i] + rad)) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        dx = np.arange(x0, x1, dtype=np.float32) - np.float32(x[i])
        dy = np.arange(y0, y1, dtype=np.float32) - np.float32(y[i])
        mask[y0:y1, x0:x1] |= (dy[:, None]**2 + dx[None, :]**2) <= np.float32(rad*rad)
    return mask

def plane_fit(bx_idx, by_idx, vals):
    # vals: block medians (cal units); coords in block indices
    if len(vals) < 50:
        return (np.nan, np.nan, np.nan)
    u = (bx_idx*128.0 + 64.0 - 2043.5) / 2043.5
    v = (by_idx*128.0 + 64.0 - 2043.5) / 2043.5
    A = np.column_stack([np.ones_like(u), u, v])
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    return tuple(float(c) for c in coef)

def measure_one(r, variant="primary"):
    prog = int(r["prog"]); filt = str(r["filt"]); det = str(r["det"]); exp = str(r["exp"])
    fl = filt.lower()
    key = f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    meta = l3io.meta_bits(hdr[0])
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    # catalogue
    ckey = f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet"
    resp = _s.get(BUCKET + ckey, timeout=180); resp.raise_for_status()
    cat = pq.read_table(io.BytesIO(resp.content))
    aper_bkg_med = np.nan
    if "aper_bkg_flux" in cat.column_names:
        ab = cat.column("aper_bkg_flux").to_numpy().astype(float)
        ab = ab[np.isfinite(ab)]
        if len(ab): aper_bkg_med = float(np.median(ab))
    ncat = int(cat.num_rows)
    cmask = catalogue_mask(data.shape, cat, use_discs=(variant=="primary"))
    del cat
    usable0 = np.isfinite(data) & (dq == 0) & (dq2 == 0) & (~cmask)
    n0 = int(usable0.sum()); frac0 = n0 / data.size
    usable = usable0.copy()
    clip_frac = 0.0
    for _ in range(2):
        vals = data[usable]
        med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = usable & (data >= med - 5*sig) & (data <= med + 5*sig)
        clip_frac = 1.0 - int(new.sum())/max(n0,1)
        if int(new.sum()) == int(usable.sum()):
            usable = new; break
        usable = new
    vals = data[usable].astype(np.float64)
    med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
    p16, p84 = ([float(v) for v in np.percentile(vals, [16, 84])] if len(vals) else [np.nan, np.nan])
    # blocks
    edges = list(range(0, 4088, 128)) + [4088]
    bxi = []; byi = []; bval = []
    for iy in range(len(edges)-1):
        for ix in range(len(edges)-1):
            ys, ye = edges[iy], edges[iy+1]; xs, xe = edges[ix], edges[ix+1]
            blk_u = usable[ys:ye, xs:xe]
            cnt = int(blk_u.sum()); tot = blk_u.size
            if cnt >= 1000 and cnt >= 0.5*tot:
                bxi.append(ix); byi.append(iy); bval.append(float(np.median(data[ys:ye, xs:xe][blk_u])))
    bxi = np.array(bxi, float); byi = np.array(byi, float); bval = np.array(bval, float)
    a, bx_, by_ = plane_fit(bxi, byi, bval)
    ev = ((bxi + byi) % 2 == 0)
    a_e, bx_e, by_e = plane_fit(bxi[ev], byi[ev], bval[ev])
    a_o, bx_o, by_o = plane_fit(bxi[~ev], byi[~ev], bval[~ev])
    badq = ""
    if frac0 < 0.20 or len(bval) < 100 or "conversion_megajanskys" not in meta:
        badq = "BADQ"
    row = dict(prog=prog, filt=filt, tier=r["tier"], date=r["date"], exp=exp, det=det,
               start=r["start"], mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]),
               header_exptime=float(meta.get("exposure_time", np.nan)),
               conversion_megajanskys=float(meta.get("conversion_megajanskys", np.nan)),
               pixel_area=float(meta.get("pixel_area", np.nan)),
               ncat=ncat, aper_bkg_med_njy_as2=aper_bkg_med,
               n_pix=data.size, n_usable0=n0, frac_usable0=frac0,
               n_usable_clip=int(usable.sum()), clip_frac=clip_frac,
               med_cal=med, mad_cal=mad, sigma_cal=1.4826*mad, p16_cal=p16, p84_cal=p84,
               med_njy_as2=med*SB, sigma_njy_as2=1.4826*mad*SB,
               p16_njy_as2=p16*SB, p84_njy_as2=p84*SB,
               ratio_to_aperbkg=(med*SB/aper_bkg_med if np.isfinite(aper_bkg_med) and aper_bkg_med != 0 else np.nan),
               nblocks=len(bval), plane_a_cal=a, plane_bx_cal=bx_, plane_by_cal=by_,
               plane_bx_njy_as2=bx_*SB, plane_by_njy_as2=by_*SB,
               grad_mag_njy_as2=float(np.hypot(bx_, by_)*SB) if np.isfinite(bx_) else np.nan,
               grad_pa_pix_deg=float(np.degrees(np.arctan2(by_, bx_))) if np.isfinite(bx_) and np.isfinite(by_) else np.nan,
               chk_bx_even_njy_as2=bx_e*SB, chk_bx_odd_njy_as2=bx_o*SB,
               chk_by_even_njy_as2=by_e*SB, chk_by_odd_njy_as2=by_o*SB,
               chk_dbx_njy_as2=(bx_e-bx_o)*SB, chk_dby_njy_as2=(by_e-by_o)*SB,
               badq=badq, status="OK", mask_variant=variant)
    del data, dq, dq2, cmask, usable0, usable, vals
    return row

def main():
    sample = pd.read_csv("work/muse_skybg/sample.csv", dtype={"exp": str})
    outp = "work/muse_skybg/frames.csv"
    done = set()
    if os.path.exists(outp):
        old = pd.read_csv(outp, dtype={"exp": str})
        done = set(zip(old["prog"].astype(int), old["exp"], old["det"], old["filt"]))
        print(f"resume: {len(done)} already done", flush=True)
    cols = None
    fout = open(outp, "a", buffering=1)
    import csv as csvm
    tstart = time.time()
    for i, r in sample.iterrows():
        kk = (int(r["prog"]), str(r["exp"]), str(r["det"]), str(r["filt"]))
        if kk in done:
            continue
        try:
            row = measure_one(r)
            st = "OK"
        except Exception as e:
            row = dict(prog=int(r["prog"]), filt=str(r["filt"]), tier=r["tier"], date=r["date"],
                       exp=str(r["exp"]), det=str(r["det"]), start=r["start"],
                       mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]), status="ERROR",
                       badq=f"{type(e).__name__}: {str(e)[:180]}")
            traceback.print_exc()
            st = "ERROR"
        if cols is None:
            if os.path.exists(outp) and os.path.getsize(outp) > 0:
                cols = pd.read_csv(outp, nrows=0).columns.tolist()
            else:
                cols = list(row.keys())
        # align to existing header if resuming with wider/narrower rows
        w = csvm.DictWriter(fout, fieldnames=cols, extrasaction="ignore")
        if fout.tell() == 0:
            w.writeheader()
        w.writerow({c: row.get(c, "") for c in cols})
        print(f"[{i}] {r['prog']} {r['exp']} {r['det']} {r['filt']} {st} elapsed={time.time()-tstart:.0f}s", flush=True)
    fout.close()
    # Amendment 2: supplementary bbox-only (crowded) pass for primary frames with usable fraction < 0.20
    try:
        prim = pd.read_csv(outp, dtype={"exp": str})
        low = prim[(prim["prog"]==1018) & (prim["frac_usable0"] < 0.20)]
        keys_low = set(zip(low["prog"].astype(int), low["exp"], low["det"], low["filt"]))
        print(f"crowded pass: {len(keys_low)} low-usable primary frames", flush=True)
        coutp = "work/muse_skybg/frames_crowded.csv"
        cdone = set()
        if os.path.exists(coutp):
            cold = pd.read_csv(coutp, dtype={"exp": str})
            cdone = set(zip(cold["prog"].astype(int), cold["exp"], cold["det"], cold["filt"]))
        cfout = open(coutp, "a", buffering=1)
        ccols = None
        for i, r in sample.iterrows():
            kk = (int(r["prog"]), str(r["exp"]), str(r["det"]), str(r["filt"]))
            if kk not in keys_low or kk in cdone:
                continue
            try:
                row = measure_one(r, variant="crowded"); st = "OK"
            except Exception as e:
                row = dict(prog=int(r["prog"]), filt=str(r["filt"]), tier=r["tier"], date=r["date"], exp=str(r["exp"]), det=str(r["det"]), start=r["start"], mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]), status="ERROR", mask_variant="crowded", badq=f"{type(e).__name__}: {str(e)[:180]}")
                traceback.print_exc(); st = "ERROR"
            if ccols is None:
                if os.path.exists(coutp) and os.path.getsize(coutp) > 0:
                    ccols = pd.read_csv(coutp, nrows=0).columns.tolist()
                else:
                    ccols = list(row.keys())
            w2 = csvm.DictWriter(cfout, fieldnames=ccols, extrasaction="ignore")
            if cfout.tell() == 0:
                w2.writeheader()
            w2.writerow({c: row.get(c, "") for c in ccols})
            print(f"[crowded] {st} elapsed={time.time()-tstart:.0f}s", flush=True)
        cfout.close()
    except Exception:
        traceback.print_exc()
    print("DONE", time.time()-tstart, flush=True)

if __name__ == "__main__":
    main()
