"""muse_1043flatpix 01_measure: per-(filter,detector) epoch stacks.

Frozen RULES.md estimator: sample/grids/planes reused read-only from
muse_1043skyflat; new L2/L4 range reads in memory only. Per group the
12 exposures are accumulated into epoch (E1/E2/E3) and stratified
random-half (R1/R2) sums, primary and bright variants. Computes
128-px high-pass epoch-pair covariances/correlations, roll-shuffle
nulls (15), random split-half, bright variant, rotation, hot-pixel
census. Saves stride-4 H_all maps and exemplar crops. Resumable:
appends one CSV row per group to group_rows.csv."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback, csv as csvm
sys.path.insert(0, "code/muse_1043flatpix")
import numpy as np, pandas as pd
import pixlib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1043flatpix"
MAPS4 = f"{W}/maps_stride4"
os.makedirs(MAPS4, exist_ok=True)
H = Wd = 4088
EPOCHS = ["E1", "E2", "E3"]
ROLLS = [(13, 29), (-41, 17), (101, -53), (257, 131), (-521, 307)]
CROP_GROUPS = {("F158", "wfi07"), ("F062", "wfi01"), ("F158", "wfi01")}


def new_acc():
    return [np.zeros((H, Wd), np.float32) for _ in range(8)] + \
           [np.zeros((H, Wd), np.uint16) for _ in range(8)]


def mean_map(sums, cnts, keys, mincnt):
    """Combined mean over accumulator slots keys; valid iff summed
    count >= mincnt (per-slot minima applied by caller via valid)."""
    tot_s = None
    tot_c = None
    for k in keys:
        tot_s = sums[k].copy() if tot_s is None else tot_s + sums[k]
        tot_c = cnts[k].copy() if tot_c is None else tot_c + cnts[k]
    out = np.full((H, Wd), np.nan, np.float32)
    valid = tot_c >= mincnt
    out[valid] = (tot_s[valid] / tot_c[valid].astype(np.float32)).astype(np.float32)
    return out, valid, tot_c


def cov_stats(a2d, b2d, bvalid_roll=None):
    m = np.isfinite(a2d) & np.isfinite(b2d)
    n = int(m.sum())
    if n < 1000:
        return dict(n=n, cov=np.nan, r=np.nan, vara=np.nan, varb=np.nan, rmsdiff=np.nan)
    av = a2d[m].astype(np.float64)
    bv = b2d[m].astype(np.float64)
    am, bm = av.mean(), bv.mean()
    da, db = av - am, bv - bm
    cov = float(np.mean(da * db))
    va, vb = float(np.mean(da * da)), float(np.mean(db * db))
    r = cov / np.sqrt(va * vb) if va > 0 and vb > 0 else np.nan
    return dict(n=n, cov=cov, r=float(r), vara=va, varb=vb,
                rmsdiff=float(np.sqrt(np.mean((av - bv) ** 2))))


def robust_clip_bounds(Hmap, valid):
    vals = Hmap[valid & np.isfinite(Hmap)].astype(np.float64)
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med)))
    s = 1.4826 * mad
    return med, s


def process_group(filt, det, exps, gidx):
    """exps: list of dicts exp, epoch, half(R1/R2). Slot order:
    0..2 primary E1,E2,E3; 3,4 primary R1,R2; 5..7 bright E1,E2,E3."""
    acc = new_acc()
    sums, cnts = acc[:8], acc[8:]
    frame_rows = []
    nok_epoch = {e: 0 for e in EPOCHS}
    for ei, e in enumerate(exps):
        exp = e["exp"]
        try:
            fP, fB, uP, uB, info = L.frame_f(exp, det, filt)
        except Exception as ex:
            frame_rows.append(dict(filt=filt, det=det, exp=exp, epoch=e["epoch"], rhalf=e["rhalf"],
                                   status="ERROR", badq=f"{type(ex).__name__}: {str(ex)[:160]}"))
            traceback.print_exc()
            continue
        if info["frac_usable0"] < 0.20:
            frame_rows.append(dict(filt=filt, det=det, exp=exp, epoch=e["epoch"], rhalf=e["rhalf"],
                                   status="BADQ", badq="frac_usable0<0.20",
                                   frac_usable0=info["frac_usable0"], fracP=info["fracP"], fracB=info["fracB"], ncat=info["ncat"]))
            del fP, fB, uP, uB
            continue
        k_ep = EPOCHS.index(e["epoch"])
        k_r = 3 if e["rhalf"] == "R1" else 4
        sums[k_ep][uP] += fP[uP]; cnts[k_ep][uP] += 1
        sums[k_r][uP] += fP[uP]; cnts[k_r][uP] += 1
        sums[5 + k_ep][uB] += fB[uB]; cnts[5 + k_ep][uB] += 1
        nok_epoch[e["epoch"]] += 1
        frame_rows.append(dict(filt=filt, det=det, exp=exp, epoch=e["epoch"], rhalf=e["rhalf"],
                               status="OK", badq="", frac_usable0=info["frac_usable0"],
                               fracP=info["fracP"], fracB=info["fracB"], ncat=info["ncat"]))
        del fP, fB, uP, uB
    # epoch mean maps + validity (epoch cnt>=2; combined all epochs >=2 and total>=6)
    emaps, evals = [], []
    for k in range(3):
        m, v, _ = mean_map(sums, cnts, [k], 2)
        emaps.append(m); evals.append(v)
    combined, cvalid, totc = mean_map(sums, cnts, [0, 1, 2], 6)
    cvalid_all = cvalid & evals[0] & evals[1] & evals[2]
    combined = np.where(cvalid_all, combined, np.nan).astype(np.float32)
    rmaps, rvals = [], []
    for k in (3, 4):
        m, v, _ = mean_map(sums, cnts, [k], 3)
        rmaps.append(m); rvals.append(v)
    bmaps, bvals = [], []
    for k in (5, 6, 7):
        m, v, _ = mean_map(sums, cnts, [k], 2)
        bmaps.append(m); bvals.append(v)
    bcombined, bcvalid, _ = mean_map(sums, cnts, [5, 6, 7], 6)
    bcvalid_all = bcvalid & bvals[0] & bvals[1] & bvals[2]
    bcombined = np.where(bcvalid_all, bcombined, np.nan).astype(np.float32)
    del sums, cnts, acc
    # high-pass (128 px, block valid iff >=8000 valid px)
    Hs, Hvals = [], []
    for m, v in zip(emaps, evals):
        h, hv = L.highpass(m, v)
        Hs.append(h); Hvals.append(hv)
    Hall, Hallv = L.highpass(combined, cvalid_all)
    HRs, HRvals = [], []
    for m, v in zip(rmaps, rvals):
        h, hv = L.highpass(m, v)
        HRs.append(h); HRvals.append(hv)
    BHs, BHvals = [], []
    for m, v in zip(bmaps, bvals):
        h, hv = L.highpass(m, v)
        BHs.append(h); BHvals.append(hv)
    BHall, BHallv = L.highpass(bcombined, bcvalid_all)
    # robust clip bounds from Hall
    med, s = robust_clip_bounds(Hall, Hallv)
    lo, hi = med - 5 * s, med + 5 * s
    def clipped(h):
        return np.clip(h, lo, hi).astype(np.float32)
    cHall = clipped(Hall)
    cHs = [clipped(h) for h in Hs]
    cHRs = [clipped(h) for h in HRs]
    # hot-pixel census (unclipped)
    vals = Hall[Hallv & np.isfinite(Hall)].astype(np.float64)
    frac5 = float(np.mean(np.abs(vals - med) > 5 * s)) if len(vals) else np.nan
    frac10 = float(np.mean(np.abs(vals - med) > 10 * s)) if len(vals) else np.nan
    valid_frac = float(Hallv.mean())
    # gated stats on clipped maps: mask invalid by NaN
    def masked(h, v):
        out = h.copy(); out[~v] = np.nan; return out
    mHs = [masked(cHs[k], Hvals[k]) for k in range(3)]
    mHall = masked(cHall, Hallv)
    mHRs = [masked(cHRs[k], HRvals[k]) for k in range(2)]
    A_pix = float(np.nanstd(mHall[Hallv].astype(np.float64))) if int(Hallv.sum()) > 1000 else np.nan
    pairs = [(0, 1), (0, 2), (1, 2)]
    covs, rs, ns, sigs, diffs = [], [], [], [], []
    roll_covs, roll_rs = [], []
    for (i, j) in pairs:
        st = cov_stats(mHs[i], mHs[j])
        covs.append(st["cov"]); rs.append(st["r"]); ns.append(st["n"]); diffs.append(st["rmsdiff"])
        sigs.append(float(np.sqrt(st["vara"] * st["varb"] / st["n"])) if st["n"] > 0 and np.isfinite(st["vara"]) else np.nan)
        del st
        for (dr, dc) in ROLLS:
            rolled = np.roll(mHs[j], (dr, dc), axis=(0, 1))
            rst = cov_stats(mHs[i], rolled)
            roll_covs.append(rst["cov"]); roll_rs.append(rst["r"])
            del rolled, rst
    cov_R_st = cov_stats(mHRs[0], mHRs[1])
    sigma_R = float(np.sqrt(cov_R_st["vara"] * cov_R_st["varb"] / cov_R_st["n"])) if cov_R_st["n"] > 0 and np.isfinite(cov_R_st["vara"]) else np.nan
    # bright
    bmed, bs = robust_clip_bounds(BHall, BHallv) if int(BHallv.sum()) > 1000 else (np.nan, np.nan)
    if np.isfinite(bs) and bs > 0:
        blo, bhi = bmed - 5 * bs, bmed + 5 * bs
        bmHs = []
        for k in range(3):
            h = np.clip(BHs[k], blo, bhi).astype(np.float32); h[~BHvals[k]] = np.nan; bmHs.append(h)
        bcovs, brs, bsigs = [], [], []
        for (i, j) in pairs:
            st = cov_stats(bmHs[i], bmHs[j])
            bcovs.append(st["cov"]); brs.append(st["r"])
            bsigs.append(float(np.sqrt(st["vara"] * st["varb"] / st["n"])) if st["n"] > 0 and np.isfinite(st["vara"]) else np.nan)
        A_pix_b = float(np.nanstd(np.clip(BHall, blo, bhi)[BHallv].astype(np.float64))) if int(BHallv.sum()) > 1000 else np.nan
    else:
        bcovs, brs, bsigs = [np.nan] * 3, [np.nan] * 3, [np.nan] * 3
        A_pix_b = np.nan
        bmHs = []
    # rotation on stride2 clipped Hall
    xs2 = mHall[::2, ::2]
    rot = mHall[::-1, ::-1][::2, ::2]
    rst = cov_stats(xs2.copy(), rot.copy())
    r_rot = rst["r"]
    # stride-4 map save + crops
    np.savez_compressed(f"{MAPS4}/{filt}_{det}.npz", Hall4=Hall[::4, ::4].copy(), valid4=Hallv[::4, ::4].copy())
    if (filt, det) in CROP_GROUPS:
        sl = np.s_[1532:2556, 1532:2556]
        np.savez_compressed(f"{W}/crop_{filt}_{det}.npz",
                            E1=emaps[0][sl].copy(), E2=emaps[1][sl].copy(), E3=emaps[2][sl].copy(),
                            Hall=Hall[sl].copy(), combined=combined[sl].copy())
    cov_min = float(np.nanmin(covs)) if any(np.isfinite(covs)) else np.nan
    r_min = float(np.nanmin(rs)) if any(np.isfinite(rs)) else np.nan
    n_minpair = int(np.nanmin(ns)) if ns else 0
    cov_roll_med = float(np.nanmedian(np.abs(roll_covs))) if roll_covs else np.nan
    r_roll_p95 = float(np.nanpercentile(roll_rs, 95)) if roll_rs else np.nan
    A_repro_min = float(np.sqrt(cov_min)) if np.isfinite(cov_min) and cov_min > 0 else 0.0
    bcov_min = float(np.nanmin(bcovs)) if any(np.isfinite(bcovs)) else np.nan
    A_repro_b = float(np.sqrt(bcov_min)) if np.isfinite(bcov_min) and bcov_min > 0 else 0.0
    # Amendment B2: exact 3-epoch combined-mean noise = median pairdiff
    # RMS / sqrt(6) (each epoch mean has equal frame count; pairdiff
    # var = 2 * epoch-mean noise var, combined var = epoch var / 3).
    noise_cons = float(np.nanmedian(diffs) / np.sqrt(6.0)) if diffs else np.nan
    meas = bool(valid_frac >= 0.80 and all(nok_epoch[e] >= 3 for e in EPOCHS) and n_minpair >= 1_000_000)
    row = dict(filt=filt, det=det, gidx=gidx,
               nexp_ok=sum(nok_epoch.values()), nok_E1=nok_epoch["E1"], nok_E2=nok_epoch["E2"], nok_E3=nok_epoch["E3"],
               valid_frac=valid_frac, measurable=meas,
               A_pix_1e3=1000 * A_pix if np.isfinite(A_pix) else np.nan,
               noise_cons_1e3=1000 * noise_cons if np.isfinite(noise_cons) else np.nan,
               robust_s_1e3=1000 * s if np.isfinite(s) else np.nan,
               frac_gt5s=frac5, frac_gt10s=frac10,
               cov_E1E2=covs[0], cov_E1E3=covs[1], cov_E2E3=covs[2],
               r_E1E2=rs[0], r_E1E3=rs[1], r_E2E3=rs[2],
               N_E1E2=ns[0], N_E1E3=ns[1], N_E2E3=ns[2], N_minpair=n_minpair,
               cov_min=cov_min, r_epoch_min=r_min,
               A_repro_min_1e3=1000 * A_repro_min,
               sigma_cov_max=float(np.nanmax(sigs)) if sigs else np.nan,
               cov_roll_med=cov_roll_med, r_roll_p95=r_roll_p95,
               roll_covs=";".join(f"{c:.4e}" if np.isfinite(c) else "nan" for c in roll_covs),
               roll_rs=";".join(f"{c:.4f}" if np.isfinite(c) else "nan" for c in roll_rs),
               cov_R=cov_R_st["cov"], r_R=cov_R_st["r"], N_R=cov_R_st["n"], sigma_cov_R=sigma_R,
               A_pix_b_1e3=1000 * A_pix_b if np.isfinite(A_pix_b) else np.nan,
               covb_min=bcov_min, A_repro_b_1e3=1000 * A_repro_b,
               r_epoch_min_b=float(np.nanmin(brs)) if any(np.isfinite(brs)) else np.nan,
               sigma_cov_b_max=float(np.nanmax(bsigs)) if bsigs else np.nan,
               r_rot=r_rot,
               sens_floor_1e3=1000 * float(np.sqrt(max(cov_roll_med, float(np.nanmax(sigs))))) if np.isfinite(cov_roll_med) and sigs else np.nan)
    return row, frame_rows


def main():
    sample = pd.read_csv("work/muse_1043skyflat/sample.csv", dtype={"exp": str})
    # frozen random split: within (filt,epoch) permute 4 exposures, 2->R1
    rng = np.random.default_rng(20261214)
    assign = {}
    split_rows = []
    for (filt, epoch), sub in sample.groupby(["filt", "epoch"], sort=True):
        exps = list(sub.sort_values("start")["exp"].astype(str))
        perm = rng.permutation(len(exps))
        for rank, idx in enumerate(perm):
            half = "R1" if rank < 2 else "R2"
            assign[exps[idx]] = half
            split_rows.append(dict(filt=filt, epoch=epoch, exp=exps[idx], rhalf=half))
    pd.DataFrame(split_rows).to_csv(f"{W}/split_assign.csv", index=False)
    groups = []
    for (filt), sub in sample.groupby("filt", sort=True):
        exps = []
        for r in sub.sort_values("start").itertuples():
            exps.append(dict(exp=str(r.exp), epoch=str(r.epoch), rhalf=assign[str(r.exp)]))
        assert len(exps) == 12, (filt, len(exps))
        for d in range(1, 19):
            groups.append((str(filt), f"wfi{d:02d}", exps))
    outp = f"{W}/group_rows.csv"
    fpath = f"{W}/frame_rows.csv"
    done = set()
    if os.path.exists(outp) and os.path.getsize(outp) > 0:
        old = pd.read_csv(outp, dtype={"filt": str, "det": str})
        done = set(zip(old["filt"], old["det"]))
        print(f"resume: {len(done)} groups done", flush=True)
    fout = open(outp, "a", buffering=1, newline="")
    ffout = open(fpath, "a", buffering=1, newline="")
    gw = fw = None
    t0 = time.time()
    for gidx, (filt, det, exps) in enumerate(groups):
        if (filt, det) in done:
            continue
        try:
            row, frows = process_group(filt, det, exps, gidx)
            st = "OK"
        except Exception as e:
            traceback.print_exc()
            row = dict(filt=filt, det=det, gidx=gidx, nexp_ok=0, measurable=False,
                       badq=f"{type(e).__name__}: {str(e)[:160]}")
            frows = []
            st = "ERROR"
        if gw is None:
            cols = pd.read_csv(outp, nrows=0).columns.tolist() if os.path.exists(outp) and os.path.getsize(outp) > 0 else list(row.keys())
            gw = csvm.DictWriter(fout, fieldnames=cols, extrasaction="ignore")
            if fout.tell() == 0:
                gw.writeheader()
            fcols = pd.read_csv(fpath, nrows=0).columns.tolist() if os.path.exists(fpath) and os.path.getsize(fpath) > 0 else \
                (list(frows[0].keys()) if frows else ["filt", "det", "exp", "epoch", "rhalf", "status", "badq", "frac_usable0", "fracP", "fracB", "ncat"])
            fw = csvm.DictWriter(ffout, fieldnames=fcols, extrasaction="ignore")
            if ffout.tell() == 0:
                fw.writeheader()
        gw.writerow({c: row.get(c, "") for c in gw.fieldnames})
        for fr in frows:
            fw.writerow({c: fr.get(c, "") for c in fw.fieldnames})
        print(f"[{gidx+1}/{len(groups)}] {filt} {det} {st} meas={row.get('measurable')} "
              f"A_repro_min1e3={row.get('A_repro_min_1e3')} elapsed={round(time.time()-t0)}s", flush=True)
    fout.close(); ffout.close()
    print("DONE", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
