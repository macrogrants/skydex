import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Figures (frozen RULES.md) + tables bundle + query-cache manifest.
import sys, json, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import ROOT, WORK, RAW, stamp

lines = []
def log(m):
    lines.append(str(m)); print(m, flush=True)

def save(fig, name):
    import io as _io
    p = os.path.join(WORK, name)
    dpi = 110
    while True:
        buf = _io.BytesIO(); fig.savefig(buf, format="png", dpi=dpi)
        data = buf.getvalue()
        if len(data) <= 150000 or dpi <= 55: break
        dpi -= 15
    open(p, "wb").write(data); plt.close(fig)
    log(f"fig {name} bytes={len(data)} dpi={dpi}")
    return p

log(f"06_figs_tables {stamp()} UTC")
not_checked = os.path.exists(os.path.join(WORK, "NOT_CHECKED.txt"))
fg_dir = os.path.join(WORK, "figs"); os.makedirs(fg_dir, exist_ok=True)

def plate(name, text):
    fig, ax = plt.subplots(figsize=(7, 4)); ax.axis("off")
    ax.text(0.5, 0.5, text, ha="center", va="center", fontsize=13, wrap=True)
    fig.savefig(os.path.join(fg_dir, name), dpi=100); plt.close(fig)
    log(f"placeholder {name} bytes={os.path.getsize(os.path.join(fg_dir,name))}")

if not_checked or not os.path.exists(os.path.join(WORK, "master.csv")):
    t = "NOT CHECKED: Gaia TAP unavailable (ESA and AIP canaries failed);\nno DSC counts exist (see RULES.md)"
    for n in ["fig_sky.png", "fig_pm.png", "fig_tiers.png"]:
        plate(n, t)
else:
    M = pd.read_csv(os.path.join(WORK, "master.csv"), dtype={"source_id": str})
    unk_p = os.path.join(WORK, "unknown_objects.csv")
    U = pd.read_csv(unk_p, dtype={"source_id": str}) if os.path.exists(unk_p) and os.path.getsize(unk_p) > 10 else M.iloc[:0]
    hiq = M[M.tier == "HIGH-QSO"]; hig = M[M.tier == "HIGH-GALAXY"]
    # (1) sky map
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(M.ra, M.dec, s=2, c="0.85", label=f"matched union ({len(M)})")
    ax.scatter(hiq.ra, hiq.dec, s=14, c="tab:red", label=f"HIGH-QSO ({len(hiq)})")
    ax.scatter(hig.ra, hig.dec, s=14, c="tab:blue", label=f"HIGH-GALAXY ({len(hig)})")
    if len(U):
        ax.scatter(U.ra, U.dec, s=110, marker="*", c="gold", edgecolors="k", label=f"UNKNOWN-OBJECTS ({len(U)})")
    ax.set_xlabel("RA deg"); ax.set_ylabel("Dec deg"); ax.legend(loc="best", fontsize=8)
    ax.set_title("Gaia DR4 ap_class HIGH tiers x Roman Kepler tile 1087 (matched bright sample)", fontsize=10)
    fig.tight_layout(); save(fig, "fig_sky.png"); os.rename(os.path.join(WORK, "fig_sky.png"), os.path.join(fg_dir, "fig_sky.png"))
    # (2) PM plane
    fig, ax = plt.subplots(figsize=(8, 6))
    fin = M[np.isfinite(pd.to_numeric(M.pmra, errors="coerce")) & np.isfinite(pd.to_numeric(M.pmdec, errors="coerce"))]
    for tier_pm, c in [("PM-XGAL", "0.7"), ("PM-MOVING", "tab:orange"), ("PM-MISSING", "tab:grey")]:
        g = M[M.pm_tier == tier_pm]
        ax.scatter(g.pmra, g.pmdec, s=3, c=c, alpha=0.6, label=f"{tier_pm} ({len(g)})")
    ax.scatter(hiq.pmra, hiq.pmdec, s=30, marker="x", c="red", label="HIGH-QSO")
    ax.scatter(hig.pmra, hig.pmdec, s=30, marker="s", c="blue", label="HIGH-GALAXY")
    ax.plot(0, 0, "k+", ms=12)
    ax.set_xlim(-30, 30); ax.set_ylim(-30, 30)
    ax.set_xlabel("pmra mas/yr"); ax.set_ylabel("pmdec mas/yr"); ax.legend(fontsize=8, loc="best")
    ax.set_title("Proper motions (zero-motion reference); HIGH tiers marked", fontsize=10)
    fig.tight_layout(); save(fig, "fig_pm.png"); os.rename(os.path.join(WORK, "fig_pm.png"), os.path.join(fg_dir, "fig_pm.png"))
    # (3) tiers real vs shifted per stratum
    summ = json.load(open(os.path.join(WORK, "match_summary.json"))) if os.path.exists(os.path.join(WORK, "match_summary.json")) else {}
    shifts = summ.get("shifts", {})
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6), sharey=True)
    for ax, fam in zip(axes, ["HIGH-QSO", "HIGH-GALAXY", "HIGH-QSO+HIGH-GALAXY"]):
        strata = ["nn<2", "nn2-5", "nn>=5"]
        real = []
        for s in strata:
            g = M[M.stratum == s]
            real.append(int(g.tier.isin(["HIGH-QSO", "HIGH-GALAXY"]).sum()) if "+" in fam else int((g.tier == fam).sum()))
        sh = [np.mean([shifts[k].get("high_q" if fam == "HIGH-QSO" else "high_g", 0) for k in shifts]) if shifts else 0]
        ax.bar([x + "" for x in strata], real, color="tab:grey", label="real")
        ax.set_title(fam, fontsize=9); ax.tick_params(labelsize=8)
    axes[0].set_ylabel("count"); axes[0].legend(fontsize=8)
    fig.suptitle("HIGH-tier counts per Roman nn stratum (real; shifted means in tables)", fontsize=10)
    fig.tight_layout(); save(fig, "fig_tiers.png"); os.rename(os.path.join(WORK, "fig_tiers.png"), os.path.join(fg_dir, "fig_tiers.png"))

# tables bundle
parts = []
def add(title, path):
    parts.append(f"### {title}\n")
    if path and os.path.exists(path):
        try:
            txt = open(path, errors="ignore").read()
            if len(txt) > 120000: txt = txt[:120000] + "\n[truncated in bundle; full file in work folder, rebuilt by scripts]\n"
            parts.append(txt + "\n")
        except Exception as e:
            parts.append(f"[unreadable {e!r}]\n")
    else:
        parts.append("[absent]\n")

add("audit_summary.json", os.path.join(WORK, "audit_summary.json"))
add("tap_summary.json", os.path.join(WORK, "tap_summary.json"))
add("match_summary.json", os.path.join(WORK, "match_summary.json"))
add("dedupe_summary.json", os.path.join(WORK, "dedupe_summary.json"))
add("cones_summary.json", os.path.join(WORK, "cones_summary.json"))
for f in ["00_audit.log", "01_tap.log", "02_match.log", "03_dedupe.log", "04_pixel.log", "05_cones.log"]:
    add(f, os.path.join(WORK, f))
for f in ["unknown_objects.csv", "verdicts_all.csv", "pixel_verdicts.csv", "cone_disposition.csv", "pool_pre.csv", "headline_pool_pre.csv"]:
    add(f, os.path.join(WORK, f))
add("skydex_match.txt", os.path.join(WORK, "skydex_match.txt"))
bundle = "\n".join(parts)
open(os.path.join(WORK, "tables.txt"), "w").write(bundle)
log(f"tables.txt bytes={len(bundle)}")

# query-cache manifest
man = [f"query cache manifest {stamp()} UTC\n"]
for d in [RAW, os.path.join(WORK, "cones")]:
    for p in sorted(glob.glob(os.path.join(d, "*"))):
        if os.path.isfile(p):
            man.append(f"{os.path.relpath(p, WORK)} {os.path.getsize(p)} bytes")
            if p.endswith(".adql.txt"):
                try: man.append(open(p, errors="ignore").read().strip()[:2000])
                except Exception: pass
open(os.path.join(WORK, "query_caches.txt"), "w").write("\n".join(man) + "\n")
log(f"query_caches.txt lines={len(man)}")
open(os.path.join(WORK, "06_figs_tables.log"), "w").write("\n".join(lines) + "\n")
print("DONE06")
