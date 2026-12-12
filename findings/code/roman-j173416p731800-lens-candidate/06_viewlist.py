"""Blind viewing list and contact sheets.
usage: 06_viewlist.py <prog> <seed> [cap]
Reads work/lens/score_<prog>.parquet, work/lens/inject_<prog>_*_cut.npz, work/lens/known/known_<field>.csv (if any).
Writes work/lens/view/<prog>/sheet_XX.png (labels are anonymous view ids only), key.csv (NOT to be opened before grading),
and an empty grades template."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L, viewlib as V
warnings.filterwarnings("ignore")
prog, seed = sys.argv[1], int(sys.argv[2])
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 300
NCTRL = 40
rng = np.random.default_rng(seed)
sc = pd.read_parquet("work/lens/score_%s.parquet" % prog)
red = sc[sc["sample"] == "red"]; blue = sc[sc["sample"] == "blue"]
items = []
real = red[red.g_real.isin(["A", "B"])].sort_values("pri", ascending=False)
ncapped = max(0, len(real) - cap)
for _, r in real.head(cap).iterrows():
    items.append(dict(kind="real", cell=r.cell, idx=int(r.idx), ra=r.ra, dec=r.dec, mgrade=r.g_real))
seen = {(r["cell"], r["idx"]) for r in items}
kfile = "work/lens/known/known_%s_matched.csv" % prog
if os.path.exists(kfile):
    k = pd.read_csv(kfile)
    k = k[k.cell.notna()].copy()
    rank = {"M25": 0, "best": 0, "confident": 1, "S12": 1, "S11": 1, "S10": 2, "S09": 2, "S08": 3, "S07": 4, "S06": 5, "probable": 5, "single-arclet": 5}
    k["rk"] = k.tier.map(rank).fillna(9)
    k = k.sort_values("rk").drop_duplicates(["cell", "idx"])
    nk = 0
    for _, r in k.iterrows():
        if (r.cell, int(r.idx)) not in seen and nk < 60:
            items.append(dict(kind="known", cell=r.cell, idx=int(r.idx), ra=r.t_ra, dec=r.t_dec, mgrade=r.g_real)); seen.add((r.cell, int(r.idx))); nk += 1
bs = blue[blue.g_real.isin(["A", "B"])]
for _, r in bs.sample(n=min(NCTRL, len(bs)), random_state=seed).iterrows():
    items.append(dict(kind="blue", cell=r.cell, idx=int(r.idx), ra=r.ra, dec=r.dec, mgrade=r.g_real))
rn = red[red.g_real == "N"]
for _, r in rn.sample(n=min(NCTRL, len(rn)), random_state=seed).iterrows():
    if (r.cell, int(r.idx)) not in seen:
        items.append(dict(kind="rednull", cell=r.cell, idx=int(r.idx), ra=r.ra, dec=r.dec, mgrade="N"))
injc = []
for f in sorted(glob.glob("work/lens/inject_%s_*_cut.npz" % prog)):
    z = np.load(f, allow_pickle=True)
    meta = pd.DataFrame(z["meta"])
    for j in range(len(meta)):
        injc.append((f, j, meta.iloc[j].to_dict()))
pick = rng.permutation(len(injc))[:NCTRL]
for p in pick:
    f, j, m = injc[p]
    items.append(dict(kind="inj", cell=m["cell"], idx=int(m["idx"]), ra=np.nan, dec=np.nan, mgrade=m["grade"], injfile=f, injrow=j,
                      thE=m["thE"], mag=m["mag"], col=m["col"], beta=m["beta"]))
order = rng.permutation(len(items))
items = [items[i] for i in order]
outdir = "work/lens/view/%s" % prog
os.makedirs(outdir, exist_ok=True)
cache = {}
def getcut(cell):
    if cell not in cache:
        if len(cache) > 6:
            cache.pop(next(iter(cache)))
        z = np.load("work/lens/cut/%s/%s.npz" % (prog, cell), allow_pickle=True)
        cache[cell] = (z["cut"], [str(f) for f in z["filts"]])
    return cache[cell]
injcache = {}
panels = []
for n, it in enumerate(items):
    it["vid"] = "v%04d" % (n + 1)
    if it["kind"] == "inj":
        if it["injfile"] not in injcache:
            z = np.load(it["injfile"], allow_pickle=True); injcache[it["injfile"]] = (z["cut"], [str(f) for f in z["filts"]])
        c, filts = injcache[it["injfile"]]; cut = c[it["injrow"]]
    else:
        c, filts = getcut(it["cell"]); cut = c[it["idx"]]
    im, a = V.pair_panel(cut, filts)
    if im is None:
        it["vid"] = ""; continue
    panels.append((it["vid"], im))
key = pd.DataFrame(items); key = key[key.vid != ""]
key.to_csv(os.path.join(outdir, "key.csv"), index=False)
per = 24
for s in range(0, len(panels), per):
    sh = V.sheet24(panels[s:s + per])
    sh.save(os.path.join(outdir, "sheet_%02d.png" % (s // per + 1)))
with open(os.path.join(outdir, "counts.txt"), "w") as f:
    f.write("viewed %d panels on %d sheets; real M-A/M-B %d (capped out %d)\n" % (len(panels), (len(panels) + per - 1) // per, len(real), ncapped))
print(open(os.path.join(outdir, "counts.txt")).read())
