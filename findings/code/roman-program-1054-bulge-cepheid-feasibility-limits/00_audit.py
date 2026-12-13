"""STEP-ZERO cadence audit (stdlib + joined t arrays). Usage: 00_audit.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import csv, json, glob, collections
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
W = os.path.join(ROOT, "work/muse_bulgeceph")
OUT = os.path.join(W, "results")
os.makedirs(OUT, exist_ok=True)

def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data/index/exposures_1054.csv"))))
    byfilt = collections.Counter(r["filt"] for r in rows)
    f146 = sorted(float(r["mjd_mid"]) for r in rows if r["filt"] == "F146")
    clusters = []; cur = [f146[0]]
    for x in f146[1:]:
        if x - cur[-1] > 1.0:
            clusters.append(cur); cur = [x]
        else:
            cur.append(x)
    clusters.append(cur)
    fields = []
    for F in range(6):
        d = np.load(os.path.join(ROOT, f"work/muse_bulgerrl/joined/f{F}_triggered.npz"))
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"])
        dq = np.load(os.path.join(ROOT, f"work/muse_bulgerrl/joined/f{F}_quiet.npz"))
        fields.append(dict(field=F, n_trig=int(len(d["ra"])), n_quiet=int(len(dq["ra"])),
                           mag_min=float(np.nanmin(d["mag"])), mag_max=float(np.nanmax(d["mag"])),
                           n1_pts=int((seg == 0).sum()), n2_pts=int((seg == 1).sum()),
                           span1_d=float(t[seg == 0].max() - t[seg == 0].min()),
                           span2_d=float(t[seg == 1].max() - t[seg == 1].min()),
                           baseline_med_d=float(np.median(t[seg == 1]) - np.median(t[seg == 0])),
                           baseline_full_d=float(t.max() - t.min())))
    span2 = float(np.median([f["span2_d"] for f in fields]))
    span1 = float(np.median([f["span1_d"] for f in fields]))
    base = float(np.median([f["baseline_med_d"] for f in fields]))
    table = []
    for P in (1, 1.5, 2, 3, 5, 10, 20, 50):
        table.append(dict(P_d=P, night2_phase_cycles=span2 / P, night1_phase_cycles=span1 / P,
                          cycles_over_baseline=base / P,
                          alias_spacing_dP=P * P / base))
    # known Cepheid step-zero counts from bulgecross matched tables
    cep_counts = {}
    for fn, clscol, fname in [("matched_VSX.csv", "cls", "VSX"), ("matched_VIVACE.csv", "Class", "VIVACE"),
                              ("matched_OGLE_OCVS.csv", "cls", "OGLE-OCVS")]:
        rd = list(csv.DictReader(open(os.path.join(ROOT, "work/muse_bulgecross", fn))))
        groups = collections.Counter()
        for r in rd:
            c = r.get(clscol, "").strip()
            if c.upper() in ("CEP", "DCEP", "DCEPS", "DCEPS(B)", "CWA", "CWB", "T2CEP"):
                key = (c, r.get("in_foot") == "True", r.get("match_varindex") == "True", r.get("match_either") == "True")
                groups[key] += 1
        cep_counts[fname] = {f"{k[0]}|foot={k[1]}|var={k[2]}|either={k[3]}": v for k, v in sorted(groups.items())}
    audit = dict(by_filter=dict(byfilt), f146_total=len(f146),
                 f146_clusters=[dict(n=len(c), span_d=float(c[-1] - c[0]), start=float(c[0])) for c in clusters],
                 fields=fields, median_span1_d=span1, median_span2_d=span2, median_baseline_d=base,
                 phase_table=table, cepheid_stepzero_counts=cep_counts,
                 n_triggered_total=int(sum(f["n_trig"] for f in fields)),
                 n_quiet_total=int(sum(f["n_quiet"] for f in fields)))
    json.dump(audit, open(os.path.join(OUT, "audit.json"), "w"), indent=1)
    lines = [f"F146 total {len(f146)}; clusters " + "; ".join(f"n={len(c)} span={c[-1]-c[0]:.4f}d" for c in clusters),
             f"per-unit kept: night1 {fields[0]['n1_pts']} pts span {span1:.4f} d; night2 {fields[0]['n2_pts']} pts span {span2:.4f} d; baseline(medians) {base:.3f} d",
             f"triggered total {audit['n_triggered_total']}; quiet total {audit['n_quiet_total']}",
             "P_d  night2_cyc  night1_cyc  cycles/baseline  alias_dP"]
    for r in table:
        lines.append(f"{r['P_d']:<4} {r['night2_phase_cycles']:.4f}     {r['night1_phase_cycles']:.4f}     {r['cycles_over_baseline']:.2f}            {r['alias_spacing_dP']:.3f}")
    txt = "\n".join(lines) + "\n\nCepheid step-zero counts:\n" + json.dumps(cep_counts, indent=1) + "\n"
    open(os.path.join(OUT, "audit.txt"), "w").write(txt)
    print(txt)

if __name__ == "__main__":
    main()
