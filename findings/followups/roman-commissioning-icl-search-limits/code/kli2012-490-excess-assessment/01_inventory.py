import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_490")
import l3io
from a490_lib import parse_wcsinfo, pix2world, tangent, key_tag, RA0, DEC0

def visit_token(key):
    m = re.search(r"_p_v(\d+)_", key)
    return m.group(1) if m else ""
def cell_of(key):
    return key.split("_")[-2] if key.endswith("_coadd.asdf") else ""
def header_centre(key):
    y, offs, fb, size = l3io.header(key)
    W = parse_wcsinfo(y)
    ra_c = float(pix2world([2499.5], [2499.5], W)[0][0]); dec_c = float(pix2world([2499.5], [2499.5], W)[1][0])
    return ra_c, dec_c

os.makedirs("work/muse_490/results", exist_ok=True)
tiles = pd.read_csv("work/muse_icl/results/tiles_1049.csv", dtype={"prog": str})
d = np.hypot((tiles.ra_c - RA0) * np.cos(np.radians(DEC0)) * 3600, (tiles.dec_c - DEC0) * 3600)
prim = tiles[d < 1150].copy()
prim["d490"] = d[d < 1150]
print("primary deduped tiles within 1150:", len(prim), flush=True)

rows = []
# primary F158 keys (actual centres known from tiles file)
for _, t in prim.iterrows():
    rows.append(dict(key=t.key, filt="f158", group="primary", cell=t.cell, visit=visit_token(t.key),
                     ra_c=t.ra_c, dec_c=t.dec_c, d490=float(t.d490), tag=key_tag(t.key)))
# primary F062 keys: header-actual centres fetched
f062_prim = prim[prim.key2.notna() & (prim.key2 != "")]
print("primary F062 keys:", len(f062_prim), flush=True)
for _, t in f062_prim.iterrows():
    try:
        ra_c, dec_c = header_centre(t.key2)
    except Exception as e:
        print("HDRFAIL", t.key2, type(e).__name__, flush=True); continue
    X, Y = tangent([ra_c], [dec_c])
    rows.append(dict(key=t.key2, filt="f062", group="primary", cell=t.cell, visit=visit_token(t.key2),
                     ra_c=ra_c, dec_c=dec_c, d490=float(np.hypot(X[0], Y[0])), tag=key_tag(t.key2)))
P = pd.DataFrame(rows)
P.to_csv("work/muse_490/results/primary_tiles.csv", index=False)
print(P.groupby("filt").size().to_dict(), flush=True)

# per-visit candidates
cand = []
cells = pd.read_csv("work/muse_jellyfish/results/cells_1049.csv", dtype={"prog": str})
dd = np.hypot((cells.ra_c - RA0) * np.cos(np.radians(DEC0)) * 3600, (cells.dec_c - DEC0) * 3600)
sel = cells[dd < 1000]
print("F158 per-visit candidates (meta<1000):", len(sel), sel.visit.value_counts().to_dict(), flush=True)
for _, t in sel.iterrows():
    cand.append(dict(key=t.key, filt="f158", cell=t.cell))
# F062 candidates: all f062 keys with cell names in primary near set
near_cells = set(prim.cell.unique())
pat = re.compile(r"^roman/public/1049/L3/r\d+_p_v(\d+)_(.+)_f062_coadd\.asdf$")
n62 = 0
for line in open("data/index/keys.tsv"):
    k = line.split("\t")[0]
    m = pat.match(k)
    if m and m.group(2) in near_cells:
        cand.append(dict(key=k, filt="f062", cell=m.group(2))); n62 += 1
print("F062 candidates by cell name:", n62, flush=True)
C = pd.DataFrame(cand).drop_duplicates("key")
print("total candidates:", len(C), flush=True)
# header-filter to actual centre < 800 for per-visit mosaics
out = []
for i, (_, t) in enumerate(C.iterrows()):
    try:
        ra_c, dec_c = header_centre(t.key)
    except Exception as e:
        print("HDRFAIL", t.key, type(e).__name__, flush=True); continue
    X, Y = tangent([ra_c], [dec_c])
    d490 = float(np.hypot(X[0], Y[0]))
    if d490 < 800:
        out.append(dict(key=t.key, filt=t.filt, cell=t.cell, visit=visit_token(t.key),
                        ra_c=ra_c, dec_c=dec_c, d490=d490, tag=key_tag(t.key)))
    if (i + 1) % 50 == 0:
        print("headers", i + 1, "/", len(C), "kept", len(out), flush=True)
V = pd.DataFrame(out)
V.to_csv("work/muse_490/results/pervisit_tiles.csv", index=False)
print("per-visit kept (<800):", len(V))
print(V.groupby(["filt", "visit"]).size().to_dict())
print("unique keys primary+pervisit:", len(set(P.key) | set(V.key)))
