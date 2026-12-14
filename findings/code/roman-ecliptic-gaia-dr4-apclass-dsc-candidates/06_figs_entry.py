import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json, re
sys.path.insert(0, "code/muse_gaiadr4eclipticapclass")
from aplib import OUT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT.mkdir(parents=True, exist_ok=True)
canary_ok = (OUT / "canary_verdict.txt").exists() and (OUT / "canary_verdict.txt").read_text().startswith("PASS")
def rd(name, cols=None):
    p = OUT / name
    if p.exists() and canary_ok:
        return pd.read_csv(p)
    return pd.DataFrame(columns=cols or [])
real = rd("tiers_real_by_field_stratum.csv")
ctrl = rd("tiers_controls_by_field_stratum.csv")
den = rd("roman_denominators.csv")
# ---- figure 1: tiers per density stratum real vs shifted mean
strata = ["nn2-3", "nn3-5", "nn5+"]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
for ax, col, lab in [(axes[0], "HIGH_QSO", "HIGH-QSO (pq>=0.9)"), (axes[1], "HIGH_GALAXY", "HIGH-GALAXY (pg>=0.9)")]:
    rv = [int(real[real.stratum == s][col].sum()) if len(real) else 0 for s in strata]
    cv = [float(ctrl[ctrl.stratum == s].groupby("kind")[col].sum().mean()) if len(ctrl) and col in ctrl else 0.0 for s in strata]
    x = np.arange(3); w = 0.38
    ax.bar(x - w/2, rv, w, label="real"); ax.bar(x + w/2, cv, w, label="shifted mean (+60RA/-60Dec)")
    for xi, v in zip(x - w/2, rv): ax.text(xi, v, str(v), ha="center", va="bottom", fontsize=8)
    for xi, v in zip(x + w/2, cv): ax.text(xi, v, f"{v:.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(strata); ax.set_title(lab, fontsize=10); ax.legend(fontsize=8)
    ax.set_ylabel("unique matched sources, sep<1as")
fig.suptitle("Gaia DR4 ap_class DSC high tiers x Roman ecliptic 1020/1083: real vs shifted, per density stratum", fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "tiers_stratum.png", dpi=130); plt.close(fig)
# ---- figure 2: per group (1020 pooled / Orion / 303)
groups = ["1020", "1083_orion", "1083_303"]
fig, ax = plt.subplots(figsize=(8, 3.8))
x = np.arange(len(groups)); w = 0.38
def gsum(df, g, col, kind=None):
    if not len(df): return 0
    q = df[df.group == g] if "group" in df.columns else df
    if kind is not None: q = q[q.kind == kind]
    return int(q[col].sum()) if col in q else 0
def gmean(df, g, col):
    if not len(df): return 0.0
    q = df[df.group == g] if "group" in df.columns else df
    return float(q.groupby("kind")[col].sum().mean()) if col in q else 0.0
rq = [gsum(real, g, "HIGH_QSO") for g in groups]; rg = [gsum(real, g, "HIGH_GALAXY") for g in groups]
cq = [gmean(ctrl, g, "HIGH_QSO") + gmean(ctrl, g, "HIGH_GALAXY") for g in groups]
ax.bar(x - w/2, rq, w, label="real HIGH-QSO"); ax.bar(x - w/2, rg, w, bottom=rq, label="real HIGH-GALAXY")
ax.bar(x + w/2, cq, w, label="shifted mean HIGH (Q+G)")
for xi, v in zip(x - w/2, [a + b for a, b in zip(rq, rg)]): ax.text(xi, v, str(int(v)), ha="center", va="bottom", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(groups)
ax.set_ylabel("unique sources, sep<1as"); ax.set_title("HIGH DSC tiers per ecliptic group (real vs shifted mean); per-field table in tables.txt", fontsize=10); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "tiers_group.png", dpi=130); plt.close(fig)
# ---- figure 3: pixel contact sheet
try:
    z = np.load(OUT / "pixel_stamps.npz", allow_pickle=True)
    keys = [k for k in z.files if k.startswith("s")]
    if keys:
        ncol = 5; nrow = int(np.ceil(len(keys) / ncol))
        fig, axes = plt.subplots(nrow, ncol, figsize=(11, 2.2 * nrow))
        axes = np.atleast_2d(axes).ravel()
        for ax in axes: ax.axis("off")
        for ax, k in zip(axes, keys):
            a = z[k].astype(float); lo, hi = np.nanpercentile(a, [5, 99.5])
            ax.imshow(np.clip(a, lo, hi), origin="lower", cmap="viridis")
            ax.set_title(k.split("_", 1)[1][-10:], fontsize=7); ax.axis("off")
        fig.suptitle("L2 pixel stamps at catalogue positions (91x91 px, 0.11as/px)", fontsize=11)
        fig.tight_layout(); fig.savefig(OUT / "pixel_contact.png", dpi=62); plt.close(fig)
        from PIL import Image
        im = Image.open(OUT / "pixel_contact.png").convert("P", palette=Image.ADAPTIVE, colors=96)
        im.save(OUT / "pixel_contact.png", optimize=True)
except Exception as e:
    print("contact sheet failed:", e, flush=True)
# ---- verdicts
def rdc(name, **kw):
    p = OUT / name
    return pd.read_csv(p, **kw) if p.exists() and canary_ok else pd.DataFrame()
H = rdc("headline_candidates.csv", dtype={"gaia_source_id": str})
P = rdc("pixel_verdicts.csv", dtype={"gaia_source_id": str})
C = rdc("cone_disposition.csv", dtype={"gaia_source_id": str})
if len(H):
    M = H.merge(P, on="gaia_source_id", how="left", suffixes=("", "_pix")).merge(C, on="gaia_source_id", how="left")
    def verdict(r):
        if not bool(r.get("outside_prior")): return "PRIOR-SELECTION"
        if r.get("pixel_status") != "MEASURED": return "PIXEL_NOT_CHECKED"
        if not bool(r.get("pixel_pass")): return "PIXEL-FAIL"
        sm = r.get("simbad_minsep")
        if pd.isna(sm): return "NOT-CHECKED-SIMBAD"
        if sm <= 10: return "KNOWN-SIMBAD"
        so = str(r.get("skydex_out", ""))
        m = re.search(r"(\d+) match\(es\)", so)
        if m and int(m.group(1)) > 0: return "KNOWN-SKYDEX"
        if not m and r.get("skydex_rc") not in (0, 0.0): return "NOT-CHECKED-SKYDEX"
        return "UNKNOWN-OBJECTS"
    M["verdict"] = M.apply(verdict, axis=1)
    inpix = set(P.gaia_source_id.astype(str)) if len(P) else set()
    M.loc[(M.outside_prior == True) & (~M.gaia_source_id.astype(str).isin(inpix)) & (M.verdict == "PIXEL_NOT_CHECKED"), "verdict"] = "NOT-PIXEL-VETTED-CAP"  # noqa: E712
else:
    M = pd.DataFrame(columns=["gaia_source_id", "verdict"])
M.to_csv(OUT / "verdicts_all_high.csv", index=False)
unknown = M[M.verdict == "UNKNOWN-OBJECTS"].copy() if len(M) and "verdict" in M else M.iloc[0:0]
unknown.to_csv(OUT / "unknown_objects.csv", index=False)
print("canary_ok", canary_ok, "verdicts:", M.verdict.value_counts().to_dict() if len(M) else {}, "UNKNOWN:", len(unknown), flush=True)
json.dump({"canary_ok": bool(canary_ok),
           "verdicts": {k: int(v) for k, v in M.verdict.value_counts().to_dict().items()} if len(M) else {},
           "unknown": int(len(unknown))}, open(OUT / "verdict_summary.json", "w"), indent=1)
parts = []
def bundle(name, obj):
    parts.append(f"### {name}\n")
    parts.append(obj.to_string(index=False) if isinstance(obj, pd.DataFrame) and len(obj) else ("(empty)\n" if isinstance(obj, pd.DataFrame) else str(obj)))
    parts.append("\n")
bundle("tiers_real_by_field_stratum.csv", real); bundle("tiers_controls_by_field_stratum.csv", ctrl)
bundle("roman_denominators.csv", den)
bundle("dedupe_notes.json", (OUT / "dedupe_notes.json").read_text() if (OUT / "dedupe_notes.json").exists() else "missing")
bundle("canary_verdict.txt", (OUT / "canary_verdict.txt").read_text() if (OUT / "canary_verdict.txt").exists() else "MISSING")
bundle("canary_verdict.json", (OUT / "canary_verdict.json").read_text() if (OUT / "canary_verdict.json").exists() else "missing")
bundle("planted_test.csv", rdc("planted_test.csv"))
bundle("headline_candidates.csv", H); bundle("pixel_verdicts.csv", P); bundle("cone_disposition.csv", C)
sel = ["gaia_source_id", "tier", "ra", "dec", "field", "group", "stratum", "gaia_sep", "ps", "pg", "pq", "outside_prior", "pixel_status", "pixel_pass", "simbad_minsep", "verdict"]
sel = [c for c in sel if c in M.columns]
bundle("verdicts_all_high.csv", M[sel].sort_values("verdict") if len(M) and sel else M)
(OUT / "tables_bundle.txt").write_text("\n".join(parts))
print("DONE06 figs+verdicts", flush=True)
