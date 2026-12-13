import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json, re
sys.path.insert(0, "code/muse_bulgeapclass")
from aplib import OUT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT.mkdir(parents=True, exist_ok=True)
real = pd.read_csv(OUT / "tiers_real_by_subfield_stratum.csv")
ctrl = pd.read_csv(OUT / "tiers_controls_by_subfield_stratum.csv")
den = pd.read_csv(OUT / "roman_denominators.csv")
# ---- figure 1: tiers per density stratum real vs shifted mean
strata = ["nn2-3", "nn3-5", "nn5+"]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=False)
for ax, col, lab in [(axes[0], "HIGH_QSO", "HIGH-QSO (pq>=0.9)"), (axes[1], "HIGH_GALAXY", "HIGH-GALAXY (pg>=0.9)")]:
    rv = [int(real[real.stratum == s][col].sum()) for s in strata]
    cv = [float(ctrl[ctrl.stratum == s].groupby("kind")[col].sum().mean()) for s in strata]
    x = np.arange(3); w = 0.38
    ax.bar(x - w/2, rv, w, label="real")
    ax.bar(x + w/2, cv, w, label="shifted mean (+60RA/-60Dec)")
    for xi, v in zip(x - w/2, rv): ax.text(xi, v, str(v), ha="center", va="bottom", fontsize=8)
    for xi, v in zip(x + w/2, cv): ax.text(xi, v, f"{v:.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(strata); ax.set_title(lab, fontsize=10); ax.legend(fontsize=8)
    ax.set_ylabel("unique matched sources, sep<1as")
fig.suptitle("Gaia DR4 ap_class DSC high tiers x Roman 1054: real vs shifted, per density stratum", fontsize=11)
fig.tight_layout(); fig.savefig(OUT / "tiers_stratum.png", dpi=130); plt.close(fig)
# ---- figure 2: per subfield
rs = real.groupby("subfield")[["HIGH_QSO", "HIGH_GALAXY", "unique_sep_lt1"]].sum().reset_index()
cs = ctrl.groupby("subfield")[["HIGH_QSO", "HIGH_GALAXY"]].sum().reset_index()
cs[["HIGH_QSO", "HIGH_GALAXY"]] = ctrl.groupby(["kind", "subfield"])[["HIGH_QSO", "HIGH_GALAXY"]].sum().groupby("subfield").mean().reset_index()[["HIGH_QSO", "HIGH_GALAXY"]].values
fig, ax = plt.subplots(figsize=(9, 3.8))
x = np.arange(6); w = 0.38
ax.bar(x - w/2, rs.HIGH_QSO, w, label="real HIGH-QSO")
ax.bar(x - w/2, rs.HIGH_GALAXY, w, bottom=rs.HIGH_QSO, label="real HIGH-GALAXY")
ax.bar(x + w/2, cs.HIGH_QSO + cs.HIGH_GALAXY, w, label="shifted mean HIGH (Q+G)")
for xi, v in zip(x - w/2, rs.HIGH_QSO + rs.HIGH_GALAXY): ax.text(xi, v, str(int(v)), ha="center", va="bottom", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels([f"F{i+1}" for i in rs.subfield])
ax.set_ylabel("unique sources, sep<1as"); ax.set_title("HIGH DSC tiers per Roman 1054 subfield (real vs shifted mean)", fontsize=11); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "tiers_subfield.png", dpi=130); plt.close(fig)
# ---- figure 3: pixel contact sheet from stamps
pixfig = None
try:
    z = np.load(OUT / "pixel_stamps.npz", allow_pickle=True)
    keys = [k for k in z.files if k.startswith("s")]
    if keys:
        ncol = 5; nrow = int(np.ceil(len(keys) / ncol))
        fig, axes = plt.subplots(nrow, ncol, figsize=(11, 2.2 * nrow))
        axes = np.atleast_2d(axes).ravel()
        for ax in axes: ax.axis("off")
        for ax, k in zip(axes, keys):
            a = z[k].astype(float)
            lo, hi = np.nanpercentile(a, [5, 99.5])
            ax.imshow(np.clip(a, lo, hi), origin="lower", cmap="viridis")
            ax.set_title(k.split("_", 1)[1][-10:], fontsize=7); ax.axis("off")
        fig.suptitle("L2 F213 pixel stamps at catalogue positions (61x61 px, 0.11as/px)", fontsize=11)
        fig.tight_layout(); fig.savefig(OUT / "pixel_contact.png", dpi=62); plt.close(fig)
        from PIL import Image
        im = Image.open(OUT / "pixel_contact.png").convert("P", palette=Image.ADAPTIVE, colors=96)
        im.save(OUT / "pixel_contact.png", optimize=True)
        pixfig = OUT / "pixel_contact.png"
except Exception as e:
    print("contact sheet failed:", e, flush=True)
# ---- verdicts
H = pd.read_csv(OUT / "headline_candidates.csv", dtype={"gaia_source_id": str})
try: P = pd.read_csv(OUT / "pixel_verdicts.csv", dtype={"gaia_source_id": str})
except Exception: P = pd.DataFrame(columns=["gaia_source_id","pixel_pass","pixel_status"])
try: C = pd.read_csv(OUT / "cone_disposition.csv", dtype={"gaia_source_id": str})
except Exception: C = pd.DataFrame(columns=["gaia_source_id","simbad_minsep","simbad_verdict","skydex_out","skydex_rc"])
M = H.merge(P, on="gaia_source_id", how="left", suffixes=("", "_pix")).merge(C, on="gaia_source_id", how="left")
def verdict(r):
    if not bool(r.get("outside_prior")): return "PRIOR-SELECTION"
    if r.get("pixel_status") != "MEASURED": return "PIXEL_NOT_CHECKED"
    if not bool(r.get("pixel_pass")): return "PIXEL-FAIL"
    # pixel pass: simbad/skydex gates
    sm = r.get("simbad_minsep")
    if pd.isna(sm): return "NOT-CHECKED-SIMBAD"
    if sm <= 10: return "KNOWN-SIMBAD"
    so = str(r.get("skydex_out", ""))
    m = re.search(r"(\d+) match\(es\)", so)
    if m and int(m.group(1)) > 0: return "KNOWN-SKYDEX"
    if not m and r.get("skydex_rc") not in (0, 0.0): return "NOT-CHECKED-SKYDEX"
    return "UNKNOWN-OBJECTS"
M["verdict"] = M.apply(verdict, axis=1)
unknown = M[M.verdict == "UNKNOWN-OBJECTS"].copy()
# catalogue eligible but not pixel-vetted due to cap: HIGH outside-prior not in pixel set
inpix = set(P.gaia_source_id.astype(str)) if len(P) else set()
M.loc[(M.outside_prior == True) & (~M.gaia_source_id.astype(str).isin(inpix)) & (M.verdict == "PIXEL_NOT_CHECKED"), "verdict"] = "NOT-PIXEL-VETTED-CAP"  # noqa: E712
M.to_csv(OUT / "verdicts_all_high.csv", index=False)
unknown.to_csv(OUT / "unknown_objects.csv", index=False)
print("verdicts:", M.verdict.value_counts().to_dict(), flush=True)
print("UNKNOWN:", len(unknown), flush=True)
json.dump({"verdicts": {k: int(v) for k, v in M.verdict.value_counts().to_dict().items()}, "unknown": int(len(unknown))},
          open(OUT / "verdict_summary.json", "w"), indent=1)
# ---- tables bundle
parts = []
def bundle(name, obj):
    parts.append(f"### {name}\n")
    if isinstance(obj, pd.DataFrame):
        parts.append(obj.to_string(index=False) if len(obj) else "(empty)\n")
    else:
        parts.append(str(obj))
    parts.append("\n")
bundle("tiers_real_by_subfield_stratum.csv", real)
bundle("tiers_controls_by_subfield_stratum.csv", ctrl)
bundle("roman_denominators.csv", den)
bundle("dedupe_notes.json", open(OUT / "dedupe_notes.json").read() if (OUT / "dedupe_notes.json").exists() else "missing")
bundle("headline_candidates.csv", H)
bundle("pixel_verdicts.csv", P)
bundle("cone_disposition.csv", C)
bundle("verdicts_all_high.csv", M[["gaia_source_id","tier","ra","dec","subfield","stratum","gaia_sep","ps","pg","pq","outside_prior","pixel_status","pixel_pass","simbad_minsep","verdict"]].sort_values("verdict") if len(M) else M)
bundle("canary_verdict.txt", open(OUT / "canary_verdict.txt").read() if (OUT / "canary_verdict.txt").exists() else "MISSING")
(OUT / "tables_bundle.txt").write_text("\n".join(parts))
print("DONE06 figs+verdicts", flush=True)
