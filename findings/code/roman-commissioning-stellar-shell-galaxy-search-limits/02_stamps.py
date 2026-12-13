"""Render F158 (+F106/F062 second filter) stamps for frozen top-20 + 10 controls per field.
361x361 px (19.9 arcsec) from family-L L3 coadds, up to 3 visits/filter, median-subtracted,
inverse-variance combined. Blind codes SG-<prog>-NN shuffled (seed 20261213).
usage: 02_stamps.py [prog ...]   outputs stamps/<code>.npz, targets.csv, stamp_status.csv, sheets/
Sheets display stamps downsampled x2 (0.11 arcsec/pix); full-res stamps kept for zooms/stats."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_shellgal")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor

PROGS = sys.argv[1:] if len(sys.argv) > 1 else ["1049", "1062", "1084"]
HALF = 180; MAXVIS = 3; SEED = 20261213
os.makedirs("work/muse_shellgal/stamps", exist_ok=True)
os.makedirs("work/muse_shellgal/sheets", exist_ok=True)
os.makedirs("work/muse_shellgal/chain", exist_ok=True)

PS = 0.055 / 3600.0
def load_cells(prog):
    m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv" % prog))], ignore_index=True)
    m = m.drop_duplicates("cell").set_index("cell")[["ra_ref", "dec_ref", "x_ref", "y_ref", "ra_c", "dec_c"]].astype(float)
    a0, d0 = np.radians(m.ra_ref), np.radians(m.dec_ref); a, d = np.radians(m.ra_c), np.radians(m.dec_c)
    cosc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.degrees(np.cos(d) * np.sin(a - a0) / cosc) / PS
    fam = np.where(abs(m.x_ref.values - xi.values - 2499.5) < 3, "L", np.where(abs(m.x_ref.values + xi.values - 2499.5) < 3, "R", "?"))
    m["family"] = fam
    return m[m.family == "L"]

def sky2pix(C, cell, ra, dec):
    c = C.loc[cell]; a0, d0 = np.radians(c.ra_ref), np.radians(c.dec_ref)
    a, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    cosc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.cos(d) * np.sin(a - a0) / cosc; eta = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / cosc
    return float(c.x_ref - np.degrees(xi) / PS), float(c.y_ref + np.degrees(eta) / PS)

def find_cell(C, ra, dec):
    d2 = ((C.ra_c - ra) * np.cos(np.radians(dec))) ** 2 + (C.dec_c - dec) ** 2
    for cell in d2.nsmallest(25).index:
        x, y = sky2pix(C, cell, ra, dec)
        if 190 <= x < 4810 and 190 <= y < 4810:
            return cell, x, y
    return None

def meta_map(prog, cells_index):
    m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv" % prog))], ignore_index=True)
    m = m.drop_duplicates(["cell", "visit", "filt"])
    m = m[m.cell.isin(cells_index)]
    m["ckey"] = m.key.str.replace("/L4/", "/L3/", regex=False).str.replace("_cat.parquet", "_coadd.asdf", regex=False)
    m["filt"] = m.filt.astype(str).str.lower(); m["visit"] = m.visit.astype(str)
    return {(r.cell, r.visit, r.filt): r for r in m.itertuples()}

def cut_one(args):
    key, x, y = args
    try:
        xi, yi = int(round(x)), int(round(y))
        arr, ya = P.read_rows(key, yi - HALF, yi + HALF)
        st = np.full((2 * HALF + 1, 2 * HALF + 1), np.nan, "f4")
        xa, xb = max(0, xi - HALF), min(P.NX - 1, xi + HALF)
        st[ya - (yi - HALF):ya - (yi - HALF) + arr.shape[0], xa - (xi - HALF):xb - (xi - HALF) + 1] = arr[:, xa:xb + 1]
        return st
    except Exception as e:
        print("cut fail", key, repr(e)[:100], flush=True)
        return None

def combine(cuts):
    arrs = [c - np.nanmedian(c) for c in cuts if c is not None and np.isfinite(c).mean() > 0.5]
    if not arrs:
        return None, 0
    cube = np.array(arrs)
    sig = np.array([1.4826 * np.nanmedian(np.abs(a)) for a in arrs])
    sig[sig <= 0] = np.nanmedian(sig[sig > 0]) if np.any(sig > 0) else 1.0
    w = (1.0 / sig ** 2)[:, None, None] * np.isfinite(cube)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.nansum(cube * w, axis=0) / np.where(w.sum(axis=0) > 0, w.sum(axis=0), np.nan)
    return out.astype("f4"), len(arrs)

# target list with shuffled blind codes (built once, all progs)
targets = []
for prog in ["1049", "1062", "1084"]:
    top = pd.read_csv("work/muse_shellgal/top20_%s.csv" % prog); top["kind"] = "top"
    ctl = pd.read_csv("work/muse_shellgal/controls_%s.csv" % prog); ctl["kind"] = "control"
    T = pd.concat([top, ctl], ignore_index=True)
    rng = np.random.default_rng(SEED)
    order = rng.permutation(len(T))
    T = T.iloc[order].reset_index(drop=True)
    for i in range(len(T)):
        T.loc[i, "code"] = "SG-%s-%02d" % (prog, i + 1)
    targets.append(T)
TALL = pd.concat(targets, ignore_index=True)
TALL.to_csv("work/muse_shellgal/targets.csv", index=False)
print("targets", len(TALL), TALL.kind.value_counts().to_dict(), flush=True)
TALL = TALL[TALL.prog.astype(str).isin(PROGS)] if "prog" in TALL else TALL
# prog column may be string; codes carry prog anyway
TALL = TALL[TALL.code.str.split("-").str[1].isin(PROGS)]
print("rendering", len(TALL), PROGS, flush=True)

cells_by_prog = {p: load_cells(p) for p in PROGS}
meta_by_prog = {p: meta_map(p, cells_by_prog[p].index) for p in PROGS}
cat_cache = {}

def visits_for(prog, cell, x, y, filt):
    ck = (prog, cell)
    if ck not in cat_cache:
        d = pd.read_parquet("work/highz/cat/%s/%s.parquet" % (prog, cell), columns=["x_centroid", "y_centroid", "visit", "filt"])
        d["visit"] = d.visit.astype(str); d["filt"] = d.filt.astype(str).str.lower()
        cat_cache[ck] = d
    d = cat_cache[ck]; d = d[d.filt == filt]
    if len(d) == 0:
        return []
    dist = np.hypot(d.x_centroid.values - x, d.y_centroid.values - y)
    ok = d[dist <= 9.0]
    out = []
    for v in sorted(ok.visit.unique()):
        m = meta_by_prog[prog].get((cell, v, filt))
        if m is not None:
            out.append((str(v), float(m.exptime) if pd.notna(m.exptime) else 0.0, str(m.ckey)))
    out.sort(key=lambda t: -t[1])
    return out[:MAXVIS]

rows = []
for t in TALL.itertuples():
    prog = t.code.split("-")[1]
    npz_path = "work/muse_shellgal/stamps/%s.npz" % t.code
    if os.path.exists(npz_path):
        print(t.code, "exists skip", flush=True); continue
    rep_ok = isinstance(t.rep_cell, str) and t.rep_cell not in ("nan", "") and np.isfinite(t.rep_x)
    if rep_ok and (float(t.rep_x) < HALF + 10 or float(t.rep_x) > P.NX - HALF - 10 or float(t.rep_y) < HALF + 10 or float(t.rep_y) > P.NX - HALF - 10):
        fc = find_cell(cells_by_prog[prog], float(t.ra), float(t.dec))
        if fc is not None:
            cell, x, y = fc; how = "rep_edge_altcell"
        else:
            cell, x, y = t.rep_cell, float(t.rep_x), float(t.rep_y); how = "rep"
    elif rep_ok:
        cell, x, y = t.rep_cell, float(t.rep_x), float(t.rep_y); how = "rep"
    else:
        fc = find_cell(cells_by_prog[prog], float(t.ra), float(t.dec))
        if fc is None:
            rows.append(dict(code=t.code, prog=prog, status="NO_CELL", nvis158=0)); continue
        cell, x, y = fc; how = "find_cell"
    jobs, labels = [], []
    for filt in ("f158", "f106", "f062"):
        vs = visits_for(prog, cell, x, y, filt)
        if not vs:
            cand = [(str(vv), float(mm.exptime) if pd.notna(mm.exptime) else 0.0, str(mm.ckey))
                    for (cc, vv, ff), mm in meta_by_prog[prog].items() if cc == cell and ff == filt]
            cand.sort(key=lambda tt: -tt[1]); vs = cand[:MAXVIS]
        for v, ex, key in vs:
            jobs.append((key, x, y)); labels.append((filt, v))
    with ThreadPoolExecutor(2) as ex:
        cuts = list(ex.map(cut_one, jobs))
    per = {}
    for (filt, v), c in zip(labels, cuts):
        if c is not None:
            per.setdefault(filt, []).append(c)
    out = {}; nvis = {}
    for filt, cs in per.items():
        comb, n = combine(cs)
        if comb is not None:
            out["s_" + filt] = comb; out["n_" + filt] = np.array(n); nvis[filt] = n
    if "s_f158" not in out:
        rows.append(dict(code=t.code, prog=prog, status="NO_STAMP", rep_how=how, cell=cell, nvis158=0)); continue
    np.savez_compressed(npz_path, **out)
    rows.append(dict(code=t.code, prog=prog, status="OK", rep_how=how, cell=cell, x=x, y=y,
                     nvis158=nvis.get("f158", 0), nvis106=nvis.get("f106", 0), nvis062=nvis.get("f062", 0),
                     ra=float(t.ra), dec=float(t.dec)))
    print(t.code, prog, how, "n158", nvis.get("f158", 0), "n106", nvis.get("f106", 0), "n062", nvis.get("f062", 0), flush=True)

R = pd.DataFrame(rows)
if len(R):
    R.to_csv("work/muse_shellgal/stamp_status_%s.csv" % "_".join(PROGS), index=False)
    print(R.status.value_counts().to_dict(), flush=True)

# ---- blind sheets for rendered stamps of these progs: 6 targets/sheet, ds2 display ----
def ds2(a):
    h, w = a.shape; h2, w2 = h // 2 * 2, w // 2 * 2
    return np.nanmean(a[:h2, :w2].reshape(h2 // 2, 2, w2 // 2, 2), axis=(1, 3))

def show(ax, arr, title):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    d = ds2(arr)
    ax.imshow(d, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=10 * sg, interpolation="nearest")
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])

codes = [t.code for t in TALL.itertuples() if os.path.exists("work/muse_shellgal/stamps/%s.npz" % t.code)]
per_sheet = 6
for si in range(0, len(codes), per_sheet):
    chunk = codes[si:si + per_sheet]
    fig, axes = plt.subplots(3, 4, figsize=(18, 13.5))
    for j, code in enumerate(chunk):
        z = np.load("work/muse_shellgal/stamps/%s.npz" % code)
        a1 = axes[j // 2, (j % 2) * 2]; a2 = axes[j // 2, (j % 2) * 2 + 1]
        show(a1, z["s_f158"], "%s F158 (n=%d)" % (code, int(z["n_f158"])))
        if "s_f106" in z:
            show(a2, z["s_f106"], "F106 (n=%d)" % int(z["n_f106"]))
        elif "s_f062" in z:
            show(a2, z["s_f062"], "F062 (n=%d)" % int(z["n_f062"]))
        else:
            a2.axis("off"); a2.set_title("%s no 2nd filter" % code, fontsize=9)
    for ax in axes.flat[len(chunk) * 2:]:
        ax.axis("off")
    fig.suptitle("muse_shellgal blind sheet %s-%d (19.9 arcsec, ds2, N up E left)" % ("_".join(PROGS), si // per_sheet + 1), fontsize=11)
    fig.tight_layout()
    fig.savefig("work/muse_shellgal/sheets/sheet_%s_%02d.png" % ("_".join(PROGS), si // per_sheet + 1), dpi=100)
    plt.close(fig)
print("sheets done", flush=True)
