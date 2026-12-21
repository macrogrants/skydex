# Targeted (GW / short-GRB) pass: keep only triggers 0-10 d after each event, apply the v2 vetoes,
# record window coverage; plus a native-cadence check at the event position (fast afterglow control).
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0, "/root/kilonova")
import knpipe as K
ROOT = "/root/kilonova"
T = pd.concat([pd.read_csv(f) for f in sys.argv[2:]], ignore_index=True).drop_duplicates("name")
RES = sys.argv[1]
import os; VER = os.environ.get("VER", "v2")
real_all = pd.read_csv(f"{ROOT}/triggers_all_{VER}.csv")
rows = []; trig = []
from multiprocessing import Pool
def one(args):
    r, f = args
    d = json.load(open(f)); s = d["summary"]
    if s.get("status") != "ok":
        return [dict(name=r["name"], event=r["event"], status=s.get("status"))], []
    te = r["t_event_btjd"]
    cov = (s["t0"] <= te + 10) and (s["t1"] >= te)
    days = max(0.0, min(s["t1"], te + 10) - max(s["t0"], te))
    zmax = tz = p999 = np.nan
    if cov:
        data = K.load(s["path"]); t, F = data[0], data[1]
        R, ref, rr, sysd = K.regress(F, t)
        cy, cx = s["cy"], s["cx"]; by, bx = int(np.floor(cy - 0.5)), int(np.floor(cx - 0.5))
        lc = R[:, by:by + 2, bx:bx + 2].sum(axis=(1, 2)); z = (lc - np.median(lc)) / K.rsig(lc)
        w = np.abs(t - te) < 0.25
        zmax = float(z[w].max()) if w.any() else np.nan
        tz = float(t[w][np.argmax(z[w])]) if w.any() else np.nan
        p999 = float(np.percentile(z, 99.9))
    row = dict(name=r["name"], event=r["event"], src=r.get("src", "GW"), sector=s["sector"], status="ok",
               dist_mpc=r["dist_mpc"], covers_0_10d=bool(cov), days_in_window=round(days, 2),
               lim5_6h=s.get("lim5_6h"), native_z_at_event=zmax, t_native_peak=tz, native_z_p999_sector=p999)
    tr = []
    for x in d["triggers"]:
        if te - 0.5 <= x["t_peak"] <= te + 10:
            x.update(event=r["event"], name=r["name"]); tr.append(x)
    return [row], tr
jobs = [(r, f) for r in T.to_dict("records") for f in glob.glob(f"{RES}/{r['name']}__*.json")]
with Pool(int(os.environ.get("NP", "8"))) as p:
    for a_, b_ in p.imap_unordered(one, jobs, chunksize=4):
        rows += a_; trig += b_
R = pd.DataFrame(rows); R.to_csv(f"{RES}_coverage.csv", index=False)
TR = pd.DataFrame(trig)
if len(TR):
    def ctx(name, sector, camera, t, by, bx):
        o = real_all[(real_all.sector == sector) & (real_all.name != name)]
        return o[(o.camera == camera) & (np.abs(o.t_peak - t) < 1)].name.nunique(), o[np.abs(o.t_peak - t) < 0.5].name.nunique(), 0
    src = open(f"{ROOT}/aggregate_{VER}.py").read()
    fdef = src[src.index("def fails"):src.index("ctx = [context")]
    exec(fdef)
    TR["fail"] = ["|".join(fails(x, *ctx(x["name"], x["sector"], x["camera"], x["t_peak"], x["by"], x["bx"]))) for x in TR.to_dict("records")]
    TR["survives"] = TR.fail == ""
    TR.to_csv(f"{RES}_triggers_window_{VER}.csv", index=False)
print(R.groupby("status").size().to_string())
ok = R[R.status == "ok"]
print("galaxy/position-sectors ok:", len(ok), " covering 0-10 d:", int(ok.covers_0_10d.sum()), " events covered:", ok[ok.covers_0_10d].event.nunique())
print("triggers in 0-10 d windows:", len(TR), " surviving v2 vetoes:", int(TR.survives.sum()) if len(TR) else 0)
if len(TR): print(TR[["event", "name", "sector", "t_peak", "kind", "mf_snr", "gen", "fail"]].to_string())
print(ok.sort_values("native_z_at_event", ascending=False)[["event", "name", "sector", "covers_0_10d", "days_in_window", "native_z_at_event", "native_z_p999_sector", "t_native_peak"]].head(15).to_string())
