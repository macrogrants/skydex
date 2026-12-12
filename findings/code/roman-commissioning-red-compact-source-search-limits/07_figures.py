"""Entry figures: (a) asinh-stretch L3 cutouts (webp) for unique 1084 pixel passers
+ the failed 1062 passer; (b) colour-colour figure for 1084 (R0-R4 sample density,
frozen passers, pixel passers, blackbody locus). L3 blocks range-read in memory.
Outputs: skydex/muse_redcompact/roman-commissioning-red-compact-source-search-limits/*.webp
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = ("1")
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, "code/highz")
import l3io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ID = "roman-commissioning-red-compact-source-search-limits"
OUT = f"skydex/muse_redcompact/{ID}"
os.makedirs(OUT, exist_ok=True)
W = "work/muse_redcompact"
PX = 0.055
metas = {}
def meta(prog):
    if prog not in metas:
        m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob(f"{W}/cat_links/{prog}/meta_*.csv")],
                      ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
        m["ckey"] = m.key.str.replace("/L4/", "/L3/", regex=False).str.replace("_cat.parquet", "_coadd.asdf", regex=False)
        metas[prog] = {(r.cell, r.visit, r.filt): r.ckey for r in m.itertuples()}
    return metas[prog]

CACHE = {}
def get_array(key):
    if key in CACHE:
        return CACHE[key]
    a = np.asarray(l3io.read_array(key, "data"))
    CACHE.clear(); CACHE[key] = a
    return a

V = pd.read_csv(f"{W}/pixel_verdicts_all.csv", dtype={"prog": str})
C = pd.read_csv(f"{W}/candidates.csv", dtype={"prog": str})
P = V[V.pixel_pass == True].merge(C.drop_duplicates(subset=["ra", "dec"]), on=["prog", "ra", "dec"], how="left", suffixes=("", "_c"))
P1084 = P[P.prog == "1084"].copy()
P1084["_ra5"] = P1084.ra.round(5); P1084["_dec5"] = P1084.dec.round(5)
P1084 = P1084.sort_values("ra").drop_duplicates(subset=["_ra5", "_dec5"])
print("unique 1084 passers", len(P1084))
failed1062 = V[(V.prog == "1062")].iloc[0]
targets = []
for _, r in P1084.iterrows():
    targets.append((str(r.prog), r.cell_c if "cell_c" in r else r.cell, float(r.x_c if "x_c" in r else r.x), float(r.y_c if "y_c" in r else r.y), float(r.ra), float(r.dec), f"passer_{r.ra:.4f}_{r.dec:+.4f}".replace("+", "p").replace("-", "m").replace(".", "d")))
targets.append(("1062", failed1062.cell, float(failed1062.x), float(failed1062.y), float(failed1062.ra), float(failed1062.dec), "failed_1062"))

def best_visit(prog, cell, x, y, filt):
    cat = pd.read_parquet(f"{W}/cat_links/{prog}/{cell}.parquet")
    cat["visit"] = cat.visit.astype(str); cat["filt"] = cat.filt.astype(str)
    near = cat[(np.hypot(cat.x_centroid - x, cat.y_centroid - y) <= 4.5) & (cat.filt == filt)].copy()
    near["sn"] = near.aper02_flux / near.aper02_flux_err
    if not len(near):
        return None
    return str(near.sort_values("sn", ascending=False).iloc[0].visit)

for prog, cell, x, y, ra, dec, name in targets:
    filts = ["f158", "f184", "f129"] if prog != "1049" else ["f062", "f158"]
    fig, axes = plt.subplots(1, len(filts), figsize=(2.6 * len(filts), 2.6))
    for ax, filt in zip(axes, filts):
        visit = best_visit(prog, cell, x, y, filt)
        if visit is None:
            ax.set_title(f"{filt}: no catalogue row", fontsize=9); ax.set_xticks([]); ax.set_yticks([])
            continue
        key = meta(prog)[(cell, visit, filt)]
        a2 = get_array(key)
        # orientation [y,x] verified in 04_pixel (swap False for 1062; check 1084 in verdicts orient cols not stored globally - resolve by peak check on candidate)
        xi, yi = int(round(x)), int(round(y)); R = 40
        sub = a2[yi - R:yi + R + 1, xi - R:xi + R + 1].astype("f8")
        if not np.isfinite(sub).sum() > 100:
            sub = a2[xi - R:xi + R + 1, yi - R:yi + R + 1].astype("f8")
        sky = np.nanmedian(sub)
        sig = 1.4826 * np.nanmedian(np.abs(sub - sky))
        disp = np.arcsinh(np.clip((sub - sky) / max(3 * sig, 1e-9), -10, 50))
        ax.imshow(disp, origin="lower", cmap="viridis", interpolation="nearest")
        ax.plot(R, R, "r+", ms=10)
        ax.set_title(filt, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{prog} RA {ra:.6f} Dec {dec:+.6f}", fontsize=9)
    png = f"{OUT}/{name}.png"; fig.savefig(png, dpi=100); plt.close(fig)
    im = Image.open(png).convert("RGB"); webp = f"{OUT}/{name}.webp"
    im.save(webp, quality=82)
    os.remove(png)
    print(name, os.path.getsize(webp), flush=True)

# colour-colour figure for 1084: sample passing R0-R4 approx from sample parquet + candidates
S = pd.read_parquet(f"{W}/sample_1084.parquet")
EE = dict(f129=0.71, f158=0.62, f184=0.52)
def mag(f, filt):
    return 31.4 - 2.5 * np.log10(np.where(f > 0, f / EE[filt], np.nan))
m129 = mag(S.f_f129.to_numpy("f8"), "f129"); m158 = mag(S.f_f158.to_numpy("f8"), "f158"); m184 = mag(S.f_f184.to_numpy("f8"), "f184")
sn158 = S.f_f158.to_numpy("f8") / S.e_f158.to_numpy("f8"); sn184 = S.f_f184.to_numpy("f8") / S.e_f184.to_numpy("f8")
sel = np.isfinite(m129) & np.isfinite(m158) & np.isfinite(m184) & (sn158 >= 8) & (sn184 >= 8)
x = (m129 - m158)[sel]; yv = (m158 - m184)[sel]
fig, ax = plt.subplots(figsize=(5.2, 4.2))
ax.hexbin(x, yv, gridsize=(90, 70), bins="log", cmap="viridis", mincnt=1)
cand = C[C.prog == "1084"]
ax.plot(cand.c129_158, cand.c158_184, "r.", ms=3, label="frozen-cut passers (99)")
pv = P1084
ax.plot(pv.c129_158, pv.c158_184, "kx", ms=7, mew=1.4, label="pixel passers (10 unique)")
L = pd.read_csv(f"{W}/locus.csv")
bb = L[(L.Av == 0) & (L.T.isin([2000, 2500, 3000, 4000, 6000, 10000]))]
ax.plot(bb["f129-f158"], bb["f158-f184"], "w-o", ms=3, lw=1, label="blackbody locus (Av=0)")
ax.axhline(0.80, color="r", lw=0.8, ls="--"); ax.axvline(0.50, color="r", lw=0.8, ls="--")
ax.set_xlabel("F129-F158 (mag)"); ax.set_ylabel("F158-F184 (mag)")
ax.set_title("Program 1084: red colours (S/N>=8 in F129/F158/F184)", fontsize=10)
ax.legend(fontsize=8); ax.set_xlim(-1, 3); ax.set_ylim(-1.5, 3)
fig.tight_layout(); png = f"{OUT}/colour_colour_1084.png"; fig.savefig(png, dpi=110); plt.close(fig)
Image.open(png).convert("RGB").save(f"{OUT}/colour_colour_1084.webp", quality=85); os.remove(png)
print("colour_colour", os.path.getsize(f"{OUT}/colour_colour_1084.webp"))
