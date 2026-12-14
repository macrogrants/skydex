"""muse_eclipticflatpix 01_measure: per-(prog,texp,filt,det) per-pixel stacks.

Frozen RULES.md estimator: sample/grids/planes reused read-only from
muse_eclipticskyflat; new L2/L4 range reads in memory only. Per group
the units (T307: 4 epochs; T120/T294: 3 strip units) are accumulated
into early/late half sums (primary and bright variants); a half-mean
pixel is valid iff usable in all ok frames of that half. Computes H8
high-pass split-half covariance (gated headline), raw all-scale
covariance (descriptive), post-hoc shift/permutation nulls on the H8
late map, bright and rotation controls, 16 tile band covariances,
saves stride-4 full primary/bright H8 maps (analysis intermediates
for 02_analyze, deleted there) and appends one resumable CSV row per
group. TexP classes are never pooled anywhere in this script."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback, csv as csvm
sys.path.insert(0, "code/muse_eclipticflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_eclipticflatpix"
MAPS4 = f"{W}/maps_stride4"
os.makedirs(MAPS4, exist_ok=True)
SHIFTS = [(13, 29), (-41, 17), (101, -53)]
H = Wd = 4088
EDGES_T = [0, 1022, 2044, 3066, 4088]


def H8(M, V):
    """Frozen H8 high-pass (lmcflatpix Amendment H1 operator): subtract
    aligned 8x8 block mean (block valid iff >=32/64 V-pixels)."""
    Hh, Ww = M.shape
    X = np.where(V, M, 0.0).astype(np.float32)
    Xr = X.reshape(Hh // 8, 8, Ww // 8, 8); Vr = V.reshape(Hh // 8, 8, Ww // 8, 8)
    cnt = Vr.sum(axis=(1, 3)); s = Xr.sum(axis=(1, 3))
    bm = np.where(cnt >= 32, s / np.maximum(cnt, 1), np.nan).astype(np.float32)
    bmp = np.repeat(np.repeat(bm, 8, axis=0), 8, axis=1)
    hp = (M - bmp).astype(np.float32)
    vcnt = np.repeat(np.repeat(cnt, 8, axis=0), 8, axis=1)
    valid = V & (vcnt >= 32) & np.isfinite(bmp)
    return hp, valid


def cov_stats(a2d, b2d, mask):
    av = a2d[mask].astype(np.float64)
    bv = b2d[mask].astype(np.float64)
    if len(av) < 1000:
        return dict(n=int(len(av)), cov=np.nan, r=np.nan, rmsa=np.nan, rmsb=np.nan)
    am, bm = av.mean(), bv.mean()
    da, db = av - am, bv - bm
    cov = float(np.mean(da * db))
    sa, sb = float(np.std(av)), float(np.std(bv))
    return dict(n=int(len(av)), cov=cov, r=cov / (sa * sb) if sa > 0 and sb > 0 else np.nan,
                rmsa=sa, rmsb=sb, am=am, bm=bm)


def pearson_stride2(x, y):
    xs = x[::2, ::2].ravel()
    ys = y[::2, ::2].ravel()
    m = np.isfinite(xs) & np.isfinite(ys)
    if int(m.sum()) < 1000:
        return np.nan, int(m.sum())
    xv, yv = xs[m].astype(np.float64), ys[m].astype(np.float64)
    return float(np.corrcoef(xv, yv)[0, 1]), int(m.sum())


def process_group(prog, texp, filt, det, units, gidx, frames_meta):
    # units: list of dicts {exp, unit_id, date} chronological/strip order
    n_units = len(units)
    early_idx = [0, 1] if n_units >= 2 else [0]
    late_idx = list(range(2, n_units)) if n_units > 2 else ([1] if n_units == 2 else [])
    sums = {k: np.zeros((H, Wd), np.float32) for k in ("Pe", "Pl", "Be", "Bl")}
    cnts = {k: np.zeros((H, Wd), np.uint8) for k in ("Pe", "Pl", "Be", "Bl")}
    frame_rows = []
    n_ok = {0: 0, 1: 0}
    n_badq = 0
    for ei, u in enumerate(units):
        exp = str(u["exp"])
        half = 0 if ei in early_idx else 1
        meta = frames_meta.get((exp, det, filt))
        tag = "ERROR"
        try:
            if meta is None:
                raise ValueError("missing frames_new row")
            if str(meta["status"]) != "OK" or str(meta["badq"]).strip() not in ("", "nan", "NaN"):
                tag = f"SKIP_frames_{meta['status']}_{meta['badq']}"
                raise RuntimeError(tag)
            fP, fB, uP, uB, info = L.frame_f(exp, det, filt, prog)
            if info["frac_usable0"] < 0.10:
                tag = "BADQ_frac"
                frame_rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, exp=exp,
                                       unit_id=u["unit_id"], half=half, status=tag,
                                       frac_usable0=info["frac_usable0"], fracP=info["fracP"], fracB=info["fracB"],
                                       ncat=info["ncat"]))
                n_badq += 1
                del fP, fB, uP, uB
                continue
            suf = "Pe" if half == 0 else "Pl"
            sums[suf][uP] += fP[uP]; cnts[suf][uP] += 1
            sufb = "Be" if half == 0 else "Bl"
            sums[sufb][uB] += fB[uB]; cnts[sufb][uB] += 1
            n_ok[half] += 1
            frame_rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, exp=exp,
                                   unit_id=u["unit_id"], half=half, status="OK",
                                   frac_usable0=info["frac_usable0"], fracP=info["fracP"], fracB=info["fracB"],
                                   ncat=info["ncat"]))
            del fP, fB, uP, uB
        except RuntimeError:
            n_badq += 1
            frame_rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, exp=exp,
                                   unit_id=u["unit_id"], half=half, status=tag))
        except Exception as e:
            n_badq += 1
            frame_rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, exp=exp,
                                   unit_id=u["unit_id"], half=half, status="ERROR",
                                   badq=f"{type(e).__name__}: {str(e)[:160]}"))
            traceback.print_exc()
    ne, nl = n_ok[0], n_ok[1]

    def half_maps(suf):
        A = np.full((H, Wd), np.nan, np.float32)
        B = np.full((H, Wd), np.nan, np.float32)
        me = (cnts[suf + "e"] == ne) if ne > 0 else np.zeros((H, Wd), bool)
        ml = (cnts[suf + "l"] == nl) if nl > 0 else np.zeros((H, Wd), bool)
        A[me] = sums[suf + "e"][me] / float(ne)
        B[ml] = sums[suf + "l"][ml] / float(nl)
        full = np.full((H, Wd), np.nan, np.float32)
        mf = me & ml
        cntT = cnts[suf + "e"].astype(np.float32) + cnts[suf + "l"].astype(np.float32)
        full[mf] = (sums[suf + "e"][mf] + sums[suf + "l"][mf]) / cntT[mf]
        return A, B, full, me, ml, mf

    A, B, F, ve_m, vl_m, vf_m = half_maps("P")
    AB, BB, FB, veb_m, vlb_m, vfb_m = half_maps("B")
    del sums, cnts
    # H8 maps and validity
    Ah, vah = H8(A, ve_m); Bh, vbh = H8(B, vl_m); Fh, vfh = H8(F, vf_m)
    ABh, vabh = H8(AB, veb_m); BBh, vbbh = H8(BB, vlb_m); FBh, vfbh = H8(FB, vfb_m)
    # raw all-scale descriptive stats (gate nothing; RULES)
    st_raw = cov_stats(A, B, ve_m & vl_m)
    cov_raw, r_raw = st_raw["cov"], st_raw["r"]
    del A, B, F, AB, BB, FB
    Ch = vah & vbh
    st = cov_stats(Ah, Bh, Ch)
    cov = st["cov"]
    covrms = float(np.sqrt(cov)) if np.isfinite(cov) and cov > 0 else 0.0
    var_e = st["rmsa"] ** 2 if np.isfinite(st["rmsa"]) else np.nan
    var_l = st["rmsb"] ** 2 if np.isfinite(st["rmsb"]) else np.nan
    sigma_cov = float(np.sqrt(var_e * var_l / st["n"])) if st["n"] > 0 and np.isfinite(var_e) and np.isfinite(var_l) else np.nan
    # nulls: 3 shifts of Bh + 2 permutations over Ch
    sh_covs, perm_rs = [], []
    if st["n"] >= 1000:
        av_all = Ah[Ch].astype(np.float64)
        amean = av_all.mean()
        for (dr, dc) in SHIFTS:
            Br = np.roll(Bh, (dr, dc), axis=(0, 1))
            Vr = np.roll(vbh, (dr, dc), axis=(0, 1))
            ms = Ch & Vr
            av = Ah[ms].astype(np.float64); bv = Br[ms].astype(np.float64)
            sh_covs.append(float(np.mean((av - av.mean()) * (bv - bv.mean()))))
            del Br, Vr, av, bv
        bv0 = Bh[Ch].astype(np.float64)
        bmean = bv0.mean()
        for ri in range(2):
            rng = np.random.default_rng(20261214 + 1000 * int(gidx) + ri)
            bv = rng.permutation(bv0)
            c = float(np.mean((av_all - amean) * (bv - bmean)))
            sh_covs.append(c)
            if np.isfinite(c) and np.isfinite(var_e) and np.isfinite(var_l) and var_e > 0 and var_l > 0:
                perm_rs.append(c / float(np.sqrt(var_e * var_l)))
        del av_all, bv0
    cov_null_med = float(np.median([abs(c) for c in sh_covs[:3]])) if len(sh_covs) >= 3 else np.nan
    shmax_amp = float(np.sqrt(max([c for c in sh_covs if c > 0], default=0.0)))
    r_perm_p95 = float(np.percentile(perm_rs, 95)) if perm_rs else np.nan
    # bright variant H8
    Cbh = vabh & vbbh
    stb = cov_stats(ABh, BBh, Cbh)
    covb = stb["cov"]
    covrms_b = float(np.sqrt(covb)) if np.isfinite(covb) and covb > 0 else 0.0
    # full-map correlations (stride2, H8 maps; NaN outside validity)
    Fh_full = np.where(vfh, Fh, np.nan).astype(np.float32)
    FBh_full = np.where(vfbh, FBh, np.nan).astype(np.float32)
    r_bright, n_bright = pearson_stride2(Fh_full, FBh_full)
    r_rot, n_rot = pearson_stride2(Fh_full, Fh_full[::-1, ::-1].copy())
    prim_h = vfh & vah & vbh
    a_pix = float(np.sqrt(np.mean((Fh_full[prim_h] - np.median(Fh_full[prim_h])) ** 2))) if int(prim_h.sum()) > 1000 else np.nan
    # tiles on H8
    tile_pos = 0; tile_arepros = []
    for iy in range(4):
        for ix in range(4):
            ys, ye, xs, xe = EDGES_T[iy], EDGES_T[iy + 1], EDGES_T[ix], EDGES_T[ix + 1]
            m = Ch[ys:ye, xs:xe]
            c = cov_stats(Ah[ys:ye, xs:xe], Bh[ys:ye, xs:xe], m)["cov"]
            if np.isfinite(c) and c > 0:
                tile_pos += 1
            tile_arepros.append(float(np.sqrt(max(c, 0.0))) if np.isfinite(c) else np.nan)
    med_tile = float(np.nanmedian(tile_arepros)) if tile_arepros else np.nan
    floor_cov = max(cov_null_med, sigma_cov) if np.isfinite(cov_null_med) and np.isfinite(sigma_cov) else np.nan
    floor_amp = float(np.sqrt(floor_cov)) if np.isfinite(floor_cov) and floor_cov >= 0 else np.nan
    measurable = bool(n_badq == 0 and ne > 0 and nl > 0 and st["n"] >= 1000000 and stb["n"] >= 1000000)
    # stride-4 maps for 02_analyze cross correlations (within texp class only there)
    np.savez_compressed(f"{MAPS4}/{prog}_{texp}_{filt}_{det}.npz",
                        Fh4=Fh_full[::4, ::4].copy(), FBh4=FBh_full[::4, ::4].copy())
    row = dict(prog=int(prog), texp_class=str(texp), filt=str(filt), det=str(det), gidx=int(gidx),
               n_units=int(n_units), n_ok_early=int(ne), n_ok_late=int(nl), n_badq=int(n_badq),
               any_badq=bool(n_badq > 0), common_h=int(st["n"]), common_bh=int(stb["n"]),
               measurable=measurable,
               cov_h=cov, covRMS_h_1e3=1000 * covrms, r_h=st["r"],
               var_early_h=var_e, var_late_h=var_l, sigma_cov=sigma_cov,
               cov_null_med=cov_null_med, shmax_amp_1e3=1000 * shmax_amp,
               floor_amp_1e3=1000 * floor_amp if np.isfinite(floor_amp) else np.nan,
               null_covs=";".join(f"{c:.6e}" for c in sh_covs),
               r_perm_p95=r_perm_p95,
               cov_bh=covb, covRMS_bh_1e3=1000 * covrms_b, r_bh=stb["r"],
               r_brightcorr_h=r_bright, n_brightcorr=int(n_bright),
               r_rot_h=r_rot, n_rot=int(n_rot),
               A_pix_h_1e3=1000 * a_pix if np.isfinite(a_pix) else np.nan,
               cov_raw=cov_raw, r_raw=r_raw,
               tiles_cov_pos=int(tile_pos), median_tile_A_repro_1e3=1000 * med_tile if np.isfinite(med_tile) else np.nan)
    del Ah, Bh, Fh, ABh, BBh, FBh, Fh_full, FBh_full
    return row, frame_rows


def main():
    sample = pd.read_csv("work/muse_eclipticskyflat/sample.csv", dtype={"exp": str})
    sample = sample.sort_values(["prog", "texp_class", "filt", "start"])
    frames = pd.read_csv("work/muse_eclipticskyflat/frames_new.csv", dtype={"exp": str})
    frames_meta = {}
    for r in frames.to_dict("records"):
        frames_meta[(str(r["exp"]), str(r["det"]), str(r["filt"]))] = r
    groups = []
    for (prog, texp, filt), sub in sample.groupby(["prog", "texp_class", "filt"], sort=True):
        units = [dict(exp=str(r.exp), unit_id=str(r.unit_id), date=str(r.date)) for r in sub.itertuples()]
        for d in range(1, 19):
            groups.append((int(prog), str(texp), str(filt), f"wfi{d:02d}", units))
    groups.sort(key=lambda g: (g[0], g[1], g[2], g[3]))
    outp = f"{W}/group_rows.csv"
    fpath = f"{W}/frame_rows.csv"
    bpath = f"{W}/tiles.csv"
    done = set()
    if os.path.exists(outp) and os.path.getsize(outp) > 0:
        old = pd.read_csv(outp, dtype={"filt": str, "det": str})
        done = set(zip(old["prog"].astype(int), old["texp_class"].astype(str), old["filt"], old["det"]))
        print(f"resume: {len(done)} groups done", flush=True)
    fout = open(outp, "a", buffering=1, newline="")
    ffout = open(fpath, "a", buffering=1, newline="")
    gw = fw = None
    t0 = time.time()
    for gidx, (prog, texp, filt, det, units) in enumerate(groups):
        if (prog, texp, filt, det) in done:
            continue
        try:
            row, frows = process_group(prog, texp, filt, det, units, gidx, frames_meta)
            st = "OK"
        except Exception as e:
            traceback.print_exc()
            row = dict(prog=prog, texp_class=texp, filt=filt, det=det, gidx=gidx,
                       n_units=len(units), n_ok_early=0, n_ok_late=0, n_badq=len(units),
                       any_badq=True, common_h=0, common_bh=0, measurable=False,
                       badq=f"{type(e).__name__}: {str(e)[:160]}")
            frows = []
            st = "ERROR"
        if gw is None:
            cols = pd.read_csv(outp, nrows=0).columns.tolist() if os.path.exists(outp) and os.path.getsize(outp) > 0 else list(row.keys())
            gw = csvm.DictWriter(fout, fieldnames=cols, extrasaction="ignore")
            if fout.tell() == 0:
                gw.writeheader()
            fcols = pd.read_csv(fpath, nrows=0).columns.tolist() if os.path.exists(fpath) and os.path.getsize(fpath) > 0 else \
                (list(frows[0].keys()) if frows else ["prog", "texp_class", "filt", "det", "exp", "unit_id", "half", "status", "frac_usable0", "fracP", "fracB", "ncat"])
            fw = csvm.DictWriter(ffout, fieldnames=fcols, extrasaction="ignore")
            if ffout.tell() == 0:
                fw.writeheader()
        gw.writerow({c: row.get(c, "") for c in gw.fieldnames})
        for fr in frows:
            fw.writerow({c: fr.get(c, "") for c in fw.fieldnames})
        print(f"[{gidx+1}/{len(groups)}] {prog} {texp} {filt} {det} {st} common_h={row.get('common_h')} "
              f"covRMS_1e3={row.get('covRMS_h_1e3')} elapsed={round(time.time()-t0)}s", flush=True)
    fout.close(); ffout.close()
    print("DONE", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
