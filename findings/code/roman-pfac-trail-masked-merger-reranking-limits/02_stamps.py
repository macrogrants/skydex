"""Render F158 (and F106) stamps for the frozen NEW masked top-20 (1084 only; RULES.md
2026-12-13), compute pixstats, and write blind contact sheets. Identical stamp procedure
to wave-4 code/muse_mergers/02_stamps.py (copied logic, paths adapted): family-L L3 coadds,
up to 3 visits/filter, catalogue detection within 0.5 arcsec (9 px), A2 fallback, A/S stats.
Codes MM2-1084-NN assigned in shuffled order (seed 20261213); kind/rank only in targets.csv.
usage: 02_stamps.py
outputs: work/muse_mergers2/stamps/<code>.npz, targets.csv, pixstats.csv, sheets/sheet_*.png"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_mergers2")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor

PROG = "1084"
HALF = 90; MAXVIS = 3
os.makedirs("work/muse_mergers2/stamps", exist_ok=True)
os.makedirs("work/muse_mergers2/sheets", exist_ok=True)
os.makedirs("work/muse_mergers2/chain", exist_ok=True)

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
    for cell in d2.nsmallest(6).index:
        x, y = sky2pix(C, cell, ra, dec)
        if 100 <= x < 4900 and 100 <= y < 4900:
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

def pixstats(stamp):
    yy, xx = np.mgrid[0:stamp.shape[0], 0:stamp.shape[1]]
    r = np.hypot(xx - HALF, yy - HALF) * 0.055
    bg = np.nanmedian(stamp[(r >= 3.0) & (r <= 4.9)])
    I = np.clip(stamp - bg, 0, None); I = np.where(np.isfinite(I), I, 0.0)
    rot = I[::-1, ::-1]; mA = r <= 2.0
    A = float(np.abs(I[mA] - rot[mA]).sum() / max(I[mA].sum(), 1e-30))
    pad = np.pad(I, 2, mode="edge"); sm = np.zeros_like(I)
    for dy in range(5):
        for dx in range(5):
            sm += pad[dy:dy + I.shape[0], dx:dx + I.shape[1]]
    sm /= 25.0; mS = r <= 1.0
    S = float(np.abs(I[mS] - sm[mS]).sum() / max(I[mS].sum(), 1e-30))
    Im = I[:, ::-1]; rotm = Im[::-1, ::-1]
    Am = float(np.abs(Im[mA] - rotm[mA]).sum() / max(Im[mA].sum(), 1e-30))
    return A, S, Am

top = pd.read_csv("work/muse_mergers2/top20_masked_1084.csv"); top["kind"] = "top_masked"
rng = np.random.default_rng(20261213)
T = top.iloc[rng.permutation(len(top))].reset_index(drop=True)
for i in range(len(T)):
    T.loc[i, "code"] = "MM2-1084-%02d" % (i + 1)
T.to_csv("work/muse_mergers2/targets.csv", index=False)
print("targets", len(T), flush=True)
print(T[["code", "new_rank", "rank", "ra", "dec"]].to_string(index=False), flush=True)

cells = load_cells(PROG)
meta = meta_map(PROG, cells.index)
cat_cache = {}
def visits_for(cell, x, y, filt):
    if cell not in cat_cache:
        d = pd.read_parquet("work/highz/cat/%s/%s.parquet" % (PROG, cell), columns=["x_centroid", "y_centroid", "visit", "filt"])
        d["visit"] = d.visit.astype(str); d["filt"] = d.filt.astype(str).str.lower()
        cat_cache[cell] = d
    d = cat_cache[cell]; d = d[d.filt == filt]
    if len(d) == 0:
        return []
    dist = np.hypot(d.x_centroid.values - x, d.y_centroid.values - y)
    ok = d[dist <= 9.0]; out = []
    for v in sorted(ok.visit.unique()):
        m = meta.get((cell, v, filt))
        if m is not None:
            out.append((str(v), float(m.exptime) if pd.notna(m.exptime) else 0.0, str(m.ckey)))
    out.sort(key=lambda t: -t[1])
    return out[:MAXVIS]

rows = []
for t in T.itertuples():
    rep_ok = isinstance(t.rep_cell, str) and t.rep_cell not in ("nan", "") and np.isfinite(t.rep_x)
    if rep_ok:
        cell, x, y = t.rep_cell, float(t.rep_x), float(t.rep_y); how = "rep"
    else:
        fc = find_cell(cells, float(t.ra), float(t.dec))
        if fc is None:
            rows.append(dict(code=t.code, prog=PROG, status="NO_CELL", nvis158=0, nvis106=0)); continue
        cell, x, y = fc; how = "find_cell"
    jobs, labels = [], []
    for filt in ("f158", "f106"):
        vs = visits_for(cell, x, y, filt)
        if not vs:
            cand = [(str(vv), float(mm.exptime) if pd.notna(mm.exptime) else 0.0, str(mm.ckey))
                    for (cc, vv, ff), mm in meta.items() if cc == cell and ff == filt]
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
        rows.append(dict(code=t.code, prog=PROG, status="NO_STAMP", rep_how=how, cell=cell, nvis158=0, nvis106=0)); continue
    np.savez_compressed("work/muse_mergers2/stamps/%s.npz" % t.code, **out)
    A, S, Am = pixstats(out["s_f158"])
    rows.append(dict(code=t.code, prog=PROG, status="OK", rep_how=how, cell=cell, x=x, y=y,
                     nvis158=nvis.get("f158", 0), nvis106=nvis.get("f106", 0),
                     A=A, S=S, A_mirror_err=abs(A - Am), ra=float(t.ra), dec=float(t.dec)))
    print(t.code, how, "n158", nvis.get("f158", 0), "n106", nvis.get("f106", 0), "A=%.3f S=%.3f" % (A, S), flush=True)

R = pd.DataFrame(rows); R.to_csv("work/muse_mergers2/pixstats.csv", index=False)
print(R.status.value_counts().to_dict(), flush=True)
ok = R[R.status == "OK"].copy()
print("mirror max err", ok.A_mirror_err.max() if len(ok) else None, flush=True)
stampmap = {c: np.load("work/muse_mergers2/stamps/%s.npz" % c) for c in ok.code}
def show(ax, arr, title):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    ax.imshow(arr, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=10 * sg, interpolation="nearest")
    ax.add_patch(plt.Circle((HALF, HALF), 0.4 / 0.055, fill=False, color="tab:red", lw=0.8))
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
per_sheet = 6
okcodes = ok.code.tolist()
for si in range(0, len(okcodes), per_sheet):
    chunk = okcodes[si:si + per_sheet]
    fig, axes = plt.subplots(2, 6, figsize=(15, 6.4))
    for j, code in enumerate(chunk):
        z = stampmap[code]
        a1 = axes[j // 3, (j % 3) * 2]; a2 = axes[j // 3, (j % 3) * 2 + 1]
        show(a1, z["s_f158"], "%s F158 (n=%d)" % (code, int(z["n_f158"])))
        if "s_f106" in z:
            show(a2, z["s_f106"], "F106 (n=%d)" % int(z["n_f106"]))
        else:
            a2.axis("off"); a2.set_title("%s F106 none" % code, fontsize=9)
    for ax in axes.flat[len(chunk) * 2:]:
        ax.axis("off")
    fig.suptitle("muse_mergers2 blind sheet %d (9.96 arcsec stamps, N up E left)" % (si // per_sheet + 1), fontsize=10)
    fig.tight_layout()
    fig.savefig("work/muse_mergers2/sheets/sheet_%02d.png" % (si // per_sheet + 1), dpi=100)
    plt.close(fig)
print("sheets done", flush=True)
