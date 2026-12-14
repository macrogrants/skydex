"""muse_bulgegain 01_census: frozen per-(filter,detector) segment-step statistics.

Implements code/muse_bulgegain/RULES.md exactly (frozen 2026-12-14T14:19Z)
for bulge program 1054. Reuses work/muse_bulgeskyflat/grids/*.npz READ-ONLY
(G, Gb block-median grids; C, Cb counts) + frames_new.csv. No network
access. Observable: per-amplifier segment level steps in the fractional
post-plane residual f (identical fgrid to muse_bulgeskyflat 03_analyze).

Outputs (work/muse_bulgegain/):
  census_groups.csv    per (filt,det) group summary with all gate values
  census_steps.csv     per (filt,det,boundary) step mean, SE, significance
  census_report.txt    real-vs-control narrative + splits + planted
  census_store.npz     step profiles, levels, shuffle distributions
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgegain"
GRIDW = "work/muse_bulgeskyflat/grids"          # read-only reuse
FRAMES = "work/muse_bulgeskyflat/frames_new.csv"  # read-only reuse
DET_ORDER = [f"wfi{d:02d}" for d in range(1, 19)]
FILT_ORDER = sorted(["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"])
SEED = 20261214
N_SHUF = 20
MIN_ROWS = 16          # frozen: channel level valid iff >=16/32 rows finite
MIN_CHAN_VALID = 30    # frozen: measurable iff >=30/32 channels valid in >=3 exp
NC = 32                # channels

# --- identical fgrid to muse_bulgeskyflat 03_analyze (copied read-only) ---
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


def levels_from_f(f):
    """channel levels (median over rows per column) + row levels (rotated
    control) + per-frame channel SEs from row scatter. Frozen estimator."""
    lev = np.full(NC, np.nan)
    sev = np.full(NC, np.nan)
    for c in range(NC):
        col = f[:, c]
        m = np.isfinite(col)
        if m.sum() >= MIN_ROWS:
            v = col[m]
            lev[c] = float(np.median(v))
            mad = float(np.median(np.abs(v - np.median(v))))
            sev[c] = 1.4826 * mad / np.sqrt(m.sum())
    rlev = np.full(NC, np.nan)
    for r in range(NC):
        row = f[r, :]
        m = np.isfinite(row)
        if m.sum() >= MIN_ROWS:
            rlev[r] = float(np.median(row[m]))
    return lev, sev, rlev


def steps_from_levels(lev):
    return lev[1:] - lev[:-1]  # 31 steps


def main():
    os.makedirs(W, exist_ok=True)
    fn = pd.read_csv(FRAMES, dtype={"exp": str})
    fn = fn.sort_values(["filt", "det", "start", "exp"]).reset_index(drop=True)
    # group key order
    fn["det"] = pd.Categorical(fn["det"], categories=DET_ORDER, ordered=True)
    fn = fn.sort_values(["filt", "det", "start", "exp"]).reset_index(drop=True)
    frames = []
    print("loading %d grids read-only from %s" % (len(fn), GRIDW), flush=True)
    for i, r in enumerate(fn.itertuples()):
        p = f"{GRIDW}/{r.exp}_{r.det}_{r.filt.lower()}.npz"
        z = np.load(p)
        G = z["G"].astype(np.float64)
        Gb = z["Gb"].astype(np.float64)
        frames.append(dict(filt=r.filt, det=str(r.det), exp=r.exp, date=r.date,
                           start=r.start, mjd=r.mjd_mid,
                           f=fgrid(G), fb=fgrid(Gb), G=G, ok=(r.status == "OK")))
        if (i + 1) % 100 == 0:
            print("  loaded %d/%d" % (i + 1, len(fn)), flush=True)
    F = pd.DataFrame(frames)
    print("all %d frames loaded; f finite fraction median %.3f" %
          (len(F), float(np.median([np.isfinite(x).mean() for x in F.f]))), flush=True)

    # ---------- per-frame levels/steps ----------
    def frame_stats(f):
        lev, sev, rlev = levels_from_f(f)
        return lev, sev, steps_from_levels(lev), steps_from_levels(rlev)

    rec = []
    for r in F.itertuples():
        lev, sev, st, rst = frame_stats(r.f)
        levb, sevb, stb, rstb = frame_stats(r.fb)
        rec.append(dict(filt=r.filt, det=r.det, exp=r.exp, date=r.date, start=r.start,
                        lev=lev, sev=sev, st=st, rst=rst,
                        levb=levb, stb=stb))
    R = pd.DataFrame(rec)

    # ---------- group aggregation ----------
    def group_steps(sub, col="st", sevc="sev"):
        """mean step profile + SEs (max of empirical, formal). Returns
        (steps, ses, n_per_step, levels_mean)."""
        n_e = len(sub)
        S = np.stack(list(sub[col]))                # (n_e, 31)
        ok = np.isfinite(S)
        n = ok.sum(axis=0)
        mean = np.where(n > 0, np.nanmean(np.where(ok, S, np.nan), axis=0), np.nan)
        with np.errstate(invalid="ignore"):
            emp = np.where(n > 1, np.nanstd(np.where(ok, S, np.nan), axis=0, ddof=1) / np.sqrt(np.maximum(n, 1)), np.nan)
        if sevc is not None:
            SEc = np.stack(list(sub[sevc]))         # (n_e, 32) channel SEs
            form = np.full(31, np.nan)
            for c in range(31):
                m = ok[:, c]
                if m.sum() > 0:
                    form[c] = float(np.sqrt(np.nansum(SEc[m, c] ** 2 + SEc[m, c + 1] ** 2)) / m.sum())
            se = np.fmax(emp, form)
        else:
            se = emp
        se = np.where(n > 0, se, np.nan)
        # levels mean over exposures (for records)
        L = np.stack(list(sub["lev"]))
        lm = np.where(np.isfinite(L).sum(axis=0) > 0, np.nanmean(np.where(np.isfinite(L), L, np.nan), axis=0), np.nan)
        return mean, se, n, lm

    def half_profiles(sub, col="st"):
        sub = sub.sort_values("start")
        n = len(sub)
        h1 = sub.iloc[: int(np.ceil(n / 2))]
        h2 = sub.iloc[int(np.ceil(n / 2)):]
        out = []
        for h in (h1, h2):
            if len(h) == 0:
                out.append(np.full(31, np.nan))
                continue
            S = np.stack(list(h[col]))
            ok = np.isfinite(S)
            out.append(np.where(ok.sum(axis=0) > 0, np.nanmean(np.where(ok, S, np.nan), axis=0), np.nan))
        return out[0], out[1]

    groups = []
    profiles = {}
    for filt in FILT_ORDER:
        for det in DET_ORDER:
            sub = R[(R.filt == filt) & (R.det == det)]
            if len(sub) == 0:
                continue
            n_exp = len(sub)
            # measurable: >=30 channels valid (>=MIN_ROWS rows) in >=3 exposures
            L = np.stack(list(sub["lev"]))
            nvalid_chan = int((np.isfinite(L).sum(axis=0) >= 3).sum())
            measurable = (nvalid_chan >= MIN_CHAN_VALID) and (n_exp >= 2)
            st, se, nst, lm = group_steps(sub)
            rst = np.stack(list(sub["rst"]))
            okr = np.isfinite(rst)
            rst_mean = np.where(okr.sum(axis=0) > 0, np.nanmean(np.where(okr, rst, np.nan), axis=0), np.nan)
            stb, seb, nstb, lmb = group_steps(sub, col="stb", sevc=None)
            r1, r2 = half_profiles(sub)
            r_split = pear(r1, r2)
            rb1, rb2 = half_profiles(sub, col="stb")
            r_split_b = pear(rb1, rb2)
            A = rms(st)
            Arow = rms(rst_mean)
            Ab = rms(stb)
            # date-pair consistency (reported only)
            dates = sorted(set(sub.date))
            dcorr = []
            if len(dates) >= 2:
                dprof = {}
                for d in dates:
                    sd = sub[sub.date == d]
                    S = np.stack(list(sd["st"]))
                    okd = np.isfinite(S)
                    dprof[d] = np.where(okd.sum(axis=0) > 0, np.nanmean(np.where(okd, S, np.nan), axis=0), np.nan)
                for i in range(len(dates)):
                    for j in range(i + 1, len(dates)):
                        dcorr.append(pear(dprof[dates[i]], dprof[dates[j]]))
            groups.append(dict(filt=filt, det=det, n_exp=n_exp, nvalid_chan=nvalid_chan,
                               measurable=measurable, A_seg=A, A_rowseg=Arow, A_seg_bright=Ab,
                               r_split=r_split, r_split_bright=r_split_b,
                               date_corr_med=float(np.nanmedian(dcorr)) if dcorr else np.nan,
                               n_dates=len(dates)))
            profiles[(filt, det)] = dict(st=st, se=se, n=nst, lm=lm, r1=r1, r2=r2,
                                         rst=rst_mean, stb=stb)
    Gdf = pd.DataFrame(groups)

    # cross-detector / cross-filter correlations
    def getp(filt, det):
        return profiles.get((filt, det), {}).get("st", np.full(31, np.nan))

    for g in groups:
        cors = [pear(getp(g["filt"], d), getp(g["filt"], g["det"])) for d in DET_ORDER if d != g["det"]]
        g["r_xdet"] = float(np.nanmedian(cors)) if len(cors) else np.nan
        cf = [pear(getp(f2, g["det"]), getp(g["filt"], g["det"])) for f2 in FILT_ORDER
              if f2 != g["filt"] and (f2, g["det"]) in profiles]
        g["r_xfilt"] = float(np.nanmedian(cf)) if len(cf) else np.nan

    # ---------- C1 shuffle nulls ----------
    print("C1 shuffle: %d realisations x %d frames" % (N_SHUF, len(F)), flush=True)
    shuf_A = {(f, d): [] for f in FILT_ORDER for d in DET_ORDER}
    shuf_r = {(f, d): [] for f in FILT_ORDER for d in DET_ORDER}
    for k in range(N_SHUF):
        sh_rec = []
        for i, r in enumerate(F.itertuples()):
            G = r.G
            rng = np.random.default_rng(SEED + 1000 * i + k)  # Amendment M1: realisation index in seed
            Gs = np.full_like(G, np.nan)
            m = np.isfinite(G)
            vals = G[m][rng.permutation(int(m.sum()))]
            Gs[m] = vals
            lev, sev, rlev = levels_from_f(fgrid(Gs))
            sh_rec.append(dict(filt=r.filt, det=r.det, exp=r.exp, date=r.date, start=r.start,
                               lev=lev, sev=sev, st=steps_from_levels(lev)))
        SH = pd.DataFrame(sh_rec)
        for filt in FILT_ORDER:
            for det in DET_ORDER:
                sub = SH[(SH.filt == filt) & (SH.det == det)]
                if len(sub) == 0:
                    continue
                st, se, n, lm = group_steps(sub)
                r1, r2 = half_profiles(sub)
                shuf_A[(filt, det)].append(rms(st))
                shuf_r[(filt, det)].append(pear(r1, r2))
        print("  shuffle %d/%d done" % (k + 1, N_SHUF), flush=True)

    for g in groups:
        a_sh = shuf_A[(g["filt"], g["det"])]
        r_sh = shuf_r[(g["filt"], g["det"])]
        g["A_sh_med"] = float(np.nanmedian(a_sh)) if a_sh else np.nan
        g["r_sh_p95"] = float(np.nanpercentile(r_sh, 95)) if r_sh else np.nan
        g["A_sh_max"] = float(np.nanmax(a_sh)) if a_sh else np.nan

    # shuffle false-positive calibration (frozen analogue of the skyflat
    # C1 calibration): does any shuffle realisation pass gates 1+2 judged
    # WITHIN the shuffle distribution?  (A_sh > 2*median(A_sh) AND
    # r_sh >= 0.5 AND r_sh > p95(r_sh))
    n_sh_total, n_sh_pass = 0, 0
    for g in groups:
        a_sh = shuf_A[(g["filt"], g["det"])]
        r_sh = shuf_r[(g["filt"], g["det"])]
        am = np.nanmedian(a_sh)
        rp = np.nanpercentile(r_sh, 95)
        for k in range(len(a_sh)):
            n_sh_total += 1
            if (np.isfinite(a_sh[k]) and np.isfinite(am) and a_sh[k] > 2 * am and
                    np.isfinite(r_sh[k]) and r_sh[k] >= 0.5 and r_sh[k] > rp):
                n_sh_pass += 1
    print("shuffle FP calibration: %d of %d realisations pass gates 1+2" % (n_sh_pass, n_sh_total), flush=True)

    # ---------- gates ----------
    for g in groups:
        g["gate1"] = bool(g["A_seg"] > 2 * g["A_sh_med"]) if np.isfinite(g["A_seg"] * g["A_sh_med"]) else False
        g["gate2"] = bool(g["r_split"] >= 0.5 and g["r_split"] > g["r_sh_p95"]) if np.isfinite(g["r_split"] * g["r_sh_p95"]) else False
        g["gate3"] = bool(g["A_seg"] > 2 * g["A_rowseg"]) if np.isfinite(g["A_seg"] * g["A_rowseg"]) else False
        g["verdict"] = ("SEGMENT-STEP-PATTERN" if (g["measurable"] and g["gate1"] and g["gate2"] and g["gate3"])
                        else ("NO-SEGMENT-STEP-PATTERN" if g["measurable"] else "UNMEASURABLE"))
        if g["verdict"] == "SEGMENT-STEP-PATTERN":
            if g["r_split"] - g["r_xdet"] >= 0.2:
                g["classification"] = "DETECTOR-SPECIFIC"
            elif g["r_xdet"] >= g["r_split"] - 0.05:
                g["classification"] = "FIELD-COMMON"
            else:
                g["classification"] = "ORIGIN-UNRESOLVED"
        else:
            g["classification"] = ""
        g["filter_common"] = bool(g["r_xfilt"] >= 0.5) if np.isfinite(g.get("r_xfilt", np.nan)) else False

    Gdf = pd.DataFrame(groups)
    Gdf.to_csv(f"{W}/census_groups.csv", index=False)

    # ---------- per-step table ----------
    rows = []
    for (filt, det), p in profiles.items():
        for c in range(31):
            rows.append(dict(filt=filt, det=det, boundary_c=c,
                             cal_x_boundary=128 * (c + 1) - 4,
                             s=float(p["st"][c]), se=float(p["se"][c]),
                             n_exp_step=int(p["n"][c]),
                             sig=bool(np.isfinite(p["st"][c]) and np.isfinite(p["se"][c]) and
                                      p["se"][c] > 0 and abs(p["st"][c]) > 4 * p["se"][c])))
    pd.DataFrame(rows).to_csv(f"{W}/census_steps.csv", index=False)

    # ---------- planted (census level, frozen) ----------
    plant_P = np.array([1e-3 * (-1.0) ** c for c in range(NC)])
    plant_steps = plant_P[1:] - plant_P[:-1]

    def plant_group(filt, det, P, fmap):
        sub = R[(R.filt == filt) & (R.det == det)]
        rec = []
        for r in sub.itertuples():
            f = fmap[(r.filt, r.det, r.exp)] + P[None, :]   # frozen: add P_c to f grid (per channel=column)
            lev, sev, rlev = levels_from_f(f)
            rec.append(dict(filt=r.filt, det=r.det, exp=r.exp, date=r.date, start=r.start,
                            lev=lev, sev=sev, st=steps_from_levels(lev)))
        subp = pd.DataFrame(rec)
        st, se, n, lm = group_steps(subp)
        r1, r2 = half_profiles(subp)
        return st, pear(r1, r2)

    fmap = {(r.filt, r.det, r.exp): r.f for r in F.itertuples()}

    meas = Gdf[Gdf.measurable]
    order = meas.sort_values(["filt", "det"])
    pg = (order.iloc[0].filt, order.iloc[0].det)
    ng = (order.iloc[1].filt, order.iloc[1].det)
    st_base = profiles[pg]["st"]
    st_pl, r_pl = plant_group(*pg, plant_P, fmap)
    diff = st_pl - st_base
    corr = pear(diff, plant_steps)
    ratio = rms(diff) / rms(plant_steps)
    st_null, r_null = plant_group(*ng, np.zeros(NC), fmap)
    diff_null = st_null - profiles[ng]["st"]
    planted_txt = [
        "Census-level planted recovery (frozen RULES):",
        "planted group %s: P_c = 1e-3*(-1)^c on all 4 exposures' f grids" % (pg,),
        "  differential step profile corr vs planted steps: %.4f (PASS >= 0.9)" % corr,
        "  differential A_seg / planted A_seg: %.4f (PASS in [0.5, 2.0])" % ratio,
        "  planted-run r_split: %.3f" % r_pl,
        "  VERDICT: %s" % ("PASS" if (corr >= 0.9 and 0.5 <= ratio <= 2.0) else "FAIL"),
        "null plant P=0 on %s: differential step RMS %.3e (expect ~0)" % (ng, rms(diff_null) if np.isfinite(rms(diff_null)) else float("nan")),
    ]
    with open(f"{W}/planted_census.txt", "w") as f:
        f.write("\n".join(planted_txt) + "\n")
    print("\n".join(planted_txt), flush=True)

    # ---------- store for figs/entry ----------
    np.savez_compressed(
        f"{W}/census_store.npz",
        filts=np.array(FILT_ORDER), dets=np.array(DET_ORDER),
        **{f"st__{f}__{d}": profiles[(f, d)]["st"] for f in FILT_ORDER for d in DET_ORDER if (f, d) in profiles},
        **{f"rst__{f}__{d}": profiles[(f, d)]["rst"] for f in FILT_ORDER for d in DET_ORDER if (f, d) in profiles},
        **{f"se__{f}__{d}": profiles[(f, d)]["se"] for f in FILT_ORDER for d in DET_ORDER if (f, d) in profiles},
        planted_diff=diff, plant_steps=plant_steps,
    )

    # ---------- report ----------
    n_meas = int(Gdf.measurable.sum())
    n_pat = int((Gdf.verdict == "SEGMENT-STEP-PATTERN").sum())
    med_A = float(Gdf.A_seg.median()) * 1e3
    med_Ash = float(Gdf.A_sh_med.median()) * 1e3
    med_Arow = float(Gdf.A_rowseg.median()) * 1e3
    med_se = float(pd.DataFrame(rows).se.median())
    n_sig = int(pd.DataFrame(rows).sig.sum())
    n_steps_tot = int(pd.DataFrame(rows).shape[0])
    # gate-only pass counts (real vs controls)
    g1 = int(Gdf.gate1.sum()); g2 = int(Gdf.gate2.sum()); g3 = int(Gdf.gate3.sum())
    g12 = int((Gdf.gate1 & Gdf.gate2).sum()); g13 = int((Gdf.gate1 & Gdf.gate3).sum())
    g23 = int((Gdf.gate2 & Gdf.gate3).sum())
    # detector-set halves
    lo = Gdf[Gdf.det.isin(DET_ORDER[:9])]; hi = Gdf[Gdf.det.isin(DET_ORDER[9:])]
    rep = []
    rep.append("muse_bulgegain 01_census report (RULES frozen 2026-12-14T14:19Z)")
    rep.append("sample: %d frames = 8 filters x 4 exposures x 18 detectors (reused bulgeskyflat grids, read-only)" % len(F))
    rep.append("groups: %d, measurable %d, SEGMENT-STEP-PATTERN %d" % (len(Gdf), n_meas, n_pat))
    rep.append("median A_seg %.3fe-3 vs shuffle floor %.3fe-3; median A_rowseg %.3fe-3" % (med_A, med_Ash, med_Arow))
    rep.append("gate pass counts: g1(shuffle) %d, g2(visit-split) %d, g3(rotated) %d; pairs g1g2 %d g1g3 %d g2g3 %d" % (g1, g2, g3, g12, g13, g23))
    rep.append("significant steps (|s|>4SE): %d of %d (Gaussian expectation ~%.2f)" % (n_sig, n_steps_tot, 4464 * 6.3e-5))
    rep.append("shuffle false-positive calibration: %d of %d group-level realisations pass gates 1+2" % (n_sh_pass, n_sh_total))
    rep.append("median per-step SE: %.3e (fractional)" % med_se)
    rep.append("detector-set halves: median A_seg wfi01-09 %.3fe-3 vs wfi10-18 %.3fe-3; patterns %d vs %d" % (
        float(lo.A_seg.median()) * 1e3, float(hi.A_seg.median()) * 1e3,
        int((lo.verdict == "SEGMENT-STEP-PATTERN").sum()), int((hi.verdict == "SEGMENT-STEP-PATTERN").sum())))
    rep.append("median r_split %.3f; median r_xdet %.3f; median r_xfilt %.3f" % (
        float(Gdf.r_split.median()), float(Gdf.r_xdet.median()), float(Gdf.r_xfilt.median())))
    if n_pat:
        rep.append("pattern groups:")
        for g in Gdf[Gdf.verdict == "SEGMENT-STEP-PATTERN"].itertuples():
            rep.append("  %s %s A_seg %.3fe-3 (shuf %.3fe-3) r_split %.3f (p95 %.3f) A_row %.3fe-3 r_xdet %.3f r_xfilt %.3f class %s" % (
                g.filt, g.det, g.A_seg * 1e3, g.A_sh_med * 1e3, g.r_split, g.r_sh_p95,
                g.A_rowseg * 1e3, g.r_xdet, g.r_xfilt, g.classification))
    with open(f"{W}/census_report.txt", "w") as f:
        f.write("\n".join(rep) + "\n")
    print("\n".join(rep), flush=True)
    print("CENSUS_DONE", flush=True)


if __name__ == "__main__":
    main()
