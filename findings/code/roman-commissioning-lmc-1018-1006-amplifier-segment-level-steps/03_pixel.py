"""muse_lmcgain 03_pixel: Stage B pixel verification + fake boundaries + plants
(RULES frozen 2026-12-14T15:57Z; deepgain B1/B2/B3 mechanics adopted from start).
Selection frozen BEFORE Stage A ran: all STEP-PATTERN cap 6 sorted; if none,
targeted fallback = top published lmcskyflat A8_ratio_sh group per program
(1018 F146 wfi16, 1006 F106 wfi03 expected; next-ranked measurable if needed).
Frames: per used unit (date for 1006, epoch for 1018) FIRST sample exposure in
start order (2 frames/group). Per frame L2 range read in-memory only, L4
catalogue via remote columns in memory, IDENTICAL Amendment-C1 primary mask
(bbox+2px union, dq==0, two 5-sigma clips) copied from muse_lmcskyflat
02_measure.py catalogue_mask(bright=False) + clipped(). Exact segment medians
true / D=32 / D=64 fake / rot90, fine 4px profile g/gshift, rot180 diagnostic.
Plants P1/P2/P3 differential on planted-proof frame. Writes only work/muse_lmcgain/.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd, requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l3io, catread
import lmcgain_lib as L

W = "work/muse_lmcgain"
LSW = "work/muse_lmcskyflat"
SB = 1e15 / 206264.806 ** 2
CATCOLS = ["x_psf", "y_psf", "psf_flux", "bbox_xmin", "bbox_xmax", "bbox_ymin", "bbox_ymax"]
_CATSIZES = None
CH_LO = lambda c: max(0, 128 * c - 4)
CH_HI = lambda c: min(4087, 128 * c + 123)


def fetch_catalogue(prog, exp, det, fl):
    global _CATSIZES
    if _CATSIZES is None:
        _CATSIZES = {}
        with open("data/index/keys.tsv") as fh:
            for line in fh:
                if line.startswith(("roman/public/1006/L4/", "roman/public/1018/L4/")) and "_cat.parquet" in line:
                    parts = line.rstrip("\n").split("\t")
                    if len(parts) >= 3:
                        _CATSIZES[parts[0]] = int(parts[2])
    ckey = f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet"
    cols, _meta, _nb = catread.read_remote_parquet_columns(ckey, _CATSIZES[ckey], CATCOLS, gap=0)
    return cols


def catalogue_mask_bbox(shape, cat):
    """Amendment C1 primary mask (lmcskyflat 02_measure catalogue_mask bright=False):
    bbox+2px union via exact int32 difference array. cat: dict of arrays."""
    H, Wd = shape
    mask = np.zeros(shape, dtype=bool)
    def col(n):
        return np.asarray(cat[n], dtype=float) if n in cat else np.full(0, np.nan)
    xmin, xmax = col("bbox_xmin"), col("bbox_xmax")
    ymin, ymax = col("bbox_ymin"), col("bbox_ymax")
    if len(xmin) == 0:
        return mask
    okb = np.isfinite(xmin) & np.isfinite(xmax) & np.isfinite(ymin) & np.isfinite(ymax)
    if okb.any():
        bx0 = np.clip(xmin[okb].astype(int) - 2, 0, Wd); bx1 = np.clip(xmax[okb].astype(int) + 3, 0, Wd)
        by0 = np.clip(ymin[okb].astype(int) - 2, 0, H); by1 = np.clip(ymax[okb].astype(int) + 3, 0, H)
        kb = (bx1 > bx0) & (by1 > by0)
        if kb.any():
            diff = np.zeros((H + 1, Wd + 1), dtype=np.int32)
            np.add.at(diff, (by0[kb], bx0[kb]), 1); np.add.at(diff, (by1[kb], bx0[kb]), -1)
            np.add.at(diff, (by0[kb], bx1[kb]), -1); np.add.at(diff, (by1[kb], bx1[kb]), 1)
            mask |= diff.cumsum(axis=0).cumsum(axis=1)[:H, :Wd] > 0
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


def seg_medians(data, usable, ranges, axis=1, min_px=20000):
    vals = np.full(32, np.nan)
    for c, (lo, hi) in enumerate(ranges):
        if axis == 1:
            u = usable[:, lo:hi + 1]; d = data[:, lo:hi + 1]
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
    Lc = f - mod
    vb = v[:-1] & v[1:]
    SL = np.full(31, np.nan); SL[vb] = Lc[1:][vb] - Lc[:-1][vb]
    r = np.sqrt(np.nanmean(SL[vb] ** 2)) if vb.sum() >= 4 else np.nan
    return dict(L=Lc, SL=SL, stepRMS=float(r), valid=v, a=a)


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
    return L.rms(a)


def pear(a, b):
    return L.pear(a, b)


def load_frame(prog, filt, det, exp):
    fl = filt.lower()
    key = f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float64) * SB
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    cat = fetch_catalogue(prog, exp, det, fl)
    ncat = int(len(cat.get("x_psf", [])))
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    cmask = catalogue_mask_bbox(data.shape, cat)
    usable = clipped(data, base & (~cmask))
    return data, usable, ncat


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


def select_groups(cen):
    sp = cen[cen["verdict"] == "STEP-PATTERN"].sort_values(["prog", "filt", "det"])
    if len(sp):
        return [(int(r.prog), str(r.filt), str(r.det)) for r in sp.itertuples()][:6], "step-pattern"
    # targeted fallback: top published lmcskyflat A8_ratio_sh per program
    ms = pd.read_csv(f"{LSW}/maps_summary.csv")
    ms["ratio"] = ms["A8_1e3"] / ms["A8_shuffle_med_1e3"]
    chosen = []
    for prog in (1018, 1006):
        sub = ms[ms["prog"] == prog].sort_values(["ratio", "filt", "det"], ascending=[False, True, True])
        for r in sub.itertuples():
            cand = cen[(cen["prog"] == prog) & (cen["filt"] == r.filt) & (cen["det"] == r.det)]
            if len(cand) and bool(cand.iloc[0]["measurable"]):
                chosen.append((int(prog), str(r.filt), str(r.det))); break
    if not chosen:
        meas = cen[cen["measurable"]].sort_values(["prog", "filt", "det"])
        chosen = [(int(meas.iloc[0]["prog"]), str(meas.iloc[0]["filt"]), str(meas.iloc[0]["det"]))]
    return sorted(chosen), "targeted-fallback"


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
             f"P2 same alternating at Delta=64 fake boundaries, seen by TRUE geometry: {pr['P2_true_stepRMS_over_planted']:.3f} of planted -> {'PASS' if pr['P2_pass'] else 'FAIL'} (frozen <= 0.25)",
             f"P3 isolated step 4e-3 channels>=16: true SL(15)/planted = {pr['P3_SL15_ratio']:.3f} (argmax boundary {pr['P3_argmax']}), fake64 SL(15) = {pr['P3_fake64_SL15_ratio']:.3f} (predicted 0.5, frozen [0.2,0.75]), fake32 SL(15) = {pr['P3_fake32_SL15_ratio']:.3f} (predicted ~1.0, reported ungated per adopted B2) -> {'PASS' if pr['P3_pass'] else 'FAIL'}",
             f"ALL PLANTS {'PASS' if pr['all_pass'] else 'FAIL'}"]
    open(f"{W}/planted_pixel_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    groups, mode = select_groups(cen)
    print(f"Stage-B groups ({mode}): {groups}", flush=True)
    fr = pd.read_csv(f"{LSW}/frames_new.csv", dtype={"exp": str})
    fr = fr[fr["status"] == "OK"].copy()
    fr["badq_s"] = fr["badq"].fillna("").astype(str).str.strip()
    fr = fr[fr["badq_s"] != "BADQ"]
    store = np.load(f"{W}/step_store.npz", allow_pickle=False)
    rows, vec = [], {}
    planted_done = False; plant_results = None
    for (prog, filt, det) in groups:
        g = fr[(fr["prog"] == prog) & (fr["filt"] == filt) & (fr["det"] == det)].sort_values(["start", "exp"]).copy()
        g["unit"] = [L.unit_of(prog, r.date, getattr(r, "epoch", "")) for r in g.itertuples()]
        first_per_unit = g.groupby("unit", sort=True).first().reset_index()
        per_unit = []
        for r in first_per_unit.to_dict("records"):
            data, usable, ncat = load_frame(prog, filt, det, r["exp"])
            st = frame_stats(data, usable)
            row = dict(prog=prog, filt=filt, det=det, unit=r["unit"], date=r["date"], exp=r["exp"],
                       ncat=ncat, n_usable=int(usable.sum()),
                       stepRMS_pix=st["true"]["stepRMS"], stepRMS_fake32=st["fake32"]["stepRMS"],
                       stepRMS_fake64=st["fake64"]["stepRMS"], stepRMS_rot90=st["rot90"]["stepRMS"],
                       stepRMS_approx=st["approx"]["stepRMS"], stepRMS_approx_fake32=st["approx_fake32"]["stepRMS"],
                       stepRMS_approx_fake64=st["approx_fake64"]["stepRMS"],
                       stepRMS_g=rms(st["g"]), stepRMS_gshift=rms(st["gshift"]))
            rows.append(row); per_unit.append((r["unit"], st))
            if not planted_done and (prog, filt, det) == groups[0]:
                a_plant = float(r["plane_a_njy_as2"])
                plant_results = run_plants(data, usable, a_plant)
                plant_results["frame"] = f"{r['exp']}_{det}_{filt.lower()}"
                plant_results["a_gunits"] = a_plant
                planted_done = True
            del data, usable, st
        SLm = np.nanmean(np.stack([s["true"]["SL"] for _, s in per_unit]), axis=0)
        SLd = np.stack([s["true"]["SL"] for _, s in per_unit])
        with np.errstate(invalid="ignore"):
            SE = np.nanstd(SLd, axis=0, ddof=1) / np.sqrt(len(per_unit))
        gm = np.nanmean(np.stack([s["g"] for _, s in per_unit]), axis=0)
        gsm = np.nanmean(np.stack([s["gshift"] for _, s in per_unit]), axis=0)
        f32 = np.nanmean(np.stack([s["fake32"]["SL"] for _, s in per_unit]), axis=0)
        f64 = np.nanmean(np.stack([s["fake64"]["SL"] for _, s in per_unit]), axis=0)
        r90 = np.nanmean(np.stack([s["rot90"]["SL"] for _, s in per_unit]), axis=0)
        key = f"{prog}_{filt}_{det}"
        SL_grid = store[f"{key}__SL"]; vb_grid = store[f"{key}__valid_b"]
        stepRMS_pix = rms(SLm)
        gates = dict(gate1=pear(SLm, np.where(vb_grid, SL_grid, np.nan)),
                     stepRMS_pix=stepRMS_pix, stepRMS_fake32=rms(f32), stepRMS_fake64=rms(f64),
                     stepRMS_rot90=rms(r90), stepRMS_g=rms(gm), stepRMS_gshift=rms(gsm),
                     r_rot180=pear(SLm, SLm[::-1]), n_units=len(per_unit))
        gates["gate1_pass"] = bool(gates["gate1"] >= 0.5)
        gates["gate2_pass"] = bool(gates["stepRMS_g"] >= 1.5 * gates["stepRMS_gshift"])
        gates["gate3_pass"] = bool(gates["stepRMS_pix"] > 1.5 * gates["stepRMS_rot90"])
        gates["gate4_pass"] = bool(gates["stepRMS_pix"] > 1.10 * gates["stepRMS_fake64"])
        gates["confirmed"] = bool(gates["gate1_pass"] and gates["gate2_pass"] and gates["gate3_pass"] and gates["gate4_pass"])
        vec[key] = dict(SL_pix=SLm, SE_pix=SE, g=gm, gshift=gsm, SL_fake32=f32, SL_fake64=f64,
                        SL_rot90=r90, SL_grid=SL_grid, valid_grid=vb_grid,
                        fp_col=np.nanmean(np.stack([s["fp_col"] for _, s in per_unit]), axis=0),
                        units=np.array([d for d, _ in per_unit], dtype="<U16"))
        rows.append(dict(prog=prog, filt=filt, det=det, unit="UNIT-MEAN", date="", exp="",
                         ncat=np.nan, n_usable=np.nan, stepRMS_approx=np.nan, **gates))
        print(f"{key}: stepRMS_pix {stepRMS_pix:.4e} fake64 {gates['stepRMS_fake64']:.4e} rot90 {gates['stepRMS_rot90']:.4e} "
              f"g {gates['stepRMS_g']:.4e} gshift {gates['stepRMS_gshift']:.4e} corr_grid {gates['gate1']:.3f} confirmed {gates['confirmed']}", flush=True)
    pd.DataFrame(rows).to_csv(f"{W}/pixel_stage.csv", index=False)
    flat = {}
    for key, d in vec.items():
        for k2, v in d.items():
            flat[f"{key}__{k2}"] = v
    np.savez_compressed(f"{W}/pixel_store.npz", **flat)
    if planted_done and plant_results is not None:
        pd.DataFrame([plant_results]).to_csv(f"{W}/planted_pixel.csv", index=False)
        write_plant_report(plant_results)
    lines = [f"muse_lmcgain Stage B (selection mode: {mode}):",
             "group | stepRMS_pix | fake32 | fake64 | rot90 | g | gshift | corr_grid | r_rot180 | confirmed"]
    for key in vec:
        d = pd.DataFrame([r for r in rows if r.get("unit") == "UNIT-MEAN" and f"{r['prog']}_{r['filt']}_{r['det']}" == key])
        if not len(d):
            continue
        r = d.iloc[0]
        lines.append(f"{key} | {r['stepRMS_pix']:.3e} | {r['stepRMS_fake32']:.3e} | {r['stepRMS_fake64']:.3e} | "
                     f"{r['stepRMS_rot90']:.3e} | {r['stepRMS_g']:.3e} | {r['stepRMS_gshift']:.3e} | {r['gate1']:.3f} | {r['r_rot180']:.3f} | {r['confirmed']}")
    open(f"{W}/pixel_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()
