import json, glob, numpy as np, pandas as pd
T = pd.read_csv("./a2_targets.csv").set_index("name")
rows = []
for f in glob.glob("./inj4/*.json"):
    d = json.load(open(f))
    if d.get("status") != "ok": rows.append(dict(name=d["name"], status=d.get("status"))); continue
    r = dict(name=d["name"], event=d["event"], status="ok", sector=f.split("tess-s")[1][:4])
    for m in ["kn_M-15", "kn_M-16", "kn+ag_211211A-like", "kn+ag_230307A-like"]:
        r[m] = bool(d.get(m, {}).get("hit"))
    rows.append(r)
R = pd.DataFrame(rows); R["dist_mpc"] = R.name.map(T.dist_mpc); R["cat"] = R.name.map(T.src)
R.to_csv("./a5_trigger_time_injections.csv", index=False)
print(R.status.value_counts().to_dict())
ok = R[R.status == "ok"]
E = ok.groupby("event").agg(n=("name", "size"), D=("dist_mpc", "median"), **{m: (m, "mean") for m in ["kn_M-15", "kn_M-16", "kn+ag_211211A-like", "kn+ag_230307A-like"]})
pd.set_option("display.width", 200); print(E.round(2).to_string())
print("events with data at the trigger:", len(E), "| recovered fraction (mean over positions):", ok[["kn_M-15", "kn_M-16", "kn+ag_211211A-like", "kn+ag_230307A-like"]].mean().round(2).to_dict())
