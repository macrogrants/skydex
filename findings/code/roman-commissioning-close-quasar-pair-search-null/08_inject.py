"""Injection-recovery through the whole chain.
Mode "model": artificial companions built from the ePSF model are added to every filter-A (and, with --both, filter-B)
cutout of a parent at the same sky offset and flux ratio; the cutouts are re-measured and the per-object confirmation
rule is applied with the thresholds of the real search.
Mode "star": a scaled image of a real bright control star from the same shard (same detector-exposure when possible)
is added at an integer-pixel shift; single-exposure detection only.
usage: 08_inject.py <cutdir> <seldir> <out.parquet> <worker k> <of n> [--ninj 4] [--mode model|star] [--sys 0.04] [--sysfile json] [--kindP S] [--maxobj N]"""
import os, sys, glob, time, zlib, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
from psfphot import *
import sel
import pandas as pd
warnings.simplefilter("ignore")
os.chdir(ROOT)
cutdir, seldir, outfn, wk, wn = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
arg = lambda k, d: (sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d)
NINJ = int(arg("--ninj", 4)); MODE = arg("--mode", "model"); SYS = float(arg("--sys", 0.04)); KINDP = arg("--kindP", "P")
T = json.load(open(seldir + "/thresholds.json"))
SYSF = json.load(open(arg("--sysfile", ""))) if "--sysfile" in sys.argv else None
sysof = lambda filt: (SYSF.get(filt, SYSF["default"]) if SYSF else SYS)
MA = pd.read_parquet(seldir + "/meas_all.parquet")
MA = MA[MA.usable & MA.cid.str.startswith(os.path.basename(cutdir.rstrip("/")) + "/")]
PA = pd.read_csv(WORK + "/parents.csv") if os.path.exists(WORK + "/parents.csv") else pd.read_csv(WORK + "/parents_F19.csv")
fa = PA.set_index("pid").filtA.to_dict()
obj = pd.read_parquet(seldir + "/objects.parquet")
_psf = {}; _sh = {}


def psf_grid(name):
    if name not in _psf:
        z = np.load(WORK + "/crds/" + name.replace(".asdf", ".npz")); _psf[name] = (z["grid"], z["px"], z["py"])
    return _psf[name]


def shard(base):
    if base not in _sh:
        if len(_sh) > 6: _sh.clear()
        z = np.load(WORK + "/" + base + ".npz"); _sh[base] = (z["data"], z["err"], z["bad"], pd.read_parquet(WORK + "/" + base + ".parquet"))
    return _sh[base]


def flat(o, m, cid, J):
    row = dict(cid=cid, ok=o["ok"])
    for k in ("x", "y", "f", "sn", "nbad_core", "chi2_1", "n_1", "resfrac", "c_x1", "c_y1", "c_f1", "c_x2", "c_y2", "c_f2", "c_chi2", "c_n", "c_chi2_1", "c_sep", "c_chi2_ext", "c_ext_sa", "c_ext_sb"):
        row[k] = o.get(k, np.nan)
    wide = []
    if o["ok"]:
        if np.isfinite(row["c_x2"]):
            dE, dN = J @ np.array([row["c_x2"] - row["c_x1"], row["c_y2"] - row["c_y1"]]); row.update(c_dE=dE, c_dN=dN, c_q=row["c_f2"] / row["c_f1"])
        for w in o.get("wide", []):
            dE, dN = J @ np.array([w["x"] - o["x"], w["y"] - o["y"]])
            wide.append(dict(cid=cid, dE=dE, dN=dN, sep_px=w["sep"], q=w["f"] / o["f"], f=w["f"], sn=w["sn"], chi2=w["chi2"], n=w["n"], chi2_broad=w["chi2_broad"], nbad=w["nbad"]))
    for k in ("c_dE", "c_dN", "c_q"):
        row.setdefault(k, np.nan)
    return row, wide


res = []
t0 = time.time()
if MODE == "model":
    P = MA[(MA.kind == KINDP)]
    if KINDP == "P":
        P = P[[fa.get(o) == f for o, f in zip(P.oid, P.filt)]]
    else:
        fieldA = PA.groupby("field").filtA.agg(lambda s: s.value_counts().index[0]).to_dict()
        P = P[[fieldA.get(fl) == f for fl, f in zip(P.field, P.filt)]]
    oids = sorted(P.oid.unique()); oids = [o for o in oids if zlib.crc32(o.encode()) % wn == wk]
    if "--maxobj" in sys.argv:
        oids = sorted(oids, key=lambda o: zlib.crc32(("m" + o).encode()))[:int(arg("--maxobj", 0))]
    for io, oid in enumerate(oids):
        g = P[P.oid == oid]
        rng = np.random.default_rng(zlib.crc32(("inj" + oid).encode()))
        for ij in range(NINJ):
            sep = 10 ** rng.uniform(np.log10(0.05), np.log10(5.0)); q = 10 ** rng.uniform(np.log10(0.03), 0.0); pa = rng.uniform(0, 2 * np.pi)
            dE, dN = sep * np.sin(pa), sep * np.cos(pa)
            rows, wides = [], []
            for r in g.itertuples():
                base, i = r.cid.split(":"); D, Er, B, Mt = shard(base); i = int(i); m = Mt.iloc[i]
                J = np.array([[m.j00, m.j01], [m.j10, m.j11]]); dx, dy = np.linalg.solve(J, [dE, dN])
                gr, px, py = psf_grid(m.psf); psf = PSF(gr, px, py, m.xdet, m.ydet)
                d = D[i].astype(float); e = Er[i].astype(float); bad = B[i].astype(bool)
                mod = q * r.f * psf(r.x + dx, r.y + dy, shape=d.shape)
                # photon-noise scale from the primary: extra variance per unit signal
                yy, xx = np.indices(d.shape); core = (np.hypot(xx - r.x, yy - r.y) <= 1.6) & ~bad & np.isfinite(e)
                sig = d[core] - r.bkg; k = np.nanmedian((e[core] ** 2 - np.nanmedian(e[~bad & np.isfinite(e)]) ** 2) / np.clip(sig, 1e-6, None)) if core.any() else 0.0
                k = max(float(k), 0.0)
                d2 = d + mod + rng.normal(0, 1, d.shape) * np.sqrt(k * np.clip(mod, 0, None)); e2 = np.sqrt(e ** 2 + k * np.clip(mod, 0, None))
                o = analyse(psf, d2, e2, bad, 48.0, 48.0, rid=2.0, sys=sysof(r.filt))
                row, w = flat(o, m, r.cid, J)
                row.update(kind="I", oid=oid, filt=r.filt, field=r.field, ra=r.ra, dec=r.dec, start=r.start, njy_per_dn=r.njy_per_dn)
                rows.append(row); wides += w
            Mi = sel.prep(pd.DataFrame(rows))
            Wi = pd.DataFrame(wides) if wides else pd.DataFrame(columns=["cid", "dE", "dN", "sep_px", "q", "f", "sn", "chi2", "n", "chi2_broad", "nbad"])
            rec = dict(oid=oid, inj=ij, sep=sep, q=q, pa=np.degrees(pa), n_exp=len(g), sn_med=float(g.sn.median()), filt=g.filt.iloc[0], n_use=int(Mi.usable.sum()),
                       found=False, n_det=0, q_rec=np.nan, sep_rec=np.nan, ch="", n_single=0)
            if Mi.usable.any():
                Dd = sel.detections(Mi, Wi, T)
                if len(Dd):
                    near = np.hypot(Dd.dE - dE, Dd.dN - dN) <= 0.08
                    rec["n_single"] = int(Dd[near].cid.nunique())
                    ob, C = sel.confirm(Mi, Dd)
                    if len(C):
                        C = C[C.confirmed & (np.hypot(C.dE - dE, C.dN - dN) <= 0.08)]
                        if len(C):
                            c = C.iloc[0]; rec.update(found=True, n_det=int(c.n_det), q_rec=float(c.q), sep_rec=float(c.sep), ch=c.ch)
            res.append(rec)
        if io % 50 == 0:
            print("  %d/%d objects  %.0f s" % (io + 1, len(oids), time.time() - t0), flush=True)
else:
    # star-stamp injection, single exposure
    SA = MA[(MA.kind == "S") & (MA.sn >= 100) & (MA.c2n1 < 3)]
    stars_by_shard = {b: g for b, g in SA.groupby(SA.cid.str.split(":").str[0])}
    P = MA[(MA.kind == "P")]
    P = P[[fa.get(o) == f for o, f in zip(P.oid, P.filt)]]
    P = P[[zlib.crc32(c.encode()) % wn == wk for c in P.cid]]
    for ip, r in enumerate(P.itertuples()):
        base, i = r.cid.split(":"); i = int(i)
        if base not in stars_by_shard:
            continue
        D, Er, B, Mt = shard(base); m = Mt.iloc[i]
        st = stars_by_shard[base]; st = st[(st.filt == r.filt)]
        same = st[(st.exp == r.exp) & (st.det == r.det)]
        st = same if len(same) else st[st.det == r.det]
        if not len(st):
            continue
        rng = np.random.default_rng(zlib.crc32(("sinj" + r.cid).encode()))
        J = np.array([[m.j00, m.j01], [m.j10, m.j11]])
        gr, px, py = psf_grid(m.psf); psf = PSF(gr, px, py, m.xdet, m.ydet)
        for ij in range(NINJ):
            s = st.iloc[rng.integers(len(st))]; si = int(s.cid.split(":")[1])
            sep = 10 ** rng.uniform(np.log10(0.05), np.log10(3.0)); q = 10 ** rng.uniform(np.log10(0.03), 0.0); pa = rng.uniform(0, 2 * np.pi)
            dx, dy = np.linalg.solve(J, [sep * np.sin(pa), sep * np.cos(pa)])
            # integer shift that puts the star nearest to the wanted position
            sx = int(round(r.x + dx - s.x)); sy = int(round(r.y + dy - s.y))
            tx, ty = s.x + sx, s.y + sy                               # true injected position in the parent cutout
            scale = q * r.f / s.f
            if scale > 0.5:
                continue
            stamp = (D[si].astype(float) - s.bkg) * scale
            d = D[i].astype(float).copy(); e = Er[i].astype(float); bad = B[i].astype(bool)
            h = 12; cy, cx = int(round(s.y)), int(round(s.x))
            ya, yb, xa, xb = cy - h, cy + h + 1, cx - h, cx + h + 1
            Ya, Xa = ya + sy, xa + sx
            if Ya < 0 or Xa < 0 or Ya + 2 * h + 1 > d.shape[0] or Xa + 2 * h + 1 > d.shape[1] or ya < 0 or xa < 0 or yb > d.shape[0] or xb > d.shape[1]:
                continue
            if B[si][ya:yb, xa:xb].any():
                continue
            d[Ya:Ya + 2 * h + 1, Xa:Xa + 2 * h + 1] += stamp[ya:yb, xa:xb]
            o = analyse(psf, d, e, bad, 48.0, 48.0, rid=2.0, sys=sysof(r.filt))
            row, w = flat(o, m, r.cid, J)
            row.update(kind="I", oid=r.oid, filt=r.filt, field=r.field, ra=r.ra, dec=r.dec, start=r.start, njy_per_dn=r.njy_per_dn)
            Mi = sel.prep(pd.DataFrame([row]))
            Wi = pd.DataFrame(w) if w else pd.DataFrame(columns=["cid", "dE", "dN", "sep_px", "q", "f", "sn", "chi2", "n", "chi2_broad", "nbad"])
            tE, tN = J @ np.array([tx - r.x, ty - r.y])
            rec = dict(oid=r.oid, cid=r.cid, inj=ij, sep=float(np.hypot(tE, tN)), q=q, sn=r.sn, filt=r.filt, usable=bool(Mi.usable.iloc[0]), found=False, ch="", star_sn=float(s.sn))
            if Mi.usable.iloc[0]:
                Dd = sel.detections(Mi, Wi, T)
                if len(Dd):
                    near = Dd[np.hypot(Dd.dE - tE, Dd.dN - tN) <= 0.08]
                    if len(near):
                        rec.update(found=True, ch="".join(sorted(set(near.ch))))
            res.append(rec)
        if ip % 200 == 0:
            print("  %d/%d cutouts  %.0f s" % (ip + 1, len(P), time.time() - t0), flush=True)
pd.DataFrame(res).to_parquet(outfn)
print("done", len(res), "injections in %.0f s" % (time.time() - t0), flush=True)
