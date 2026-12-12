import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

OUT = "work/muse_jellyfish/results"
Ms = []
for prog in ["1061", "1049", "1062", "1084"]:
    m = pd.read_csv(f"{OUT}/measure_{prog}.csv", dtype={"prog": str})
    Ms.append(m)
M = pd.concat(Ms, ignore_index=True)
M.to_csv(f"{OUT}/measure_all.csv", index=False)
lines = []
def out(s=""):
    print(s, flush=True); lines.append(s)

out("=== totals by prog x kind ===")
for (prog, kind), g in M.groupby(["prog", "kind"]):
    meas = g[g.measured == True]
    out(f"{prog} {kind}: rows={len(g)} measured={len(meas)} centre_fail={int(g.centre_fail.fillna(False).sum()) if 'centre_fail' in g else '?'} "
        f"real_pass={int(g.passed.sum())} rot_pass={int(g.rot_passed.sum())} mirror_pass={int(g.mirror_passed.sum())} "
        f"real_rate_meas={g.passed.sum()/max(len(meas),1):.4f} rot_rate={g.rot_passed.sum()/max(len(meas),1):.4f}")
out("\n=== per cluster (members, measured) ===")
mem = M[(M.kind == "member") & (M.measured == True)]
for cid, g in mem.groupby("cluster_id"):
    out(f"{cid}: n_meas={len(g)} real={int(g.passed.sum())} rot={int(g.rot_passed.sum())} "
        f"field_scaled_expected={np.nan:.1f}")
# field-scaled expectation per prog
out("\n=== field-scaled expected member passes (field rate x member measured N) ===")
for prog in ["1061", "1049", "1062", "1084"]:
    f = M[(M.prog == prog) & (M.kind == "field") & (M.measured == True)]
    mm = M[(M.prog == prog) & (M.kind == "member") & (M.measured == True)]
    fr = f.passed.sum() / max(len(f), 1)
    out(f"{prog}: field_rate={fr:.4f} (n={len(f)}, pass={int(f.passed.sum())}) member_meas={len(mm)} expected_field_passes={fr*len(mm):.1f} actual_member_pass={int(mm.passed.sum())}")
out("\n=== members by cluster with expected (using prog field rate) ===")
for prog in ["1061", "1049", "1062", "1084"]:
    f = M[(M.prog == prog) & (M.kind == "field") & (M.measured == True)]
    fr = f.passed.sum() / max(len(f), 1)
    mm = M[(M.prog == prog) & (M.kind == "member") & (M.measured == True)]
    for cid, g in mm.groupby("cluster_id"):
        out(f"{prog} {cid}: n={len(g)} real={int(g.passed.sum())} rot={int(g.rot_passed.sum())} exp_field={fr*len(g):.1f}")

out("\n=== injections ===")
Its = []
for prog in ["1061", "1049", "1062", "1084"]:
    try:
        i = pd.read_csv(f"{OUT}/inject_{prog}.csv", dtype={"prog": str})
        if len(i):
            Its.append(i)
            out(f"{prog}: n={len(i)} pass={int(i.passed_inj.sum())} median tail_frac_inj={i.tail_frac_inj.median():.3f} median shift={i.shift_inj.median():.2f} median S={i.S_tail_inj.median():.1f}")
    except FileNotFoundError:
        out(f"{prog}: no inject file")
if Its:
    I = pd.concat(Its, ignore_index=True)
    out(f"ALL injections: n={len(I)} pass={int(I.passed_inj.sum())} rate={I.passed_inj.mean():.3f}")

out("\n=== passers (all kinds) companion breakdown ===")
p = M[M.passed == True]
out(f"total passers={len(p)} members={int((p.kind=='member').sum())} field={int((p.kind=='field').sum())}")
out(f"member passers companion(flag)={int(p[p.kind=='member'].companion.sum())} broad={int(p[p.kind=='member'].companion_broad.sum())} noflag={int(((p.kind=='member')&(~p.companion)).sum())}")
p.to_csv(f"{OUT}/passers_all.csv", index=False)
open(f"{OUT}/summary_counts.txt", "w").write("\n".join(lines) + "\n")
print("saved summary_counts.txt, passers_all.csv")
