import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np, pandas as pd, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "work/muse_ydwarfpm/results"; F = "work/muse_ydwarfpm/figs"
os.makedirs(F, exist_ok=True)
K = pd.read_csv(f"{R}/kepler_bulk_joined.csv")
C = pd.read_csv(f"{R}/cosmos_bulk_joined.csv")

# --- figures ---
kv = K[(K.yMeanPSFMag > 0) & (K.zMeanPSFMag > 0) & (K.iMeanPSFMag > 0)].copy()
fig, ax = plt.subplots(figsize=(7, 4.5))
u = kv[kv["class"] == "ultracool dwarf candidate"]
ax.scatter(kv.mu, kv.z_y, s=3, c="#bbbbbb", label=f"Kepler bulk (valid PS1 colours, n={len(kv)})")
ax.scatter(u.mu, u.z_y, s=8, c="#2266cc", label=f"ultracool class (n={len(u)})")
up = u[u.published804]
ax.scatter(up.mu, up.z_y, s=26, facecolors="none", edgecolors="#d23b2e", label=f"in published 804 (n={len(up)})")
ax.axhline(1.30, color="#d23b2e", ls="--"); ax.axvline(25, color="#d23b2e", ls="--")
ax.set_xlim(0, 300); ax.set_ylim(0, 1.6); ax.set_xlabel("proper motion mu (mas/yr)"); ax.set_ylabel("PS1 z - y (mag)")
ax.set_title("Kepler bulk: late-T/Y box needs z-y >= 1.30 and mu >= 25\n(no row with valid i/z/y passes all clauses; see text)")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{F}/kepler_plane.png", dpi=130); plt.close(fig)

cf = C[np.isfinite(C.c062_158)].copy()
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(cf.pm, cf.c062_158, s=3, c="#bbbbbb", label=f"COSMOS bulk finite F062-F158 (n={len(cf)})")
uc = C[C.cls_UCD == True]
ax.scatter(uc.pm, [5.6] * len(uc), s=30, marker="x", c="#2266cc", label="pm UCD class (8): F062 undetected, plotted at 5.6")
ax.axhline(5.50, color="#d23b2e", ls="--"); ax.axhline(3.50, color="#888888", ls=":")
ax.axvline(20, color="#d23b2e", ls="--")
ax.set_xlim(0, 120); ax.set_ylim(-1, 7); ax.set_xlabel("proper motion (mas/yr)"); ax.set_ylabel("Roman F062 - F158 (mag)")
ax.set_title("COSMOS bulk: Tier-A box needs F062-F158 >= 5.5, pm >= 20\n(zero finite-colour rows; all 8 UCD-class rows are F062-undetected)")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{F}/cosmos_plane.png", dpi=130); plt.close(fig)

# --- per-object table (near-pass / control / Tier-B rows; no primary passers) ---
rows = []
def krow(idx, tag):
    r = K[K.idx == idx].iloc[0]
    tier = "G-none" if (pd.isna(r.g_id) or r.g_id == 0) else "G-PMcheck"
    rows.append(dict(bulk="Kepler1087", tag=tag, id=f"idx{idx}", ra=round(r.rra, 5), dec=round(r.rdec, 5),
                     pm=round(r.mu, 1), pm_pm=round(r.pmE, 1), pm_pd=round(r.pmN, 1), F146=round(r.mag, 2),
                     colour1=f"z-y {r.z_y:.2f}" if r.yMeanPSFMag > 0 else "z-y invalid (y=-999 sentinel)",
                     colour2=f"i-F146 {r.i_F146:.2f}" if r.iMeanPSFMag > 0 else "i missing (-999)",
                     published=("published804" if r.published804 else "not in 804"), klass=r["class"], gaia_tier=tier))
def crow(name, tag):
    r = C[C.name == name].iloc[0]
    tier = "G-none" if pd.isna(r.gaia_dr3) else "G-present"
    rows.append(dict(bulk="COSMOS1049", tag=tag, id=name, ra=round(r.ra_roman, 5), dec=round(r.dec_roman, 5),
                     pm=round(r.pm, 1), pm_pm=round(r.pmra_cosdec, 1), pm_pd=round(r.pmdec, 1), F146=round(r.F158m, 2),
                     colour1=(f"F062-F158 {r.c062_158:.2f}" if np.isfinite(r.c062_158) else "F062 undetected"),
                     colour2=f"F814W-F158 {r.c814_158:.2f}",
                     published=("published47" if r.published47 else "not in 47"), klass="UCD" if r.cls_UCD else "", gaia_tier=tier))
krow(10995045, "primary-near: z-y>=1.3 but i-F146 fails")
krow(15904671, "primary-near: z-y>=1.3, i missing, published")
krow(1683049, "shifted-control new row (not a candidate)")
for nm in ["J100114.43+024127.0", "J100010.66+020636.9"]:
    crow(nm, "TierB (F062 undetected), published UCD")
T = pd.DataFrame(rows)
T.to_csv(f"{R}/per_object_table.csv", index=False)

# --- Skydex dedupe via match.py ---
pos = []
for _, r in T.iterrows():
    pos.append(dict(id=r.id, ra=r.ra, dec=r.dec))
pos.append(dict(id="CFBDS_T5_control", ra=150.294, dec=2.442))  # approx from name J100113+022622; refined below if wide row present
try:
    w = pd.read_csv(f"{R}/control_T5.csv")
    if len(w):
        pos[-1] = dict(id="CFBDS_T5_control", ra=float(w.iloc[0].ra), dec=float(w.iloc[0].dec))
except Exception:
    pass
P = pd.DataFrame(pos); P.to_csv(f"{R}/dedupe_positions.csv", index=False)
out = subprocess.run([sys.executable, "code/skydex/match.py", "--csv", f"{R}/dedupe_positions.csv",
                      "--id-col", "id", "--radius", "5", "--out", f"{R}/skydex_dedupe.csv"],
                     capture_output=True, text=True)
open(f"{R}/skydex_dedupe.txt", "w").write(out.stdout + out.stderr)
print(out.stdout[:2000])

# --- tables bundle ---
with open(f"{R}/tables.txt", "w") as f:
    f.write("### selection_log.txt\n" + open(f"{R}/selection_log.txt").read() + "\n")
    f.write("### per_object_table.csv\n" + T.to_csv(index=False) + "\n")
    f.write("### skydex_dedupe.txt\n" + open(f"{R}/skydex_dedupe.txt").read() + "\n")
    f.write("### control_T5.csv\n")
    try:
        f.write(open(f"{R}/control_T5.csv").read())
    except FileNotFoundError:
        f.write("not available\n")
print(T.to_string(index=False))
print("done")
