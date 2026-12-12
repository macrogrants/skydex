"""Cut-outs for the companion search. For every cal file holding a target: range-read the rows within +-450 px of each target (whole
lz4 chunks, typically 16-20 MB instead of 207 MB) and the dq array, then save 61x61 px cut-outs (nJy/pixel, no background removed) of
  kind 0: the target at its track-predicted position,
  kind 1: clean point sources of the same detector rows from the L4 catalogue (S/N > 20, not extended, image_flags = psf_flags = 0,
          nearest neighbour > 1.5 arcsec): PSF references and matched-brightness controls (up to 60, the brightest 25 always kept),
  kind 2: blank positions displaced by +-10 and +-20 arcsec along the target's direction of motion (moving with it).
usage: A2_fetch.py [targets.csv] [threads] [outdir-name] [half-size px, default 30]   -> work/satellite/<outdir-name, default cut>/<name>.npz ; nothing else is kept."""
import sys, os, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slib
from concurrent.futures import ThreadPoolExecutor
W = "work/satellite"; T = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else W + "/targets.csv"); NTH = int(sys.argv[2]) if len(sys.argv) > 2 else 3; H = int(sys.argv[4]) if len(sys.argv) > 4 else 30; CUT = sys.argv[3] if len(sys.argv) > 3 else "cut"; os.makedirs(W + "/" + CUT, exist_ok=True)
def cut(a, x0, y0): return a[y0 - H:y0 + H + 1, x0 - H:x0 + H + 1]
def work(item):
    name, g = item; out = "%s/%s/%s.npz" % (W, CUT, name)
    if os.path.exists(out): return 0
    t0 = time.time(); prog = str(g.prog.iloc[0]); c = slib.open_cal(prog, name); rr = [(y - 450, y + 451) for y in g.y]
    img, nb = slib.read_sparse(c, "data", rr); img = img * np.float32(c["scale"]); dq = slib.read_block(c, "dq", np.uint32, (4088, 4088)); nb += 1e6
    rowok = np.isfinite(img[:, 2000]) | np.isfinite(img[:, 100]) | np.isfinite(img[:, 3900])           # rows actually loaded (bad pixels are not NaN in L2 as a rule; three columns to be safe)
    full = np.zeros(4088, bool)
    for ya, yb in rr: full[max(int(ya), 0):min(int(yb), 4088)] = True
    K = []; 
    def add(kind, ident, x, y, flux, sn, sid):
        x0, y0 = int(round(x)), int(round(y))
        if not (H + 2 <= x0 < 4088 - H - 2 and H + 2 <= y0 < 4088 - H - 2): return
        if not full[y0 - H:y0 + H + 1].all(): return
        K.append((kind, ident, x, y, x0, y0, flux, sn, sid))
    for r in g.itertuples():
        add(0, r.sid, r.x, r.y, np.nan, np.nan, r.sid)
        J = np.array([[r.Jxe, r.Jye], [r.Jxn, r.Jyn]]); v = np.array([r.rateE, r.rateN]); v = v / np.hypot(*v)
        for k in (-20, -10, 10, 20):
            d = np.linalg.solve(J, v * k); add(2, "%s|%+d" % (r.sid, k), r.x + d[0], r.y + d[1], np.nan, np.nan, r.sid)
    cat = pd.read_parquet("%s/%s_%s.parquet" % (g.catdir.iloc[0], g.exp.iloc[0], g.filt.iloc[0])); cat = cat[cat.det == g.det.iloc[0]]
    sn = cat.psf_flux / cat.psf_flux_err; s = cat[(sn > 20) & (~cat.is_extended) & (cat.image_flags == 0) & (cat.psf_flags == 0) & (cat.nn_distance > 1.5)].copy(); s["sn"] = sn
    s = s[[bool(full[max(int(round(y)) - H, 0):int(round(y)) + H + 1].all()) for y in s.y_psf]].sort_values("psf_flux", ascending=False)
    if len(s) > 60: s = pd.concat([s.iloc[:25], s.iloc[25:].sample(35, random_state=1)])
    if H > 30 and len(s) > 16: s = s.iloc[:16]                          # large cut-outs (asteroid trails): the 16 brightest stars suffice for the line-spread function
    for q in s.itertuples(): add(1, str(q.label), q.x_psf, q.y_psf, q.psf_flux, q.sn, "")
    np.savez_compressed(out, kind=np.array([k[0] for k in K], np.int8), ident=np.array([k[1] for k in K]), sid=np.array([k[8] for k in K]), x=np.array([k[2] for k in K]), y=np.array([k[3] for k in K]),
                        x0=np.array([k[4] for k in K]), y0=np.array([k[5] for k in K]), flux=np.array([k[6] for k in K]), sn=np.array([k[7] for k in K]),
                        cut=np.array([cut(img, k[4], k[5]) for k in K], np.float32), dq=np.array([cut(dq, k[4], k[5]) for k in K], np.uint32))
    print("%s targets %d stars %d blanks %d  %.1f MB  %.1fs" % (name, (np.array([k[0] for k in K]) == 0).sum(), (np.array([k[0] for k in K]) == 1).sum(), (np.array([k[0] for k in K]) == 2).sum(), nb / 1e6, time.time() - t0), flush=True)
    return nb
items = list(T.groupby("name")); print(len(items), "cal files", flush=True)
def safe(it):
    try: return work(it)
    except Exception as e: print("FAILED", it[0], repr(e)[:200], flush=True); return 0
with ThreadPoolExecutor(NTH) as ex: tot = sum(ex.map(safe, items))
print("done; %.1f GB read" % (tot / 1e9))
