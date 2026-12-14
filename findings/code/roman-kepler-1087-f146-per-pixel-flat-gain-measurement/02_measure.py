"""muse_kepflatpix 02_measure: per-pixel flat accumulators per detector
(frozen RULES.md). Detector-by-detector, resumable per detector.
For each detector: epoch A/B, random R1/R2 and bright-epoch per-pixel
sum/sumsq/count maps over the 36-exposure sample; then frozen
per-detector statistics (high-pass 128 px, clipped), spatial-shuffle
nulls (20), thumbnails/crops/subsample for cross-detector and figures,
and the stored 32x32 block grids. Full maps are NOT retained."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback, warnings
sys.path.insert(0, "code/muse_kepflatpix")
import numpy as np, pandas as pd
import pixlib

W = "work/muse_kepflatpix"
PROD = f"{W}/detprod"
DETS = [f"wfi{d:02d}" for d in range(1, 19)]


def rms(vals):
    v = np.asarray(vals, dtype=np.float64)
    v = v[np.isfinite(v)]
    return float(np.sqrt(np.mean(v * v))) if v.size else np.nan


def mean_map(s, c, mincnt):
    out = np.full(s.shape, np.nan, dtype=np.float32)
    m = c >= mincnt
    out[m] = (s[m] / np.maximum(c[m].astype(np.float32), 1.0)).astype(np.float32)
    return out, m


def main():
    os.makedirs(PROD, exist_ok=True)
    man = pd.read_csv(f"{W}/sample.csv", dtype={"exp": str})
    summ_path = f"{W}/summary_partial.csv"
    done_dets = set()
    if os.path.exists(summ_path):
        old = pd.read_csv(summ_path)
        done_dets = set(old.loc[old["status"] == "DONE", "det"].astype(str))
        print(f"resume: detectors done {sorted(done_dets)}", flush=True)
    frames_path = f"{W}/frames.csv"
    fout = open(frames_path, "a", buffering=1)
    fcols = ["exp", "det", "epoch", "rhalf", "start", "frac0", "nblocks", "plane_a",
             "bx", "by", "conv", "badq", "status"]
    if fout.tell() == 0:
        fout.write(",".join(fcols) + "\n")

    # frozen common subsample positions for cross-detector correlations
    sub_rng = np.random.default_rng(20261216)
    sub_idx = None

    for det in DETS:
        if det in done_dets and os.path.exists(f"{PROD}/{det}.npz"):
            print(f"skip {det} (done)", flush=True)
            continue
        tdet = time.time()
        acc = {}
        shape = None
        Gb_stack = []
        frame_rows = []
        n_ok = {"A": 0, "B": 0}
        for _, r in man.iterrows():
            exp = str(r["exp"]); epoch = str(r["epoch"]); rhalf = str(r["rhalf"])
            try:
                res = pixlib.measure_frame_full(exp, det)
                if shape is None:
                    shape = res["shape"]
                    for name in ("sumA", "sumB", "sqA", "sqB", "sumR1", "sumR2",
                                 "sumAb", "sumBb"):
                        acc[name] = np.zeros(shape, dtype=np.float32)
                    for name in ("cntA", "cntB", "cntR1", "cntR2", "cntAb", "cntBb"):
                        acc[name] = np.zeros(shape, dtype=np.uint16)
                    sub_idx = np.sort(sub_rng.choice(shape[0] * shape[1], size=262144, replace=False)) \
                        if sub_idx is None else sub_idx
                badq = (res["frac0"] < 0.10 or res["nblocks"] < 100 or not np.isfinite(res["conv"]))
                row = dict(exp=exp, det=det, epoch=epoch, rhalf=rhalf, start=str(r["start"]),
                           frac0=res["frac0"], nblocks=res["nblocks"], plane_a=res["plane"][0],
                           bx=res["plane"][1], by=res["plane"][2], conv=res["conv"],
                           badq=("BADQ" if badq else ""), status="OK")
                frame_rows.append(row)
                Gb_stack.append(res["G"].astype(np.float32))
                if badq:
                    continue
                n_ok[epoch] += 1
                f = res["f"]; u = res["usable"]
                fz = np.where(u, f, np.float32(0.0)).astype(np.float32)
                if epoch == "A":
                    acc["sumA"] += fz; acc["sqA"] += fz * fz; acc["cntA"] += u.astype(np.uint16)
                else:
                    acc["sumB"] += fz; acc["sqB"] += fz * fz; acc["cntB"] += u.astype(np.uint16)
                if rhalf == "R1":
                    acc["sumR1"] += fz; acc["cntR1"] += u.astype(np.uint16)
                else:
                    acc["sumR2"] += fz; acc["cntR2"] += u.astype(np.uint16)
                ub = res["usable_b"]
                fzb = np.where(ub, f, np.float32(0.0)).astype(np.float32)
                if epoch == "A":
                    acc["sumAb"] += fzb; acc["cntAb"] += ub.astype(np.uint16)
                else:
                    acc["sumBb"] += fzb; acc["cntBb"] += ub.astype(np.uint16)
                del res, f, fz, fzb
            except Exception as e:
                traceback.print_exc()
                det_short = f"{type(e).__name__}: {str(e)[:150]}"
                frame_rows.append(dict(exp=exp, det=det, epoch=epoch, rhalf=rhalf,
                                       start=str(r["start"]), frac0=np.nan, nblocks=0,
                                       plane_a=np.nan, bx=np.nan, by=np.nan, conv=np.nan,
                                       badq=det_short, status="ERROR"))
                Gb_stack.append(np.full((32, 32), np.nan, dtype=np.float32))
        for row in frame_rows:
            fout.write(",".join(str(row.get(c, "")) for c in fcols) + "\n")
        fout.flush()

        # ---- frozen per-detector statistics ----
        meanA, vA = mean_map(acc["sumA"], acc["cntA"], 12)
        meanB, vB = mean_map(acc["sumB"], acc["cntB"], 12)
        meanAb, vAb = mean_map(acc["sumAb"], acc["cntAb"], 12)
        meanBb, vBb = mean_map(acc["sumBb"], acc["cntBb"], 12)
        meanR1, vR1 = mean_map(acc["sumR1"], acc["cntR1"], 12)
        meanR2, vR2 = mean_map(acc["sumR2"], acc["cntR2"], 12)
        vall = (acc["cntA"] >= 12) & (acc["cntB"] >= 12)
        meanAll = np.full(shape, np.nan, dtype=np.float32)
        tot_c = (acc["cntA"].astype(np.float32) + acc["cntB"].astype(np.float32))
        meanAll[vall] = ((acc["sumA"][vall] + acc["sumB"][vall]) / tot_c[vall]).astype(np.float32)

        HA, vHA = pixlib.highpass(meanA, vA)
        HB, vHB = pixlib.highpass(meanB, vB)
        HAb, vHAb = pixlib.highpass(meanAb, vAb)
        HBb, vHBb = pixlib.highpass(meanBb, vBb)
        HR1, vHR1 = pixlib.highpass(meanR1, vR1)
        HR2, vHR2 = pixlib.highpass(meanR2, vR2)
        Hall, vHall = pixlib.highpass(meanAll, vall)

        lo, hi, medH, sigH = pixlib.clip_bounds(Hall, vHall, nsig=5.0)
        def C(H):
            return pixlib.apply_clip(H, lo, hi)
        Hall_c, HA_c, HB_c = C(Hall), C(HA), C(HB)
        HAb_c, HBb_c, HR1_c, HR2_c = C(HAb), C(HBb), C(HR1), C(HR2)

        A_pix = rms(Hall_c[vHall])
        A_pix_unclipped = rms(Hall[vHall])
        maskAB = vHA & vHB
        DH = (HA_c - HB_c)[maskAB]
        noise_rms = rms(DH) / 2.0
        excess = float(np.sqrt(max(A_pix ** 2 - noise_rms ** 2, 0.0))) if np.isfinite(A_pix) else np.nan
        r_epoch = pixlib.pearson(HA_c[maskAB], HB_c[maskAB])
        maskR = vHR1 & vHR2
        r_rand = pixlib.pearson(HR1_c[maskR], HR2_c[maskR])
        maskBb = vHAb & vHBb
        r_epoch_b = pixlib.pearson(HAb_c[maskBb], HBb_c[maskBb])
        vallb = (acc["cntAb"] >= 12) & (acc["cntBb"] >= 12)
        meanAllb = np.full(shape, np.nan, dtype=np.float32)
        tot_cb = (acc["cntAb"].astype(np.float32) + acc["cntBb"].astype(np.float32))
        meanAllb[vallb] = ((acc["sumAb"][vallb] + acc["sumBb"][vallb]) / tot_cb[vallb]).astype(np.float32)
        Hallb, vHallb = pixlib.highpass(meanAllb, vallb)
        A_pix_b = rms(C(Hallb)[vHallb])
        r_rot = pixlib.pearson(Hall_c[vHall], np.rot90(Hall_c, 2)[vHall])
        # raw descriptive
        med_raw = float(np.nanmedian(meanAll[vall])) if vall.any() else np.nan
        rms_raw = rms((meanAll[vall] - med_raw).astype(np.float64)) if vall.any() else np.nan
        r_epoch_raw = pixlib.pearson(meanA[vA & vB], meanB[vA & vB])
        # per-frame scatter (descriptive)
        def frame_sigma(s, sq, c):
            m = c >= 12
            var = (sq[m].astype(np.float64) - s[m].astype(np.float64) ** 2 / c[m]) / np.maximum(c[m] - 1, 1)
            var = np.maximum(var, 0.0)
            return float(np.median(np.sqrt(var))) if var.size else np.nan
        sig_frame = 0.5 * (frame_sigma(acc["sumA"], acc["sqA"], acc["cntA"]) +
                           frame_sigma(acc["sumB"], acc["sqB"], acc["cntB"]))
        # hot-pixel census (unclipped)
        hv = Hall[vHall & np.isfinite(Hall)] if vHall.any() else np.array([])
        frac5 = float(np.mean(np.abs(hv - medH) > 5 * sigH)) if hv.size else np.nan
        frac10 = float(np.mean(np.abs(hv - medH) > 10 * sigH)) if hv.size else np.nan
        # C1 spatial shuffle nulls (20)
        detidx = int(det[3:])
        a_vals = HA_c[maskAB].astype(np.float64); b_vals = HB_c[maskAB].astype(np.float64)
        r_sh = []
        for k in range(20):
            rng = np.random.default_rng(20261214 + 1000 * detidx + k)
            r_sh.append(pixlib.pearson(rng.permutation(a_vals), b_vals))
        r_sh = np.array(r_sh, dtype=float)
        valid_frac = float(vHall.sum()) / float(shape[0] * shape[1])

        # products: thumbnail (16-px bins), central crop, subsample, block grids
        crop = (slice(1532, 2556), slice(1532, 2556))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            Hc = Hall_c[:4080, :4080]
            thumb = np.nanmean(Hc.reshape(255, 16, 255, 16), axis=(1, 3)).astype(np.float32)
        np.savez_compressed(f"{PROD}/{det}.npz",
                            thumb_Hall=thumb,
                            crop_Hall=Hall_c[crop].astype(np.float32),
                            crop_HA=HA_c[crop].astype(np.float32),
                            crop_HB=HB_c[crop].astype(np.float32),
                            sub_idx=sub_idx.astype(np.int64),
                            sub_Hall=Hall_c.ravel()[sub_idx].astype(np.float32),
                            sub_valid=(vHall.ravel()[sub_idx] & np.isfinite(Hall_c.ravel()[sub_idx])),
                            block_grids=np.asarray(Gb_stack, dtype=np.float32),
                            r_shuffle=r_sh)
        row = dict(det=det, status="DONE", shape0=int(shape[0]), shape1=int(shape[1]),
                   n_ok_A=int(n_ok["A"]), n_ok_B=int(n_ok["B"]),
                   n_err=int(sum(1 for r0 in frame_rows if r0["status"] == "ERROR")),
                   n_badq=int(sum(1 for r0 in frame_rows if r0["status"] == "OK" and r0["badq"] == "BADQ")),
                   valid_frac=valid_frac,
                   A_pix_1e3=A_pix * 1e3, A_pix_unclipped_1e3=A_pix_unclipped * 1e3,
                   robust_sigma_1e3=sigH * 1e3, median_H_1e3=medH * 1e3,
                   noise_rms_1e3=noise_rms * 1e3, excess_rms_1e3=excess * 1e3,
                   sig_frame=sig_frame, r_epoch=r_epoch, r_rand=r_rand,
                   r_epoch_bright=r_epoch_b, A_pix_bright_1e3=A_pix_b * 1e3,
                   r_rot=r_rot, rms_raw_1e3=rms_raw * 1e3, r_epoch_raw=r_epoch_raw,
                   frac_gt5sig=frac5, frac_gt10sig=frac10,
                   r_shuffle_med=float(np.nanmedian(r_sh)),
                   r_shuffle_p95=float(np.nanpercentile(r_sh, 95)) if np.isfinite(r_sh).any() else np.nan,
                   clip_lo_1e3=lo * 1e3, clip_hi_1e3=hi * 1e3)
        cols = list(row.keys())
        wmode = "a" if os.path.exists(summ_path) else "w"
        hdr = (not os.path.exists(summ_path)) or os.path.getsize(summ_path) == 0
        with open(summ_path, wmode) as fh:
            if hdr:
                fh.write(",".join(cols) + "\n")
            fh.write(",".join(str(row.get(c, "")) for c in cols) + "\n")
        print(f"{det} DONE {time.time()-tdet:.0f}s A_pix={A_pix*1e3:.3f}e-3 noise={noise_rms*1e3:.3f}e-3 "
              f"r_epoch={r_epoch:.3f} r_rand={r_rand:.3f} valid={valid_frac:.3f}", flush=True)
        del acc, meanA, meanB, meanAll, HA, HB, Hall, Hall_c
    fout.close()
    print("MEASURE DONE", flush=True)


if __name__ == "__main__":
    main()
