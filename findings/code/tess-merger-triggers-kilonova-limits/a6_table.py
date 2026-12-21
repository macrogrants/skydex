import pandas as pd, numpy as np
T = pd.read_csv("./a2_targets.csv"); A = pd.read_csv("./a1_triggers_all.csv").set_index("name")
C = pd.read_csv("./results_grb4_coverage.csv"); I = pd.read_csv("./a5_trigger_time_injections.csv")
rows = []
for ev, g in T.groupby("event"):
    c = C[C.event == ev]; i = I[(I.event == ev) & (I.status == "ok")]
    a = A.loc[ev]; a = a.iloc[0] if isinstance(a, pd.DataFrame) else a
    rows.append(dict(trigger=ev, type=a["cat"], z=a["z"] if isinstance(a["z"], str) else "", positions=len(g), sectors=g.sectors.iloc[0],
                     trigger_inside_TESS_data=len(i) > 0, days_covered_0_10=round(c.days_in_window.max(), 2) if len(c) else 0,
                     lim5_6h_Tmag=round(c.lim5_6h.median(), 2) if len(c) else np.nan, dist_used_mpc=round(g.dist_mpc.median(), 0),
                     rec_kn_M15=round(i["kn_M-15"].mean(), 2) if len(i) else np.nan, rec_kn_M16=round(i["kn_M-16"].mean(), 2) if len(i) else np.nan,
                     rec_211211A_like=round(i["kn+ag_211211A-like"].mean(), 2) if len(i) else np.nan, rec_230307A_like=round(i["kn+ag_230307A-like"].mean(), 2) if len(i) else np.nan,
                     native_z_at_trigger=round(c.native_z_at_event.max(), 1) if len(c) else np.nan))
R = pd.DataFrame(rows).sort_values("trigger"); R.to_csv("./A_tess_trigger_limits_table.csv", index=False)
pd.set_option("display.width", 250); print(R.drop(columns=["z"]).to_string(index=False))
print("triggers:", len(R), " trigger time inside TESS data:", int(R.trigger_inside_TESS_data.sum()))
