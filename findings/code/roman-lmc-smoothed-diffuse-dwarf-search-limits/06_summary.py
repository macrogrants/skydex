import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Summary numbers, verdicts, figures and tables bundle for
muse_lmcsmooth (RULES.md). Reads survivors/counts/tiles/injections/
tier2/finalists_catalog; writes summary.json, SUMMARY.txt, figs/*.webp,
tables.txt (into work dir; entry generator copies Figs)."""
import sys, json
sys.path.insert(0, "code/muse_lmcsmooth")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT = "work/muse_lmcsmooth"
os.makedirs(f"{OUT}/figs", exist_ok=True)

surv = pd.read_csv(f"{OUT}/survivors.csv")
cnt = pd.read_csv(f"{OUT}/counts.csv")
til = pd.read_csv(f"{OUT}/tile_stats.csv")
inj = pd.read_csv(f"{OUT}/injections.csv")
tier2 = pd.read_csv(f"{OUT}/tier2.csv") if os.path.exists(f"{OUT}/tier2.csv") else pd.DataFrame()
cat = pd.read_csv(f"{OUT}/finalists_catalog.csv") if os.path.exists(f"{OUT}/finalists_catalog.csv") else pd.DataFrame()
clog = json.load(open(f"{OUT}/catalog_log.json")) if os.path.exists(f"{OUT}/catalog_log.json") else {}
pc = pd.read_csv(f"{OUT}/positive_controls.csv") if os.path.exists(f"{OUT}/positive_controls.csv") else pd.DataFrame()

S = {}
S["tiles_included"] = int(len(til))
S["tiles_ok"] = int((til.status == "ok").sum()) if "status" in til else 0
S["gross_area_deg2"] = float(til.gross_area_deg2.sum())
S["usable_area_deg2"] = float(til.usable_area_deg2.sum())
S["snr_valid_area_deg2_included"] = float((til.snr_valid_frac * til.gross_area_deg2).sum())
S["mean_usable_frac"] = float(til.usable_frac.mean())
S["mean_catmasked_frac_of_valid"] = float(til.catmasked_frac_of_valid.mean())
S["sigmaSN_median"] = {c: float(til[c].median()) for c in ["sigmaSN_1p5", "sigmaSN_3", "sigmaSN_6"]}
S["survivors_total"] = int(len(surv))
S["class_tally"] = surv.class_tier1.value_counts().to_dict()
S["counts_dedup"] = {}
for mode in ["real", "invert", "rot180"]:
    sub = cnt[(cnt["mode"] == mode) & (cnt["kernel"] == "dedup")].groupby("thresh")["n"].sum()
    S["counts_dedup"][mode] = {str(int(k)): int(v) for k, v in sub.items()}
S["counts_by_kernel_ge6"] = {}
for mode in ["real", "invert", "rot180"]:
    sub = cnt[(cnt["mode"] == mode) & (cnt["thresh"] == 6) & (cnt["kernel"] != "dedup")].groupby("kernel")["n"].sum()
    S["counts_by_kernel_ge6"][mode] = {str(k): int(v) for k, v in sub.items()}

ok = inj[inj.status == "ok"] if "status" in inj else inj
S["injections"] = dict(total_rows=int(len(inj)), ok=int(len(ok)),
                       no_position=int((inj.status != "ok").sum()) if "status" in inj else 0,
                       recovered_ge5=int(ok.recovered.sum()) if "recovered" in ok else 0,
                       recovered_ge6=int(ok.recovered_ge6.sum()) if "recovered_ge6" in ok else 0)
S["injection_grid_ge5"] = {}
if len(ok):
    g = ok.groupby(["Re", "mu_e"])["recovered"].agg(["sum", "count"])
    for (Re, mu), r in g.iterrows():
        S["injection_grid_ge5"][f"Re{Re:g}_mu{int(mu)}"] = [int(r["sum"]), int(r["count"])]

# verdicts
fin = surv[surv.class_tier1 == "D"].copy()
m = fin.merge(tier2, on=["pid", "cell", "ra", "dec"], how="left", suffixes=("", "_t2")) if len(tier2) else fin
if len(cat):
    for col in cat.columns:
        if col not in m.columns:
            m = m.merge(cat[["pid", col]], on="pid", how="left")
        elif col != "pid":
            m[col] = m["pid"].map(dict(zip(cat.pid, cat[col])))
simbad_ok = bool(clog.get("simbad_control_pass"))
def verdict(r):
    reasons = []
    if not np.isfinite(r.get("nearest_sep", np.nan)):
        reasons.append("catalogue_coverage_absent_nearest30_nan")  # Amendment 4
    if not bool(r.get("tier2_pass")):
        reasons.append("tier2_fail_or_unmeasured")
    if not simbad_ok:
        reasons.append("simbad_not_checked_control_failed")
    elif bool(r.get("simbad_known60")):
        reasons.append("simbad_known_cluster_or_nebula_60as")
    if np.isfinite(r.get("skydex_nearest_sep_as", np.nan)) and float(r.get("skydex_nearest_sep_as")) < 10:
        reasons.append("skydex_match_within_10as")
    if bool(r.get("lmcclusters_dup60")) or bool(r.get("oldclusters_dup60")):
        reasons.append("duplicate_lmcclusters_or_oldclusters_60as")
    return ("CANDIDATE" if not reasons else "rejected:" + ",".join(reasons))
if len(m):
    m["verdict"] = m.apply(verdict, axis=1)
m.to_csv(f"{OUT}/finalists_verdicts.csv", index=False)
S["finalists_tier1D"] = int(len(fin))
S["tier2_profile_pass"] = int(m.tier2_profile_pass.sum()) if "tier2_profile_pass" in m else 0
S["tier2_second_pass"] = int(m.second_pass.sum()) if "second_pass" in m else 0
S["tier2_pass"] = int(m.tier2_pass.sum()) if "tier2_pass" in m else 0
S["candidates"] = int((m.verdict == "CANDIDATE").sum()) if len(m) else 0
S["simbad_control_pass"] = simbad_ok
S["positive_controls_in_footprint"] = int(len(pc))
S["positive_controls_survivor60"] = int(pc.survivor_within60.sum()) if len(pc) and "survivor_within60" in pc else 0
cand = m[m.verdict == "CANDIDATE"] if len(m) else m
S["candidate_pids"] = list(cand.pid) if len(cand) else []

json.dump(S, open(f"{OUT}/summary.json", "w"), indent=1)
with open(f"{OUT}/SUMMARY.txt", "w") as f:
    f.write(json.dumps(S, indent=1) + "\n")
print(json.dumps(S, indent=1))

# --- figures (webp, <=150 KB each targeted) ---
def save_webp(fig, name):
    p = f"{OUT}/figs/{name}.png"
    fig.savefig(p, dpi=110, bbox_inches="tight")
    plt.close(fig)
    im = Image.open(p).convert("RGB")
    im.save(f"{OUT}/figs/{name}.webp", quality=82)
    os.remove(p)

ths = [4, 5, 6, 7, 8, 10]
fig, ax = plt.subplots(figsize=(6.2, 3.6))
for mode, col in [("real", "#257de0"), ("invert", "#e03a31"), ("rot180", "#2aa56b")]:
    ys = [S["counts_dedup"][mode].get(str(t), 0) for t in ths]
    ax.plot(ths, ys, marker="o", label=mode, color=col)
ax.set_yscale("log"); ax.set_xlabel("deduped S/N threshold"); ax.set_ylabel("peak count (all tiles)")
ax.set_title("Real vs controls (deduped peaks)"); ax.legend(); ax.grid(alpha=0.3, which="both")
save_webp(fig, "counts_real_vs_control")

if len(ok):
    piv_r = ok.pivot_table(index="mu_e", columns="Re", values="recovered", aggfunc="sum").fillna(0)
    piv_n = ok.pivot_table(index="mu_e", columns="Re", values="recovered", aggfunc="count").fillna(0)
    frac = piv_r / piv_n.replace(0, np.nan)
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    im = ax.imshow(frac.values, vmin=0, vmax=1, cmap="viridis", aspect="auto")
    ax.set_xticks(range(len(frac.columns)), [f"Re={c:g}" for c in frac.columns])
    ax.set_yticks(range(len(frac.index)), [f"mu_e={int(i)}" for i in frac.index])
    ax.set_title("Injection recovery (S/N>=5 fraction)")
    for i in range(frac.shape[0]):
        for j in range(frac.shape[1]):
            ax.text(j, i, f"{int(piv_r.values[i,j])}/{int(piv_n.values[i,j])}", ha="center", va="center",
                    color="white" if frac.values[i,j] < 0.6 else "black", fontsize=9)
    fig.colorbar(im, ax=ax, shrink=0.85)
    save_webp(fig, "recovery_grid")

# example stamps: strongest Tier1 D that failed Tier2, and (if any) strongest Tier2 passer; convert png->webp
def stamp_webp(pid, name):
    src = f"{OUT}/stamps/{pid}.png"
    if not os.path.exists(src):
        return False
    Image.open(src).convert("RGB").save(f"{OUT}/figs/{name}.webp", quality=85)
    return True

examples = {}
if len(m):
    md = m.sort_values("sn_dedup", ascending=False)
    fail = md[md.verdict != "CANDIDATE"]
    if len(fail) and stamp_webp(fail.pid.iloc[0], "example_strongest_rejected"):
        examples["strongest_rejected"] = str(fail.pid.iloc[0])
    pas = md[md.tier2_profile_pass == True] if "tier2_profile_pass" in md else md.iloc[0:0]
    if len(pas) and stamp_webp(pas.pid.iloc[0], "example_strongest_tier2profile"):
        examples["strongest_tier2profile"] = str(pas.pid.iloc[0])
json.dump(examples, open(f"{OUT}/figs/examples.json", "w"), indent=1)
print("examples", examples)

# --- tables bundle ---
lines = []
lines.append("### counts.csv (pooled real/invert/rot180 by kernel & threshold)")
lines.append(cnt.groupby(["mode", "kernel", "thresh"])["n"].sum().reset_index().to_string(index=False))
lines.append("\n### tile_stats summary")
lines.append(f"tiles ok {S['tiles_ok']}/{S['tiles_included']} gross {S['gross_area_deg2']:.3f} deg2 usable {S['usable_area_deg2']:.3f} deg2 snr-valid(included) {S['snr_valid_area_deg2_included']:.3f} deg2")
lines.append(f"mean usable frac {S['mean_usable_frac']:.3f}; mean catalogue-masked frac of SNR-valid {S['mean_catmasked_frac_of_valid']:.3f}")
lines.append(f"median sigma_SN (nJy/arcsec2): {S['sigmaSN_median']}")
lines.append("\n### survivors Tier-1 tally")
lines.append(str(S["class_tally"]))
lines.append(f"total deduped S/N>=6 survivors {S['survivors_total']}")
lines.append("\n### injections.csv summary (full grid in attached injections.csv)")
lines.append(str(S["injections"]))
for k, v in S["injection_grid_ge5"].items():
    lines.append(f"{k}: {v[0]}/{v[1]}")
lines.append("\n### finalists (Tier-1 D) verdict summary")
if len(m):
    lines.append(m.verdict.value_counts().to_string())
    lines.append("\nTier-2 passers (pid, ra, dec, sn, simbad/dedupe flags):")
    sel = m[m.tier2_pass == True] if "tier2_pass" in m else m.iloc[0:0]
    cols = [c for c in ["pid", "cell", "ra", "dec", "sn_dedup", "simbad_note", "skydex_nearest_sep_as",
                        "lmcclusters_nearest_sep_as", "oldclusters_nearest_sep_as", "verdict"] if c in sel.columns]
    lines.append(sel[cols].to_string(index=False) if len(sel) else "(none)")
lines.append("\n### positive_controls.csv summary")
lines.append(f"SIMBAD clusters in footprint (approx): {S['positive_controls_in_footprint']}; with survivor <60as: {S['positive_controls_survivor60']}")
lines.append(f"\nSIMBAD control pass: {simbad_ok}; catalog log date: {clog.get('date_utc')}")
open(f"{OUT}/tables.txt", "w").write("\n".join(lines))
print("wrote SUMMARY, figs, tables.txt")
for fn in sorted(os.listdir(f"{OUT}/figs")):
    print(fn, os.path.getsize(f"{OUT}/figs/{fn}"))
