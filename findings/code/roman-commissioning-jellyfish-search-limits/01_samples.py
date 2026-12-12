import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, csv, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

# 01_samples.py: frozen clusters -> member + field-pool samples from
# sample2 (read-only reuse), companion flags, cell assignment metadata.
# No pixel data touched.

OUT = "work/muse_jellyfish/results"
os.makedirs(OUT, exist_ok=True)

# --- frozen clusters (RULES.md) ---
clusters = []
clusters.append(dict(cluster_id="Abell3128", prog="1061", name="ACT-CL J0330.9-5228",
                     ra=52.7347, dec=-52.4720, R=600.0, inner=60.0,
                     centre_src="SIMBAD Harvard TAP ACT-CL J0330.9-5228"))
rows = list(csv.DictReader(open("work/muse_clusters/results/nearest_clg_all.csv")))
seen = {}
for r in rows:
    if not r["nearest_ClG_arcsec"] or float(r["nearest_ClG_arcsec"]) > 180:
        continue
    k = (r["prog"], r["nearest_name"])
    if k not in seen:
        seen[k] = r
for (prog, name), r in seen.items():
    clusters.append(dict(cluster_id=f"{prog}_{name}".replace(" ", "_").replace("/", "_"),
                         prog=str(prog), name=name, ra=float(r["ra"]), dec=float(r["dec"]),
                         R=180.0, inner=30.0,
                         centre_src=f"wave1 peak; SIMBAD nearest {name} {float(r['nearest_ClG_arcsec']):.1f}arcsec"))
cdf = pd.DataFrame(clusters)
cdf.to_csv(f"{OUT}/clusters_frozen.csv", index=False)
print("clusters", len(cdf)); print(cdf.to_string(), flush=True)

def sep_arcsec(ra, dec, r0, c0):
    return np.hypot((ra - r0) * np.cos(np.radians(c0)), dec - c0) * 3600.0

def pa_deg(ra, dec, r0, c0):
    # PA (east of north) of vector centre->galaxy
    dx = (ra - r0) * np.cos(np.radians(c0)); dy = dec - c0
    return (np.degrees(np.arctan2(dx, dy)) + 360.0) % 360.0

rng = np.random.default_rng(20261212)
all_out = []
for prog in ["1061", "1049", "1062", "1084"]:
    cl = cdf[cdf.prog == prog].reset_index(drop=True)
    if len(cl) == 0:
        continue
    d = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",
                        columns=["ra", "dec", "m158"])
    ra = d.ra.values; dec = d.dec.values; mag = d.m158.values
    # separations to every centre of this prog (and field rule needs all progs' centres? use own prog only:
    # clusters are in disjoint fields per prog, so own-prog centres suffice)
    seps = np.column_stack([sep_arcsec(ra, dec, r.ra, r.dec) for r in cl.itertuples()])
    nearest = np.argmin(seps, axis=1); rmin = seps[np.arange(len(d)), nearest]
    in_mag = (mag >= 19.0) & (mag <= 23.0)
    # member assignment
    is_member = np.zeros(len(d), bool); member_cl = np.full(len(d), -1, int)
    for j, r in enumerate(cl.itertuples()):
        m = in_mag & (seps[:, j] >= r.inner) & (seps[:, j] <= r.R) & (nearest == j)
        # drop if inside another cluster's inner cut
        for k, r2 in enumerate(cl.itertuples()):
            if k != j:
                m &= ~(seps[:, k] < r2.inner)
        is_member |= m; member_cl[m] = j
    # field pool: mag cut, beyond R+180 of every centre in prog
    lim = np.array([r.R + 180.0 for r in cl.itertuples()])
    is_field = in_mag & np.all(seps > lim[None, :], axis=1)
    sel = np.where(is_member | is_field)[0]
    sub = pd.DataFrame(dict(ra=ra[sel], dec=dec[sel], m158=mag[sel],
                            kind=np.where(is_member[sel], "member", "field"),
                            cluster_id=[cl.cluster_id.values[member_cl[i]] if is_member[i] else "" for i in sel],
                            cluster_name=[cl.name.values[member_cl[i]] if is_member[i] else "" for i in sel],
                            r_centre=[rmin[i] if is_member[i] else rmin[i] for i in sel],
                            nearest_centre=[cl.cluster_id.values[nearest[i]] for i in sel],
                            pa_anti=[pa_deg(ra[i], dec[i], cl.ra.values[nearest[i]], cl.dec.values[nearest[i]]) for i in sel],
                            prog=prog))
    # companion flag: other sample2 source within 6" with mag < m+2.5 (full sample2)
    tree = cKDTree(np.column_stack([ra * np.cos(np.radians(np.median(dec))), dec]))
    # query in degrees-scaled coords: 6arcsec = 6/3600 deg in dec; ra scaled
    pairs = tree.query_ball_point(np.column_stack([sub.ra.values * np.cos(np.radians(np.median(dec))), sub.dec.values]),
                                  r=6.0 / 3600.0)
    comp = np.zeros(len(sub), bool); compd = np.full(len(sub), np.nan)
    compb = np.zeros(len(sub), bool)
    for i, idxs in enumerate(pairs):
        best = np.nan
        for j in idxs:
            dd = sep_arcsec(ra[j], dec[j], sub.ra.values[i], sub.dec.values[i])
            if dd < 0.3:
                continue
            if mag[j] < sub.m158.values[i] + 2.5:
                compb[i] = True
            if dd < 3.5 and mag[j] < sub.m158.values[i] + 1.5:
                if not np.isfinite(best) or dd < best:
                    best = dd
        if np.isfinite(best):
            comp[i] = True; compd[i] = best
    sub["companion"] = comp; sub["companion_sep"] = compd; sub["companion_broad"] = compb
    # injection targets: field, 19<=m<=21, 50 per prog by seeded permutation
    sub["inject_target"] = False
    fidx = np.where((sub.kind.values == "field") & (sub.m158.values >= 19) & (sub.m158.values <= 21))[0]
    if len(fidx):
        perm = rng.permutation(fidx)[:50]
        sub.loc[sub.index[perm], "inject_target"] = True
    sub["src_index"] = sel
    all_out.append(sub)
    print(prog, "sample2", len(d), "members", int((sub.kind == "member").sum()),
          "fieldpool", int((sub.kind == "field").sum()),
          "member/companion", int(((sub.kind == "member") & sub.companion).sum()), flush=True)
    print(sub[sub.kind == "member"].groupby("cluster_id").size().to_string(), flush=True)

S = pd.concat(all_out, ignore_index=True)
S.to_csv(f"{OUT}/samples.csv", index=False)
print("TOTAL", len(S), S.kind.value_counts().to_dict(), flush=True)
print("saved", f"{OUT}/samples.csv")
