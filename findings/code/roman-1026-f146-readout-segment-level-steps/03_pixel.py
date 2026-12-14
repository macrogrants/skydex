"""muse_1026gain 03_pixel: Stage B pixel-level verification + fake boundaries
+ plants (RULES.md frozen 2026-12-14T15:58Z, 'Stage B'). Adapted from
muse_kepgain 03_pixel.py (muse_deepgain B1/B2/B3 mechanics) with this
field's identical grid mask (muse_1026skyflat Amendment A1: bbox+2px
catalogue mask, no discs) and a single frame per detector.
Selection (frozen before Stage A ran): all WITHIN-FRAME-STEP-CANDIDATE
groups capped at first 6 sorted det; if none, targeted fallback = ONE
detector, argmax of muse_1026skyflat's PUBLISHED A8_single (their
maps_summary.csv, ties by sorted det), labelled not-a-census.
Per group: one L2 range read (data/dq/dq2, nothing retained), L4
catalogue in memory, exact masked-pixel medians per segment for true
channels, Delta=32/64 shifted grids, rot90 row segments, within-frame
pixel row halves, fine 4-px profiles (g/gshift), rot180 diagnostic.
Plants P1/P2/P3 differential on the first group's frame."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l3io

W = "work/muse_1026gain"
KSW = "work/muse_1026skyflat"
SB = 1e15 / 206264.806 ** 2
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session(); _s.headers["User-Agent"] = "python-requests"
PROG, FILT, EXP = 1026, "F146", "r0102601001001001001_0001"
CH_LO = lambda c: max(0, 128 * c - 4)
CH_HI = lambda c: min(4087, 128 * c + 123)


def catalogue_mask(shape, cat):
    """muse_1026skyflat Amendment A1 primary mask (identical): bbox+2px
    for every source with finite bbox; no discs."""
    H, Wd = shape
    mask = np.zeros(shape, dtype=bool)
    if cat is None or cat.num_rows == 0:
        return mask
    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)
    xmin = col("bbox_xmin").astype(float); xmax = col("bbox_xmax").astype(float)
    ymin = col("bbox_ymin").astype(float); ymax = col("bbox_ymax").astype(float)
    for i in range(len(xmin)):
        if np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - 2); x1 = min(Wd, int(xmax[i]) + 3)
            y0 = max(0, int(ymin[i]) - 2); y1 = min(H, int(ymax[i]) + 3)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
    return mask


def clipped(data, usable0):
    usable = usable0.copy()
    for _ in range(2):
        if int(usable.sum()) == 0:
            break
        vals = data[usable]
        med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = usable & (data >= med - 5 * sig) & (data <= med + 5 * sig)
        if int(new.sum()) == int(usable.sum()):
            usable = new; break
        usable = new
    return usable


def segment_ranges(delta=0):
    return [(max(0, 128 * c - 4 + delta), min(4087, 128 * c + 123 + delta)) for c in range(32)]


def seg_medians(data, usable, ranges, axis=1, min_px=20000, rows=None):
    vals = np.full(32, np.nan)
    for c, (lo, hi) in enumerate(ranges):
        if axis == 1:
            u = usable[:, lo:hi + 1] if rows is None else usable[rows, lo:hi + 1]
            d = data[:, lo:hi + 1] if rows is None else data[rows, lo:hi + 1]
        else:
            u = usable[lo:hi + 1, :]; d = data[lo:hi + 1, :]
        n = int(u.sum())
        if n >= min_px:
            vals[c] = float(np.median(d[u]))
    return vals


def seg_pipeline(vals, u_nominal):
    v = np.isfinite(vals)
    if v.sum() < 8:
        return dict(L=np.full(32, np.nan), SL=np.full(31, np.nan), stepRMS=np.nan)
    A = np.column_stack([np.ones(int(v.sum())), u_nominal[v]])
    coef, *_ = np.linalg.lstsq(A, vals[v], rcond=None)
    a, bx = float(coef[0]), float(coef[1])
    if not np.isfinite(a) or a == 0:
        return dict(L=np.full(32, np.nan), SL=np.full(31, np.nan), stepRMS=np.nan)
    f = (vals - (a + bx * u_nominal)) / a
    t = (np.arange(32) - 15.5) / 15.5
    A3 = np.column_stack([np.ones(int(v.sum())), t[v], t[v] ** 2, t[v] ** 3])
    co, *_ = np.linalg.lstsq(A3, f[v], rcond=None)
    mod = co[0] + co[1] * t + co[2] * t ** 2 + co[3] * t ** 3
    L = f - mod
    vb = v[:-1] & v[1:]
    SL = np.full(31, np.nan); SL[vb] = L[1:][vb] - L[:-1][vb]
    r = np.sqrt(np.nanmean(SL[vb] ** 2)) if vb.sum() >= 4 else np.nan
    return dict(L=L, SL=SL, stepRMS=float(r), valid=v, a=a)


def fine_profile(data, usable, axis=1, min_px=500):
    nbin = 4088 // 4
    med = np.full(nbin, np.nan)
    for b in range(nbin):
        lo, hi = 4 * b, 4 * b + 3
        u = usable[:, lo:hi + 1] if axis == 1 else usable[lo:hi + 1, :]
        d = data[:, lo:hi + 1] if axis == 1 else data[lo:hi + 1, :]
        n = int(u.sum())
        if n >= min_px:
            med[b] = float(np.median(d[u]))
    v = np.isfinite(med)
    if v.sum() < 64:
        return np.full(nbin, np.nan)
    ub = (4 * np.arange(nbin) + 2.0 - 2043.5) / 2043.5
    A = np.column_stack([np.ones(int(v.sum())), ub[v]])
    coef, *_ = np.linalg.lstsq(A, med[v], rcond=None)
    a, bx = float(coef[0]), float(coef[1])
    if not np.isfinite(a) or a == 0:
        return np.full(nbin, np.nan)
    return (med - (a + bx * ub)) / a


def g_vectors(fp):
    g = np.full(31, np.nan); gs = np.full(31, np.nan)
    for c in range(31):
        i = 32 * c + 31
        w1, w2 = fp[i - 8:i], fp[i:i + 8]
        w3, w4 = fp[i + 8:i + 16], fp[i + 16:i + 24]
        if np.isfinite(w1).sum() >= 6 and np.isfinite(w2).sum() >= 6:
            g[c] = float(np.nanmean(w2) - np.nanmean(w1))
        if np.isfinite(w3).sum() >= 6 and np.isfinite(w4).sum() >= 6:
            gs[c] = float(np.nanmean(w4) - np.nanmean(w3))
    return g, gs


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def pear(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 8:
        return np.nan
    aa, bb = a[m], b[m]
    if aa.std() <= 0 or bb.std() <= 0:
        return np.nan
    return float(np.corrcoef(aa, bb)[0, 1])


def u_of(ranges):
    return np.array([((lo + hi) / 2.0 - 2043.5) / 2043.5 for lo, hi in ranges])


def frame_stats(data, usable):
    out = {}
    R0 = segment_ranges(0)
    out["true"] = seg_pipeline(seg_medians(data, usable, R0, 1), u_of(R0))
    for d in (32, 64):
        Rd = segment_ranges(d)
        out[f"fake{d}"] = seg_pipeline(seg_medians(data, usable, Rd, 1), u_of(Rd))
    out["rot90"] = seg_pipeline(seg_medians(data, usable, R0, 0), u_of(R0))
    # within-frame pixel row halves (rows 0:2044 vs 2044:4088)
    out["top"] = seg_pipeline(seg_medians(data, usable, R0, 1, min_px=10000, rows=slice(0, 2044)), u_of(R0))
    out["bot"] = seg_pipeline(seg_medians(data, usable, R0, 1, min_px=10000, rows=slice(2044, 4088)), u_of(R0))
    out["r_rowhalf_pix"] = pear(out["top"]["SL"], out["bot"]["SL"])
    fpc = fine_profile(data, usable, 1)
    out["g"], out["gshift"] = g_vectors(fpc)
    for tag, delta in (("", 0), ("_fake32", 32), ("_fake64", 64)):
        Rd = segment_ranges(delta)
        approx = np.full(32, np.nan)
        for c, (lo, hi) in enumerate(Rd):
            seg_bins = fpc[lo // 4:hi // 4 + 1]
            if np.isfinite(seg_bins).sum() >= 24:
                approx[c] = float(np.nanmedian(seg_bins))
        out[f"approx{tag}"] = seg_pipeline(approx, u_of(Rd))
    out["fp_col"] = fpc
    return out


def load_frame(det):
    fl = FILT.lower()
    key = f"roman/public/{PROG}/L2/{EXP}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float64) * SB
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    ckey = f"roman/public/{PROG}/L4/{EXP}_{det}_{fl}_cat.parquet"
    resp = _s.get(BUCKET + ckey, timeout=300); resp.raise_for_status()
    cat = pq.read_table(io.BytesIO(resp.content))
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    cmask = catalogue_mask(data.shape, cat)
    ncat = int(cat.num_rows); del cat
    usable = clipped(data, base & (~cmask))
    return data, usable, ncat


def select_groups(cen):
    cand = cen[cen["verdict"] == "WITHIN-FRAME-STEP-CANDIDATE"].sort_values("det")
    if len(cand):
        return list(cand["det"][:6]), "step-candidate"
    ms = pd.read_csv(f"{KSW}/maps_summary.csv", dtype={"det": str})
    ms = ms.sort_values(["A8_single_1e3", "det"], ascending=[False, True])
    det = str(ms.iloc[0]["det"])
    return [det], "targeted-fallback (argmax published A8_single)"


def run_plants(data, usable, a):
    res = {}
    p = 2e-3 * a; q = 4e-3 * a
    base = frame_stats(data, usable)
    dcol = np.zeros(4088)
    for c in range(32):
        dcol[CH_LO(c):CH_HI(c) + 1] = p * (-1.0) ** c
    st = frame_stats(data + dcol[None, :], usable)
    exp = np.array([p * ((-1.0) ** (c + 1) - (-1.0) ** c) for c in range(31)]) / a
    rec = st["true"]["SL"] - base["true"]["SL"]
    res["P1_corr"] = pear(rec, exp); res["P1_stepRMS_ratio"] = rms(rec) / rms(exp)
    res["P1_pass"] = bool(res["P1_corr"] >= 0.9 and 0.5 <= res["P1_stepRMS_ratio"] <= 2.0)
    dcol = np.zeros(4088)
    for c, (lo, hi) in enumerate(segment_ranges(64)):
        # shifted grid: last segment may run past edge; clip handled in ranges
        dcol[lo:hi + 1] = p * (-1.0) ** c
    st = frame_stats(data + dcol[None, :], usable)
    rec2 = st["true"]["SL"] - base["true"]["SL"]
    res["P2_true_stepRMS_over_planted"] = rms(rec2) / (2 * p / a)
    res["P2_pass"] = bool(res["P2_true_stepRMS_over_planted"] <= 0.25)
    dcol = np.zeros(4088)
    for c in range(16, 32):
        dcol[CH_LO(c):CH_HI(c) + 1] = q
    st = frame_stats(data + dcol[None, :], usable)
    rec3 = (st["true"]["SL"] - base["true"]["SL"]) * a / q
    res["P3_SL15_ratio"] = float(rec3[15]); res["P3_argmax"] = int(np.nanargmax(np.abs(rec3)))
    res["P3_fake64_SL15_ratio"] = float((st["fake64"]["SL"][15] - base["fake64"]["SL"][15]) * a / q)
    res["P3_fake32_SL15_ratio"] = float((st["fake32"]["SL"][15] - base["fake32"]["SL"][15]) * a / q)
    res["P3_pass"] = bool(0.5 <= res["P3_SL15_ratio"] <= 2.0 and res["P3_argmax"] == 15
                          and 0.2 <= res["P3_fake64_SL15_ratio"] <= 0.75)
    res["all_pass"] = bool(res["P1_pass"] and res["P2_pass"] and res["P3_pass"])
    return res


def write_plant_report(pr):
    lines = [f"planted-proof frame {pr['frame']} (a = {pr['a_gunits']:.1f} G-units)",
             f"P1 alternating +-2e-3 per true channel: corr {pr['P1_corr']:.3f}, stepRMS ratio {pr['P1_stepRMS_ratio']:.3f} -> {'PASS' if pr['P1_pass'] else 'FAIL'} (frozen corr>=0.9, ratio [0.5,2])",
             f"P2 same alternating at Delta=64 fake boundaries, seen by TRUE geometry: {pr['P2_true_stepRMS_over_planted']:.3f} of planted -> {'PASS' if pr['P2_pass'] else 'FAIL'} (frozen <=0.25)",
             f"P3 isolated step 4e-3 channels>=16: true SL(15)/planted = {pr['P3_SL15_ratio']:.3f} (argmax {pr['P3_argmax']}), fake64 {pr['P3_fake64_SL15_ratio']:.3f} (predicted 0.5, [0.2,0.75]), fake32 {pr['P3_fake32_SL15_ratio']:.3f} (predicted ~1.0, ungated) -> {'PASS' if pr['P3_pass'] else 'FAIL'}",
             f"ALL PLANTS {'PASS' if pr['all_pass'] else 'FAIL'}"]
    open(f"{W}/planted_pixel_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    groups, mode = select_groups(cen)
    print(f"Stage-B groups ({mode}): {groups}", flush=True)
    fr = pd.read_csv(f"{KSW}/frames_new.csv", dtype={"exp": str})
    store = np.load(f"{W}/step_store.npz", allow_pickle=False)
    rows = []; vec = {}; plant_results = None
    for det in groups:
        data, usable, ncat = load_frame(det)
        st = frame_stats(data, usable)
        SLm = st["true"]["SL"]
        key = f"1026_F146_{det}"
        SL_grid = store[f"{det}__SL"]; vb_grid = store[f"{det}__valid_b"]
        stepRMS_pix = rms(SLm)
        gates = dict(
            gate1_corr_grid=pear(SLm, np.where(vb_grid, SL_grid, np.nan)),
            stepRMS_pix=stepRMS_pix,
            stepRMS_fake32=rms(st["fake32"]["SL"]), stepRMS_fake64=rms(st["fake64"]["SL"]),
            stepRMS_rot90=rms(st["rot90"]["SL"]),
            stepRMS_g=rms(st["g"]), stepRMS_gshift=rms(st["gshift"]),
            stepRMS_approx=rms(st["approx"]["SL"]),
            stepRMS_approx_fake32=rms(st["approx_fake32"]["SL"]),
            stepRMS_approx_fake64=rms(st["approx_fake64"]["SL"]),
            r_rot180=pear(SLm, SLm[::-1]), r_rowhalf_pix=st["r_rowhalf_pix"],
            n_usable=int(usable.sum()), ncat=ncat)
        gates["gate1_pass"] = bool(gates["gate1_corr_grid"] >= 0.5)
        gates["gate2_pass"] = bool(gates["stepRMS_g"] >= 1.5 * gates["stepRMS_gshift"])
        gates["gate3_pass"] = bool(gates["stepRMS_pix"] > 1.5 * gates["stepRMS_rot90"])
        gates["gate4_pass"] = bool(gates["stepRMS_pix"] > 1.10 * gates["stepRMS_fake64"])
        gates["confirmed"] = bool(gates["gate1_pass"] and gates["gate2_pass"] and gates["gate3_pass"] and gates["gate4_pass"])
        row = dict(prog=PROG, filt=FILT, det=det, exp=EXP, mode=mode, **gates)
        rows.append(row)
        vec[key] = dict(SL_pix=SLm, SL_top=st["top"]["SL"], SL_bot=st["bot"]["SL"],
                        g=st["g"], gshift=st["gshift"], SL_fake32=st["fake32"]["SL"],
                        SL_fake64=st["fake64"]["SL"], SL_rot90=st["rot90"]["SL"],
                        SL_grid=SL_grid, valid_grid=vb_grid, fp_col=st["fp_col"])
        print(f"{key}: pix {stepRMS_pix:.4e} fake64 {gates['stepRMS_fake64']:.4e} rot90 {gates['stepRMS_rot90']:.4e} "
              f"g {gates['stepRMS_g']:.4e} gshift {gates['stepRMS_gshift']:.4e} corr_grid {gates['gate1_corr_grid']:.3f} "
              f"r_rowhalf_pix {gates['r_rowhalf_pix']:.3f} confirmed {gates['confirmed']}", flush=True)
        if plant_results is None:
            a_plant = float(fr[fr.det == det].iloc[0]["plane_a_njy_as2"])
            plant_results = run_plants(data, usable, a_plant)
            plant_results["frame"] = f"{EXP}_{det}_f146"; plant_results["a_gunits"] = a_plant
        del data, usable, st
    pd.DataFrame(rows).to_csv(f"{W}/pixel_stage.csv", index=False)
    flat = {}
    for key, d in vec.items():
        for k2, v in d.items():
            flat[f"{key}__{k2}"] = v
    np.savez_compressed(f"{W}/pixel_store.npz", **flat)
    if plant_results is not None:
        pd.DataFrame([plant_results]).to_csv(f"{W}/planted_pixel.csv", index=False)
        write_plant_report(plant_results)
    lines = [f"muse_1026gain Stage B (selection mode: {mode}; groups {groups}):",
             "det | stepRMS_pix | fake32 | fake64 | rot90 | g | gshift | corr_grid | r_rot180 | r_rowhalf_pix | gates1234 | confirmed"]
    for r in rows:
        lines.append(f"{r['det']} | {r['stepRMS_pix']:.3e} | {r['stepRMS_fake32']:.3e} | {r['stepRMS_fake64']:.3e} | "
                     f"{r['stepRMS_rot90']:.3e} | {r['stepRMS_g']:.3e} | {r['stepRMS_gshift']:.3e} | {r['gate1_corr_grid']:.3f} | "
                     f"{r['r_rot180']:.3f} | {r['r_rowhalf_pix']:.3f} | {int(r['gate1_pass'])}{int(r['gate2_pass'])}{int(r['gate3_pass'])}{int(r['gate4_pass'])} | {r['confirmed']}")
    open(f"{W}/pixel_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()
