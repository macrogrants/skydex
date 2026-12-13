"""Catalogue-level injections (RULES sec.6): multiply fluxes in one multi
cluster by (1+A), identical prep (common mode fixed from real) + screen.
12 units x 1200 searched stars, A cyclic {0.30,0.60,1.20}."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import prep_lib as PL

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); W = os.path.join(ROOT, "work/muse_bulgesn")
BAD_PFLAG = (1 << 1) | (1 << 12)
UNITS = [f"f{f}_n2_wfi{d:02d}" for f in range(6) for d in (1, 10)]
AMPS = [0.30, 0.60, 1.20]
rows = []
for u in UNITS:
    d = np.load(os.path.join(ROOT, "work/bulge/lc", u + ".npz"))
    F = np.array(d["psf_flux"], dtype="f4")
    bad = ~np.isfinite(F) | (F <= 0) | ((np.asarray(d["psf_flags"]) & BAD_PFLAG) != 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    F[bad] = np.nan
    Fap = np.array(d["aper02_flux"], dtype="f4")
    badap = ~np.isfinite(Fap) | (Fap <= 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
    Fap[badap] = np.nan
    P0 = PL.prep(F, Fap); cm = P0["cm"]
    sig0 = P0["sig"]
    searched = np.nonzero(P0["usable"] & np.isfinite(sig0) & (sig0 > 0) & (sig0 <= 0.025))[0]
    rng = np.random.default_rng(20261213 + (abs(hash(u)) % 100000))
    # deterministic hash-independent seed: use crc32
    import zlib; rng = np.random.default_rng(20261213 + zlib.crc32(u.encode()) % 100000)
    pick = rng.choice(searched, size=min(1200, searched.size), replace=False)
    mjd = np.asarray(d["mjd"], "f8"); lab, clist = PL.clusters_of(mjd)
    multi = [j for j, c in enumerate(clist) if len(c) >= 3]
    dxm = np.asarray(d["dx"], dtype="f4"); dym = np.asarray(d["dy"], dtype="f4")
    with np.errstate(all="ignore"):
        magv = 31.4 - 2.5 * np.log10(np.where(P0["med"] > 0, P0["med"], np.nan))[pick]
    Fin = F[pick].copy(); Fapin = Fap[pick].copy()
    meta = []
    for k, i in enumerate(pick):
        A = AMPS[k % 3]
        c = int(multi[rng.integers(1, len(multi))])  # index>=1 among multi (clist idx = same for first five)
        idx = clist[c]
        Fin[k, idx] *= (1.0 + A); Fapin[k, idx] *= (1.0 + A)
        meta.append(dict(unit=u, sid_local=k, sid=int(i), A=A, cluster=c, mag=float(magv[k])))
    Pi = PL.prep(Fin, Fapin, cm_fixed=cm)
    # searched mask in injected subset: all picked (sigma recomputed may grow; keep frozen sample)
    searched_i = np.ones(len(pick), bool)
    srows = PL.screen(Pi["r"], Pi["rap"], Pi["sig"], dxm[pick], dym[pick], clist, searched_i)
    bysid = {m["sid_local"]: m for m in meta}
    recovered = {(rr["sid"], rr["cluster"]) for rr in srows if rr["pass_all_cat"]}
    recovered6 = {(rr["sid"], rr["cluster"]) for rr in srows if rr["pass_C1_C6"]}
    for m in meta:
        key = (m["sid_local"], m["cluster"])
        m.update(rec_allcat=int(key in recovered), rec_C1C6=int(key in recovered6),
                 sigma_inj=float(Pi["sig"][m["sid_local"]]))
        rows.append(m)
    print(u, "searched_pool", int(searched.size), "pick", len(pick),
          "rec_allcat", sum(x["rec_allcat"] for x in meta if x["unit"] == u), flush=True)
df = pd.DataFrame(rows)
os.makedirs(os.path.join(W, "results"), exist_ok=True)
df.to_csv(os.path.join(W, "results/injections.csv"), index=False)
g = df.groupby("A").agg(n=("rec_allcat", "size"), rec_all=("rec_allcat", "sum"),
                        rec_6=("rec_C1C6", "sum")).reset_index()
g["eff_allcat"] = g["rec_all"] / g["n"]; g["eff_C1C6"] = g["rec_6"] / g["n"]
g.to_csv(os.path.join(W, "results/injection_recovery.csv"), index=False)
df["mag_bin"] = pd.cut(df["mag"], [14, 17, 18, 19, 20, 22])
df["sig_bin"] = pd.cut(df["sigma_inj"], [0, 0.012, 0.020, 0.025, 1])
gb = df.groupby(["A", "mag_bin"], observed=True)["rec_allcat"].agg(["size", "sum"]).reset_index()
gs = df.groupby(["A", "sig_bin"], observed=True)["rec_allcat"].agg(["size", "sum"]).reset_index()
with open(os.path.join(W, "results/injection_summary.txt"), "w") as f:
    f.write(g.to_string(index=False) + "\n\nby mag:\n" + gb.to_string(index=False) + "\n\nby sigma:\n" + gs.to_string(index=False) + "\n")
print(g.to_string(index=False))
