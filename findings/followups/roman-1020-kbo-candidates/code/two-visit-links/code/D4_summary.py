"""D4: summary of the D3 joint fits (real pairs and controls) of field r141 against the LINK criterion of RULES_D.
-> work/satellite/D/D4_links.csv, D4_links.txt"""
import os, json, glob, numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
M = pd.read_csv("work/satellite/D/D1_map.csv").set_index("id")
def mag(k):
    if k.startswith("S5"): return pd.read_csv("work/satellite/D/1020_1024_r141_%s_obs.csv" % k).mag.median()
    return M.loc["SH-R1020-" + k, "mag"]
R = []
for f in sorted(glob.glob("work/satellite/D/fits/*.json")):
    j = json.load(open(f)); t = j["tag"].split("_"); kind = t[0]
    a, b = (t[1], t[2]) if not t[1] == "S5" else ("S5_" + t[2], t[3])
    if t[1] != "S5" and t[2] == "S5": b = "S5_" + t[3]
    if kind == "ctl":
        rest = j["tag"].split("_%s_%s_" % (a, b))[-1]
    else: rest = ""
    vm = np.abs(np.array(j["visit_mean_mas"])).max()
    R.append(dict(kind=kind, X=a, Y=b, realisation=rest, control=j["control"], n=j["n"], chi2_dof=j["chi2_dof"], rms_mas=j["rms_mas"], max_visit_mean_mas=vm, rho=j["rho"], a=j["a"], e=j["e"], inc=j["inc"],
                  bound=j["bound"], best_bound_chi2_dof=(j["best_bound_chi2"] / j["dof"]) if j["best_bound_chi2"] else np.nan, link=j["link"], dmag=abs(mag(a) - mag(b))))
R = pd.DataFrame(R); R["link_and_mag"] = R.link & (R.dmag <= 0.5); R.to_csv("work/satellite/D/D4_links.csv", index=False)
re_ = R[R.kind == "real"].sort_values("chi2_dof"); ct = R[R.kind == "ctl"]
L = ["D4: joint N-body fits of cross-date pairs in field r141 (RULES_D, D3 with amendment D-1). LINK = chi2/dof <= 2, visit means < 10 mas, best orbit bound; brightness within 0.5 mag reported alongside.",
     "real pairs fitted: %d; passing LINK: %d; of these with brightness within 0.5 mag: %d" % (len(re_), re_.link.sum(), re_.link_and_mag.sum()), "", "real pairs, best first:",
     re_.to_string(index=False, float_format=lambda v: "%.3f" % v), ""]
if len(ct):
    L.append("controls (translated 60-600 arcsec, seed 20261212, and mirrored), per real pair:")
    for (a, b), g in ct.groupby(["X", "Y"]):
        L.append("  %s-%s: %d realisations, passing LINK %d; smallest chi2/dof %.2f" % (a, b, len(g), g.link.sum(), g.chi2_dof.min()))
open("work/satellite/D/D4_links.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
