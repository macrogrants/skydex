"""muse_eclipticskyflat 03_analyze: frozen per-(prog,texp,filt,det) statistics.

Adapted from muse_skyflat 03_analyze (identical estimator/statistics,
texp_class added to every grouping key; no pooling across exposure-time
classes). Inputs: work/muse_eclipticskyflat/{sample.csv,frames_new.csv,
grids/*.npz}. Slot geometry: L4 catalogue medians fetched once per
(prog,texp_class) from the public bucket and cached to slot_geometry.csv.
Outputs: maps_summary.csv, date_deltas.csv, focalplane_summary.csv,
leave_one_det_out.csv, xdet_rows.csv, xfilt_rows.csv, xt_rows.csv,
shuffle_dists.csv, maps_store.npz, focalplane_store.npz, controls_summary.txt.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq

W = "work/muse_eclipticskyflat"
DET_ORDER = [f"wfi{d:02d}" for d in range(1, 19)]
SEED = 20261214
N_SHUF = 20
N_FP_PERM = 1000
BUCKET = "https://stpubdata.s3.amazonaws.com/"

UU = (np.arange(32) * 128.0 + 64.0 - 2043.5) / 2043.5
VV = (np.arange(32) * 128.0 + 64.0 - 2043.5) / 2043.5
Ug, Vg = np.meshgrid(UU, VV)


def plane_fit(G):
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.nan, np.nan, np.nan
    u = Ug[ys, xs]
    v = Vg[ys, xs]
    A = np.column_stack([np.ones_like(u), u, v])
    coef, *_ = np.linalg.lstsq(A, G[ys, xs], rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2])


def fgrid(G):
    a, bx, by = plane_fit(G)
    if not np.isfinite(a) or a == 0:
        return np.full_like(G, np.nan)
    return (G - (a + bx * Ug + by * Vg)) / a


def arcmin_map(f32):
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4 * I:4 * I + 4, 4 * J:4 * J + 4]
            if int(np.isfinite(sub).sum()) >= 8:
                out[I, J] = float(np.nanmedian(sub))
    return out


def pear(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 8:
        return np.nan
    aa, bb = a[m], b[m]
    if aa.std() <= 0 or bb.std() <= 0:
        return np.nan
    return float(np.corrcoef(aa, bb)[0, 1])


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 8 else np.nan


def slot_geometry(man, prog, texp):
    cache = f"{W}/slot_geometry.csv"
    if os.path.exists(cache):
        s = pd.read_csv(cache)
        ss = s[(s.prog == prog) & (s.texp_class == texp)]
        if len(ss) == 18:
            ra0, dec0 = float(ss.ra_med.median()), float(ss.dec_med.median())
            cosd = np.cos(np.radians(dec0))
            dra = (ss.ra_med - ra0 + 180.0) % 360.0 - 180.0
            x = dra * cosd * 3600.0
            y = (ss.dec_med - dec0) * 3600.0
            return {d: (float(xx), float(yy)) for d, xx, yy in zip(ss.det, x, y)}
    mp = man[(man.prog == prog) & (man.texp_class == texp)].sort_values("start")
    exp0, filt0 = str(mp.iloc[0]["exp"]), str(mp.iloc[0]["filt"])
    rows = []
    sess = requests.Session(); sess.headers["User-Agent"] = "python-requests"
    for d in DET_ORDER:
        key = f"roman/public/{prog}/L4/{exp0}_{d}_{filt0.lower()}_cat.parquet"
        resp = sess.get(BUCKET + key, timeout=180); resp.raise_for_status()
        cat = pq.read_table(io.BytesIO(resp.content), columns=["ra", "dec"])
        rows.append(dict(prog=prog, texp_class=texp, det=d, exp=exp0, filt=filt0,
                         ra_med=float(np.median(cat.column("ra").to_numpy())),
                         dec_med=float(np.median(cat.column("dec").to_numpy()))))
    df = pd.DataFrame(rows)
    mode = "a" if os.path.exists(cache) else "w"
    df.to_csv(cache, mode=mode, header=(mode == "w"), index=False)
    return slot_geometry(man, prog, texp)


def main():
    fn = pd.read_csv(f"{W}/frames_new.csv", dtype={"exp": str})
    cols = ["prog", "filt", "texp_class", "unit_id", "unit_type", "epoch_count",
            "date", "exp", "det", "start", "mjd_mid", "exptime", "roll_ref",
            "conversion_megajanskys", "frac_usable0", "nblocks",
            "plane_a_njy_as2", "badq", "status", "source"]
    f = fn[[c for c in cols if c in fn.columns]].copy()
    f["prog"] = f["prog"].astype(int)
    f = f.sort_values(["texp_class", "prog", "filt", "det", "unit_id", "exp"]).reset_index(drop=True)
    f["fidx"] = np.arange(len(f))
    F = f[(f["status"] == "OK")].copy()
    F["badq_s"] = F["badq"].fillna("").astype(str).str.strip()
    F = F[F["badq_s"] != "BADQ"].copy()
    unit_meta = {}
    for r in F.itertuples():
        unit_meta[(r.prog, r.texp_class, r.filt, r.det, r.unit_id)] = r

    G_map, Gb_map, meta_map = {}, {}, {}
    for r in F.itertuples():
        fl = str(r.filt).lower()
        p = f"{W}/grids/{r.exp}_{r.det}_{fl}.npz"
        if not os.path.exists(p):
            continue
        z = np.load(p)
        k = (r.prog, r.texp_class, r.filt, r.det, r.unit_id)
        G_map[k] = z["G"]; Gb_map[k] = z["Gb"]; meta_map[k] = r.fidx

    keys = sorted(G_map.keys())
    groups = {}
    for k in keys:
        groups.setdefault((k[0], k[1], k[2], k[3]), []).append(k)
    for gk in groups:
        groups[gk] = sorted(groups[gk], key=lambda k: k[4])  # unit order

    R, Rb = {}, {}
    for gk, ks in groups.items():
        units = [k[4] for k in ks]
        nd = len(units)
        Gs = np.stack([G_map[k] for k in ks])
        A8 = np.stack([arcmin_map(fgrid(G_map[k])) for k in ks])
        valid = np.all(np.isfinite(A8), axis=0)
        rolls = np.array([unit_meta[k].roll_ref for k in ks], dtype=float)
        if nd < 2 or valid.sum() < 40:
            R[gk] = dict(n_units=nd, n_valid=int(valid.sum()), measurable=False, units=units, rolls=rolls)
        else:
            ne = int(np.ceil(nd / 2))
            F32 = np.stack([fgrid(G_map[k]) for k in ks])
            valid32 = np.all(np.isfinite(F32), axis=0)
            mean8 = np.nanmean(A8, axis=0); mean8[~valid] = np.nan
            mean32 = np.nanmean(F32, axis=0); mean32[~valid32] = np.nan
            e8 = np.nanmean(A8[:ne], axis=0); e8[~valid] = np.nan
            l8 = np.nanmean(A8[ne:], axis=0); l8[~valid] = np.nan
            R[gk] = dict(n_units=nd, n_valid=int(valid.sum()), measurable=True, units=units,
                         valid=valid, valid32=valid32, A8=A8, Gs=Gs, F32=F32,
                         mean8=mean8, mean32=mean32, early8=e8, late8=l8, rolls=rolls)
        A8b = np.stack([arcmin_map(fgrid(Gb_map[k])) for k in ks])
        validb = np.all(np.isfinite(A8b), axis=0)
        if nd >= 2 and validb.sum() >= 40:
            ne = int(np.ceil(nd / 2))
            mean8b = np.nanmean(A8b, axis=0); mean8b[~validb] = np.nan
            e8b = np.nanmean(A8b[:ne], axis=0); e8b[~validb] = np.nan
            l8b = np.nanmean(A8b[ne:], axis=0); l8b[~validb] = np.nan
            Rb[gk] = dict(measurable=True, mean8=mean8b, early8=e8b, late8=l8b)
        else:
            Rb[gk] = dict(measurable=False)

    S = {}
    for gk, d in R.items():
        if not d.get("measurable"):
            continue
        nd = d["n_units"]; ne = int(np.ceil(nd / 2))
        a8sh, rsh = [], []
        for real in range(N_SHUF):
            maps = []
            for di, k in enumerate(sorted(groups[gk], key=lambda k: k[4])):
                fidx = meta_map[k]
                rng = np.random.default_rng(SEED + 1000 * fidx + real)
                G = d["Gs"][di]
                vals = G[np.isfinite(G)]
                perm = rng.permutation(len(vals))
                Gsh = np.full_like(G, np.nan)
                Gsh[np.isfinite(G)] = vals[perm]
                maps.append(arcmin_map(fgrid(Gsh)))
            A8s = np.stack(maps)
            v = np.all(np.isfinite(A8s), axis=0)
            if v.sum() < 40:
                a8sh.append(np.nan); rsh.append(np.nan); continue
            m = np.nanmean(A8s, axis=0); m[~v] = np.nan
            a8sh.append(rms(m))
            e = np.nanmean(A8s[:ne], axis=0); e[~v] = np.nan
            l = np.nanmean(A8s[ne:], axis=0); l[~v] = np.nan
            rsh.append(pear(e, l))
        S[gk] = (np.array(a8sh), np.array(rsh))

    rows = []
    maps_store = {}
    for gk, d in sorted(R.items()):
        prog, texp, filt, det = gk
        k0 = groups[gk][0]
        um = unit_meta.get(k0)
        row = dict(prog=prog, texp_class=texp, filt=filt, det=det,
                   unit_type=str(um.unit_type) if um is not None else "",
                   epoch_count=int(um.epoch_count) if um is not None else 0,
                   n_units=d["n_units"], n_dates=d["n_units"], n_valid_bins=d.get("n_valid"),
                   units=";".join(d["units"]))
        if not d.get("measurable"):
            row.update(measurable=False, verdict="UNMEASURABLE", roll_spread_deg=np.nan)
            rows.append(row); continue
        A8 = rms(d["mean8"]) * 1e3
        A32 = rms(d["mean32"]) * 1e3
        r_split = pear(d["early8"], d["late8"])
        a8sh, rsh = S[gk]
        a8sh_med = float(np.nanmedian(a8sh)) * 1e3
        fin = rsh[np.isfinite(rsh)]
        rsh_p95 = float(np.nanpercentile(fin, 95)) if len(fin) else np.nan
        db = Rb[gk]
        if db.get("measurable"):
            A8b = rms(db["mean8"]) * 1e3
            r_split_b = pear(db["early8"], db["late8"])
        else:
            A8b, r_split_b = np.nan, np.nan
        r_rot = pear(d["mean8"], np.rot90(d["mean8"], 2))
        row.update(measurable=True,
                   roll_spread_deg=float(np.nanmax(d["rolls"]) - np.nanmin(d["rolls"])),
                   A8_1e3=A8, A32_1e3=A32, A8_shuffle_med_1e3=a8sh_med,
                   r_split=r_split, r_shuffle_p95=rsh_p95,
                   A8_bright_1e3=A8b, r_split_bright=r_split_b, r_rot=r_rot)
        g_noise = A8 > 2 * a8sh_med
        g_repro = (np.isfinite(r_split) and r_split >= 0.5 and
                   np.isfinite(rsh_p95) and r_split > rsh_p95)
        g_dil = (np.isfinite(A8b) and A8 > 0 and A8b / A8 >= 0.5 and
                 np.isfinite(r_split_b) and r_split_b >= 0.5)
        verdict = "REPRODUCIBLE-PATTERN" if (g_noise and g_repro and g_dil) else "NO-REPRODUCIBLE-PATTERN"
        row.update(gate_noise=bool(g_noise), gate_repro=bool(g_repro), gate_dilation=bool(g_dil),
                   verdict=verdict)
        rows.append(row)
        maps_store[f"{prog}_{texp}_{filt}_{det}"] = d["mean8"]
    M = pd.DataFrame(rows)

    def mv(gk):
        d = R.get(gk, {})
        if d.get("measurable"):
            return d["mean8"], d["valid"]
        return None, None

    xdet_rows, xfilt_rows, xt_rows = [], [], []
    for gk, d in sorted(R.items()):
        if not d.get("measurable"):
            continue
        prog, texp, filt, det = gk
        mi, vi = mv(gk)
        cors = []
        for detj in DET_ORDER:
            if detj == det:
                continue
            mj, vj = mv((prog, texp, filt, detj))
            if mj is None:
                continue
            both = vi & vj
            if both.sum() >= 20:
                cors.append(pear(mi[both], mj[both]))
        r_xdet = float(np.nanmedian(cors)) if cors else np.nan
        cf = []
        for gk2 in R:
            if gk2[0] != prog or gk2[1] != texp or gk2[3] != det or gk2[2] == filt:
                continue
            mj, vj = mv(gk2)
            if mj is None:
                continue
            both = vi & vj
            if both.sum() >= 20:
                cf.append(pear(mi[both], mj[both]))
        r_xfilt = float(np.nanmedian(cf)) if cf else np.nan
        sel = (M.prog == prog) & (M.texp_class == texp) & (M.filt == filt) & (M.det == det)
        M.loc[sel, "r_xdet"] = r_xdet
        M.loc[sel, "r_xfilt"] = r_xfilt
        xdet_rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, r_xdet=r_xdet, n_pairs=len(cors)))
        xfilt_rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, r_xfilt=r_xfilt, n_pairs=len(cf)))
        # D-XT descriptive cross-exptime-class (1020 only, never a gate)
        if prog == 1020:
            other = "P1020_T120" if texp == "P1020_T307" else "P1020_T307"
            if texp == "P1020_T307":
                mj, vj = mv((prog, other, filt, det))
                if mj is not None:
                    both = vi & vj
                    r_xt = pear(mi[both], mj[both]) if both.sum() >= 20 else np.nan
                    xt_rows.append(dict(prog=prog, filt=filt, det=det, texp_a=texp, texp_b=other,
                                        r_xt=r_xt, n_bins=int(both.sum())))

    def classify(r):
        if r["verdict"] != "REPRODUCIBLE-PATTERN":
            return ""
        rx = r.get("r_xdet", np.nan)
        if np.isfinite(rx) and r["r_split"] - rx >= 0.2:
            return "DETECTOR-SPECIFIC"
        if np.isfinite(rx) and rx >= r["r_split"] - 0.05:
            return "FIELD-COMMON"
        return "ORIGIN-UNRESOLVED"

    M["classification"] = M.apply(classify, axis=1)
    M["flag_symmetric"] = M.apply(
        lambda r: bool(r["verdict"] == "REPRODUCIBLE-PATTERN" and np.isfinite(r["r_rot"])
                       and r["r_rot"] >= r["r_split"]), axis=1)
    M["flag_filter_common"] = M.apply(
        lambda r: bool(r["verdict"] == "REPRODUCIBLE-PATTERN" and np.isfinite(r.get("r_xfilt", np.nan))
                       and r["r_xfilt"] >= 0.5), axis=1)

    loo = []
    for (prog, texp) in sorted(set(zip(M.prog, M.texp_class))):
        sub = M[(M.prog == prog) & (M.texp_class == texp) & (M.verdict == "REPRODUCIBLE-PATTERN")]
        for det in DET_ORDER:
            s2 = sub[sub.det != det]
            loo.append(dict(prog=prog, texp_class=texp, left_out=det,
                            med_A8_1e3=float(s2["A8_1e3"].median()) if len(s2) else np.nan,
                            n_repro=int(len(s2))))
    LOO = pd.DataFrame(loo)

    man = pd.read_csv(f"{W}/sample.csv", dtype={"exp": str})
    deltas = []
    for r in F.itertuples():
        k = (r.prog, r.texp_class, r.filt, r.det, r.unit_id)
        if k not in G_map:
            continue
        fg = fgrid(G_map[k])
        deltas.append(dict(prog=r.prog, texp_class=r.texp_class, filt=r.filt, det=r.det,
                           unit_id=r.unit_id, date=r.date, exp=r.exp,
                           unit_type=r.unit_type, epoch_count=int(r.epoch_count),
                           delta=float(np.nanmean(fg)) if np.isfinite(fg).any() else np.nan,
                           level_asb_njy_as2=float(r.plane_a_njy_as2) * float(r.conversion_megajanskys)))
    D = pd.DataFrame(deltas)
    D.to_csv(f"{W}/date_deltas.csv", index=False)

    fp_rows = []
    fp_store = {}
    for (prog, texp) in sorted(set(zip(D.prog, D.texp_class))):
        slots = slot_geometry(man, int(prog), str(texp))
        for filt in sorted(D[(D.prog == prog) & (D.texp_class == texp)].filt.unique()):
            g = D[(D.prog == prog) & (D.texp_class == texp) & (D.filt == filt)]
            piv = g.pivot_table(index="unit_id", columns="det", values="delta")
            piv = piv[[c for c in DET_ORDER if c in piv.columns]]
            units_sorted = sorted(piv.index.tolist())
            piv = piv.loc[units_sorted]
            vecs = piv.to_numpy()
            ok = np.all(np.isfinite(vecs), axis=1)
            vecs = vecs[ok]
            if len(vecs) < 2:
                continue
            cors = [pear(vecs[i], vecs[j]) for i in range(len(vecs)) for j in range(i + 1, len(vecs))]
            c_fp = float(np.nanmean(cors))
            seed = SEED + 7 * int(prog) + (int(filt[1:]) if filt.startswith("F") else 0) + (107 if texp.endswith("T120") else 0)
            rng = np.random.default_rng(seed)
            nd, nslot = vecs.shape
            null = np.empty(N_FP_PERM)
            for t in range(N_FP_PERM):
                vp = np.empty_like(vecs)
                for i in range(nd):
                    vp[i] = vecs[i, rng.permutation(nslot)]
                cs = [pear(vp[i], vp[j]) for i in range(nd) for j in range(i + 1, nd)]
                null[t] = np.nanmean(cs)
            p99 = float(np.nanpercentile(null, 99))
            dbar = np.nanmean(vecs, axis=0)
            xs = np.array([slots[d][0] for d in piv.columns])
            ys = np.array([slots[d][1] for d in piv.columns])
            xk = (xs - xs.mean()) / 1000.0
            yk = (ys - ys.mean()) / 1000.0
            A = np.column_stack([np.ones(len(dbar)), xk, yk])
            coef, *_ = np.linalg.lstsq(A, dbar, rcond=None)
            resid = dbar - A @ coef
            grad_kas = float(np.hypot(coef[1], coef[2]))
            grad_deg_1e3 = grad_kas * 3.6 * 1e3
            rms_fp = float(np.sqrt(np.mean(resid ** 2)))
            gnull = np.empty(N_FP_PERM)
            for t in range(N_FP_PERM):
                db = dbar[rng.permutation(len(dbar))]
                c2, *_ = np.linalg.lstsq(A, db, rcond=None)
                gnull[t] = float(np.hypot(c2[1], c2[2])) * 3.6 * 1e3
            fp_rows.append(dict(prog=int(prog), texp_class=texp, filt=filt,
                                unit_type=str(g.unit_type.iloc[0]), epoch_count=int(g.epoch_count.iloc[0]),
                                n_units=len(vecs), n_dates=len(vecs), C_fp=c_fp,
                                C_fp_null_p99=p99,
                                grad_fp_1e3_per_deg=grad_deg_1e3,
                                grad_null_p95_1e3_per_deg=float(np.nanpercentile(gnull, 95)),
                                rms_about_plane_1e3=rms_fp * 1e3,
                                fp_pattern=bool(c_fp > p99)))
            fp_store[f"{int(prog)}_{texp}_{filt}"] = dict(dbar=dbar, xs=xs, ys=ys, dates=units_sorted)
    FP = pd.DataFrame(fp_rows)

    M = M.sort_values(["texp_class", "prog", "filt", "det"])
    M.to_csv(f"{W}/maps_summary.csv", index=False)
    FP.to_csv(f"{W}/focalplane_summary.csv", index=False)
    LOO.to_csv(f"{W}/leave_one_det_out.csv", index=False)
    pd.DataFrame(xdet_rows).to_csv(f"{W}/xdet_rows.csv", index=False)
    pd.DataFrame(xfilt_rows).to_csv(f"{W}/xfilt_rows.csv", index=False)
    pd.DataFrame(xt_rows).to_csv(f"{W}/xt_rows.csv", index=False)
    sh_rows = []
    fp_pass = 0; fp_tot = 0
    for gk, (a8sh, rsh) in S.items():
        drow = M[(M.prog == gk[0]) & (M.texp_class == gk[1]) & (M.filt == gk[2]) & (M.det == gk[3])]
        a8med = float(drow["A8_shuffle_med_1e3"].iloc[0]) if len(drow) else np.nan
        p95 = float(drow["r_shuffle_p95"].iloc[0]) if len(drow) else np.nan
        for i in range(len(a8sh)):
            a8v = a8sh[i] * 1e3 if np.isfinite(a8sh[i]) else np.nan
            passes = bool(np.isfinite(a8v) and np.isfinite(a8med) and a8v > 2 * a8med
                          and np.isfinite(rsh[i]) and rsh[i] >= 0.5 and np.isfinite(p95) and rsh[i] > p95)
            fp_pass += int(passes); fp_tot += 1
            sh_rows.append(dict(prog=gk[0], texp_class=gk[1], filt=gk[2], det=gk[3], real=i,
                                A8_sh_1e3=a8v, r_sh=rsh[i], passes_gates12=passes))
    pd.DataFrame(sh_rows).to_csv(f"{W}/shuffle_dists.csv", index=False)
    np.savez_compressed(f"{W}/maps_store.npz", **maps_store)
    fpflat = {}
    for k, v in fp_store.items():
        fpflat[f"{k}_dbar"] = v["dbar"]
        fpflat[f"{k}_xy"] = np.stack([v["xs"], v["ys"]])
    np.savez_compressed(f"{W}/focalplane_store.npz", **fpflat)

    lines = [f"muse_eclipticskyflat 03_analyze {pd.Timestamp.utcnow().isoformat()}",
             "grid units: data*SB (skyslope convention); analysis quantities fractional; texp classes never pooled",
             f"frames OK non-BADQ with grids: {len(G_map)} of {len(f)} rows total",
             f"(prog,texp,filt,det) groups: {len(R)}; measurable: {sum(1 for d in R.values() if d.get('measurable'))}",
             f"REPRODUCIBLE-PATTERN maps: {int((M.verdict == 'REPRODUCIBLE-PATTERN').sum())}",
             f"verdict counts: {M.verdict.value_counts().to_dict()}",
             f"classifications: { {k: int(v) for k, v in M.classification.value_counts().items()} }",
             f"flags: symmetric {int(M.flag_symmetric.sum())}, filter_common {int(M.flag_filter_common.sum())}",
             f"shuffle false positives (gates1+2): {fp_pass} of {fp_tot}",
             f"focal-plane FP-PATTERN (prog,texp,filt): {int(FP.fp_pattern.sum()) if len(FP) else 0} of {len(FP)}"]
    open(f"{W}/controls_summary.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
