"""Field B: control of the VISTA VHS epoch on Gaia stars. Twelve S >= 5 Gaia stars (the nine faintest real movers at
G >= 18.5 and the three whose Euclid-Roman motion is false according to Gaia) are passed through 29_euclid_epochs.py;
this script compares the VHS-to-Roman motion with Gaia's.
usage: 37_vhs_control.py <name> [make]    'make' writes work/pm/<name>/gctl.csv (the list); without it, reads gctl_epochs.csv
Output: work/pm/<name>/vhs_gaia_control.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
name = sys.argv[1]; O = W + "/" + name; T = pd.read_csv(O + "/third_epoch.csv")
if len(sys.argv) > 2 and sys.argv[2] == "make":
    g = T[T.grp == "Gaia star"].copy(); g["gpm"] = np.hypot(g.g_pmra, g.g_pmdec)
    L = pd.concat([g[(g.gpm >= 30) & (g.g_G >= 18.5)].sort_values("g_G", ascending=False).head(9), g[g.gpm < 30]])
    L["name"] = ["G%02d_%s" % (i, "real" if p >= 30 else "false") for i, p in enumerate(L.gpm)]; L[["name", "fid"]].to_csv(O + "/gctl.csv", index=False); sys.exit()
T = T.set_index("fid"); L = pd.read_csv(O + "/gctl.csv").set_index("name"); R = pd.read_csv(O + "/gctl_epochs.csv"); TR = 2026.76
v = R[R.source == "VISTA VHS"].copy(); v["vhs_pmx"] = -1e3 * v.x / (TR - v.epoch); v["vhs_pmy"] = -1e3 * v.y / (TR - v.epoch); v["err"] = 1e3 * v.sig / (TR - v.epoch)
for a, b in [("gaia_pmra", "g_pmra"), ("gaia_pmdec", "g_pmdec"), ("search_pmx", "pmx"), ("search_pmy", "pmy"), ("G", "g_G")]: v[a] = [T[b][L.fid[n]] for n in v.name]
k = v.x.notna(); d = np.hypot(v.vhs_pmx - v.gaia_pmra, v.vhs_pmy - v.gaia_pmdec)[k]
out = ["VHS-to-Roman motion against Gaia DR3 for %d Gaia stars (mas/yr): median |difference| %.1f, largest %.1f; in units of the VHS error: median %.1f, largest %.1f" % (k.sum(), d.median(), d.max(), (d / v.err[k]).median(), (d / v.err[k]).max()),
       "names ending in _false are the three stars whose Euclid-Roman motion (search_pm) is contradicted by Gaia", ""]
pd.set_option("display.width", 250); out.append(v[["name", "G", "epoch", "vhs_pmx", "vhs_pmy", "err", "gaia_pmra", "gaia_pmdec", "search_pmx", "search_pmy"]].round(1).to_string(index=False))
open(O + "/vhs_gaia_control.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
