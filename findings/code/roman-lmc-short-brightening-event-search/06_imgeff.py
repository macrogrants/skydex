#!/usr/bin/env python
"""Image-level against catalogue-level efficiency of selection E for the SAME events on the SAME stars
(03_search --injfile writes {tag}_imgc.parquet and {tag}_imgi.parquet), then the pixel vetting of the
image-level events that pass (imginj.py vet).  The same file serves code/lmcshort and code/m13.

  06_imgeff.py select --dir <injection search dir>     pass/fail tables, writes {tag}_imgi_eval.parquet for the vetting
  06_imgeff.py summary --dir <injection search dir>    paired efficiencies, vetting pass rates, imginj_summary.json
"""
import os, sys, glob, json, importlib
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # 2026-12-12 successor: before numpy
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
mode, d = sys.argv[1], sys.argv[sys.argv.index("--dir") + 1]
os.environ["LMCSHORT_SEARCH"] = d
sel = importlib.import_module("04_select")
from common import *
RES = os.path.join(WORK, "results"); OUTD = os.path.join(WORK, "imginj")
C = sel.CUTS
TE = np.array([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 4, 8, 16, 30])
lab = [f"{TE[i]:g}-{TE[i + 1]:g}" for i in range(len(TE) - 1)]


def load(kind):
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else "*"          # one set, e.g. wfi08_d1 (select step while other sets are still being written)
    fs = sorted(glob.glob(os.path.join(d, f"{only}_{kind}.parquet")))
    df = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    raw = df.copy()
    df["mag"] = df.mag0; df["iso_frac"] = df.iso_frac_inj
    df = sel.need(df, sel.ECOLS)
    df["searched"] = sel.quality(raw.assign(mag=raw.mag0), C)
    _, m = sel.flow(sel.sel_E(df, "S_inj", ref="none"))
    ep = {}
    t_fit = np.full(len(df), np.nan)
    for (det, date), g in df.groupby(["det", "date"]):
        t = pd.read_csv(os.path.join(d, f"{det}_d{date}_epochs.csv")).t_h.values
        t_fit[df.index.get_indexer(g.index)] = np.interp(g.i0.fillna(0).values, np.arange(len(t)), t)
    df["pass_E"] = m & (np.abs(t_fit - df.t0_h) <= np.maximum(0.07, 2 * df.hwhm.fillna(0) * CADENCE_S / 3600))
    return df


c = load("imgc"); i = load("imgi")
assert len(c) == len(i) and (c.inj_index.values == i.inj_index.values).all() and (c.det.values == i.det.values).all()
if mode == "select":
    for (det, date), g in i.groupby(["det", "date"]):
        g.to_parquet(os.path.join(d, f"{det}_d{date}_imgi_eval.parquet"))
        print(det, date, "image-level events passing E:", int(g.pass_E.sum()), "of", len(g), "; catalogue-level:", int(c.pass_E[g.index].sum()))
    sys.exit(0)
out = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.append(s)
pd.set_option("display.width", 250)
# vetting results (image-level events that passed E; possibly a random subset per set)
V = []
for f in sorted(glob.glob(os.path.join(OUTD, "vet_img_*.csv"))):
    v = pd.read_csv(f); tag = os.path.basename(f)[8:-4]; v["det"] = tag.split("_d")[0]; v["date"] = int(tag.split("_d")[1]); V.append(v)
V = pd.concat(V, ignore_index=True) if V else pd.DataFrame()
if len(V): V["vet_ok"] = V.V4_pixel_confirms & V.V4b_on_star & V.V2_neighbours_ok & V.V7_not_fixed_pixel
summ = {}
for date in sorted(c.date.unique()):
    for det in ["all"] + sorted(c.det[c.date == date].unique()):
        m = (c.date == date).values & c.searched.values & (c.u0_inj <= 1).values
        if det != "all": m &= (c.det == det).values
        rows = []
        for k in range(len(TE) - 1):
            b = m & (c.tE_h >= TE[k]).values & (c.tE_h < TE[k + 1]).values
            w = c.u0_inj.values[b]
            if b.sum() < 10: rows.append(dict(tE_h=lab[k], n=int(b.sum()))); continue
            pc = np.average(c.pass_E.values[b], weights=w); pi = np.average(i.pass_E.values[b], weights=w)
            both = np.average(c.pass_E.values[b] & i.pass_E.values[b], weights=w)
            r = dict(tE_h=lab[k], n=int(b.sum()), eff_catalogue=pc, eff_image=pi, both=both, only_catalogue=pc - both, only_image=pi - both, ratio=pi / pc if pc > 0 else np.nan)
            if len(V):
                vv = V[(V.date == date) & ((V.det == det) if det != "all" else True)]
                ii = i[b & i.pass_E.values]
                vv = vv.merge(ii[["det", "date", "inj_index", "u0_inj"]].rename(columns={"u0_inj": "u0w"}), on=["det", "date", "inj_index"])
                if len(vv) >= 5:
                    fv = np.average(vv.vet_ok, weights=vv.u0w)
                    r.update(n_vetted=len(vv), vet_pass=fv, V4=np.average(vv.V4_pixel_confirms, weights=vv.u0w), V4b=np.average(vv.V4b_on_star, weights=vv.u0w),
                             V2=np.average(vv.V2_neighbours_ok, weights=vv.u0w), V7=np.average(vv.V7_not_fixed_pixel, weights=vv.u0w), eff_image_vetted=pi * fv, ratio_vetted=pi * fv / pc if pc > 0 else np.nan)
            rows.append(r)
        Tt = pd.DataFrame(rows)
        say(f"\n===== date {date}, {det}: paired efficiency of selection E, catalogue level against image level (impact parameter uniform in [0,1]) =====")
        say(Tt.round(3).to_string(index=False))
        if det == "all":
            Tt.to_csv(os.path.join(RES, f"imginj_eff_date{date}.csv"), index=False)
            summ[int(date)] = Tt
# one number: sum over Einstein-time bins of efficiency (equal weight per log bin where both are measured), image / catalogue
tot_c = tot_i = tot_iv = 0.0; n = 0
for date, Tt in summ.items():
    g = Tt.dropna(subset=["eff_catalogue"]) if "eff_catalogue" in Tt else Tt.iloc[:0]
    tot_c += g.eff_catalogue.sum(); tot_i += g.eff_image.sum(); n += int(g.n.sum())
    tot_iv += (g.eff_image_vetted.fillna(g.eff_image * (np.average(V.vet_ok) if len(V) else 1.0))).sum() if "eff_image_vetted" in g else g.eff_image.sum()
J = dict(n_events=n, image_over_catalogue_selection_only=tot_i / tot_c if tot_c > 0 else None, image_over_catalogue_including_vetting=tot_iv / tot_c if tot_c > 0 else None,
         n_vetted=int(len(V)), vet_pass_all=float(V.vet_ok.mean()) if len(V) else None, V4=float(V.V4_pixel_confirms.mean()) if len(V) else None,
         V4b=float(V.V4b_on_star.mean()) if len(V) else None, V2=float(V.V2_neighbours_ok.mean()) if len(V) else None, V7=float(V.V7_not_fixed_pixel.mean()) if len(V) else None,
         events_with_saturated_exposure=None, disagree_fraction=float((c.pass_E != i.pass_E)[c.searched & (c.u0_inj <= 1)].mean()))
# moving-object test V6 on injected events, which do not move (imginj.mover_stats; added 2026-12-12 with the V6 amendment)
if len(V) and "V6_not_mover" in V and V.V6_not_mover.notna().any():
    v6 = V[V.V6_not_mover.notna()].copy(); tf = lambda x: x.astype(str) == "True"
    v6["short"] = v6.n_diff_in_event < 36
    J.update(V6_n=int(len(v6)), V6_frozen_pass=float(tf(v6.V6_not_mover).mean()), V6_half_shift_part_pass=float(tf(v6.V6_half_shift_part_ok).mean()), V6_stack_part_pass=float(tf(v6.V6_stack_part_ok).mean()))
    say("\n===== moving-object test V6 as frozen, applied to injected events (they do not move) =====")
    for (date, short), g in v6.groupby(["date", "short"]):
        say(f"date {date}, {'fewer than 36' if short else '36 or more'} in-event exposures: {len(g)} events; pass V6 {tf(g.V6_not_mover).mean():.3f}; half-shift part {tf(g.V6_half_shift_part_ok).mean():.3f}; shift-and-stack part {tf(g.V6_stack_part_ok).mean():.3f}; "
            f"median half shift {g.half_shift_pix.median():.3f} pix")
    fr = (v6.dF_true_nJy / (10 ** ((31.4 - v6.mag) / 2.5))).clip(upper=10)
    for lo_, hi_ in ((0, 0.05), (0.05, 0.15), (0.15, 0.5), (0.5, 11)):
        g = v6[(fr >= lo_) & (fr < hi_)]
        if len(g) >= 5: say(f"peak excess {lo_:g} to {hi_:g} of the star's flux: {len(g)} events; half-shift part passes {tf(g.V6_half_shift_part_ok).mean():.3f}")
say("\nsummary:", json.dumps(J, indent=1))
json.dump(J, open(os.path.join(RES, "imginj_summary.json"), "w"), indent=1)
open(os.path.join(RES, "imginj_efficiency.txt"), "w").write("\n".join(out) + "\n")
