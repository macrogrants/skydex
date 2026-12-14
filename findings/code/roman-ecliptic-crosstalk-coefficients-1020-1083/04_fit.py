import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""04 fit: per-pair crosstalk coefficients per stratum and family, frozen gates
(RULES.md), family/transform/separation summaries, saturated-subset analogue,
planted summary. Never pools across strata."""
import sys, os, glob, json
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "muse_eclipticcrosstalk") + "/"
rng = np.random.default_rng(20261214)
STRATA = ("S120", "S307", "S294")

chunks = sorted(glob.glob(W + "chunks/*.csv"))
print("chunks", chunks, flush=True)
M = pd.concat([pd.read_csv(c, dtype={"prog": str, "exp": str}) for c in chunks], ignore_index=True) if chunks else pd.DataFrame()
print("measurements", len(M), flush=True)
if len(M):
    print(M.groupby(["stratum", "family"]).size().to_string(), flush=True)

def clean_mask(d):
    # Amendment A1 (2026-12-14): measured-source QA in addition to the frozen clean rows
    qa = (d.source_peak >= 5000) & (d.source_flux02 >= 20000) & ((d.source_flux02 / d.source_kron) >= 0.02)
    m = qa & (d.victim_ndq == 0) & np.isfinite(d.coeff) & np.isfinite(d.coeff_ctrl) & np.isfinite(d.coeff_raw) & (d.source_flux02 > 0)
    # every used shift must be DQ-clean: shiftA used iff finite flux02 recorded with ndq>=0
    a_bad = np.isfinite(d.shiftA_flux02) & (d.shiftA_ndq != 0)
    b_bad = np.isfinite(d.shiftB_flux02) & (d.shiftB_ndq != 0)
    return m & (~a_bad) & (~b_bad)

def boot_med_se(vals, nrep=400):
    vals = np.asarray(vals, float); vals = vals[np.isfinite(vals)]
    n = len(vals)
    if n < 10: return np.nan
    idx = rng.integers(0, n, size=(nrep, n))
    return float(np.std(np.median(vals[idx], axis=1)))

def pair_stats(g):
    """g clean rows for one pair/subset."""
    n = len(g)
    if n == 0:
        return dict(n=0, med=np.nan, se=np.nan, med_ctrl=np.nan, se_ctrl=np.nan, med_raw=np.nan, detected=False)
    med = float(np.median(g.coeff)); se = boot_med_se(g.coeff.values)
    medc = float(np.median(g.coeff_ctrl)); sec = boot_med_se(g.coeff_ctrl.values)
    medr = float(np.median(g.coeff_raw))
    det = bool(n >= 25 and np.isfinite(se) and abs(med) > 3*se and abs(medc) < abs(med)/2.0
               and np.sign(medr) == np.sign(med))
    return dict(n=int(n), med=med, se=se, med_ctrl=medc, se_ctrl=sec, med_raw=medr, detected=det)

lines = []
def emit(s=""):
    lines.append(s); print(s)

rows = []
summary = {"strata": {}}
if len(M):
    M["clean"] = clean_mask(M)
    Mc = M[M.clean].copy()
    emit(f"# crosstalk fits: rows={len(M)} clean={len(Mc)} ({len(Mc)/max(len(M),1):.3f})")
    for stratum in STRATA:
        ms = Mc[Mc.stratum == stratum]
        emit(f"\n### {stratum} clean by family: " + str(ms.groupby('family').size().to_dict()) +
             f" sources={ms.source_id.nunique()}")
        ssum = {"families": {}}
        for fam in ("INTRA", "INTER"):
            mf = ms[ms.family == fam]
            pair_rows = []
            for pair, g in mf.groupby("pair"):
                st = pair_stats(g)
                r0 = g.iloc[0]
                row = dict(stratum=stratum, family=fam, pair=pair, kind=str(r0.kind), chan_sep=int(r0.chan_sep),
                           subset="all", **st)
                rows.append(row); pair_rows.append(row)
                # saturated subset (catalogue flag bit2 of source)
                gs = g[g.source_sat.astype(bool)]
                if len(gs) >= 10:
                    row2 = dict(stratum=stratum, family=fam, pair=pair, kind=str(r0.kind), chan_sep=int(r0.chan_sep),
                                subset="sat", **pair_stats(gs))
                    rows.append(row2)
            tested = [r for r in pair_rows if r["n"] >= 25]
            detp = [r for r in tested if r["detected"]]
            meds = np.array([r["med"] for r in tested], float)
            emit(f"{stratum} {fam}: pairs tested(n>=25)={len(tested)} detected={len(detp)} "
                 f"median-of-pair-medians={np.nanmedian(meds) if len(meds) else np.nan:.3e} "
                 f"p16={np.nanpercentile(meds,16) if len(meds) else np.nan:.3e} p84={np.nanpercentile(meds,84) if len(meds) else np.nan:.3e}")
            for r in sorted(detp, key=lambda z: -abs(z["med"]/z["se"]) if z["se"] else 0)[:20]:
                emit(f"  DETECTED {r['pair']} n={r['n']} med={r['med']:.3e} +/- {r['se']:.3e} ctrl={r['med_ctrl']:.3e} raw={r['med_raw']:.3e}")
            ssum["families"][fam] = dict(n_pairs_tested=len(tested), n_detected=len(detp),
                                         detected_pairs=[r["pair"] for r in detp],
                                         pair_med_median=float(np.nanmedian(meds)) if len(meds) else None)
            if fam == "INTER":
                ssum["by_transform"] = {}
                for trn, gt in [(t, [r for r in tested if r["kind"] == t]) for t in ("same", "flipx", "flipy", "flipboth")]:
                    mm = np.array([r["med"] for r in gt], float)
                    ssum["by_transform"][trn] = dict(n_pairs=len(gt), n_detected=sum(r["detected"] for r in gt),
                                                     pair_med_median=float(np.nanmedian(mm)) if len(mm) else None)
                    emit(f"  {stratum} INTER {trn}: pairs={len(gt)} detected={sum(r['detected'] for r in gt)} pair-med-median={np.nanmedian(mm) if len(mm) else np.nan:.3e}")
            else:
                ssum["by_sep"] = {}
                bins = [(1, 1), (2, 2), (3, 4), (5, 8), (9, 31)]
                for lo, hi in bins:
                    for kind in ("same", "mirror"):
                        gt = [r for r in tested if lo <= r["chan_sep"] <= hi and r["kind"] == kind]
                        mm = np.array([r["med"] for r in gt], float)
                        key = f"sep{lo}-{hi}_{kind}"
                        ssum["by_sep"][key] = dict(n_pairs=len(gt), n_detected=sum(r["detected"] for r in gt),
                                                   pair_med_median=float(np.nanmedian(mm)) if len(mm) else None)
                        emit(f"  {stratum} INTRA sep{lo}-{hi} {kind}: pairs={len(gt)} detected={sum(r['detected'] for r in gt)} pair-med-median={np.nanmedian(mm) if len(mm) else np.nan:.3e}")
            # pooled-within-stratum sensitivity (labelled, never across strata)
            if len(mf):
                st_all = pair_stats(mf)
                ssum["families"][fam]["pooled_within_stratum"] = st_all
                emit(f"  {stratum} {fam} pooled-within-stratum (sensitivity): n={st_all['n']} med={st_all['med']:.3e} +/- {st_all['se']:.3e} ctrl={st_all['med_ctrl']:.3e}")
        summary["strata"][stratum] = ssum
    # shifted-control raw summary per stratum/family
    emit("\n### shifted-control raw coefficients (clean rows)")
    for (stratum, fam), g in Mc.groupby(["stratum", "family"]):
        emit(f"{stratum} {fam}: n={len(g)} median_ctrl={np.median(g.coeff_ctrl):.3e} p16={np.percentile(g.coeff_ctrl,16):.3e} p84={np.percentile(g.coeff_ctrl,84):.3e}")

P = pd.DataFrame(rows)
P.to_csv(W + "pairs.csv", index=False)
# compact per-stratum/family pair tables (subset=all, n>=10) for bundling under the 500 KB/file limit
for (stratum, fam), g in P[(P.subset == "all") & (P.n >= 10)].groupby(["stratum", "family"]):
    gg = g.sort_values("pair")
    with open(W + f"pairs_{stratum}_{fam}.txt", "w") as fh:
        fh.write("pair kind chan_sep n median_coeff se median_ctrl median_raw detected\n")
        for r in gg.itertuples():
            fh.write(f"{r.pair} {r.kind} {int(r.chan_sep)} {int(r.n)} {r.med:.4e} {r.se:.4e} {r.med_ctrl:.4e} {r.med_raw:.4e} {bool(r.detected)}\n")
summary["counts"] = dict(n_rows=int(len(M)) if len(M) else 0,
                         n_clean=int(M.clean.sum()) if len(M) else 0,
                         n_sources=int(M.source_id.nunique()) if len(M) else 0,
                         n_sources_qa=int(M[M.clean].source_id.nunique()) if len(M) else 0,
                         by_stratum_family=(M.groupby(["stratum", "family"]).size().to_dict() if len(M) else {}))
# json-safe keys
summary["counts"]["by_stratum_family"] = {f"{k[0]}|{k[1]}": int(v) for k, v in summary["counts"]["by_stratum_family"].items()} if isinstance(summary["counts"]["by_stratum_family"], dict) else {}

pf = W + "planted_proof.csv"
if os.path.exists(pf):
    Pl = pd.read_csv(pf)
    if len(Pl):
        med = float(np.median(Pl.ratio))
        summary["planted"] = dict(n=int(len(Pl)), med_ratio=med, p16=float(np.percentile(Pl.ratio, 16)),
                                  p84=float(np.percentile(Pl.ratio, 84)), gate_pass=bool(len(Pl) >= 10 and 0.7 <= med <= 1.4))
        emit(f"\nplanted n={len(Pl)} median ratio={med:.3f} gate={summary['planted']['gate_pass']}")
    else:
        summary["planted"] = dict(n=0, gate_pass=False)
else:
    summary["planted"] = dict(n=0, gate_pass=False)

sel = pd.read_csv(W + "selected_exposures.csv", dtype={"prog": str}) if os.path.exists(W+"selected_exposures.csv") else pd.DataFrame()
summary["selected_exposures"] = sel.to_dict("records") if len(sel) else []
emit(f"\ncounts {summary['counts']}")
open(W + "tables.txt", "w").write("\n".join(lines) + "\n")
json.dump(summary, open(W + "summary.json", "w"), indent=1, default=float)
print("WROTE pairs.csv tables.txt summary.json", flush=True)
