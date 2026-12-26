#!/usr/bin/env python3
"""Run the difference-image search over a list of unWISE tiles, with fake-source injection in every tile.
usage: run_tiles.py tiles.txt OUTDIR [nproc]     Checkpoint: one csv of detections + one csv of injections + one json summary per tile."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, time, traceback, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import planediff as pdf
NINJ = 120
import io, requests
from concurrent.futures import ThreadPoolExecutor
def gaia_tile(ra0, dec0, rad=1.25, pmmin=50):
    """Gaia DR3 sources with pm > pmmin mas/yr around the tile centre (IRSA TAP)."""
    q = f"select source_id,ra,dec,pmra,pmdec,pm,parallax,phot_g_mean_mag,phot_rp_mean_mag from gaia_dr3_source where contains(point('ICRS',ra,dec),circle('ICRS',{ra0:.5f},{dec0:.5f},{rad}))=1 and pm>{pmmin}"
    for i in range(4):
        try:
            x = requests.post("https://irsa.ipac.caltech.edu/TAP/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC=200000, QUERY=q), timeout=400)
            if x.status_code == 200 and x.text.startswith("source_id"): return pd.read_csv(io.StringIO(x.text))
        except Exception: pass
        time.sleep(10 * (i + 1))
    return None
def gaia_match(d, g):
    """nearest Gaia mover to each detection after moving the Gaia place (epoch 2016.0) to the detection epoch"""
    for c in ("g_d", "g_pm", "g_G", "g_plx", "g_pmra", "g_pmdec"): d[c] = np.nan
    d["g_ok"] = g is not None
    if g is None or len(g) == 0 or len(d) == 0: return d
    for i, r in d.iterrows():
        cd = np.cos(np.radians(r.dec)); dt = r.t0 - 2016.0
        dx = ((g.ra.values - r.ra + 180) % 360 - 180) * cd * 3600 + g.pmra.values / 1000 * dt; dy = (g.dec.values - r.dec) * 3600 + g.pmdec.values / 1000 * dt
        dd = np.hypot(dx, dy); j = int(np.argmin(dd))
        if dd[j] < 15: d.loc[i, ["g_d", "g_pm", "g_G", "g_plx", "g_pmra", "g_pmdec"]] = [dd[j], g.pm.values[j], g.phot_g_mean_mag.values[j], g.parallax.values[j], g.pmra.values[j], g.pmdec.values[j]]
    return d
TILES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "checkpoints", "unwise_tiles.csv")
def one(args):
    t, out = args; f = f"{out}/{t}"
    if os.path.exists(f + ".json"): return t, "cached"
    t0 = time.time()
    try:
        T_ = pd.read_csv(TILES).set_index("tile").loc[t]; gf = None   # Gaia is matched afterwards, per candidate (the archive is too slow for a per-tile pull)
        ep, nf = pdf.epochs(t); E, M, L, N, w, I11 = pdf.slices(t); E1, M1, L1, N1, _, I1 = pdf.slices(t, "w1"); td = time.time() - t0
        rows, npos, nneg = pdf.detect(E, M, L, I11, ep, W1=(E1, M1, L1, I1)); d = pd.DataFrame(pdf.to_sky(rows, w, ep)); d["tile"] = t
        import zlib; rng = np.random.default_rng(zlib.crc32(t.encode()))
        Ei, Mi, Li, tr, W1i, Ii = pdf.inject(E, M, L, ep, NINJ, rng, W1=(E1, M1, L1), I=(I11, I1))
        ri, _, _ = pdf.detect(Ei, Mi, Li, Ii[0], ep, W1=(W1i[0], W1i[1], W1i[2], Ii[1])); di = pd.DataFrame(pdf.to_sky(ri, w, ep))
        inj = pd.DataFrame(tr, columns=["x", "y", "mag", "pm", "vx", "vy", "col"]); inj["tile"] = t
        RC = ["r_w2", "r_pm", "r_dchi_m", "r_dchi_v", "r_zp", "r_zn", "r_dist", "r_epm", "r_col", "r_col_lim"]
        for c in RC: inj[c] = np.nan
        if len(di):
            for i, r in inj.iterrows():
                dd = np.hypot(di.x - r.x, di.y - r.y); j = dd.idxmin()
                if dd[j] < 2.5:
                    q = di.loc[j]; inj.loc[i, RC] = [q.w2, q.pm, q.chi0 - q.chim, q.chiv - q.chim, q.zp, q.zn, dd[j], np.hypot(q.epmra, q.epmdec), q.col, q.col_lim]
        g = None
        d.to_csv(f + "_det.csv", index=False); inj.to_csv(f + "_inj.csv", index=False)
        ra0, dec0 = w.all_pix2world(1023.5, 1023.5, 0)
        json.dump(dict(tile=t, ra=float(ra0), dec=float(dec0), epochs=ep, nframes=nf, ncov=[float(np.nanmedian(n)) for n in N], npos=npos, nneg=nneg, npairs=len(d), n_gaia=(-1 if g is None else len(g)),
                       good_frac=float(np.isfinite(L - E).mean()), t_dl=td, t_all=time.time() - t0), open(f + ".json", "w"))
        return t, f"{len(d)} pairs, {inj.r_w2.notna().sum()}/{NINJ} fakes, {time.time()-t0:.0f}s"
    except Exception as e:
        open(f + ".err", "w").write(traceback.format_exc()); return t, "FAIL " + repr(e)[:150]
def main(tiles, out, nproc=3):
    os.makedirs(out, exist_ok=True); from multiprocessing import Pool
    with Pool(nproc) as p:
        for i, (t, msg) in enumerate(p.imap_unordered(one, [(t, out) for t in tiles])): print(i, t, msg, flush=True)
if __name__ == "__main__":
    main([l.strip() for l in open(sys.argv[1]) if l.strip()], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3)
