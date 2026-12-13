import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, re, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code")
from s3util import get

# Only the two centre_sensitive clusters from centre_sensitivity.csv (frozen RULES).
# Stamp centres are NOT moved; stamps document the ambiguity only.
TARGETS = [
 dict(label="abell3128_rep", prog="1061", ra=52.731261, dec=-52.463051, cen=1.75, half=180.0,
      alt=(52.676426,-52.621385,"alt maxS-suspect centre (580 arcsec away, off-stamp direction)")),
 dict(label="abell3128_alt", prog="1061", ra=52.676426, dec=-52.621385, cen=1.75, half=180.0,
      alt=(52.731261,-52.463051,"rep centre")),
 dict(label="nsc173609_both", prog="1084", ra=263.9349, dec=72.6199, cen=0.75, half=260.0,
      alt=(263.963693,72.636560,"rep centre; second cross = alt row centre 263.906328,72.603227")),
]
ALT2 = (263.906328, 72.603227)
os.makedirs("work/muse_clusterrich/figs", exist_ok=True)
metas = {}
for prog in ("1061","1084"):
    src = "work/muse_clusters/catraw" if prog == "1061" else "work/highz/cat"
    m = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(f"{src}/{prog}/meta_*.csv")], ignore_index=True).drop_duplicates(["cell","visit","filt"])
    metas[prog] = m[m.filt.str.lower()=="f158"].copy()
def find(prog, ra, dec):
    if prog == "1061":
        best = (1e18, None)
        for f in sorted(glob.glob("work/muse_clusters/catraw/1061/*.parquet")):
            d = pd.read_parquet(f, columns=["ra", "dec"])
            dist = (((d.ra.values-ra)*np.cos(np.radians(dec)))**2 + (d.dec.values-dec)**2)
            j = int(np.argmin(dist))
            if dist[j] < best[0]:
                best = (float(dist[j]), os.path.basename(f)[:-8])
        m = metas[prog]; m = m[m.cell == best[1]]
        return m.iloc[0]
    m = metas[prog]
    d = ((m.ra_c.astype(float)-ra)*np.cos(np.radians(dec)))**2 + (m.dec_c.astype(float)-dec)**2
    return m.iloc[int(np.argmin(d.values))]
samples = {}
# build key index for needed cells only
needed = {}
for t in TARGETS:
    row = find(t["prog"], t["ra"], t["dec"])
    needed[t["label"]] = (str(row.cell), str(row.visit))
print("cells:", needed, flush=True)
keys = {}
pats = {}
for prog, (cell, visit) in [(t["prog"], needed[t["label"]]) for t in TARGETS]:
    if (prog, cell, visit) not in pats:
        pats[(prog, cell, visit)] = re.compile(rf"^roman/public/{prog}/L3/r\d+_p_v{visit}_{re.escape(cell)}_f158_coadd\.asdf\t")
with open("data/index/keys.tsv") as fh:
    for line in fh:
        for k, pat in pats.items():
            if k not in keys and pat.search(line):
                keys[k] = line.split("\t")[0]
print("keys:", keys, flush=True)
import asdf
for t in TARGETS:
    prog, (cell, visit) = t["prog"], needed[t["label"]]
    key = keys.get((prog, cell, visit))
    if not key:
        print("NOKEY", t["label"], prog, cell, visit, flush=True); continue
    dest = f"work/muse_clusterrich/l3tmp_{t['label']}.asdf"
    get(key, dest)
    if prog not in samples:
        samples[prog] = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    samp = samples[prog]
    with asdf.open(dest) as af:
        rom = af.tree["roman"]; img = np.array(rom.data); wcs = rom.meta.wcs
        ra, dec, half = t["ra"], t["dec"], t["half"]
        sub = samp[(np.abs((samp.ra-ra)*np.cos(np.radians(dec))) < half/3600*1.05) & (np.abs(samp.dec-dec) < half/3600*1.05)]
        cx, cy = [float(v[0]) for v in wcs.world_to_pixel_values([ra],[dec])]
        px, py = wcs.world_to_pixel_values(sub.ra.values, sub.dec.values)
        hpx = int(half/0.11); x0, x1 = int(cx-hpx), int(cx+hpx); y0, y1 = int(cy-hpx), int(cy+hpx)
        cut = img[max(y0,0):y1, max(x0,0):x1]
        ox, oy = max(x0,0), max(y0,0)
        med = np.nanmedian(cut); mad = np.nanmedian(np.abs(cut-med))*1.4826
        p99 = np.nanpercentile(cut, 99); scale = max(3*mad, (p99-med)/3.0, 1e-30)
        disp = np.arcsinh(np.clip((cut-med)/scale, -2, 10))
        fig, ax = plt.subplots(figsize=(8,8))
        ax.imshow(disp, origin="lower", cmap="gray_r", vmin=-1, vmax=3)
        px = np.asarray(px, float) - ox; py = np.asarray(py, float) - oy
        inslice = np.abs(sub.C1.values - t["cen"]) <= 0.20
        rel = (px>=0)&(px<cut.shape[1])&(py>=0)&(py<cut.shape[0])
        ax.scatter(px[rel&~inslice], py[rel&~inslice], s=20, facecolors="none", edgecolors="gray", alpha=0.5)
        ax.scatter(px[rel&inslice], py[rel&inslice], s=80, facecolors="none", edgecolors="red", label="slice members (rep slice)")
        if inslice.sum():
            j = np.where(inslice)[0][np.argmin(sub.m158.values[inslice])]
            if rel[j]: ax.scatter([px[j]],[py[j]], s=260, marker="*", color="cyan", label="brightest slice member")
        ax.scatter([cx-ox],[cy-oy], s=300, marker="+", color="cyan", lw=3, label="stamp centre")
        ax.add_patch(plt.Circle((cx-ox, cy-oy), 180/0.11, fill=False, color="cyan", lw=2))
        ax.add_patch(plt.Circle((cx-ox, cy-oy), 90/0.11, fill=False, color="yellow", lw=1.5))
        if t["label"] == "nsc173609_both":
            for (ara, adec, lab) in [(263.963693,72.636560,"rep"), ALT2+("alt",)]:
                gx, gy = [float(v[0]) for v in wcs.world_to_pixel_values([ara],[adec])]
                ax.scatter([gx-ox],[gy-oy], s=320, marker="x", color="magenta", lw=2.5)
                ax.annotate(lab, (gx-ox, gy-oy), color="magenta", fontsize=11)
        else:
            ax.annotate(t["alt"][2], (cx-ox, cy-oy), color="cyan", fontsize=9, xytext=(10,10), textcoords="offset points")
        ax.set_title(f"{t['label']} prog{prog} centre {ra:.4f},{dec:+.4f} +- {half:.0f} arcsec, F158 coadd {cell}")
        ax.set_xticks([]); ax.set_yticks([]); ax.legend(loc="lower left", fontsize=8)
        fig.tight_layout()
        out = f"work/muse_clusterrich/figs/{t['label']}.png"
        fig.savefig(out, dpi=100); plt.close(fig)
        print("rendered", out, "cell", cell, "visit", visit, flush=True)
    os.remove(dest)
    print("deleted", dest, flush=True)
print("PIXEL DONE")
