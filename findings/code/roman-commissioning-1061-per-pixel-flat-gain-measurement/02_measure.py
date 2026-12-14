"""muse_1061flatpix 02_measure: per-(filter,detector) per-pixel flat
stacks and frozen statistics (RULES.md). 90 groups x 9 frames:
early=P01-P05, late=P06-P09. H8 high-pass gated stats, 3 shift nulls,
20-permutation subsample null, bands, bright variant. Stride-4 H8 full
maps + exemplar crops saved; resumable per group in groups.csv."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback, csv as csvm
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL

H = W = 4088
FILTS = ["F062", "F106", "F146", "F158", "F213"]
DETS = [f"wfi{i:02d}" for i in range(1, 19)]
SHIFTS = [(13, 29), (-41, 17), (101, -53)]
EDGES_T = [0, 1022, 2044, 3066, 4088]
EDGES_B = list(range(0, 4088, 511)) + [4088]
EXEMPLARS = {("F062", "wfi01"), ("F146", "wfi07"), ("F213", "wfi18")}
OUT = "work/muse_1061flatpix"


def meanmap(s, c):
    out = np.full((H, W), np.nan, dtype=np.float32)
    np.divide(s, c, out=out, where=c > 0)
    return out


def process_group(filt, det, rows, gi):
    sums = {k: np.zeros((H, W), dtype=np.float32) for k in ("e", "l", "eb", "lb")}
    cnts = {k: np.zeros((H, W), dtype=np.int16) for k in ("e", "l", "eb", "lb")}
    nok = {"early": 0, "late": 0}
    frame_rows = []
    for r in rows:
        exp = str(r["exp"]); half = str(r["half"]); pointing = str(r["pointing"])
        row = dict(filt=filt, det=det, exp=exp, pointing=pointing, half=half, status="ERROR")
        try:
            f, uP, uB, info = FL.frame_f(exp, det, filt)
            row.update(frac_usable0=info["frac_usable0"], fracP=info["fracP"],
                       fracB=info["fracB"], ncat=info["ncat"], plane_a=info["plane_a"],
                       status="OK" if info["frac_usable0"] >= 0.10 else "BADQ_frac")
            if info["frac_usable0"] < 0.10:
                frame_rows.append(row); continue
            nok[half] += 1
            suf = "e" if half == "early" else "l"
            sums[suf] += np.where(uP, f, 0.0).astype(np.float32); cnts[suf] += uP
            sums[suf + "b"] += np.where(uB, f, 0.0).astype(np.float32); cnts[suf + "b"] += uB
            del f, uP, uB
        except Exception as ex:
            row["status"] = f"ERROR_{type(ex).__name__}:{str(ex)[:140]}"
            traceback.print_exc()
        frame_rows.append(row)
    ce, cl = cnts["e"].astype(np.int32), cnts["l"].astype(np.int32)
    ceb, clb = cnts["eb"].astype(np.int32), cnts["lb"].astype(np.int32)
    cntT = ce + cl; cntTb = ceb + clb
    ve, vl = ce >= 2, cl >= 2
    veb, vlb = ceb >= 2, clb >= 2
    split = ve & vl; primary = split & (cntT >= 6)
    splitb = veb & vlb; primaryb = splitb & (cntTb >= 6)
    E, L, F = meanmap(sums["e"], ce), meanmap(sums["l"], cl), meanmap(sums["e"] + sums["l"], cntT)
    Eb, Lb, Fb = meanmap(sums["eb"], ceb), meanmap(sums["lb"], clb), meanmap(sums["eb"] + sums["lb"], cntTb)
    del sums
    Ehp, evh = FL.H8(E, ve); Lhp, lvh = FL.H8(L, vl); Fhp, fvh = FL.H8(F, cntT > 0)
    Ebhp, evbh = FL.H8(Eb, veb); Lbhp, lvbh = FL.H8(Lb, vlb); Fbhp, fvbh = FL.H8(Fb, cntTb > 0)
    split_hp = split & evh & lvh
    primary_hp = primary & split_hp & fvh
    splitb_hp = splitb & evbh & lvbh
    primaryb_hp = primaryb & splitb_hp & fvbh
    cov_raw, r_raw, _, _, nsp_raw = FL.cov_stats(E, L, split)
    cov, r, ve_v, vl_v, nsp = FL.cov_stats(Ehp, Lhp, split_hp)
    sigma_cov = float(np.sqrt(ve_v * vl_v / nsp)) if nsp > 0 and np.isfinite(ve_v) and np.isfinite(vl_v) else np.nan
    a_pix = FL.rms_about_median(Fhp, primary_hp)
    a_pix_raw = FL.rms_about_median(F, primary)
    covb, rb, _, _, nsb = FL.cov_stats(Ebhp, Lbhp, splitb_hp)
    r_brightcorr = FL.pearson(Fhp, Fbhp, primary_hp & primaryb_hp)
    # C1 shifts
    cov_sh = []; a_sh = []
    for (dy, dx) in SHIFTS:
        Lsh = np.roll(Lhp, shift=(dy, dx), axis=(0, 1))
        vsh = np.roll(lvh, shift=(dy, dx), axis=(0, 1))
        c_i, _, _, _, _ = FL.cov_stats(Ehp, Lsh, ve & vl & evh & vsh)
        cov_sh.append(c_i); a_sh.append(float(np.sqrt(max(c_i, 0.0))) if np.isfinite(c_i) else np.nan)
        del Lsh, vsh
    cov_shift_med = float(np.median([abs(c) for c in cov_sh])) if all(np.isfinite(cov_sh)) else np.nan
    # C2 permutations on subsample
    r_perm_p95 = r_perm_max = np.nan
    if nsp > 0:
        idx = np.flatnonzero(split_hp)[::64]
        ev = Ehp.ravel()[idx].astype(np.float64); lv = Lhp.ravel()[idx].astype(np.float64)
        ok = np.isfinite(ev) & np.isfinite(lv); ev, lv = ev[ok], lv[ok]
        if len(ev) > 100:
            rng = np.random.default_rng(20261214 + 1000 * int(gi))
            ec = ev - ev.mean(); lc0 = lv - lv.mean()
            den = np.sqrt((ec @ ec) * (lc0 @ lc0))
            if den > 0:
                rp = [float(ec @ lc0[rng.permutation(len(lc0))] / den) for _ in range(20)]
                r_perm_p95 = float(np.percentile(rp, 95)); r_perm_max = float(np.max(rp))
    # bands
    tile_cov_pos = 0; tile_arepros = []
    for iy in range(4):
        for ix in range(4):
            m = split_hp[EDGES_T[iy]:EDGES_T[iy + 1], EDGES_T[ix]:EDGES_T[ix + 1]]
            c, _, _, _, _ = FL.cov_stats(Ehp[EDGES_T[iy]:EDGES_T[iy + 1], EDGES_T[ix]:EDGES_T[ix + 1]],
                                         Lhp[EDGES_T[iy]:EDGES_T[iy + 1], EDGES_T[ix]:EDGES_T[ix + 1]], m)
            if np.isfinite(c) and c > 0:
                tile_cov_pos += 1
            tile_arepros.append(float(np.sqrt(max(c, 0.0))) if np.isfinite(c) else np.nan)
    med_tile_arepro = float(np.nanmedian(tile_arepros)) if tile_arepros else np.nan
    # rotation (descriptive)
    rotm = primary_hp & primary_hp[::-1, ::-1]
    r_rot = FL.pearson(Fhp, Fhp[::-1, ::-1], rotm) if int(rotm.sum()) > 100 else np.nan
    measurable = bool(nok["early"] >= 2 and nok["late"] >= 2 and nsp >= 1000000
                      and int(primary_hp.sum()) >= 1000000 and nsb >= 1000000)
    a_repro = float(np.sqrt(max(cov, 0.0))) if np.isfinite(cov) else np.nan
    a_reprob = float(np.sqrt(max(covb, 0.0))) if np.isfinite(covb) else np.nan
    floor_cov = max(cov_shift_med, sigma_cov) if np.isfinite(cov_shift_med) and np.isfinite(sigma_cov) else np.nan
    max_ash = float(np.nanmax(a_sh)) if a_sh and np.isfinite(a_sh).any() else np.nan
    gate1 = bool(measurable and np.isfinite(cov) and np.isfinite(floor_cov) and floor_cov > 0
                 and cov > 10 * floor_cov and np.isfinite(a_repro) and np.isfinite(max_ash)
                 and a_repro >= 2 * max_ash and a_repro >= 1e-3)
    gate2 = bool(tile_cov_pos >= 12 and np.isfinite(med_tile_arepro) and med_tile_arepro > 0)
    gate3 = bool(np.isfinite(r) and nsp > 0 and r > 5 / np.sqrt(nsp))
    gate4 = bool(np.isfinite(a_reprob) and np.isfinite(a_repro) and a_repro > 0
                 and a_reprob >= 0.5 * a_repro and np.isfinite(r_brightcorr) and r_brightcorr >= 0.5)
    verdict = ("REPRODUCIBLE-PERPIXEL-FLAT" if (measurable and gate1 and gate2 and gate3 and gate4)
               else ("UNMEASURABLE" if not measurable else "NO-REPRODUCIBLE-PERPIXEL-FLAT"))
    grow = dict(filt=filt, det=det, group_index=int(gi), n_sel=len(rows),
                n_ok_early=nok["early"], n_ok_late=nok["late"],
                n_split_hp=int(nsp), n_primary_hp=int(primary_hp.sum()), n_splitb_hp=int(nsb),
                frac_split_hp=float(nsp / (H * W)), frac_primary_hp=float(int(primary_hp.sum()) / (H * W)),
                A_pix=a_pix, A_pix_raw=a_pix_raw, cov_split=cov, A_repro=a_repro, r_split=r,
                var_early=ve_v, var_late=vl_v, sigma_cov=sigma_cov,
                cov_shift1=cov_sh[0], cov_shift2=cov_sh[1], cov_shift3=cov_sh[2],
                A_sh1=a_sh[0], A_sh2=a_sh[1], A_sh3=a_sh[2], cov_shift_med=cov_shift_med,
                max_A_sh=max_ash, floor_amp=float(np.sqrt(floor_cov)) if np.isfinite(floor_cov) and floor_cov >= 0 else np.nan,
                A_repro_b=a_reprob, r_split_b=rb, r_brightcorr=r_brightcorr,
                r_perm_p95=r_perm_p95, r_perm_max=r_perm_max, r_rot=r_rot,
                cov_raw=cov_raw, r_split_raw=r_raw,
                A_repro_raw=float(np.sqrt(max(cov_raw, 0.0))) if np.isfinite(cov_raw) else np.nan,
                tiles_cov_pos=int(tile_cov_pos), median_tile_A_repro=med_tile_arepro,
                gate1=gate1, gate2=gate2, gate3=gate3, gate4=gate4,
                measurable=measurable, verdict=verdict)
    # stride-4 H8 full map (intermediate for cross-det/filter in analyze)
    os.makedirs(f"{OUT}/stride4", exist_ok=True)
    s4 = np.where(fvh, Fhp, np.nan).astype(np.float32)[::4, ::4]
    np.savez_compressed(f"{OUT}/stride4/{filt}_{det}.npz", Fhp_s4=s4,
                        primary_hp_s4=primary_hp[::4, ::4])
    if (filt, det) in EXEMPLARS:
        os.makedirs(f"{OUT}/crops", exist_ok=True)
        sl = np.s_[1532:2556, 1532:2556]
        np.savez_compressed(f"{OUT}/crops/exemplar_{filt}_{det}.npz",
                            E=E[sl], L=L[sl], F=F[sl], Ehp=Ehp[sl], Lhp=Lhp[sl], Fhp=Fhp[sl],
                            cnt_e=cnts["e"][sl], cnt_l=cnts["l"][sl],
                            primary_hp=primary_hp[sl], split_hp=split_hp[sl])
    del E, L, F, Eb, Lb, Fb, Ehp, Lhp, Fhp, Ebhp, Lbhp, Fbhp, cnts
    return grow, frame_rows


def main():
    man = pd.read_csv(f"{OUT}/frames1061.csv", dtype={"exp": str})
    groups = [(f, d) for f in FILTS for d in DETS]
    gpath, fpath = f"{OUT}/groups.csv", f"{OUT}/frames_rows.csv"
    done = set()
    if os.path.exists(gpath) and os.path.getsize(gpath) > 0:
        old = pd.read_csv(gpath)
        done = set(zip(old.filt.astype(str), old.det.astype(str)))
        print(f"resume: {len(done)} groups done", flush=True)
    grow_cols = None
    frame_cols = ["filt", "det", "exp", "pointing", "half", "status",
                  "frac_usable0", "fracP", "fracB", "ncat", "plane_a"]
    gf = open(gpath, "a", buffering=1); ff = open(fpath, "a", buffering=1)
    t0 = time.time()
    for gi, (filt, det) in enumerate(groups):
        if (filt, det) in done:
            continue
        rows = man[(man.filt == filt)].sort_values("pointing_index").to_dict("records")
        try:
            grow, frame_rows = process_group(filt, det, rows, gi)
        except Exception:
            traceback.print_exc(); continue
        if grow_cols is None:
            grow_cols = (pd.read_csv(gpath, nrows=0).columns.tolist()
                         if os.path.exists(gpath) and os.path.getsize(gpath) > 0 else list(grow.keys()))
        w = csvm.DictWriter(gf, fieldnames=grow_cols, extrasaction="ignore")
        if gf.tell() == 0:
            w.writeheader()
        w.writerow({c: grow.get(c, "") for c in grow_cols})
        wf = csvm.DictWriter(ff, fieldnames=frame_cols, extrasaction="ignore")
        if ff.tell() == 0:
            wf.writeheader()
        for fr_ in frame_rows:
            wf.writerow({c: fr_.get(c, "") for c in frame_cols})
        print(f"[{gi+1}/90] {filt} {det} {grow['verdict']} A_pix={grow['A_pix']:.5f} "
              f"A_repro={grow['A_repro']:.5f} r={grow['r_split']:.4f} {round(time.time()-t0)}s", flush=True)
    gf.close(); ff.close()
    print("DONE", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
