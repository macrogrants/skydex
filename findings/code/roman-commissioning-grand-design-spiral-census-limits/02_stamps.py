"""Render F158 (and F106 where available) stamps for the frozen top-20 per field plus the
10-per-field bulk controls, compute pixel asymmetry/clumpiness, and write blind contact sheets.
Stamps: 181x181 px from family-L L3 coadds (up to 3 visits, catalogue detection within 0.5 arcsec
in that cell/visit/filter), median-subtracted per cutout, inverse-variance combined.
Coadd rows are read by HTTP range request (copied photlib in this folder); nothing bulky is kept.
Codes SP-<prog>-<NN> are assigned in shuffled order (seed 20261212) over top+controls together;
the mapping kind/rank lives only in targets.csv, not on the sheets.
usage: 02_stamps.py [nthr]   (download threads only; stamps built in the main thread)
outputs: work/muse_spiral/stamps/<code>.npz, targets.csv, pixstats.csv, sheets/sheet_*.png"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_spiral")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor

PROGS = ["1049", "1062", "1084"]
HALF = 90; MAXVIS = 3
os.makedirs("work/muse_spiral/stamps", exist_ok=True)
os.makedirs("work/muse_spiral/sheets", exist_ok=True)
os.makedirs("work/muse_spiral/chain", exist_ok=True)

# ---- family L cells and sky<->pixel (copied logic from code/highz/cellwcs.py) ----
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
    """A (r<=2.0 arcsec, 180-deg rotation about centre), S (r<=1.0 arcsec, 5x5 boxcar residual)."""
    yy, xx = np.mgrid[0:stamp.shape[0], 0:stamp.shape[1]]
    r = np.hypot(xx - HALF, yy - HALF) * 0.055
    bg = np.nanmedian(stamp[(r >= 3.0) & (r <= 4.9)])
    I = np.clip(stamp - bg, 0, None)
    I = np.where(np.isfinite(I), I, 0.0)
    rot = I[::-1, ::-1]
    mA = r <= 2.0
    A = float(np.abs(I[mA] - rot[mA]).sum() / max(I[mA].sum(), 1e-30))
    # 5x5 boxcar smooth (valid region only via padding with edge values of clipped stamp)
    ker = np.ones((5, 5)) / 25.0
    pad = np.pad(I, 2, mode="edge")
    sm = np.zeros_like(I)
    for dy in range(5):
        for dx in range(5):
            sm += pad[dy:dy + I.shape[0], dx:dx + I.shape[1]]
    sm /= 25.0
    mS = r <= 1.0
    S = float(np.abs(I[mS] - sm[mS]).sum() / max(I[mS].sum(), 1e-30))
    # mirrored sanity: flip left-right about centre column, A must be unchanged
    Im = I[:, ::-1]; rotm = Im[::-1, ::-1]
    Am = float(np.abs(Im[mA] - rotm[mA]).sum() / max(Im[mA].sum(), 1e-30))
    return A, S, Am


def lane_stat(stamp):
    """PA from 2nd moments r<=2arcsec; perpendicular profile dip depth (characterisation only)."""
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    r=np.hypot(xx-HALF,yy-HALF)*0.055
    bg=np.nanmedian(stamp[(r>=3.0)&(r<=4.9)])
    I=np.clip(stamp-bg,0,None); I=np.where(np.isfinite(I),I,0.0)
    m=r<=2.0
    w=I[m]; x=(xx-HALF)[m]*0.055; y=(yy-HALF)[m]*0.055
    if w.sum()<=0: return np.nan,np.nan, np.nan
    cx=(w*x).sum()/w.sum(); cy=(w*y).sum()/w.sum()
    cxx=(w*(x-cx)**2).sum()/w.sum(); cyy=(w*(y-cy)**2).sum()/w.sum(); cxy=(w*(x-cx)*(y-cy)).sum()/w.sum()
    theta=0.5*np.arctan2(2*cxy, cxx-cyy)  # angle of major axis in (x,y) pixel coords, rad from +x
    # perpendicular coordinate for each pixel
    perp=-(x-cx)*np.sin(theta)+(y-cy)*np.cos(theta)
    along=(x-cx)*np.cos(theta)+(y-cy)*np.sin(theta)
    sel=np.abs(along)<=0.8
    bins=np.arange(-1.05,1.06,0.15); prof=[]
    for i in range(len(bins)-1):
        mm=sel&(perp>=bins[i])&(perp<bins[i+1])
        prof.append(w[mm].mean() if mm.sum()>=5 else np.nan)
    prof=np.array(prof); centres=0.5*(bins[:-1]+bins[1:])
    cen=prof[np.abs(centres)<=0.075]
    side=np.nanmax(prof[(np.abs(centres)>=0.375)&(np.abs(centres)<=1.0)]) if np.any(np.isfinite(prof[(np.abs(centres)>=0.375)&(np.abs(centres)<=1.0)])) else np.nan
    depth=float((side-cen[0])/side) if len(cen) and np.isfinite(side) and side>0 else np.nan
    pa=float(np.degrees(np.arctan2(np.cos(theta), np.sin(theta))))  # approx E-of-N: x east(?) in stamp coords; recorded as image PA estimate
    # image coords: stamp origin lower-left, columns = -RA-ish depending on WCS; PA here is stamp-frame, labelled as such in tables
    return pa, depth, float(np.sqrt(max(cxx,cyy)))


def m2_stat(stamp, r50):
    """m=2 azimuthal power fraction in annulus 1.0-2.5 x r50 (clipped 0.35-2.5 arcsec); characterisation only."""
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    dx=(xx-HALF)*0.055; dy=(yy-HALF)*0.055; r=np.hypot(dx,dy); th=np.arctan2(dy,dx)
    bg=np.nanmedian(stamp[(r>=3.0)&(r<=4.9)])
    I=np.clip(stamp-bg,0,None); I=np.where(np.isfinite(I),I,0.0)
    pad=np.pad(I,1,mode="edge"); sm=np.zeros_like(I)
    for ddy in range(3):
        for ddx in range(3): sm+=pad[ddy:ddy+I.shape[0],ddx:ddx+I.shape[1]]
    I=sm/9.0
    r50c=float(np.clip(r50,0.35,1.5)); lo=max(0.35,1.0*r50c); hi=min(2.5,2.5*r50c)
    m=(r>=lo)&(r<=hi); w=I[m]
    if w.sum()<=0: return np.nan
    return float(np.abs((w*np.exp(2j*th[m])).sum()/w.sum()))

# ---- build target list with shuffled blind codes ----
targets = []
for prog in PROGS:
    top = pd.read_csv("work/muse_spiral/top20_%s.csv" % prog); top["kind"] = "top"
    ctl = pd.read_csv("work/muse_spiral/controls15_%s.csv" % prog); ctl["kind"] = "control"
    T = pd.concat([top, ctl], ignore_index=True)
    rng = np.random.default_rng(20261212)
    order = rng.permutation(len(T))
    T = T.iloc[order].reset_index(drop=True)
    for i, r in enumerate(T.itertuples()):
        T.loc[i, "code"] = "SP-%s-%02d" % (prog, i + 1)
    targets.append(T)
TALL = pd.concat(targets, ignore_index=True)
TALL.to_csv("work/muse_spiral/targets.csv", index=False)
print("targets", len(TALL), TALL.kind.value_counts().to_dict(), flush=True)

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
    prog = str(t.prog) if hasattr(t, "prog") else None
    # prog column exists in top/controls csvs
    prog = t.code.split("-")[1]
    rep_ok = isinstance(t.rep_cell, str) and t.rep_cell not in ("nan", "") and np.isfinite(t.rep_x)
    if rep_ok:
        cell, x, y = t.rep_cell, float(t.rep_x), float(t.rep_y); how = "rep"
    else:
        fc = find_cell(cells_by_prog[prog], float(t.ra), float(t.dec))
        if fc is None:
            rows.append(dict(code=t.code, prog=prog, status="NO_CELL", nvis158=0, nvis106=0)); continue
        cell, x, y = fc; how = "find_cell"
    jobs, labels = [], []
    for filt in ("f158", "f106", "f062"):
        vs = visits_for(prog, cell, x, y, filt)
        if not vs:
            # Amendment A2 fallback: cell's visits (largest exptime) regardless of catalogue row
            cand = [(str(vv), float(mm.exptime) if pd.notna(mm.exptime) else 0.0, str(mm.ckey))
                    for (cc, vv, ff), mm in meta_by_prog[prog].items() if cc == cell and ff == filt]
            cand.sort(key=lambda t: -t[1]); vs = cand[:MAXVIS]
        for v, ex, key in vs:
            jobs.append((key, x, y)); labels.append((filt, v))
    with ThreadPoolExecutor(1) as ex:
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
        rows.append(dict(code=t.code, prog=prog, status="NO_STAMP", rep_how=how, cell=cell, nvis158=0, nvis106=0)); continue
    np.savez_compressed("work/muse_spiral/stamps/%s.npz" % t.code, **out)
    A, S, Am = pixstats(out["s_f158"])
    m2v = m2_stat(out["s_f158"], float(t.r50))
    # synthetic disturbance response (RULES): rotate 180, scale 0.35, shift +14 px in x added to clipped stamp
    yy, xx = np.mgrid[0:181, 0:181]; rr = np.hypot(xx - HALF, yy - HALF) * 0.055
    bg = np.nanmedian(out["s_f158"][(rr >= 3.0) & (rr <= 4.9)])
    base = np.clip(out["s_f158"] - bg, 0, None); base = np.where(np.isfinite(base), base, 0.0)
    inj = base.copy(); add = np.roll(0.35 * base[::-1, ::-1], 14, axis=1); add[:, :14] = 0
    inj = inj + add
    mA = rr <= 2.0
    Ainj = float(np.abs(inj[mA] - inj[::-1, ::-1][mA]).sum() / max(inj[mA].sum(), 1e-30))
    rows.append(dict(code=t.code, prog=prog, status="OK", rep_how=how, cell=cell, x=x, y=y,
                     nvis158=nvis.get("f158", 0), nvis106=nvis.get("f106", 0), nvis062=nvis.get("f062", 0),
                     A=A, S=S, A_mirror_err=abs(A - Am), A_inject=Ainj,
                     ra=float(t.ra), dec=float(t.dec), r50_cat=float(t.r50), m2pow=m2v))
    print(t.code, prog, how, "n158", nvis.get("f158", 0), "n106", nvis.get("f106", 0), "A=%.3f S=%.3f" % (A, S), flush=True)

R = pd.DataFrame(rows)
R.to_csv("work/muse_spiral/pixstats.csv", index=False)
print(R.status.value_counts().to_dict(), flush=True)
ok = R[R.status == "OK"].copy()
ok["kind"] = ok.code.map(dict(zip(TALL.code, TALL.kind)))
print(ok.groupby(["prog", "kind"])[["A", "S"]].median().to_string(), flush=True)
print("mirror max err", ok.A_mirror_err.max(), flush=True)

# ---- blind contact sheets: 4 galaxies per sheet (2 rows x 4 cols), F158 + second filter ----
okcodes = ok.code.tolist()
stampmap = {c: np.load("work/muse_spiral/stamps/%s.npz" % c) for c in okcodes}
def show(ax, arr, title):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    ax.imshow(arr, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=10 * sg, interpolation="nearest")
    ax.add_patch(plt.Circle((HALF, HALF), 0.4 / 0.055, fill=False, color="tab:red", lw=0.8))
    ax.set_title(title, fontsize=10); ax.set_xticks([]); ax.set_yticks([])
per_sheet = 4
for si in range(0, len(okcodes), per_sheet):
    chunk = okcodes[si:si + per_sheet]
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    for j, code in enumerate(chunk):
        z = stampmap[code]
        a1 = axes[j // 2, (j % 2) * 2]; a2 = axes[j // 2, (j % 2) * 2 + 1]
        show(a1, z["s_f158"], "%s F158 (n=%d)" % (code, int(z["n_f158"])))
        if "s_f106" in z:
            show(a2, z["s_f106"], "F106 (n=%d)" % int(z["n_f106"]))
        elif "s_f062" in z:
            show(a2, z["s_f062"], "F062 (n=%d)" % int(z["n_f062"]))
        else:
            a2.axis("off"); a2.set_title("%s second none" % code, fontsize=10)
    for ax in axes.flat[len(chunk) * 2:]:
        ax.axis("off")
    fig.suptitle("muse_spiral blind sheet %d (9.96 arcsec stamps, N up E left)" % (si // per_sheet + 1), fontsize=11)
    fig.tight_layout()
    fig.savefig("work/muse_spiral/sheets/sheet_%02d.png" % (si // per_sheet + 1), dpi=110)
    plt.close(fig)
print("sheets done", flush=True)
