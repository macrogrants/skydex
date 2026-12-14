"""muse_eclipticgain 03_pixel: Stage B pixel-level verification + fake
boundaries + plants (RULES 'Stage B'; kepgain/muse_deepgain B1/B2/B3
mechanics adopted from the start). Selection (frozen BEFORE Stage A ran):
all STEP-PATTERN groups capped at first 6 in sorted (prog,texp,filt,det)
order; if none, targeted fallback = top muse_eclipticskyflat near-pass
(1020, P1020_T120, F062, wfi18) if measurable here, else first measurable.
Frames: the single sample exposure of each used unit per group, plus the
planted-proof frame = first frame of the first group.

Per frame: L2 range read (data/dq/dq2; nothing retained), L4 catalogue in
memory, IDENTICAL muse_eclipticskyflat frozen mask (magnitude discs
20/12/8/5/3/2/1.2/0.8 arcsec UNION bbox+2px all sources + two 5-sigma
clips), then exact masked-pixel medians per segment for: true channels;
Delta=32/64 shifted grids (fake boundaries); rot90 row segments; fine
4-px bin profiles for the g/gshift boundary steps; rot180 orientation
diagnostic. Plants P1/P2/P3 (differential) on the planted-proof frame.
In-memory only; writes tables under work/muse_eclipticgain/ only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l3io

W = "work/muse_eclipticgain"
SB = 1e15 / 206264.806 ** 2
ARCSEC_PER_PIX = 0.1092
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"
FALLBACK = (1020, "P1020_T120", "F062", "wfi18")  # eclipticskyflat top near-pass (published ratio 3.276)
CH_LO = lambda c: max(0, 128 * c - 4)
CH_HI = lambda c: min(4087, 128 * c + 123)


# ---------------- masking (copied from muse_eclipticskyflat 02_measure.py, identical) --
def radius_arcsec(mag, bright=False):
    if not np.isfinite(mag):
        base = 0.8
    elif mag < 17:
        base = 20.0
    elif mag < 18:
        base = 12.0
    elif mag < 19:
        base = 8.0
    elif mag < 20:
        base = 5.0
    elif mag < 21:
        base = 3.0
    elif mag < 22:
        base = 2.0
    elif mag < 24:
        base = 1.2
    else:
        base = 0.8
    if bright and np.isfinite(mag) and mag < 19:
        base *= 2.0
    return base


def catalogue_mask(shape, cat, bright=False):
    H, Wd = shape
    mask = np.zeros(shape, dtype=bool)
    if cat is None or cat.num_rows == 0:
        return mask

    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)

    x = col("x_psf").astype(float)
    y = col("y_psf").astype(float)
    pf = col("psf_flux").astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    xmin = col("bbox_xmin").astype(float)
    xmax = col("bbox_xmax").astype(float)
    ymin = col("bbox_ymin").astype(float)
    ymax = col("bbox_ymax").astype(float)
    for i in range(len(x)):
        if np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - 2); x1 = min(Wd, int(xmax[i]) + 3)
            y0 = max(0, int(ymin[i]) - 2); y1 = min(H, int(ymax[i]) + 3)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
        if not (np.isfinite(x[i]) and np.isfinite(y[i])):
            continue
        rad = radius_arcsec(float(mag[i]), bright) / ARCSEC_PER_PIX
        x0 = max(0, int(np.floor(x[i] - rad))); x1 = min(Wd, int(np.ceil(x[i] + rad)) + 1)
        y0 = max(0, int(np.floor(y[i] - rad))); y1 = min(H, int(np.ceil(y[i] + rad)) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        dx = np.arange(x0, x1, dtype=np.float32) - np.float32(x[i])
        dy = np.arange(y0, y1, dtype=np.float32) - np.float32(y[i])
        mask[y0:y1, x0:x1] |= (dy[:, None] ** 2 + dx[None, :] ** 2) <= np.float32(rad * rad)
    return mask


def clipped(data, usable0):
    usable = usable0.copy()
    for _ in range(2):
        if int(usable.sum()) == 0:
            break
        vals = data[usable]
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = usable & (data >= med - 5 * sig) & (data <= med + 5 * sig)
        if int(new.sum()) == int(usable.sum()):
            usable = new
            break
        usable = new
    return usable


# ---------------- segment machinery (muse_deepgain, B1 exact medians) ----------
def segment_ranges(delta=0):
    """(lo, hi) inclusive x ranges of the 32 segments for shift delta."""
    return [(max(0, 128 * c - 4 + delta), min(4087, 128 * c + 123 + delta)) for c in range(32)]


def seg_medians(data, usable, ranges, axis=1, min_px=20000):
    """Median of usable pixels per segment. axis=1: column ranges (x);
    axis=0: row ranges (y, rot90 control)."""
    vals = np.full(32, np.nan)
    for c, (lo, hi) in enumerate(ranges):
        if axis == 1:
            u = usable[:, lo:hi + 1]
            d = data[:, lo:hi + 1]
        else:
            u = usable[lo:hi + 1, :]
            d = data[lo:hi + 1, :]
        n = int(u.sum())
        if n >= min_px:
            vals[c] = float(np.median(d[u]))
    return vals


def seg_pipeline(vals, u_nominal):
    """Plane a+bx*u on valid segment values, fractional, cubic removal, steps."""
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
    SL = np.full(31, np.nan)
    SL[vb] = L[1:][vb] - L[:-1][vb]
    r = np.sqrt(np.nanmean(SL[vb] ** 2)) if vb.sum() >= 4 else np.nan
    return dict(L=L, SL=SL, stepRMS=float(r), valid=v, a=a)


def fine_profile(data, usable, axis=1, min_px=500):
    """4-px bin medians along axis (x if axis=1), fractional after a+bx*u plane."""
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
    """Frozen boundary steps from the fine column profile:
    g(c)  = mean(fp[32c+31:32c+39]) - mean(fp[32c+23:32c+31])   (+-32 px across true boundary)
    gshift(c) = same windows moved +64 px (inside channel c+1)."""
    g = np.full(31, np.nan)
    gs = np.full(31, np.nan)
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


# ---------------- frame loading ------------------------------------------------
def load_frame(prog, filt, det, exp):
    fl = str(filt).lower()
    key = f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float64) * SB
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    ckey = f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet"
    resp = _s.get(BUCKET + ckey, timeout=180)
    resp.raise_for_status()
    cat = pq.read_table(io.BytesIO(resp.content))
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    cmask = catalogue_mask(data.shape, cat)
    ncat = int(cat.num_rows)
    del cat
    usable = clipped(data, base & (~cmask))
    return data, usable, ncat


def u_of(ranges):
    return np.array([((lo + hi) / 2.0 - 2043.5) / 2043.5 for lo, hi in ranges])


def frame_stats(data, usable):
    """All frozen per-frame pixel quantities."""
    out = {}
    R0 = segment_ranges(0)
    out["true"] = seg_pipeline(seg_medians(data, usable, R0, 1), u_of(R0))
    for d in (32, 64):
        Rd = segment_ranges(d)
        out[f"fake{d}"] = seg_pipeline(seg_medians(data, usable, Rd, 1), u_of(Rd))
    out["rot90"] = seg_pipeline(seg_medians(data, usable, R0, 0), u_of(R0))
    fpc = fine_profile(data, usable, 1)
    out["g"], out["gshift"] = g_vectors(fpc)
    # secondary: fine-profile approximations (median-of-bin-medians), reported
    for tag, delta in (("", 0), ("_fake32", 32), ("_fake64", 64)):
        Rd = segment_ranges(delta)
        approx = np.full(32, np.nan)
        for c, (lo, hi) in enumerate(Rd):
            b1, b2 = lo // 4, hi // 4
            seg_bins = fpc[b1:b2 + 1]
            if np.isfinite(seg_bins).sum() >= 24:
                approx[c] = float(np.nanmedian(seg_bins))
        out[f"approx{tag}"] = seg_pipeline(approx, u_of(Rd))
    out["fp_col"] = fpc
    return out


# ---------------- main ---------------------------------------------------------
def select_groups(cen):
    """Frozen selection: STEP-PATTERN groups (prog,texp,filt,det) capped at
    first 6 sorted; else targeted fallback = eclipticskyflat top near-pass
    group if measurable here, else first measurable group."""
    sp = cen[(cen["verdict"] == "STEP-PATTERN")].sort_values(["prog", "texp_class", "filt", "det"])
    if len(sp):
        return [(int(r.prog), str(r.texp_class), str(r.filt), str(r.det)) for r in sp.head(6).itertuples()], "step-pattern"
    meas = cen[cen["measurable"]].sort_values(["prog", "texp_class", "filt", "det"])
    cand = cen[(cen["prog"] == FALLBACK[0]) & (cen["texp_class"] == FALLBACK[1]) &
               (cen["filt"] == FALLBACK[2]) & (cen["det"] == FALLBACK[3])]
    if len(cand) and bool(cand.iloc[0]["measurable"]):
        return [FALLBACK], "targeted-fallback"
    r0 = meas.iloc[0]
    return [(int(r0["prog"]), str(r0["texp_class"]), str(r0["filt"]), str(r0["det"]))], "targeted-fallback"


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    groups, mode = select_groups(cen)
    print(f"Stage-B groups ({mode}): {groups}", flush=True)
    import eclipticgain_lib as EL
    fr = EL.load_frames_ok()
    store = np.load(f"{W}/step_store.npz", allow_pickle=False)
    rows, vec = [], {}
    planted_done = False
    plant_results = None
    for (prog, texp, filt, det) in groups:
        g = fr[(fr["prog"] == prog) & (fr["texp_class"] == texp) & (fr["filt"] == filt) &
               (fr["det"] == det)].sort_values(["unit_id", "start", "exp"])
        # frozen: the single sample exposure of each used unit (3 strip / 4 epoch)
        first_per_unit = g.groupby("unit_id", sort=True).first().reset_index()
        per_date = []
        for r in first_per_unit.to_dict("records"):
            data, usable, ncat = load_frame(prog, filt, det, r["exp"])
            st = frame_stats(data, usable)
            row = dict(prog=prog, texp_class=texp, filt=filt, det=det, unit=r["unit_id"], exp=r["exp"],
                       ncat=ncat, n_usable=int(usable.sum()),
                       stepRMS_pix=st["true"]["stepRMS"],
                       stepRMS_fake32=st["fake32"]["stepRMS"],
                       stepRMS_fake64=st["fake64"]["stepRMS"],
                       stepRMS_rot90=st["rot90"]["stepRMS"],
                       stepRMS_approx=st["approx"]["stepRMS"],
                       stepRMS_approx_fake32=st["approx_fake32"]["stepRMS"],
                       stepRMS_approx_fake64=st["approx_fake64"]["stepRMS"],
                       stepRMS_g=rms(st["g"]), stepRMS_gshift=rms(st["gshift"]))
            rows.append(row)
            per_date.append((r["unit_id"], st))
            # planted-proof frame: first frame of the first group
            if not planted_done and (prog, texp, filt, det) == groups[0]:
                a_plant = float(r["plane_a_njy_as2"])
                plant_results = run_plants(data, usable, a_plant)
                plant_results["frame"] = f"{r['exp']}_{det}_{str(filt).lower()}"
                plant_results["a_gunits"] = a_plant
                planted_done = True
            del data, usable, st
        # group aggregation (unit-mean vectors)
        SLm = np.nanmean(np.stack([s["true"]["SL"] for _, s in per_date]), axis=0)
        SLd = np.stack([s["true"]["SL"] for _, s in per_date])
        with np.errstate(invalid="ignore"):
            SE = np.nanstd(SLd, axis=0, ddof=1) / np.sqrt(len(per_date))
        gm = np.nanmean(np.stack([s["g"] for _, s in per_date]), axis=0)
        gsm = np.nanmean(np.stack([s["gshift"] for _, s in per_date]), axis=0)
        f32 = np.nanmean(np.stack([s["fake32"]["SL"] for _, s in per_date]), axis=0)
        f64 = np.nanmean(np.stack([s["fake64"]["SL"] for _, s in per_date]), axis=0)
        r90 = np.nanmean(np.stack([s["rot90"]["SL"] for _, s in per_date]), axis=0)
        key = f"{prog}_{texp}_{filt}_{det}"
        SL_grid = store[f"{key}__SL"]
        vb_grid = store[f"{key}__valid_b"]
        stepRMS_pix = rms(SLm)
        gates = dict(
            gate1=pear(SLm, np.where(vb_grid, SL_grid, np.nan)),
            stepRMS_pix=stepRMS_pix,
            stepRMS_fake32=rms(f32), stepRMS_fake64=rms(f64),
            stepRMS_rot90=rms(r90), stepRMS_g=rms(gm), stepRMS_gshift=rms(gsm),
            r_rot180=pear(SLm, SLm[::-1]), n_units=len(per_date))
        gates["gate1_pass"] = bool(gates["gate1"] >= 0.5)
        gates["gate2_pass"] = bool(gates["stepRMS_g"] >= 1.5 * gates["stepRMS_gshift"])
        gates["gate3_pass"] = bool(gates["stepRMS_pix"] > 1.5 * gates["stepRMS_rot90"])
        gates["gate4_pass"] = bool(gates["stepRMS_pix"] > 1.10 * gates["stepRMS_fake64"])
        gates["confirmed"] = bool(gates["gate1_pass"] and gates["gate2_pass"] and
                                  gates["gate3_pass"] and gates["gate4_pass"])
        vec[key] = dict(SL_pix=SLm, SE_pix=SE, g=gm, gshift=gsm,
                        SL_fake32=f32, SL_fake64=f64, SL_rot90=r90,
                        SL_grid=SL_grid, valid_grid=vb_grid,
                        fp_col=np.nanmean(np.stack([s["fp_col"] for _, s in per_date]), axis=0),
                        units=np.array([d for d, _ in per_date], dtype="<U24"))
        rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, unit="UNIT-MEAN", exp="",
                         ncat=np.nan, n_usable=np.nan, stepRMS_approx=np.nan,
                         **gates))
        print(f"{key}: stepRMS_pix {stepRMS_pix:.4e} fake64 {gates['stepRMS_fake64']:.4e} "
              f"rot90 {gates['stepRMS_rot90']:.4e} g {gates['stepRMS_g']:.4e} "
              f"gshift {gates['stepRMS_gshift']:.4e} corr_grid {gates['gate1']:.3f} "
              f"confirmed {gates['confirmed']}", flush=True)
    pd.DataFrame(rows).to_csv(f"{W}/pixel_stage.csv", index=False)
    flat = {}
    for key, d in vec.items():
        for k2, v in d.items():
            flat[f"{key}__{k2}"] = v
    np.savez_compressed(f"{W}/pixel_store.npz", **flat)
    if planted_done and plant_results is not None:
        pdf = pd.DataFrame([plant_results])
        pdf.to_csv(f"{W}/planted_pixel.csv", index=False)
        write_plant_report(plant_results)
    write_report(rows, vec, mode)


def run_plants(data, usable, a):
    """P1/P2/P3 on the planted-proof frame (mask fixed; plants post-mask).
    All recoveries are DIFFERENTIAL: planted run minus the unplanted baseline
    of the same frame (muse_deepgain Amendment B3 mechanics, adopted from the
    start; thresholds unchanged)."""
    res = {}
    p = 2e-3 * a          # alternating amplitude per channel (G-units)
    q = 4e-3 * a          # isolated step amplitude
    base = frame_stats(data, usable)
    # P1: alternating per TRUE channel
    dcol = np.zeros(4088)
    for c in range(32):
        dcol[CH_LO(c):CH_HI(c) + 1] = p * (-1.0) ** c
    st = frame_stats(data + dcol[None, :], usable)
    exp = np.array([p * ((-1.0) ** (c + 1) - (-1.0) ** c) for c in range(31)]) / a
    rec = st["true"]["SL"] - base["true"]["SL"]
    res["P1_corr"] = pear(rec, exp)
    res["P1_stepRMS_ratio"] = rms(rec) / rms(exp)
    res["P1_pass"] = bool(res["P1_corr"] >= 0.9 and 0.5 <= res["P1_stepRMS_ratio"] <= 2.0)
    # P2: alternating pinned to Delta=64 FAKE boundaries; true geometry must NOT see it
    dcol = np.zeros(4088)
    for c, (lo, hi) in enumerate(segment_ranges(64)):
        dcol[lo:hi + 1] = p * (-1.0) ** c
    st = frame_stats(data + dcol[None, :], usable)
    rec2 = st["true"]["SL"] - base["true"]["SL"]
    res["P2_true_stepRMS_over_planted"] = rms(rec2) / (2 * p / a)
    res["P2_pass"] = bool(res["P2_true_stepRMS_over_planted"] <= 0.25)
    # P3: isolated step +q for channels >= 16 (true boundary 15)
    dcol = np.zeros(4088)
    for c in range(16, 32):
        dcol[CH_LO(c):CH_HI(c) + 1] = q
    st = frame_stats(data + dcol[None, :], usable)
    rec3 = (st["true"]["SL"] - base["true"]["SL"]) * a / q
    res["P3_SL15_ratio"] = float(rec3[15])
    res["P3_argmax"] = int(np.nanargmax(np.abs(rec3)))
    res["P3_fake64_SL15_ratio"] = float((st["fake64"]["SL"][15] - base["fake64"]["SL"][15]) * a / q)
    res["P3_fake32_SL15_ratio"] = float((st["fake32"]["SL"][15] - base["fake32"]["SL"][15]) * a / q)
    res["P3_pass"] = bool(0.5 <= res["P3_SL15_ratio"] <= 2.0 and res["P3_argmax"] == 15
                          and 0.2 <= res["P3_fake64_SL15_ratio"] <= 0.75)
    res["all_pass"] = bool(res["P1_pass"] and res["P2_pass"] and res["P3_pass"])
    return res


def write_plant_report(pr):
    lines = [f"planted-proof frame {pr['frame']} (a = {pr['a_gunits']:.1f} G-units)",
             f"P1 alternating +-2e-3 per true channel: corr {pr['P1_corr']:.3f}, "
             f"stepRMS ratio {pr['P1_stepRMS_ratio']:.3f} -> {'PASS' if pr['P1_pass'] else 'FAIL'} "
             f"(frozen corr>=0.9, ratio [0.5,2])",
             f"P2 same alternating at Delta=64 fake boundaries, seen by TRUE geometry: "
             f"{pr['P2_true_stepRMS_over_planted']:.3f} of planted -> "
             f"{'PASS' if pr['P2_pass'] else 'FAIL'} (frozen <= 0.25)",
             f"P3 isolated step 4e-3 channels>=16: true SL(15)/planted = {pr['P3_SL15_ratio']:.3f} "
             f"(argmax boundary {pr['P3_argmax']}), fake64 SL(15) = {pr['P3_fake64_SL15_ratio']:.3f} "
             f"(predicted 0.5, frozen [0.2,0.75]), fake32 SL(15) = {pr['P3_fake32_SL15_ratio']:.3f} "
             f"(predicted ~1.0, reported ungated per adopted B2) -> "
             f"{'PASS' if pr['P3_pass'] else 'FAIL'}",
             f"ALL PLANTS {'PASS' if pr['all_pass'] else 'FAIL'}"]
    open(f"{W}/planted_pixel_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


def write_report(rows, vec, mode):
    lines = [f"muse_eclipticgain Stage B (selection mode: {mode}):",
             "group | stepRMS_pix | fake32 | fake64 | rot90 | g | gshift | corr_grid | r_rot180 | confirmed"]
    for key in vec:
        v = vec[key]
        d = pd.DataFrame([r for r in rows if r.get("unit") == "UNIT-MEAN" and
                          f"{r['prog']}_{r['texp_class']}_{r['filt']}_{r['det']}" == key])
        if not len(d):
            continue
        r = d.iloc[0]
        lines.append(f"{key} | {r['stepRMS_pix']:.3e} | {r['stepRMS_fake32']:.3e} | "
                     f"{r['stepRMS_fake64']:.3e} | {r['stepRMS_rot90']:.3e} | {r['stepRMS_g']:.3e} | "
                     f"{r['stepRMS_gshift']:.3e} | {r['gate1']:.3f} | {r['r_rot180']:.3f} | {r['confirmed']}")
    open(f"{W}/pixel_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()
