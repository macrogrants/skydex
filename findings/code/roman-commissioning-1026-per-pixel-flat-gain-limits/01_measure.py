"""muse_1026flatpix 01_measure: single-frame per-pixel scatter per
detector (RULES.md frozen Branch B). 18 detector-exposures of the
single 1026 F146 exposure. Per detector: f, H8 high-pass, winsorised
RMS, pipeline-err floor V_err=(63/64)*mean(e^2), excess bracket, tile
and row/col band tables, bright variant, C1 err-shuffle / C2 pixel
permutation / C3 roll correlations, r_rot. Stride-4 H maps + exemplar
crops saved. Resumable per detector in detectors.csv."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback, csv as csvm
sys.path.insert(0, "code/muse_1026flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL

H = W = 4088
FILT = "F146"
DETS = [f"wfi{i:02d}" for i in range(1, 19)]
EXP = "r0102601001001001001_0001"
ROLLS = [(13, 29), (-41, 17), (101, -53)]
EDGES_T = [0, 1022, 2044, 3066, 4088]
EDGES_B = list(range(0, 4088, 511)) + [4088]
EXEMPLARS = {"wfi01", "wfi07", "wfi18"}
OUT = "work/muse_1026flatpix"


def excess_bracket(var_wins, v_err):
    def sq(v):
        return float(np.sqrt(max(v, 0.0))) if np.isfinite(v) else np.nan
    return (sq(var_wins - v_err), sq(var_wins - 1.21 * v_err), sq(var_wins - 0.81 * v_err))


def band_stats(hsub, hvsub, esub):
    _raw, rms_w, _med, _sig, n = FL.winsor_stats(hsub, hvsub)
    if n < 2 or not np.isfinite(rms_w):
        return dict(n=int(n), a_pix=np.nan, a_err=np.nan, a_ex=np.nan)
    ev = esub[hvsub].astype(np.float64)
    ev = ev[np.isfinite(ev)]
    v_err = float((63.0 / 64.0) * np.mean(ev ** 2)) if len(ev) else np.nan
    a_ex, _lo, _hi = excess_bracket(rms_w ** 2, v_err)
    return dict(n=int(n), a_pix=float(rms_w), a_err=float(np.sqrt(v_err)) if np.isfinite(v_err) else np.nan,
                a_ex=float(a_ex))


def process_det(det, di):
    row = dict(filt=FILT, det=det, exp=EXP, det_index=int(di), status="ERROR")
    f, uP, uB, e, info = FL.frame_f(EXP, det, FILT)
    row.update(frac_usable0=info["frac_usable0"], fracP=info["fracP"], fracB=info["fracB"],
               ncat=info["ncat"], plane_a=info["plane_a"], plane_bx=info["plane_bx"],
               plane_by=info["plane_by"])
    if info["frac_usable0"] < 0.10:
        row["status"] = "BADQ_frac"
        return row, []
    row["status"] = "OK"
    Hm, hv = FL.H8(f, uP)
    Hb, hvb = FL.H8(f, uB)
    rms_raw, a_pix, med_h, sig_h, n_h = FL.winsor_stats(Hm, hv)
    _r2, a_pix_b, _mb, _sb, n_hb = FL.winsor_stats(Hb, hvb)
    ev = e[hv].astype(np.float64); ev = ev[np.isfinite(ev)]
    v_err = float((63.0 / 64.0) * np.mean(ev ** 2)) if len(ev) else np.nan
    evb = e[hvb].astype(np.float64); evb = evb[np.isfinite(evb)]
    v_err_b = float((63.0 / 64.0) * np.mean(evb ** 2)) if len(evb) else np.nan
    var_wins = float(a_pix ** 2) if np.isfinite(a_pix) else np.nan
    var_wins_b = float(a_pix_b ** 2) if np.isfinite(a_pix_b) else np.nan
    a_ex, a_ex_lo, a_ex_hi = excess_bracket(var_wins, v_err)
    a_ex_b, a_ex_lo_b, a_ex_hi_b = excess_bracket(var_wins_b, v_err_b)
    r_brightcorr = FL.pearson(Hm, Hb, hv & hvb)
    # C1 err-shuffle (degenerate mechanics check, frozen statement)
    rng1 = np.random.default_rng(20261214 + int(di))
    v_sh = []
    for _ in range(20):
        perm = rng1.permutation(len(ev))
        v_sh.append(float((63.0 / 64.0) * np.mean(ev[perm] ** 2)))
    v_sh = np.array(v_sh)
    # C2 pixel permutation of H (RMS invariant by construction)
    hv_vals = Hm[hv].astype(np.float64)
    hv_vals = hv_vals[np.isfinite(hv_vals)]
    rng2 = np.random.default_rng(20261215 + int(di))
    perm_rms = []
    for _ in range(5):
        pv = hv_vals[rng2.permutation(len(hv_vals))]
        med_p = float(np.median(pv))
        perm_rms.append(float(np.sqrt(np.mean((pv - med_p) ** 2))))
    del hv_vals
    perm_rms_maxdev = float(np.max(np.abs(np.array(perm_rms) - rms_raw))) if perm_rms and np.isfinite(rms_raw) else np.nan
    # C3 rolls
    r_rolls = []
    for (dy, dx) in ROLLS:
        Hr = np.roll(Hm, shift=(dy, dx), axis=(0, 1))
        hvr = np.roll(hv, shift=(dy, dx), axis=(0, 1))
        r_rolls.append(FL.pearson(Hm, Hr, hv & hvr))
        del Hr, hvr
    r_roll_med = float(np.median([abs(x) for x in r_rolls if np.isfinite(x)])) if r_rolls else np.nan
    r_roll_max = float(np.max([abs(x) for x in r_rolls if np.isfinite(x)])) if r_rolls else np.nan
    rotm = hv & hv[::-1, ::-1]
    r_rot = FL.pearson(Hm, Hm[::-1, ::-1], rotm) if int(rotm.sum()) > 100 else np.nan
    measurable_sf = bool(n_h >= 1000000 and info["frac_usable0"] >= 0.10)
    row.update(
        n_Hvalid=int(n_h), frac_Hvalid=float(n_h / (H * W)),
        n_Hvalid_bright=int(n_hb),
        A_pix_raw=rms_raw, A_pix=a_pix, median_H=med_h, robust_sigma_H=sig_h,
        V_err=v_err, A_err=float(np.sqrt(v_err)) if np.isfinite(v_err) and v_err >= 0 else np.nan,
        var_wins=var_wins, A_ex=a_ex, A_ex_lo=a_ex_lo, A_ex_hi=a_ex_hi,
        UL_model=a_ex_hi, UL_total=a_pix,
        A_pix_b=a_pix_b, A_err_b=float(np.sqrt(v_err_b)) if np.isfinite(v_err_b) and v_err_b >= 0 else np.nan,
        A_ex_b=a_ex_b, A_ex_lo_b=a_ex_lo_b, A_ex_hi_b=a_ex_hi_b,
        r_brightcorr=r_brightcorr, r_rot=r_rot,
        C1_Verr_shuffle_med=float(np.median(v_sh)), C1_Verr_shuffle_std=float(np.std(v_sh)),
        C2_perm_rms_maxdev=perm_rms_maxdev,
        r_roll1=r_rolls[0], r_roll2=r_rolls[1], r_roll3=r_rolls[2],
        abs_r_roll_med=r_roll_med, abs_r_roll_max=r_roll_max,
        measurable_singleframe=measurable_sf,
        verdict=("UNMEASURABLE-FOR-REPRODUCIBILITY" if measurable_sf else "UNMEASURABLE-SINGLEFRAME"))
    # bands
    band_rows = []
    tiles_pos = 0
    for iy in range(4):
        for ix in range(4):
            ys, ye = EDGES_T[iy], EDGES_T[iy + 1]; xs, xe = EDGES_T[ix], EDGES_T[ix + 1]
            bs = band_stats(Hm[ys:ye, xs:xe], hv[ys:ye, xs:xe], e[ys:ye, xs:xe])
            if np.isfinite(bs["a_pix"]) and np.isfinite(bs["a_err"]) and bs["a_pix"] ** 2 > bs["a_err"] ** 2:
                tiles_pos += 1
            band_rows.append(dict(filt=FILT, det=det, band_kind="tile",
                                  band_index=int(iy * 4 + ix), **bs))
    for ib in range(8):
        ys, ye = EDGES_B[ib], EDGES_B[ib + 1]
        bs = band_stats(Hm[ys:ye, :], hv[ys:ye, :], e[ys:ye, :])
        band_rows.append(dict(filt=FILT, det=det, band_kind="rowband", band_index=int(ib), **bs))
        xs, xe = EDGES_B[ib], EDGES_B[ib + 1]
        bs = band_stats(Hm[:, xs:xe], hv[:, xs:xe], e[:, xs:xe])
        band_rows.append(dict(filt=FILT, det=det, band_kind="colband", band_index=int(ib), **bs))
    row["tiles_excess_pos"] = int(tiles_pos)
    os.makedirs(f"{OUT}/stride4", exist_ok=True)
    s4 = np.where(hv, Hm, np.nan).astype(np.float32)[::4, ::4]
    np.savez_compressed(f"{OUT}/stride4/{FILT}_{det}.npz", H_s4=s4, hv_s4=hv[::4, ::4])
    if det in EXEMPLARS:
        os.makedirs(f"{OUT}/crops", exist_ok=True)
        sl = np.s_[1532:2556, 1532:2556]
        np.savez_compressed(f"{OUT}/crops/exemplar_{det}.npz",
                            f=f[sl], H=Hm[sl], Hbright=Hb[sl], hv=hv[sl], hvb=hvb[sl], e=e[sl])
    del f, uP, uB, e, Hm, Hb, hv, hvb
    return row, band_rows


def main():
    plan = pd.read_csv(f"{OUT}/detexp_plan.csv", dtype={"exp": str})
    dets = [d for d in DETS if d in set(plan.det.astype(str))]
    dpath, bpath = f"{OUT}/detectors.csv", f"{OUT}/bands.csv"
    done = set()
    if os.path.exists(dpath) and os.path.getsize(dpath) > 0:
        old = pd.read_csv(dpath)
        done = set(old.det.astype(str))
        print(f"resume: {len(done)} detectors done", flush=True)
    det_cols = None
    band_cols = ["filt", "det", "band_kind", "band_index", "n", "a_pix", "a_err", "a_ex"]
    df = open(dpath, "a", buffering=1); bf = open(bpath, "a", buffering=1)
    t0 = time.time()
    for di, det in enumerate(dets):
        if det in done:
            continue
        try:
            grow, band_rows = process_det(det, di)
        except Exception:
            traceback.print_exc(); continue
        if det_cols is None:
            det_cols = (pd.read_csv(dpath, nrows=0).columns.tolist()
                        if os.path.exists(dpath) and os.path.getsize(dpath) > 0 else list(grow.keys()))
        w = csvm.DictWriter(df, fieldnames=det_cols, extrasaction="ignore")
        if df.tell() == 0:
            w.writeheader()
        w.writerow({c: grow.get(c, "") for c in det_cols})
        wb = csvm.DictWriter(bf, fieldnames=band_cols, extrasaction="ignore")
        if bf.tell() == 0:
            wb.writeheader()
        for br in band_rows:
            wb.writerow({c: br.get(c, "") for c in band_cols})
        print(f"[{di+1}/18] {det} {grow.get('status')} {grow.get('verdict')} "
              f"A_pix={grow.get('A_pix')} A_err={grow.get('A_err')} A_ex={grow.get('A_ex')} "
              f"tiles_pos={grow.get('tiles_excess_pos')} {round(time.time()-t0)}s", flush=True)
    df.close(); bf.close()
    print("DONE", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
