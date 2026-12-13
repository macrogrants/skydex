"""Build muse_rcb limits entry (0 claim-ready) + tables/code bundles."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import shutil
ROOT = "."; OUT = ROOT + "/work/muse_rcb/results"; FIG = ROOT + "/work/muse_rcb/figs"; CODE = ROOT + "/code/muse_rcb"
ID = "roman-pfac-rcb-fade-search-limits"; DEST = ROOT + "/skydex/muse_rcb/" + ID
os.makedirs(DEST + "/code", exist_ok=True)
for f in ["screen_plane.png", "injection_recovery.png", "fade_lightcurves.png"]:
    shutil.copy(FIG + "/" + f, DEST + "/" + f)
def sanitise(t):
    return t.replace(".", ".").replace("USER", "USER")
parts = []
def add(name, path):
    parts.append("### " + name + "\n" + sanitise(open(path, errors="ignore").read()).rstrip())
for nm in ["summary.txt", "tier_counts.csv", "vet.csv", "vet_pixel.csv", "vet_latent.csv",
           "vet_perdate.csv", "vet_perfilter.csv", "injection_recovery.csv",
           "catalogue_checks.log", "catalogue_skydex.csv", "log_02_vet.txt"]:
    add(nm, OUT + "/" + nm)
open(DEST + "/code/tables.txt", "w").write("\n\n".join(parts) + "\n")
for f in ["01_rcb.py", "02_vet.py", "03_figures_summary.py", "04_catalogues.py", "05_make_entry.py", "calio.py", "run_all.sh"]:
    open(DEST + "/code/" + f, "w").write(sanitise(open(CODE + "/" + f).read()))
open(DEST + "/code/RULES.md", "w").write(sanitise(open(ROOT + "/work/muse_rcb/RULES.md").read()))
short = "RCB-like fade search of 2,649 PFAC stars: 0 claim-ready; two-date fade limits by depth"
assert len(short) <= 120, len(short)
tmpl = open(CODE + "/entry_template.md").read()
entry = tmpl.replace("__ID__", ID).replace("__SHORT__", short)
open(DEST + "/" + ID + ".md", "w").write(entry)
print("wrote", DEST + "/" + ID + ".md", "short_len", len(short))
