import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."
OUT = f"{ROOT}/work/muse_movinggroups"
s = pd.read_csv(f"{OUT}/run_summary.csv")
g = pd.read_csv(f"{OUT}/groups_all.csv")
inj = pd.read_csv(f"{OUT}/injections.csv")

verdict = {"fields": {}, "injections": {}}
for field in ["COSMOS", "Kepler"]:
    real = s[(s.field == field) & (s.kind == "real")].iloc[0]
    ctl = s[(s.field == field) & (s.kind != "real")]
    ctl_maxmax = int(ctl["max_group_N"].max())
    real_groups = g[(g.field == field) & (g.kind == "real") & (~g.bulk_core)]
    cands = []
    for r in real_groups.itertuples():
        cands.append(dict(cluster=int(r.cluster), N=int(r.N),
                          passes_Nge8=bool(r.N >= 8),
                          passes_gt_control_max=bool(r.N > ctl_maxmax),
                          candidate=bool(r.N >= 8 and r.N > ctl_maxmax)))
    verdict["fields"][field] = dict(
        n=int(real["n_clustered"] * 0 + (s[(s.field == field)]["n_noise"].iloc[0] + real["n_clustered"])),
        real_n_groups=int(real["n_groups"]), real_max_group_N=int(real["max_group_N"]),
        real_members_in_groups=int(real["members_in_groups"]),
        real_bulk_core_N=int(real["bulk_core_N"]), real_n_noise=int(real["n_noise"]),
        control_n_groups=dict(mean=float(ctl["n_groups"].mean()), sd=float(ctl["n_groups"].std(ddof=1)),
                              min=int(ctl["n_groups"].min()), max=int(ctl["n_groups"].max())),
        control_max_group_N=dict(mean=float(ctl["max_group_N"].mean()), sd=float(ctl["max_group_N"].std(ddof=1)),
                                 min=int(ctl["max_group_N"].min()), max=int(ctl["max_group_N"].max())),
        control_members_in_groups=dict(mean=float(ctl["members_in_groups"].mean()),
                                       sd=float(ctl["members_in_groups"].std(ddof=1)),
                                       min=int(ctl["members_in_groups"].min()), max=int(ctl["members_in_groups"].max())),
        control_bulk_core_N=dict(mean=float(ctl["bulk_core_N"].mean()), sd=float(ctl["bulk_core_N"].std(ddof=1)),
                                 min=int(ctl["bulk_core_N"].min()), max=int(ctl["bulk_core_N"].max())),
        rank_of_real_max_group_N=int((ctl["max_group_N"] < real["max_group_N"]).sum() + 1),
        n_control_max_ge_real=int((ctl["max_group_N"] >= real["max_group_N"]).sum()),
        groups=[cands[i] for i in range(len(cands))],
        n_candidates=int(sum(c["candidate"] for c in cands)))
    # rank definition note: rank 1 = smallest; report count of controls >= real instead as primary
for (field, ninj), sub in inj.groupby(["field", "N_inj"]):
    verdict["injections"][f"{field}_N{ninj}"] = dict(recovered=int(sub["recovered"].sum()), n=int(len(sub)))
verdict["any_candidate"] = any(v["n_candidates"] > 0 for v in verdict["fields"].values())
with open(f"{OUT}/verdict.json", "w") as f:
    json.dump(verdict, f, indent=1)
print(json.dumps(verdict, indent=1))

# figure: per field, control max_group_N distribution vs real marker; n_groups real vs controls
fig, axes = plt.subplots(2, 2, figsize=(9, 6.5))
for row, field in enumerate(["COSMOS", "Kepler"]):
    ctl = s[(s.field == field) & (s.kind != "real")]
    real = s[(s.field == field) & (s.kind == "real")].iloc[0]
    for col, ax in [("max_group_N", axes[row, 0]), ("n_groups", axes[row, 1])]:
        vals = ctl[col].to_numpy(float)
        ax.hist(vals, bins=np.arange(-0.5, max(vals.max(), float(real[col])) + 1.5, 1.0),
                color="0.75", edgecolor="0.4")
        ax.axvline(float(real[col]), color="red", lw=2, label=f"real = {float(real[col]):.0f}")
        ax.legend(fontsize=8)
    axes[row, 0].set_title(f"{field}: max non-bulk group N (40 controls)", fontsize=10)
    axes[row, 1].set_title(f"{field}: number of groups N>=6 (40 controls)", fontsize=10)
fig.tight_layout()
fig.savefig(f"{OUT}/real_vs_controls.png", dpi=130)
print("figure written")
