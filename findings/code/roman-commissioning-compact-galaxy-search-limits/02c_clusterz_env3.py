import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# A3: NED redshifts for matched cluster centres; conditional physical filter.
import io, json, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree
UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
def ned_cone(ra, dec, rad_deg):
    q = "SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %.6f, %.6f, %.4f)) = 1" % (ra, dec, rad_deg)
    try:
        r = requests.post("https://ned.ipac.caltech.edu/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=180)
        if r.status_code != 200 or r.text.lstrip().startswith("<"): return None
        return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
    except Exception:
        return None
ctl = ned_cone(50.6738, -37.2082, 0.01)
ned_ok = ctl is not None and len(ctl) and ctl.prefname.astype(str).str.contains("NGC 1316").any()
print("NED control NGC1316:", "OK" if ned_ok else "FAILED -> centre z NOT CHECKED", flush=True)
C = pd.read_csv("work/muse_clusters/results/real_all_matched.csv", dtype={"prog": str})
C = C[C["nearest_name"].astype(str).str.strip().isin(["", "[]"]) == False].copy()
print("matched centres", len(C), C.groupby("prog").size().to_dict(), flush=True)
rows = []
for i, r in C.iterrows():
    z = np.nan; name = ""
    if ned_ok:
        d = ned_cone(float(r.ra), float(r.dec), 300 / 3600); time.sleep(0.2)
        if d is not None and len(d):
            d2 = d[(d.prefphytype.astype(str).str.contains("GClstr|GGroup|GPair", case=False, na=False)) & np.isfinite(pd.to_numeric(d.z, errors="coerce"))]
            if len(d2):
                d2 = d2.assign(dist=np.hypot((d2.ra - r.ra) * np.cos(np.radians(r.dec)), d2.dec - r.dec) * 3600).sort_values("dist")
                z = float(pd.to_numeric(d2.z.iloc[0], errors="coerce")); name = str(d2.prefname.iloc[0])
    rows.append(dict(prog=str(r.prog), ra=float(r.ra), dec=float(r.dec), wave1_name=str(r.nearest_name), ned_name=name, z=z))
    print(rows[-1], flush=True)
Z = pd.DataFrame(rows); Z.to_csv("work/muse_compactgal/results/cluster_centres_z.csv", index=False)
print("centres with z:", int(np.isfinite(Z.z).sum()), "/", len(Z), Z.groupby("prog").z.apply(lambda s: int(np.isfinite(s).sum())).to_dict(), flush=True)
# conditional physical filter on v2 passers (env file has dist to host/cluster from A2 run; recompute C-ASSOC here)
from astropy.cosmology import FlatLambdaCDM
cosmo = FlatLambdaCDM(H0=70, Om0=0.3)
A = pd.read_csv("work/muse_compactgal/results/candidates_v2_env.csv", dtype={"prog": str})
summ = {}; out = []
for prog, sub in A.groupby("prog"):
    s = sub.copy(); prog = str(prog)
    cz = Z[(Z.prog == prog) & np.isfinite(Z.z)]
    dec0 = float(s.dec.mean())
    def xy(ra, dec): return np.c_[ra * np.cos(np.radians(dec0)), dec] * 3600.0
    pts = xy(s.ra.to_numpy(float), s.dec.to_numpy(float))
    s["cluster_z"] = np.nan; s["cluster_name"] = ""; s["dist_known_cluster"] = np.nan
    if len(cz):
        tree = cKDTree(xy(cz.ra.to_numpy(float), cz.dec.to_numpy(float)))
        dist, idx = tree.query(pts)
        s["dist_known_cluster"] = dist; s["cluster_z"] = cz.z.to_numpy(float)[idx]; s["cluster_name"] = cz.ned_name.to_numpy(str)[idx]
    if prog == "1061":
        d_ab = np.hypot((s.ra.to_numpy(float) - 52.725) * np.cos(np.radians(s.dec.to_numpy(float))), s.dec.to_numpy(float) + 52.39) * 3600
        m_ab = d_ab < np.nan_to_num(s.dist_known_cluster.to_numpy(float), nan=np.inf)
        s.loc[m_ab, "dist_known_cluster"] = d_ab[m_ab]; s.loc[m_ab, "cluster_z"] = 0.060141; s.loc[m_ab, "cluster_name"] = "Abell 3128 (adopted centre)"
    # star r50 med per bin: recompute approx from r50_lo_bin and stored? r50_lo = med+4sig not med. Use global star med per prog from selection summary v2
    summ_v2 = json.load(open("work/muse_compactgal/results/selection_summary_v2.json"))
    st = summ_v2[prog]["star_stats"]
    bins = np.clip(np.floor(s.m158_ap.to_numpy(float)).astype(int), 19, 24)
    star_med = np.array([st[str(b)]["r50_med"] if np.isfinite(st[str(b)]["r50_med"]) else st["19"]["r50_med"] for b in bins])
    s["r50_star_med_bin"] = star_med
    re_dec = np.sqrt(np.maximum(s.r50_f158.to_numpy(float) ** 2 - star_med ** 2, 0.0))
    s["re_dec_arcsec"] = re_dec
    assoc = s.dist_known_cluster.to_numpy(float) <= (600 if prog == "1061" else 90)
    ok = assoc & np.isfinite(s.cluster_z.to_numpy(float))
    # physical conversions only where ok
    kpc_per_arcsec = np.full(len(s), np.nan); DM = np.full(len(s), np.nan)
    if ok.any():
        z = s.cluster_z.to_numpy(float)[ok]
        kpc_per_arcsec[ok] = cosmo.kpc_proper_per_arcmin(z).value / 60.0
        DM[ok] = cosmo.distmod(z).value
    s["re_dec_kpc"] = re_dec * kpc_per_arcsec
    s["M158_cond"] = s.m158_ap.to_numpy(float) - DM - 0.5
    phys = ok & (s.re_dec_kpc.to_numpy(float) >= 0.03) & (s.re_dec_kpc.to_numpy(float) <= 1.20) & (s.M158_cond.to_numpy(float) >= -21) & (s.M158_cond.to_numpy(float) <= -11)
    s["A3_pass"] = phys
    summ[prog] = dict(n_v2=int(len(s)), n_assoc90=int(ok.sum()), n_phys=int(phys.sum()),
                      fail_re=float(np.sum(ok & ~((s.re_dec_kpc.to_numpy(float) >= 0.03) & (s.re_dec_kpc.to_numpy(float) <= 1.20)))),
                      fail_M=float(np.sum(ok & ((s.re_dec_kpc.to_numpy(float) >= 0.03) & (s.re_dec_kpc.to_numpy(float) <= 1.20)) & ~((s.M158_cond.to_numpy(float) >= -21) & (s.M158_cond.to_numpy(float) <= -11)))))
    print(prog, summ[prog], flush=True)
    out.append(s)
B = pd.concat(out, ignore_index=True); B.to_csv("work/muse_compactgal/results/candidates_A3.csv", index=False)
json.dump(summ, open("work/muse_compactgal/results/A3_summary.json", "w"), indent=1)
P = B[B.A3_pass]; print("A3 passers", len(P), P.groupby("prog").size().to_dict() if len(P) else {}, flush=True)
