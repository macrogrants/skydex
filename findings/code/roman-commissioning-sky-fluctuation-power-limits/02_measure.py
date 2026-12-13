import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, time, traceback, csv as csvm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq
import l3io

SBUNIT = 1e15 / 206264.806**2
ARCSEC_PER_PIX = 0.1092
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session(); _s.headers["User-Agent"] = "python-requests"
SCALES = [1,2,4,8,16,32,64,128,256]
SUBSET = ["wfi01","wfi04","wfi07","wfi10","wfi13","wfi16"]
INDEX = {}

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

def fetch_cat(prog, exp, det, filt):
    key = f"roman/public/{prog}/L4/{exp}_{det}_{str(filt).lower()}_cat.parquet"
    r = _s.get(BUCKET + key, timeout=180); r.raise_for_status()
    return pq.read_table(io.BytesIO(r.content))

def cat_cols(cat):
    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)
    return col

def catalogue_mask(shape, cat):
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    if cat is None or cat.num_rows == 0:
        return mask
    col = cat_cols(cat)
    x = col("x_psf").astype(float); y = col("y_psf").astype(float)
    pf = col("psf_flux").astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5*np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    xmin = col("bbox_xmin").astype(float); xmax = col("bbox_xmax").astype(float)
    ymin = col("bbox_ymin").astype(float); ymax = col("bbox_ymax").astype(float)
    for i in range(len(x)):
        if np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - 2); x1 = min(W, int(xmax[i]) + 3)
            y0 = max(0, int(ymin[i]) - 2); y1 = min(H, int(ymax[i]) + 3)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
        if not (np.isfinite(x[i]) and np.isfinite(y[i])):
            continue
        rad = radius_arcsec(float(mag[i])) / ARCSEC_PER_PIX
        x0 = max(0, int(np.floor(x[i] - rad))); x1 = min(W, int(np.ceil(x[i] + rad)) + 1)
        y0 = max(0, int(np.floor(y[i] - rad))); y1 = min(H, int(np.ceil(y[i] + rad)) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        dx = np.arange(x0, x1, dtype=np.float32) - np.float32(x[i])
        dy = np.arange(y0, y1, dtype=np.float32) - np.float32(y[i])
        mask[y0:y1, x0:x1] |= (dy[:, None]**2 + dx[None, :]**2) <= np.float32(rad*rad)
    return mask

def load_index(prog):
    if prog not in INDEX:
        d = pd.read_csv(f"data/index/exposures_{prog}.csv", dtype={"exp": str})
        INDEX[prog] = d.sort_values("start").reset_index(drop=True)
    return INDEX[prog]

def persistence_mask(shape, prog, curr_start, curr_mjd):
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    info = dict(persist_ok=False, persist_prev_exp="", persist_prev_filt="", persist_gap_h=np.nan,
                persist_nsrc=0)
    try:
        d = load_index(prog)
        prev = d[d["start"] < curr_start]
        if len(prev) == 0:
            return mask, info
        pr = prev.iloc[-1]
        info["persist_prev_exp"] = str(pr["exp"]); info["persist_prev_filt"] = str(pr["filt"])
        info["persist_gap_h"] = float((curr_mjd - float(pr["mjd_mid"])) * 24.0)
        cat = fetch_cat(prog, str(pr["exp"]), CURRENT_DET[0], str(pr["filt"]))
        col = cat_cols(cat)
        x = col("x_psf").astype(float); y = col("y_psf").astype(float)
        pf = col("psf_flux").astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            mag = np.where(pf > 0, 31.4 - 2.5*np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
        rad = 2.0 / ARCSEC_PER_PIX
        n = 0
        for i in range(len(x)):
            if not (np.isfinite(x[i]) and np.isfinite(y[i]) and np.isfinite(mag[i]) and mag[i] < 19.0):
                continue
            n += 1
            x0 = max(0, int(np.floor(x[i] - rad))); x1 = min(W, int(np.ceil(x[i] + rad)) + 1)
            y0 = max(0, int(np.floor(y[i] - rad))); y1 = min(H, int(np.ceil(y[i] + rad)) + 1)
            if x1 <= x0 or y1 <= y0:
                continue
            dx = np.arange(x0, x1, dtype=np.float32) - np.float32(x[i])
            dy = np.arange(y0, y1, dtype=np.float32) - np.float32(y[i])
            mask[y0:y1, x0:x1] |= (dy[:, None]**2 + dx[None, :]**2) <= np.float32(rad*rad)
        info["persist_ok"] = True; info["persist_nsrc"] = int(n)
    except Exception:
        traceback.print_exc()
    return mask, info

CURRENT_DET = [""]

def load_frame(r):
    prog = int(r["prog"]); filt = str(r["filt"]); det = str(r["det"]); exp = str(r["exp"])
    CURRENT_DET[0] = det
    fl = filt.lower()
    key = f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    meta = l3io.meta_bits(hdr[0])
    conv = float(meta.get("conversion_megajanskys", np.nan))
    factor = conv * SBUNIT
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    if np.isfinite(factor):
        data *= np.float32(factor)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    cat = fetch_cat(prog, exp, det, filt)
    ncat = int(cat.num_rows)
    cmask = catalogue_mask(data.shape, cat)
    del cat
    pmask, pinfo = persistence_mask(data.shape, prog, str(r["start"]), float(r["mjd_mid"]))
    finite_dq = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    base = finite_dq & (~cmask) & (~pmask)
    npersist_added = int((pmask & finite_dq & (~cmask)).sum())
    fr = dict(prog=prog, filt=filt, tier=str(r["tier"]), date=str(r["date"]), exp=exp, det=det,
              start=str(r["start"]), mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]),
              conversion_megajanskys=conv, ncat=ncat, n_pix=int(data.size),
              frac_base=float(base.sum()) / data.size, npersist_pix_added=npersist_added)
    fr.update(pinfo)
    return dict(data=data, base=base, finite_dq=finite_dq, frame=fr)

def clip_usable(data, base):
    usable = base.copy()
    for _ in range(2):
        vals = data[usable]
        if vals.size == 0:
            break
        med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = usable & (data >= med - 5*sig) & (data <= med + 5*sig)
        if int(new.sum()) == int(usable.sum()):
            usable = new; break
        usable = new
    return usable

def plane_stats(means, ix, iy, B):
    cx = ix.astype(np.float64) * B + (B - 1) / 2.0
    cy = iy.astype(np.float64) * B + (B - 1) / 2.0
    u = (cx - 2043.5) / 2043.5; v = (cy - 2043.5) / 2043.5
    y = means.astype(np.float64)
    n = float(len(y))
    Su = float(u.sum()); Sv = float(v.sum()); Sy = float(y.sum())
    Suu = float((u*u).sum()); Svv = float((v*v).sum()); Suv = float((u*v).sum())
    Suy = float((u*y).sum()); Svy = float((v*y).sum())
    A = np.array([[n, Su, Sv],[Su, Suu, Suv],[Sv, Suv, Svv]])
    b = np.array([Sy, Suy, Svy])
    try:
        coef = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        coef = np.array([Sy/n if n else np.nan, 0.0, 0.0])
    resid = y - (coef[0] + coef[1]*u + coef[2]*v)
    if len(y) > 3:
        det_std = float(np.sqrt(np.sum(resid**2) / (len(y) - 3)))
    else:
        det_std = float(np.std(resid)) if len(y) else np.nan
    rmed = float(np.median(resid)) if len(y) else np.nan
    det_rob = float(1.4826 * np.median(np.abs(resid - rmed))) if len(y) else np.nan
    return det_std, det_rob

def level_stats(S, C, B, sigma_pix):
    thresh = 0.5 * B * B
    kept = C >= thresh
    n = int(kept.sum())
    if n < 10:
        return dict(nblocks=n, meancov=np.nan, raw_std=np.nan, raw_robust=np.nan,
                    detrend_std=np.nan, detrend_robust=np.nan, white_std=np.nan, excess_var=np.nan)
    cvals = C[kept].astype(np.float64)
    means = S[kept].astype(np.float64) / cvals
    iy, ix = np.nonzero(kept)
    raw_std = float(np.std(means, ddof=1))
    med = float(np.median(means))
    raw_rob = float(1.4826 * np.median(np.abs(means - med)))
    det_std, det_rob = plane_stats(means, ix, iy, B)
    white = float(sigma_pix * np.sqrt(np.mean(1.0 / cvals)))
    return dict(nblocks=n, meancov=float(np.mean(cvals / (B*B))),
                raw_std=raw_std, raw_robust=raw_rob, detrend_std=det_std,
                detrend_robust=det_rob, white_std=white,
                excess_var=float(det_std**2 - white**2))

def block_levels(values, usable):
    H, W = values.shape
    S = values.reshape(H//2, 2, W//2, 2).sum(axis=(1,3), dtype=np.float64)
    C = usable.reshape(H//2, 2, W//2, 2).sum(axis=(1,3), dtype=np.int64).astype(np.float64)
    levels = {2: (S, C)}
    B = 2
    while B < 256:
        h = (S.shape[0]//2)*2; w = (S.shape[1]//2)*2
        S = S[:h, :w].reshape(h//2, 2, w//2, 2).sum(axis=(1,3))
        C = C[:h, :w].reshape(h//2, 2, w//2, 2).sum(axis=(1,3))
        B *= 2
        levels[B] = (S, C)
    return levels

def masked_array(data, usable):
    arr = np.zeros(data.shape, dtype=np.float32)
    arr[usable] = data[usable]
    return arr

FRAME_FIELDS = ["prog","filt","tier","date","exp","det","start","mjd_mid","exptime","conversion_megajanskys",
                "ncat","n_pix","frac_base","n_usable_clip","clip_frac","median_sb","sigma_pix_sb",
                "persist_ok","persist_prev_exp","persist_prev_filt","persist_gap_h","persist_nsrc",
                "npersist_pix_added","badq","status"]
SCALE_FIELDS = ["prog","filt","tier","date","exp","det","mode","B","arcsec","nblocks","meancov",
                "raw_std","raw_robust","detrend_std","detrend_robust","white_std","excess_var","sigma_pix_sb"]

def main():
    sample = pd.read_csv("work/muse_diffusebg/sample.csv", dtype={"exp": str})
    fout_p = "work/muse_diffusebg/frames.csv"; sout_p = "work/muse_diffusebg/scales.csv"
    done_frames = set(); done_modes = set()
    if os.path.exists(fout_p) and os.path.getsize(fout_p) > 0:
        old = pd.read_csv(fout_p, dtype={"exp": str})
        ok = old[old["status"]=="OK"]
        done_frames = set(zip(ok["prog"].astype(int), ok["exp"], ok["det"]))
        print(f"resume: {len(done_frames)} frames done", flush=True)
    if os.path.exists(sout_p) and os.path.getsize(sout_p) > 0:
        olds = pd.read_csv(sout_p, dtype={"exp": str, "det": str})
        done_modes = set(zip(olds["prog"].astype(int), olds["exp"], olds["det"], olds["mode"]))
    fnew = not (os.path.exists(fout_p) and os.path.getsize(fout_p) > 0)
    snew = not (os.path.exists(sout_p) and os.path.getsize(sout_p) > 0)
    fout = open(fout_p, "a", newline=""); sout = open(sout_p, "a", newline="")
    fw = csvm.DictWriter(fout, fieldnames=FRAME_FIELDS); sw = csvm.DictWriter(sout, fieldnames=SCALE_FIELDS)
    if fnew: fw.writeheader(); fout.flush()
    if snew: sw.writeheader(); sout.flush()
    seed_index = {}
    for idx, (i, r) in enumerate(sample.iterrows()):
        seed_index[(int(r["prog"]), str(r["exp"]), str(r["det"]))] = idx

    def process(fr_obj, other_base, fidx):
        fr = fr_obj["frame"]; key = (fr["prog"], fr["exp"], fr["det"])
        data = fr_obj["data"]
        usable_real = clip_usable(data, fr_obj["base"])
        vals_real = data[usable_real]
        if vals_real.size == 0:
            median = np.nan; sigma_pix = np.nan
        else:
            median = float(np.median(vals_real))
            sigma_pix = float(1.4826 * np.median(np.abs(vals_real.astype(np.float64) - median)))
        modes = []
        arr = masked_array(data, usable_real); modes.append(("real", arr, usable_real, sigma_pix))
        if np.isfinite(sigma_pix) and sigma_pix > 0 and vals_real.size:
            rng = np.random.default_rng(20261212 + int(fidx)*17 + 1)
            sh = vals_real.copy(); rng.shuffle(sh)
            arr = np.zeros(data.shape, dtype=np.float32); arr[usable_real] = sh; del sh
            modes.append(("shuffle", arr, usable_real, sigma_pix))
            rng = np.random.default_rng(20261212 + int(fidx)*17 + 2)
            arr = np.zeros(data.shape, dtype=np.float32)
            arr[usable_real] = rng.normal(median, sigma_pix, size=int(vals_real.size)).astype(np.float32)
            modes.append(("synth", arr, usable_real, sigma_pix))
            usable_rot = np.rot90(usable_real, 2) & fr_obj["finite_dq"]
            arr = masked_array(data, usable_rot); modes.append(("rotmask", arr, usable_rot, None))
            if other_base is not None:
                base_cross = other_base & fr_obj["finite_dq"]
                usable_cross = clip_usable(data, base_cross)
                arr = masked_array(data, usable_cross); modes.append(("crosstime", arr, usable_cross, None))
        real256_n = 0
        for mode, arr, umask, b1rob in modes:
            mkey = (fr["prog"], fr["exp"], fr["det"], mode)
            if mkey in done_modes:
                continue
            if mode == "real":
                levels = block_levels(arr, umask)
            else:
                levels = block_levels(arr, umask)
            # B=1 row
            v1 = arr[umask].astype(np.float64)
            if v1.size >= 10 and np.isfinite(sigma_pix):
                rstd = float(np.std(v1, ddof=1))
                if b1rob is not None and np.isfinite(b1rob):
                    rrob = float(b1rob)
                else:
                    m1 = float(np.median(v1)); rrob = float(1.4826*np.median(np.abs(v1-m1)))
                row = dict(prog=fr["prog"], filt=fr["filt"], tier=fr["tier"], date=fr["date"], exp=fr["exp"], det=fr["det"],
                           mode=mode, B=1, arcsec=ARCSEC_PER_PIX, nblocks=int(v1.size), meancov=1.0,
                           raw_std=rstd, raw_robust=rrob, detrend_std=rstd, detrend_robust=rrob,
                           white_std=float(sigma_pix), excess_var=float(rstd**2 - sigma_pix**2), sigma_pix_sb=sigma_pix)
                sw.writerow(row)
            del v1
            for B in (2,4,8,16,32,64,128,256):
                S, C = levels[B]
                st = level_stats(S, C, B, sigma_pix if np.isfinite(sigma_pix) else np.nan)
                if mode == "real" and B == 256:
                    real256_n = st["nblocks"]
                row = dict(prog=fr["prog"], filt=fr["filt"], tier=fr["tier"], date=fr["date"], exp=fr["exp"], det=fr["det"],
                           mode=mode, B=B, arcsec=B*ARCSEC_PER_PIX, nblocks=st["nblocks"], meancov=st["meancov"],
                           raw_std=st["raw_std"], raw_robust=st["raw_robust"], detrend_std=st["detrend_std"],
                           detrend_robust=st["detrend_robust"], white_std=st["white_std"], excess_var=st["excess_var"],
                           sigma_pix_sb=sigma_pix)
                sw.writerow(row)
            del levels, arr
            done_modes.add(mkey)
        sout.flush()
        if key not in done_frames:
            badq = ""
            if (not np.isfinite(fr["frac_base"])) or fr["frac_base"] < 0.20 or real256_n < 20:
                # real256_n may be 0 if real mode was already done in a previous run; recheck from done_modes path
                if key[0] and real256_n == 0 and (key[0], key[1], key[2], "real") in done_modes:
                    badq = "" if fr["frac_base"] >= 0.20 else "BADQ"
                else:
                    badq = "BADQ"
            row = dict(fr); row.update(dict(n_usable_clip=int(usable_real.sum()),
                clip_frac=float(1.0 - usable_real.sum()/max(int(fr_obj["base"].sum()),1)),
                median_sb=median, sigma_pix_sb=sigma_pix, badq=badq, status="OK"))
            fw.writerow({c: row.get(c, "") for c in FRAME_FIELDS}); fout.flush()
            done_frames.add(key)
        return real256_n

    def frame_done(key):
        return key in done_frames

    def modes_done(key, need_cross):
        ms = ["real","shuffle","synth","rotmask"] + (["crosstime"] if need_cross else [])
        return all((key[0], key[1], key[2], m) in done_modes for m in ms)

    t0 = time.time(); nproc = 0
    groups = []
    for (prog, filt), g in sample.groupby(["prog","filt"], sort=False):
        groups.append((prog, filt, g))
    for prog, filt, g in groups:
        erows = g[g["tier"]=="earliest"]; lrows = g[g["tier"]=="latest"]
        ldet = {str(r["det"]): r for _, r in lrows.iterrows()}
        for _, r in erows.iterrows():
            det = str(r["det"]); ekey = (int(r["prog"]), str(r["exp"]), det)
            if det not in SUBSET:
                if frame_done(ekey) and modes_done(ekey, False):
                    continue
                try:
                    obj = load_frame(r)
                    process(obj, None, seed_index[ekey]); del obj
                except Exception:
                    traceback.print_exc()
                nproc += 1
                print(f"[{nproc}] single {prog} {r['exp']} {det} {filt} elapsed={time.time()-t0:.0f}s", flush=True)
            else:
                lr = ldet.get(det)
                if lr is None:
                    continue
                lkey = (int(lr["prog"]), str(lr["exp"]), det)
                if frame_done(ekey) and frame_done(lkey) and modes_done(ekey, True) and modes_done(lkey, True):
                    continue
                try:
                    oe = load_frame(r); ol = load_frame(lr)
                    process(oe, ol["base"], seed_index[ekey])
                    process(ol, oe["base"], seed_index[lkey])
                    del oe, ol
                except Exception:
                    traceback.print_exc()
                nproc += 2
                print(f"[{nproc}] pair {prog} {filt} {det} elapsed={time.time()-t0:.0f}s", flush=True)
    fout.close(); sout.close()
    print("DONE", time.time()-t0, "processed approx", nproc, flush=True)

if __name__ == "__main__":
    main()
