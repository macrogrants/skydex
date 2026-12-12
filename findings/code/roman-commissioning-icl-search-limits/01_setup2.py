import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, warnings, time
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_icl")
import l3io

# A1 mosaic tile selection (RULES.md amendment A1). Per program: candidate
# tiles by meta centre, headers -> actual centres, dedup, keep near clusters.
cf = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})
SHORT = {"1049": "f062", "1062": "f062", "1084": "f106", "1061": "f062"}
ANN = {True: (550.0, 700.0), False: (320.0, 450.0)}  # abell, other

def parse_wcsinfo(y):
    i = y.find("\n    wcsinfo:")
    if i < 0:
        i = y.find("wcsinfo:")
    seg = y[i:i + 4000]
    def f(name):
        return float(re.search(rf"\b{name}: ([-+0-9.eE]+)", seg).group(1))
    m = re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]", seg)
    pc = np.array([[float(v) for v in m.group(1).split(",")], [float(v) for v in m.group(2).split(",")]])
    return (f("ra_ref"), f("dec_ref"), f("x_ref"), f("y_ref"), f("pixel_scale_ref"),
            float(pc[0, 0]), float(pc[0, 1]), float(pc[1, 0]), float(pc[1, 1]))

def pix2world(x, yv, W):
    ra0, dec0, xr, yr, ps, a, b, c, d = W
    pc = np.array([[a, b], [c, d]])
    d0 = np.radians(dec0); cd = np.radians(ps)
    u = pc @ np.vstack([np.atleast_1d(x) - xr, np.atleast_1d(yv) - yr])
    xi, eta = cd * u[0], cd * u[1]
    rho = np.hypot(xi, eta); cc = np.arctan(rho)
    dec = np.arcsin(np.cos(cc) * np.sin(d0) + np.where(rho > 0, eta * np.sin(cc) * np.cos(d0) / np.maximum(rho, 1e-30), 0))
    ra = np.radians(ra0) + np.arctan2(xi * np.sin(cc), rho * np.cos(cc) * np.cos(cc) - eta * np.sin(cc) * np.cos(cc))
    # note: corrected below via standard formula implementation in mosaic module; here only centre needed with rho small? use astropy-free standard:
    ra = np.radians(ra0) + np.arctan2(xi * np.sin(cc), rho * np.cos(d0) * np.cos(cc) - eta * np.sin(d0) * np.sin(cc))
    return np.degrees(ra) % 360, np.degrees(dec)

def header_info(key):
    y, offs, fb, size = l3io.header(key)
    W = parse_wcsinfo(y)
    mb = l3io.meta_bits(y)
    ra_c, dec_c = pix2world([2499.5], [2499.5], W)
    return W, mb, float(ra_c[0]), float(dec_c[0])

keymap = {}
pat = re.compile(r"^roman/public/(\d+)/L3/r\d+_p_v(\d+)_(.+)_([a-z0-9]+)_coadd\.asdf$")
for line in open("data/index/keys.tsv"):
    k = line.split("\t")[0]
    m = pat.match(k)
    if m and m.group(1) in SHORT and m.group(4) == SHORT[m.group(1)]:
        keymap.setdefault((m.group(1), m.group(3)), []).append((m.group(2), k))
for kk in keymap:
    keymap[kk].sort()

all_centres = []
for prog, g in cf.groupby("prog"):
    prog = str(prog)
    cells = pd.read_csv(f"work/muse_jellyfish/results/cells_{prog}.csv", dtype={"prog": str})
    # candidate preselection by meta centre within bg_outer+300 of any cluster
    keep_idx = set()
    for _, c in g.iterrows():
        bg_outer = ANN[bool(c.cluster_id == "Abell3128")][1]
        dra = (cells.ra_c - c.ra) * np.cos(np.radians(c.dec)) * 3600.0
        ddec = (cells.dec_c - c.dec) * 3600.0
        d = np.hypot(dra, ddec)
        keep_idx.update(cells.index[d < bg_outer + 300].tolist())
    cand = cells.loc[sorted(keep_idx)].copy()
    print(prog, "candidate tiles (meta)", len(cand), flush=True)
    t0 = time.time()
    rows = []
    for i, r in enumerate(cand.itertuples()):
        try:
            W, mb, ra_c, dec_c = header_info(r.key)
        except Exception as e:
            print("HDRFAIL", prog, r.cell, type(e).__name__, flush=True)
            continue
        rows.append(dict(prog=prog, cell=r.cell, visit=str(r.visit), key=r.key,
                         ra_c=ra_c, dec_c=dec_c, exp_time=mb.get("exposure_time"),
                         max_exp_time=mb.get("max_exposure_time"),
                         ra_ref=W[0], dec_ref=W[1], x_ref=W[2], y_ref=W[3], ps=W[4],
                         pc00=W[5], pc01=W[6], pc10=W[7], pc11=W[8]))
        if (i + 1) % 50 == 0:
            print(prog, i + 1, "headers", round(time.time() - t0, 1), flush=True)
    T = pd.DataFrame(rows)
    # dedup by actual centre rounded to 5 arcsec: key = rounded tangent coords rel prog origin
    ra0 = float(np.median(g.ra)); dec0 = float(np.median(g.dec))
    T["X"] = (T.ra_c - ra0) * np.cos(np.radians(dec0)) * 3600.0
    T["Y"] = (T.dec_c - dec0) * 3600.0
    T["ckey"] = list(zip(np.round(T.X / 5).astype(int), np.round(T.Y / 5).astype(int)))
    T = T.sort_values(["exp_time", "key"], ascending=[False, True]).drop_duplicates("ckey", keep="first")
    # keep if actual centre within bg_outer+250 of any cluster in prog
    def near_any(row):
        for _, c in g.iterrows():
            bg_outer = ANN[bool(c.cluster_id == "Abell3128")][1]
            d = np.hypot((row.ra_c - c.ra) * np.cos(np.radians(c.dec)) * 3600.0, (row.dec_c - c.dec) * 3600.0)
            if d < bg_outer + 250:
                return True
        return False
    T = T[T.apply(near_any, axis=1)].reset_index(drop=True)
    # second filter key per tile cell name
    def find2(row):
        cands = keymap.get((prog, row.cell), [])
        if not cands:
            return ""
        mv = [k for v, k in cands if v.lstrip("0") == str(row.visit).lstrip("0")]
        return (mv or [cands[0][1]])[0]
    T["key2"] = T.apply(find2, axis=1)
    T["second_filt"] = SHORT[prog]
    # tangent origin for accumulation
    T["ra0"] = ra0; T["dec0"] = dec0
    T.to_csv(f"work/muse_icl/results/tiles_{prog}.csv", index=False)
    print(prog, "kept tiles", len(T), "with second key", int((T.key2 != "").sum()),
          "elapsed", round(time.time() - t0, 1), flush=True)
print("done")
