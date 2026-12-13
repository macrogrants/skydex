import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np, pandas as pd

OUT = "work/muse_ydwarfpm/results"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261213)
log = []

# ---------- Kepler bulk ----------
K = pd.read_csv("work/pm/kepler1087/products/kepler_confirmed_all.csv")
Pub = pd.read_csv("work/pm/kepler1087/products/kepler_candidates.csv")
obj_cols = ["idx", "mag", "ext", "nDetections", "ndate", "snr",
            "gMeanPSFMag", "rMeanPSFMag", "iMeanPSFMag", "zMeanPSFMag", "yMeanPSFMag",
            "iMeanPSFMagErr", "zMeanPSFMagErr", "yMeanPSFMagErr",
            "ni", "nz", "ny", "g_id", "G", "g_pmra", "g_pmdec", "gclass"]
O = pd.read_parquet("work/pm/kepler1087/obj.parquet", columns=obj_cols)
K = K.merge(O, on="idx", suffixes=("", "_obj"), how="left", validate="one_to_one")
K["published804"] = K.idx.isin(set(Pub.idx))
K["z_y"] = K.zMeanPSFMag - K.yMeanPSFMag
K["i_z"] = K.iMeanPSFMag - K.zMeanPSFMag
K["i_F146"] = K.iMeanPSFMag - K.mag
K["y_F146"] = K.yMeanPSFMag - K.mag
log.append(f"kepler bulk rows {len(K)} obj-joined {K.zMeanPSFMag.notna().sum()} published804 {K.published804.sum()} class counts {K['class'].value_counts().to_dict() if 'class' in K else '?'}")

def kepler_box(df, zylo, zyhi, mumin):
    m = (df.mag >= mumin) & (df.z_y >= zylo) & (df.z_y < zyhi) & (df.i_F146 >= 2.50) & (df.mag >= 19.0)
    # note: bulk mag column is F146 (same as obj mag); faint cut mag>=19 applied on it below
    m = (df["mu"] >= mumin) & (df.z_y >= zylo) & (df.z_y < zyhi) & (df.i_F146 >= 2.50) & (df.mag >= 19.0)
    m &= (df.zMeanPSFMag > 0) & (df.yMeanPSFMag > 0) & (df.iMeanPSFMag > 0)
    m &= (df.nz >= 1) & (df.ny >= 1) & (df.ni >= 1)
    m &= (df.zMeanPSFMagErr < 0.30) & (df.yMeanPSFMagErr < 0.30) & (df.iMeanPSFMagErr < 0.30)
    return m

K["mu"] = np.hypot(K.pmE, K.pmN)
k_primary = kepler_box(K, 1.30, np.inf, 25.0)
k_shift = kepler_box(K, 0.70, 1.00, 25.0)
k_mu40 = kepler_box(K, 1.30, np.inf, 40.0)
log.append(f"kepler primary(z-y>=1.30,mu>=25) {k_primary.sum()} of which published804 {(k_primary & K.published804).sum()} new {(k_primary & ~K.published804).sum()}")
log.append(f"kepler primary mu>=40 {k_mu40.sum()} published {(k_mu40 & K.published804).sum()}")
log.append(f"kepler shifted(0.70<=z-y<1.00) {k_shift.sum()} published {(k_shift & K.published804).sum()} new {(k_shift & ~K.published804).sum()}")
# PM scramble: permute mu over rows, recount primary (colours fixed)
base_mask = kepler_box(K.assign(mu=pd.Series(np.inf, index=K.index)), 1.30, np.inf, 0.0)
muvals = K.mu.values; perm_counts = []
idxs = np.where(base_mask.values)[0]
for _ in range(1000):
    pm = rng.permutation(muvals)
    perm_counts.append(int((pm[idxs] >= 25.0).sum()))
perm_counts = np.array(perm_counts)
log.append(f"kepler PM-scramble primary-colour rows {len(idxs)} scramble count median {np.median(perm_counts):.1f} 95pct {np.percentile(perm_counts,95):.1f} real-with-mu>=25 {int(k_primary.sum())}")
kpass = K[k_primary].copy()
kpass.to_csv(f"{OUT}/kepler_primary.csv", index=False)
K.to_csv(f"{OUT}/kepler_bulk_joined.csv", index=False)

# ---------- COSMOS bulk ----------
C = pd.read_csv("work/pm/cosmos/products/cosmos_pm_stars.csv")
Fin = pd.read_csv("work/pm/cosmos/products/cosmos_candidates_final.csv")
Mcols = ["rid", "ra", "dec", "sn_f062", "sn_f158", "n_f062", "n_f158", "ext", "sharp", "mag_f062", "mag_f158"]
M = pd.read_parquet("work/pm/cosmos/roman_master.parquet", columns=Mcols)
C = C.merge(M, left_on="rid", right_on="rid", suffixes=("", "_m"), how="left")
C["published47"] = C.rid.isin(set(Fin.rid)) | C.name.isin(set(Fin.name))
C["F062m"] = C.mag_f062_m if "mag_f062_m" in C else C.mag_f062
C["F158m"] = C.mag_f158_m if "mag_f158_m" in C else C.mag_f158
C["c062_158"] = C.F062m - C.F158m
C["c814_158"] = C.F814W - C.F158m
log.append(f"cosmos bulk rows {len(C)} master-joined {C.sn_f158.notna().sum()} published47 {C.published47.sum()}")

def cosmos_base(df):
    return (df.pm >= 20.0) & (df.S >= 10.0) & (df.sn_f158 >= 10.0) & (df.n_f158 >= 3.0) & (df.F158m >= 21.0) & (df.c814_158 >= 2.80) & (df.ext <= 0.5)

base = cosmos_base(C)
tierA = base & np.isfinite(C.c062_158) & (C.n_f062 >= 1) & (C.c062_158 >= 5.50)
tierB = base & (~np.isfinite(C.c062_158) | ~(C.n_f062 >= 1))
shift = base & np.isfinite(C.c062_158) & (C.c062_158 >= 3.50) & (C.c062_158 < 5.50)
log.append(f"cosmos base(pm>=20,S>=10,sn158>=10,F158>=21,F814-158>=2.8,ext<=0.5) {base.sum()}")
log.append(f"cosmos TierA(F062-F158>=5.5) {tierA.sum()} published47 {(tierA & C.published47).sum()} new {(tierA & ~C.published47).sum()}")
log.append(f"cosmos TierB(F062 undetected) {tierB.sum()} published47 {(tierB & C.published47).sum()}")
log.append(f"cosmos shifted(3.5<=F062-F158<5.5) {shift.sum()} published47 {(shift & C.published47).sum()} new {(shift & ~C.published47).sum()}")
# PM scramble for COSMOS: permute (pm,S) pairs jointly
pmvals = C[["pm", "S"]].values
bidx = np.where((base & np.isfinite(C.c062_158) & (C.n_f062 >= 1) & (C.c062_158 >= 5.50) & (C.pm >= 0)).values)[0]
# colour-only set (drop pm/S clauses):
colmask = np.isfinite(C.c062_158) & (C.n_f062 >= 1) & (C.c062_158 >= 5.50) & (C.sn_f158 >= 10.0) & (C.n_f158 >= 3.0) & (C.F158m >= 21.0) & (C.c814_158 >= 2.80) & (C.ext <= 0.5)
cidx = np.where(colmask.values)[0]
perm_c = []
for _ in range(1000):
    p = rng.permutation(len(C))
    pm_p = C.pm.values[p]; S_p = C.S.values[p]
    perm_c.append(int(((pm_p[cidx] >= 20.0) & (S_p[cidx] >= 10.0)).sum()))
perm_c = np.array(perm_c)
log.append(f"cosmos PM-scramble colour rows {len(cidx)} median {np.median(perm_c):.1f} 95pct {np.percentile(perm_c,95):.1f} real TierA {int(tierA.sum())}")
C[tierA].to_csv(f"{OUT}/cosmos_tierA.csv", index=False)
C[tierB].to_csv(f"{OUT}/cosmos_tierB.csv", index=False)
C[shift].to_csv(f"{OUT}/cosmos_shifted.csv", index=False)
C.to_csv(f"{OUT}/cosmos_bulk_joined.csv", index=False)

# Positive control: known T5 in wide pairs
try:
    Wp = pd.read_csv("work/pm/cosmos/products/cosmos_wide_pairs.csv")
    t5 = Wp[Wp.simbad.astype(str).str.contains("CFBDS", na=False)]
    log.append(f"control T5 rows in wide_pairs: {len(t5)}")
    if len(t5):
        r = t5.iloc[0]
        log.append(f"control T5 mag_f062 {r.get('mag_f062')} mag_f158 {r.get('mag_f158')} F814W {r.get('F814W')} c062_158 {r.get('mag_f062', np.nan)-r.get('mag_f158', np.nan) if 'mag_f062' in r else 'NA'} c814_158 {r.get('F814W', np.nan)-r.get('mag_f158', np.nan) if 'F814W' in r else 'NA'}")
        t5.to_csv(f"{OUT}/control_T5.csv", index=False)
except FileNotFoundError:
    log.append("control T5: cosmos_wide_pairs.csv not found")

open(f"{OUT}/selection_log.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
