import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import json
from collections import deque
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree, distance

ROOT = "."
OUT = f"{ROOT}/work/muse_movinggroups"
POS_SCALE, PM_SCALE, EPS, MIN_SAMP = 300.0, 4.0, 1.0, 4
N_SEED = 20

def scaled(ra, dec, pmra, pmdec):
    ra0, dec0 = np.median(ra), np.median(dec)
    x = (ra - ra0) * np.cos(np.radians(dec0)) * 3600.0
    y = (dec - dec0) * 3600.0
    return np.column_stack([x / POS_SCALE, y / POS_SCALE,
                            pmra / PM_SCALE, pmdec / PM_SCALE]), (x, y)

def dbscan(z):
    tree = cKDTree(z)
    neigh = tree.query_ball_point(z, r=EPS)
    n = len(z)
    core = np.array([len(v) >= MIN_SAMP for v in neigh])
    lab = np.full(n, -1, dtype=int)
    cid = 0
    for i in range(n):
        if lab[i] != -1 or not core[i]:
            continue
        lab[i] = cid
        dq = deque([i])
        while dq:
            j = dq.popleft()
            for m in neigh[j]:
                if lab[m] == -1:
                    lab[m] = cid
                    if core[m]:
                        dq.append(m)
        cid += 1
    return lab, core

def summarise(field, kind, seed, lab, core, df):
    ra = df["ra"].to_numpy(float); dec = df["dec"].to_numpy(float)
    pmra = df["pmra"].to_numpy(float); pmdec = df["pmdec"].to_numpy(float)
    cosd = np.cos(np.radians(np.median(dec)))
    rows = []
    for c in sorted(set(lab.tolist()) - {-1}):
        m = lab == c
        n = int(m.sum())
        if n < 6:
            continue
        xy = np.column_stack([ra[m] * cosd * 3600.0, dec[m] * 3600.0])
        if n <= 250:
            extent = float(distance.pdist(xy).max()) if n > 1 else 0.0
        else:
            extent = float(np.nan)  # bulk core: max pairwise not computed (see RULES)
        def mad_sig(v):
            med = np.median(v)
            return float(1.4826 * np.median(np.abs(v - med)))
        rows.append(dict(field=field, kind=kind, seed=seed, cluster=c, N=n,
                         bulk_core=bool(n > 200), N_core=int(core[m].sum()),
                         ra_mean=float(ra[m].mean()), dec_mean=float(dec[m].mean()),
                         pmra_mean=float(pmra[m].mean()), pmdec_mean=float(pmdec[m].mean()),
                         pmra_mad=float(mad_sig(pmra[m])), pmdec_mad=float(mad_sig(pmdec[m])),
                         pmra_std=float(pmra[m].std()), pmdec_std=float(pmdec[m].std()),
                         extent_arcsec=extent,
                         rms_radius_arcsec=float(np.sqrt(((xy - xy.mean(axis=0)) ** 2).sum(axis=1).mean()))))
    return rows

def run_one(field, kind, seed, df, ra, dec, pmra, pmdec):
    z, _ = scaled(ra, dec, pmra, pmdec)
    lab, core = dbscan(z)
    rows = summarise(field, kind, seed, lab, core, df)
    nonbulk = [r["N"] for r in rows if not r["bulk_core"]]
    bulk = [r["N"] for r in rows if r["bulk_core"]]
    summ = dict(field=field, kind=kind, seed=seed, n_groups=len(nonbulk),
                max_group_N=max(nonbulk) if nonbulk else 0,
                members_in_groups=int(sum(nonbulk)),
                n_bulk_core=len(bulk),
                bulk_core_N=max(bulk) if bulk else 0,
                n_noise=int((lab == -1).sum()), n_clustered=int((lab >= 0).sum()),
                n_clusters_ge6=len(rows))
    return rows, summ, lab

samples = pd.read_parquet(f"{OUT}/samples.parquet")
all_rows, all_summ = [], []
real_labels = {}
for field in ["COSMOS", "Kepler"]:
    df = samples[samples["field"] == field].reset_index(drop=True)
    ra = df["ra"].to_numpy(float); dec = df["dec"].to_numpy(float)
    pmra = df["pmra"].to_numpy(float); pmdec = df["pmdec"].to_numpy(float)
    rows, summ, lab = run_one(field, "real", -1, df, ra, dec, pmra, pmdec)
    all_rows += rows; all_summ.append(summ); real_labels[field] = lab
    print(field, "real", summ, flush=True)
    np.save(f"{OUT}/labels_real_{field}.npy", lab)
    for kind in ["pm_shuffled", "pos_scrambled"]:
        for s in range(N_SEED):
            rng = np.random.default_rng(20261213 + s)
            perm = rng.permutation(len(df))
            if kind == "pm_shuffled":
                r_, d_, a_, c_ = ra, dec, pmra[perm], pmdec[perm]
            else:
                r_, d_, a_, c_ = ra[perm], dec[perm], pmra, pmdec
            rows, summ, _ = run_one(field, kind, s, df, r_, d_, a_, c_)
            all_rows += rows; all_summ.append(summ)
        cs = [x for x in all_summ if x["field"] == field and x["kind"] == kind]
        print(field, kind, "max_group_N range",
              min(x["max_group_N"] for x in cs), max(x["max_group_N"] for x in cs),
              "n_groups range", min(x["n_groups"] for x in cs),
              max(x["n_groups"] for x in cs), flush=True)

groups = pd.DataFrame(all_rows)
groups.to_csv(f"{OUT}/groups_all.csv", index=False)
pd.DataFrame(all_summ).to_csv(f"{OUT}/run_summary.csv", index=False)

# member lists for REAL groups only (with df index into samples subset = original order per field)
mem_rows = []
for field in ["COSMOS", "Kepler"]:
    df = samples[samples["field"] == field].reset_index(drop=True)
    lab = real_labels[field]
    g = groups[(groups["field"] == field) & (groups["kind"] == "real")]
    cmap = {row.cluster: i for i, row in enumerate(g.itertuples())}
    for i in range(len(df)):
        if lab[i] in cmap:
            mem_rows.append(dict(field=field, cluster=int(lab[i]), pos=i,
                                 id=df["id"].iloc[i], ra=float(df["ra"].iloc[i]),
                                 dec=float(df["dec"].iloc[i]), pmra=float(df["pmra"].iloc[i]),
                                 pmdec=float(df["pmdec"].iloc[i]),
                                 in_cosmos_final=bool(df["in_cosmos_final"].iloc[i]),
                                 in_kepler772=bool(df["in_kepler772"].iloc[i]),
                                 in_widepairs=bool(df["in_widepairs"].iloc[i])))
pd.DataFrame(mem_rows).to_csv(f"{OUT}/real_group_members.csv", index=False)

# --- injections into PM-shuffled copies (RULES s5) ---
inj_rows = []
for field in ["COSMOS", "Kepler"]:
    df = samples[samples["field"] == field].reset_index(drop=True)
    ra = df["ra"].to_numpy(float); dec = df["dec"].to_numpy(float)
    pmra = df["pmra"].to_numpy(float); pmdec = df["pmdec"].to_numpy(float)
    for ninj in [8, 12, 20]:
        rec = 0
        for t in range(10):
            rng = np.random.default_rng(20261213 + 1000 + t)
            perm = rng.permutation(len(df))
            a_, c_ = pmra[perm], pmdec[perm]
            base = rng.integers(0, len(df)); basep = rng.integers(0, len(df))
            c0 = np.cos(np.radians(dec[basep]))
            ira = dec_ = None
            sx = rng.normal(0, 1, ninj); sy = rng.normal(0, 1, ninj)
            i_ra = ra[basep] + (sx * POS_SCALE / 3600.0) / max(c0, 1e-6)
            i_dec = dec[basep] + (sy * POS_SCALE / 3600.0)
            i_pmra = a_[base] + rng.normal(0, 2.0, ninj)
            i_pmdec = c_[base] + rng.normal(0, 2.0, ninj)
            RA = np.concatenate([ra, i_ra]); DEC = np.concatenate([dec, i_dec])
            A = np.concatenate([a_, i_pmra]); C = np.concatenate([c_, i_pmdec])
            z, _ = scaled(RA, DEC, A, C)
            lab, core = dbscan(z)
            inj_lab = lab[len(df):]
            ok = False
            for cl in set(inj_lab.tolist()) - {-1}:
                if int((inj_lab == cl).sum()) >= 0.6 * ninj and int((lab == cl).sum()) >= 6:
                    ok = True
            rec += ok
            inj_rows.append(dict(field=field, N_inj=ninj, trial=t, recovered=bool(ok)))
        print(field, "inj", ninj, "recovered", rec, "/10", flush=True)
pd.DataFrame(inj_rows).to_csv(f"{OUT}/injections.csv", index=False)
print("DONE")
