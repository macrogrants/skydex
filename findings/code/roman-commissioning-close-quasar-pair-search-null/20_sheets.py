"""Contact sheets for the viewing step of the rules (section 6): every grade-1 object, and an equal number of control
stars with a confirmed companion drawn at random (fixed seed), shown the same way: the cutout of the exposure with
the highest S/N in the companion's filter, detector orientation, 0.11 arcsec per pixel, asinh stretch.
usage: 20_sheets.py <seldir>
Writes <seldir>/sheets/grade1_<k>.png, control_stars_<k>.png and <seldir>/control_star_companions_viewed.csv."""
import os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
from PIL import Image, ImageDraw
os.chdir(ROOT)
seldir = sys.argv[1]; OUT = seldir + "/sheets"; os.makedirs(OUT, exist_ok=True)
G = pd.read_csv(seldir + "/candidates.csv"); G = G[G.grade == 1].sort_values("sep")
BF = pd.read_csv(seldir + "/g1like_by_field.csv"); EXCL = set(BF.field[BF.excluded])
C = pd.read_parquet(seldir + "/companions.parquet"); O = pd.read_parquet(seldir + "/objects.parquet")
C = C.merge(O[["kind", "oid", "filt", "field", "sn_med"]], on=["kind", "oid", "filt"])
S = C[(C.kind == "S") & C.confirmed & (C.sep >= G.sep.min()) & (C.sep <= 5.0) & (C.q >= 0.10) & ~C.field.isin(EXCL)]
S = S.sample(n=min(len(G), len(S)), random_state=20261212).sort_values("sep")
S[["oid", "field", "filt", "sep", "pa", "q", "n_det", "n_use", "twofilter", "dcol", "sn_med"]].round(3).to_csv(seldir + "/control_star_companions_viewed.csv", index=False)
MA = pd.read_parquet(seldir + "/meas_all.parquet", columns=["cid", "oid", "kind", "filt", "sn", "usable"])
_npz = {}


def stamp(kind, oid, filt):
    m = MA[(MA.oid == oid) & (MA.kind == kind) & (MA.filt == filt) & MA.usable].sort_values("sn", ascending=False)
    if not len(m): return None
    base, i = m.cid.iloc[0].split(":")
    if base not in _npz:
        if len(_npz) > 6: _npz.clear()
        _npz[base] = np.load(WORK + "/" + base + ".npz")["data"]
    d = _npz[base][int(i)].astype(float); d = d - np.nanmedian(d); pk = np.nanmax(d[44:53, 44:53])
    s = np.arcsinh(d / (0.01 * pk)) / np.arcsinh(1 / 0.01)
    return Image.fromarray((255 * np.clip((s + 0.15) / 1.15, 0, 1)[::-1]).astype("u1")).resize((194, 194), Image.NEAREST)


def sheet(T, kind, name, per=40, ncol=8):
    for k in range(0, len(T), per):
        t = T.iloc[k:k + per]; nrow = int(np.ceil(len(t) / ncol)); im = Image.new("L", (ncol * 196, nrow * 212), 30); dr = ImageDraw.Draw(im)
        for j, r in enumerate(t.itertuples()):
            x, y = (j % ncol) * 196, (j // ncol) * 212; st = stamp(kind, r.oid, r.filt)
            if st is not None: im.paste(st, (x + 1, y + 17))
            dr.text((x + 3, y + 3), "%s %s %.2f\" q%.2f" % (str(r.oid)[-13:], r.filt, r.sep, r.q), fill=255)
        im.save(OUT + "/%s_%d.png" % (name, k // per))


sheet(G, "P", "grade1"); sheet(S, "S", "control_stars")
print(len(G), "grade-1 companions,", len(S), "control-star companions drawn from", int(((C.kind == "S") & C.confirmed & (C.q >= 0.10) & ~C.field.isin(EXCL)).sum()))
