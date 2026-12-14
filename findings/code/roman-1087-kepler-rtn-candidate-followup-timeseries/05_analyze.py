import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import glob, json
import numpy as np, pandas as pd
import sys
sys.path.insert(0, 'code/muse_rtnkep')
import stamplib

ORIG = ["r0108701001001001001_0001", "r0108701001001001001_0002",
        "r0108702029001001012_0001", "r0108702029001001012_0002"]

def main():
    sel = pd.read_csv("work/muse_rtnkep/selected_pixels.csv")
    exps = pd.read_csv("work/muse_rtnkep/selected_exposures.csv")
    exps = exps[exps.keep == 1].sort_values("start").reset_index(drop=True)
    exps["exp_index"] = range(len(exps))
    files = sorted(glob.glob("work/muse_rtnkep/chunks/*.npz"))
    expect = len(exps) * 18
    print("chunks", len(files), "expected", expect, flush=True)
    assert len(files) == expect, f"incomplete census {len(files)}/{expect}"
    # assemble per-pixel series
    series = {int(pid): dict(sig=[], seed=[], exc=[], hot=[], warm=[]) for pid in sel.pixel_id}
    orig_seed = {}  # pixel_id -> list of (exp, seed) for original 4
    orig_exp_index = {}
    for _, r in exps.iterrows():
        if r.exp in ORIG: orig_exp_index[str(r.exp)] = int(r.exp_index)
    for f in files:
        z = np.load(f)
        for pid, s, sd, e, h, w in zip(z["pixel_id"].tolist(), z["sig"].tolist(),
                                       z["seed"].tolist(), z["exc"].tolist(),
                                       z["hot"].tolist(), z["warm"].tolist()):
            d = series[int(pid)]
            d["sig"].append(float(s)); d["seed"].append(bool(sd))
            d["exc"].append(float(e)); d["hot"].append(bool(h)); d["warm"].append(bool(w))
    rows = []
    for r in sel.itertuples():
        d = series[int(r.pixel_id)]
        assert len(d["sig"]) == len(exps), (r.pixel_id, len(d["sig"]))
        sig = np.array(d["sig"]); seed = np.array(d["seed"])
        summ = stamplib.pixel_summary(sig, seed)
        exc = np.array(d["exc"]); ok = np.isfinite(sig)
        summ.update(dict(pixel_id=int(r.pixel_id), group=str(r.group), det=int(r.det),
                         y=int(r.y), x=int(r.x), pattern=str(r.pattern),
                         hotcnt_orig=int(r.hotcnt_orig), warmcnt_orig=int(r.warmcnt_orig),
                         k_orig=int(r.k_orig),
                         median_exc=float(np.nanmedian(exc[ok])) if ok.any() else np.nan,
                         frac_hot=float(np.mean(np.array(d["hot"])[ok])) if ok.any() else np.nan,
                         frac_warm=float(np.mean(np.array(d["warm"])[ok])) if ok.any() else np.nan))
        # original-epoch pattern from stamp series
        if all(e in orig_exp_index for e in ORIG):
            idx = [orig_exp_index[e] for e in ORIG]
            nA = int(seed[idx[0]]) + int(seed[idx[1]])
            nB = int(seed[idx[2]]) + int(seed[idx[3]])
            summ["orig_stamp_pattern"] = f"A{nA}B{nB}"
            oi = idx
            summ["orig_stamp_sig"] = ";".join(f"{sig[i]:.2f}" if np.isfinite(sig[i]) else "nan" for i in oi)
        rows.append(summ)
    df = pd.DataFrame(rows)
    df.to_csv("work/muse_rtnkep/per_pixel.csv", index=False)
    cand = df[df.group == "rtn_candidate"]
    # original pattern reproduction for candidates
    match = 0; tot = 0; mism = {}
    for r in cand.itertuples():
        want = "A2B0" if r.pattern == "A2B0" else "A0B2"
        tot += 1
        if r.orig_stamp_pattern == want: match += 1
        else: mism[r.orig_stamp_pattern] = mism.get(r.orig_stamp_pattern, 0) + 1
    # aggregates
    agg_rows = []
    CLASSES = ["persistent-high", "two-state-flip", "never-seed", "rare-seed",
               "near-threshold", "other-intermediate", "no-valid"]
    for g, sub in df.groupby("group"):
        row = dict(group=g, n=len(sub))
        for c in CLASSES: row[f"n_{c}"] = int((sub.cls == c).sum())
        row["n_seedfrac0"] = int((sub.frac_seed == 0).sum())
        row["n_seedfrac1"] = int((sub.frac_seed == 1).sum())
        row["median_of_median_sig"] = float(sub.median_sig.median())
        row["q25_median_sig"] = float(sub.median_sig.quantile(0.25))
        row["q75_median_sig"] = float(sub.median_sig.quantile(0.75))
        row["median_frac_seed"] = float(sub.frac_seed.median())
        row["median_transitions"] = float(sub.transitions.median())
        agg_rows.append(row)
    agg = pd.DataFrame(agg_rows)
    agg.to_csv("work/muse_rtnkep/by_group.csv", index=False)
    # candidates by pattern and by detector
    by_pat = cand.groupby("pattern").agg(
        n=("pixel_id", "count"), n_persistent_high=("cls", lambda s: int((s == "persistent-high").sum())),
        n_two_state=("cls", lambda s: int((s == "two-state-flip").sum())),
        n_never=("cls", lambda s: int((s == "never-seed").sum())),
        median_frac_seed=("frac_seed", "median"), median_sig=("median_sig", "median"),
        median_transitions=("transitions", "median")).reset_index()
    by_pat.to_csv("work/muse_rtnkep/candidates_by_pattern.csv", index=False)
    by_det = cand.groupby("det").agg(
        n=("pixel_id", "count"), n_persistent_high=("cls", lambda s: int((s == "persistent-high").sum())),
        n_two_state=("cls", lambda s: int((s == "two-state-flip").sum())),
        n_never=("cls", lambda s: int((s == "never-seed").sum())),
        n_near=("cls", lambda s: int((s == "near-threshold").sum())),
        median_frac_seed=("frac_seed", "median"), median_sig=("median_sig", "median")).reset_index()
    by_det.to_csv("work/muse_rtnkep/candidates_by_detector.csv", index=False)
    # candidates by original DQ class
    cand2 = cand.copy()
    cand2["dq_orig"] = np.where(cand2.hotcnt_orig >= 1, "hot_any", np.where(cand2.warmcnt_orig >= 1, "warm_only", "neither"))
    by_dq = cand2.groupby("dq_orig").agg(
        n=("pixel_id", "count"), n_persistent_high=("cls", lambda s: int((s == "persistent-high").sum())),
        n_two_state=("cls", lambda s: int((s == "two-state-flip").sum())),
        n_never=("cls", lambda s: int((s == "never-seed").sum())),
        median_frac_seed=("frac_seed", "median"), median_sig=("median_sig", "median")).reset_index()
    by_dq.to_csv("work/muse_rtnkep/candidates_by_dqorig.csv", index=False)
    pilot = json.load(open("work/muse_rtnkep/pilot.json")) if os.path.exists("work/muse_rtnkep/pilot.json") else {}
    headline = dict(
        n_exposures=len(exps), exp_start=str(exps.start.min()), exp_end=str(exps.start.max()),
        n_selected_pixels=len(sel), n_candidates=len(cand),
        orig_pattern_match=match, orig_pattern_total=tot,
        orig_pattern_mismatches={k: int(v) for k, v in sorted(mism.items())},
        by_group=agg.to_dict("records"),
        cand_by_pattern=by_pat.to_dict("records"),
        cand_persistent_high=int((cand.cls == "persistent-high").sum()),
        cand_two_state=int((cand.cls == "two-state-flip").sum()),
        cand_never=int((cand.cls == "never-seed").sum()),
        cand_rare=int((cand.cls == "rare-seed").sum()),
        cand_near=int((cand.cls == "near-threshold").sum()),
        cand_other=int((cand.cls == "other-intermediate").sum()),
        pilot_mode=pilot.get("mode"),
    )
    with open("work/muse_rtnkep/headline.json", "w") as f:
        json.dump(headline, f, indent=2)
    print(json.dumps(headline, indent=2), flush=True)
    print("ANALYZE DONE", flush=True)

if __name__ == "__main__":
    main()
