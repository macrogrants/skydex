import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pick example pixel stamps (one per class/prog) and convert to webp <=150KB for the draft.
# usage: 08_figures.py <outdir>
import sys, glob
import pandas as pd
from PIL import Image
outdir = sys.argv[1] if len(sys.argv) > 1 else "skydex/muse_compactgal/roman-commissioning-compact-galaxy-search-limits"
os.makedirs(outdir, exist_ok=True)
V = pd.read_csv("work/muse_compactgal/results/verdicts.csv", dtype={"prog": str})
picks = []
for (prog, cls), g in V.groupby(["prog", "pixel_class"]):
    picks.append(g.sort_values("m158_ap").iloc[0])
S = V[V.verdict.str.startswith("SURVIVOR")]
for _, r in S.head(6).iterrows():
    picks.append(r)
manifest = []
for r in picks:
    pat = "work/muse_compactgal/stamps/%s/stamp_%s_*_%.4f_%.4f.png" % (r.prog, r.prog, float(r.ra), float(r.dec))
    fs = sorted(glob.glob(pat))
    if not fs:
        print("MISSING stamp", pat); continue
    name = "ex_%s_%s_%.4f_%.4f.webp" % (r.prog, str(r.pixel_class).replace(" ", "_").replace("/", "_")[:18], float(r.ra), float(r.dec))
    im = Image.open(fs[0]).convert("RGB")
    im.thumbnail((620, 620))
    im.save(os.path.join(outdir, name), "WEBP", quality=82)
    sz = os.path.getsize(os.path.join(outdir, name))
    manifest.append(dict(file=name, prog=str(r.prog), pixel_class=str(r.pixel_class), verdict=str(r.verdict),
                         ra=float(r.ra), dec=float(r.dec), bytes=sz))
    print(name, sz, r.pixel_class, r.verdict)
pd.DataFrame(manifest).to_csv(os.path.join(outdir, "figure_manifest.csv"), index=False)
print("figures", len(manifest), "max bytes", max([m["bytes"] for m in manifest], default=0))
