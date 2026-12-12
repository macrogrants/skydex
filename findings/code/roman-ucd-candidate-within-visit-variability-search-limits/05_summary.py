"""Summary, verdicts, figures, tables bundle for muse_browndwarfvar.
Rules: work/muse_browndwarfvar/RULES.md frozen 2026-12-12 22:31 UTC.
Outputs: results/{summary.txt,verdicts.csv}, figs/*.png, skydex entry tables.txt+figs.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; OUT = f"{ROOT}/work/muse_browndwarfvar/results"; FIGS = f"{ROOT}/work/muse_browndwarfvar/figs"
os.makedirs(FIGS, exist_ok=True)
EID = "roman-ucd-candidate-within-visit-variability-search-limits"
SDIR = f"{ROOT}/skydex/muse_browndwarfvar/{EID}"
os.makedirs(SDIR, exist_ok=True)
lines = []
def say(s):
    print(s, flush=True); lines.append(str(s))

tg = pd.read_csv(f"{OUT}/targets.csv")
lc = pd.read_parquet(f"{OUT}/lightcurves_corr.parquet")
gs = pd.read_csv(f"{OUT}/group_stats.csv")
cov = pd.read_csv(f"{OUT}/coverage_visit.csv")
vet = pd.read_csv(f"{OUT}/vetting.csv") if os.path.exists(f"{OUT}/vetting.csv") else pd.DataFrame()
inj = pd.read_csv(f"{OUT}/injections.csv")
pix = pd.read_csv(f"{OUT}/vet_pixel.csv") if os.path.exists(f"{OUT}/vet_pixel.csv") else pd.DataFrame(columns=["target_id","cat_flux","pixel_aper","tier","visit"])
lat = pd.read_csv(f"{OUT}/vet_latent.csv") if os.path.exists(f"{OUT}/vet_latent.csv") else pd.DataFrame(columns=["target_id","latent_frac_of_dev"])
offs = pd.read_csv(f"{OUT}/offsets.csv"); jit = pd.read_csv(f"{OUT}/jitter.csv")
TIERS = ["K_UCD", "C_UCD", "ENS_COS", "CTL_COSF", "CTL_KEP"]
TGT = ["K_UCD", "C_UCD"]

def uniq_tier(tier):
    sub = gs[gs.tier == tier]
    if len(sub) == 0:
        return dict(groups=0, prim_groups=0, prim_visits=0, prim_targets=0, sec_groups=0, sec_visits=0, sec_targets=0, testable_visits=0, sec_testable_visits=0)
    prim_visits = sub[sub.primary_pass].groupby(["target_id", "visit"]).ngroups if sub.primary_pass.any() else 0
    sec_visits = sub[sub.secondary_pass].groupby(["target_id", "visit"]).ngroups if sub.secondary_pass.any() else 0
    testable = sub[((sub.group == "pooled") & (sub.n >= 6)) | ((sub.group != "pooled") & (sub.n >= 4))]
    test_visits = testable.groupby(["target_id", "visit"]).ngroups if len(testable) else 0
    sec_testable = sub[sub.n >= 2]
    sec_test_visits = sec_testable.groupby(["target_id", "visit"]).ngroups if len(sec_testable) else 0
    return dict(groups=len(sub), prim_groups=int(sub.primary_pass.sum()), prim_visits=int(prim_visits),
                prim_targets=int(sub[sub.primary_pass].target_id.nunique()),
                sec_groups=int(sub.secondary_pass.sum()), sec_visits=int(sec_visits),
                sec_targets=int(sub[sub.secondary_pass].target_id.nunique()),
                testable_visits=int(test_visits), sec_testable_visits=int(sec_test_visits))

say("=== SUMMARY muse_browndwarfvar ===")
U = {}
for tier in TIERS:
    U[tier] = uniq_tier(tier)
    say(f"tier {tier}: {U[tier]}")
for tier in TGT:
    sub = lc[lc.tier == tier]
    say(f"tier {tier}: points={len(sub)} targets={sub.target_id.nunique()} median_fracerr={np.median(sub.err/sub.flux):.4f} median_mag={31.4-2.5*np.log10(np.median(sub.flux)):.2f}")
say(f"offsets actions: {offs.action.value_counts().to_dict()} (cells={len(offs)})")
say("jitter:"); say(jit.to_string())

# ensemble rates per field
def ens_rate(source, kind):
    if source == "pm_kepler":
        sub = gs[gs.tier == "CTL_KEP"]
    else:
        sub = gs[gs.tier.isin(["ENS_COS", "CTL_COSF"])]
    if kind == "primary":
        testable = sub[((sub.group == "pooled") & (sub.n >= 6)) | ((sub.group != "pooled") & (sub.n >= 4))]
        denom = testable.groupby(["target_id","visit"]).ngroups if len(testable) else 0
        numer = sub[sub.primary_pass].groupby(["target_id","visit"]).ngroups if sub.primary_pass.any() else 0
    else:
        testable = sub[sub.n >= 2]
        denom = testable.groupby(["target_id","visit"]).ngroups if len(testable) else 0
        numer = sub[sub.secondary_pass].groupby(["target_id","visit"]).ngroups if sub.secondary_pass.any() else 0
    rate = numer/denom if denom else np.nan
    say(f"ensemble {source} {kind}: {numer}/{denom} = {rate:.4f}" if denom else f"ensemble {source} {kind}: 0/0")
    return numer, denom, rate

rates = {}
for src in ["pm_kepler", "pm_cosmos"]:
    for kind in ["primary", "secondary"]:
        rates[(src, kind)] = ens_rate(src, kind)

# pixel summary per (target,visit)
pix_summ = {}
if len(pix):
    for (tid, vis), g in pix.groupby(["target_id", "visit"]):
        cats = g.cat_flux.values; apers = g.pixel_aper.values
        ok = np.isfinite(apers)
        if ok.sum() >= 2:
            c2, a2 = cats[ok], apers[ok]
            imax, imin = int(np.argmax(c2)), int(np.argmin(c2))
            cf = (c2[imax]-c2[imin])/c2[imin] if c2[imin] > 0 else np.nan
            pf = (a2[imax]-a2[imin])/a2[imin] if a2[imin] > 0 else np.nan
            ratio = pf/cf if cf else np.nan
        else:
            cf = pf = ratio = np.nan
        okpass = bool(np.isfinite(ratio) and 0.5 <= ratio <= 1.5)
        pix_summ[(tid, int(vis))] = dict(cat_frac=cf, pix_frac=pf, ratio=ratio, pix_pass=okpass)
        say(f"PIXSUM {tid} visit={vis}: cat_frac={cf:.3f} pix_frac={pf:.3f} ratio={ratio:.3f} pass_ratio={okpass}")
latmax = {}
if len(lat):
    for tid, v in lat.groupby("target_id").latent_frac_of_dev.max().items():
        latmax[tid] = float(v)
        say(f"LATENT {tid}: max latent_frac_of_dev={v:.2g}")

say("INJECTIONS (COSMOS pm_cosmos ensemble):")
for r in inj[inj.source == "pm_cosmos"].itertuples():
    say(f"  {r.kind} amp={r.amplitude} P={r.period_min}min prim {r.n_primary_recovered}/{r.n_primary_testable_groups} sec_groups={r.n_secondary_recovered_groups} stars_any={r.n_stars_recovered_any}/{r.n_stars}")
say("INJECTIONS (Kepler pm_kepler disc controls):")
for r in inj[inj.source == "pm_kepler"].itertuples():
    say(f"  {r.kind} amp={r.amplitude} P={r.period_min}min sec_groups={r.n_secondary_recovered_groups} stars_any={r.n_stars_recovered_any}/{r.n_stars}")

# ---------- verdicts per target passer ----------
vet_idx = {}
if len(vet):
    for r in vet.itertuples():
        vet_idx[(r.target_id, int(r.visit))] = r
src_of = tg.set_index("target_id")["source"].to_dict()
verdicts = []
tgt_pass = gs[(gs.primary_pass | gs.secondary_pass) & gs.tier.isin(TGT)]
for tid, g in tgt_pass.groupby("target_id"):
    tier = g.tier.iloc[0]; src = src_of.get(tid, g.source.iloc[0])
    prim_vis = sorted(set(g[g.primary_pass].visit.astype(int)))
    sec_vis = sorted(set(g[g.secondary_pass & ~g.primary_pass].visit.astype(int)))
    all_vis = sorted(set(prim_vis) | set(sec_vis))
    reasons = []
    claim = True
    # primary path
    if len(prim_vis) >= 2:
        path = "primary>=2visits"
    elif len(prim_vis) == 1:
        gv = g[g.visit == prim_vis[0]]
        filt_prim = sum(1 for grp in gv[gv.primary_pass].group if grp != "pooled")
        pooled_ls_cov = gv[gv.group == "pooled"].ls_phase_cov.max() if (gv.group == "pooled").any() else np.nan
        if (src == "pm_cosmos" and filt_prim >= 2) or (src == "pm_kepler" and np.isfinite(pooled_ls_cov) and pooled_ls_cov >= 0.5):
            path = "primary1visit+replication"
        else:
            claim = False; path = "primary1visit_no_replication"
    elif len(sec_vis) >= 2:
        # secondary claim path needs ensemble <1pct for both kinds relevant
        _, _, rsec = rates.get((src, "secondary"), (0, 0, np.nan))
        if np.isfinite(rsec) and rsec < 0.01:
            path = "secondary>=2visits"
        else:
            claim = False; path = "secondary>=2visits_ensemble_blocked"
    else:
        claim = False; path = "single_visit"
    # vetting checks on passing visits
    for vis in all_vis:
        vr = vet_idx.get((tid, int(vis)))
        if vr is None:
            reasons.append(f"v{vis}:no_vet_row"); claim = False
        else:
            if not (bool(vr.flag_pass) and bool(vr.uncorr_pass)):
                reasons.append(f"v{vis}:flag_or_uncorr_fail"); claim = False
            if np.isfinite(vr.ls_scramble_p):
                if not (vr.ls_scramble_p < 0.01):
                    reasons.append(f"v{vis}:ls_scramble_p={vr.ls_scramble_p:.3g}"); claim = False
            # split-half only required on primary path single visit; record
            if len(prim_vis) == 1 and not (bool(vr.half0_pass) and bool(vr.half1_pass)):
                reasons.append(f"v{vis}:split_half_fail"); claim = False
        ps = pix_summ.get((tid, int(vis)))
        if ps is None:
            reasons.append(f"v{vis}:no_pixel"); claim = False
        elif not ps["pix_pass"]:
            reasons.append("v%d:pixel_ratio_fail" % vis); claim = False
    lm = latmax.get(tid, np.nan)
    if np.isfinite(lm) and lm >= 0.20:
        reasons.append("latent_fail"); claim = False
    if not np.isfinite(lm) and len(all_vis):
        reasons.append("latent_not_measured"); claim = False
    # ensemble <1pct for primary path
    if len(prim_vis) >= 1:
        _, _, rprim = rates.get((src, "primary"), (0, 0, np.nan))
        if not (np.isfinite(rprim) and rprim < 0.01):
            reasons.append("ensemble_primary_rate_ge_1pct"); claim = False
    if claim:
        verdict = "CLAIM_READY"
    elif any("pixel_ratio_fail" in r for r in reasons):
        verdict = "PIXEL_FAILED"
    elif any("ensemble" in r for r in reasons):
        verdict = "ENSEMBLE_BLOCKED"
    elif path == "single_visit" or "single_visit" in path:
        verdict = "UNRESOLVED_SINGLE_VISIT"
    else:
        verdict = "NOT_CLAIM_READY"
    verdicts.append(dict(target_id=tid, tier=tier, source=src, name=g.name.iloc[0],
                         primary_visits=";".join(map(str, prim_vis)), secondary_visits=";".join(map(str, sec_vis)),
                         path=path, verdict=verdict, claim_ready=claim,
                         reasons=";".join(reasons), max_latent_frac=lm))
verdf = pd.DataFrame(verdicts)
verdf.to_csv(f"{OUT}/verdicts.csv", index=False)
say("VERDICTS:"); say(verdf.to_string() if len(verdf) else "(no target passers)")

# ---------- figure 1: target passers (or top diagnostic groups if none) ----------
passers = tgt_pass.drop_duplicates(["target_id", "visit"]).sort_values("p").head(8)
mode = "screen passers" if len(passers) else "no target passers: highest-maxdev diagnostic groups (NOT passers)"
if len(passers) == 0:
    passers = gs[gs.tier.isin(TGT)].sort_values("maxdev_sigma", ascending=False).drop_duplicates(["target_id","visit"]).head(8)
fig, axes = plt.subplots(2, 4, figsize=(11, 4.6), sharey=True)
axes = axes.ravel()
for ax, r in zip(axes, passers.itertuples()):
    g = lc[lc.target_id == r.target_id].sort_values("mjd")
    for vis, col in [(0, "#257de0"), (1, "#e07b25"), (2, "#3a9e4d")]:
        gv = g[g.visit == vis]
        if len(gv):
            ax.scatter((gv.mjd.values - gv.mjd.values.min())*1440, gv.flux_c.values/np.median(gv.flux_c.values), c=col, s=26, label=f"visit {vis}")
    ax.axhline(1.0, color="gray", lw=0.7)
    ax.set_title(r.target_id.replace("kep_", "").replace("cos_", "")[:34], fontsize=8)
    ax.tick_params(labelsize=7)
for ax in axes[len(passers):]:
    ax.axis("off")
fig.suptitle(f"muse_browndwarfvar: {mode}", fontsize=10)
fig.tight_layout()
fig.savefig(f"{FIGS}/passer_panels.png", dpi=130)
plt.close(fig)

# ---------- figure 2: injections ----------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
ax = axes[0]
s0 = inj[inj.source == "pm_cosmos"]
for (kind, amp), col in [(("sine", 0.2), "#257de0"), (("sine", 0.4), "#1a5fb4"), (("box", 0.4), "#e07b25")]:
    s = s0[(s0.kind == kind) & (s0.amplitude == amp)].sort_values("period_min")
    if len(s) and (s.n_primary_testable_groups > 0).all():
        ax.plot(s.period_min, s.n_primary_recovered/s.n_primary_testable_groups, "o-", color=col, label=f"{kind} {amp}")
ax.set_xscale("log"); ax.set_xlabel("injected period (min)"); ax.set_ylabel("primary recovery (COSMOS ensemble)")
ax.set_title("COSMOS within-visit recovery", fontsize=10); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax = axes[1]
s0 = inj[inj.source == "pm_kepler"]
for (kind, amp), col in [(("sine", 0.2), "#257de0"), (("sine", 0.4), "#1a5fb4"), (("box", 0.4), "#e07b25")]:
    s = s0[(s0.kind == kind) & (s0.amplitude == amp)].sort_values("period_min")
    if len(s):
        ax.plot(s.period_min, s.n_stars_recovered_any/s.n_stars, "o-", color=col, label=f"{kind} {amp}")
ax.set_xscale("log"); ax.set_xlabel("injected period (min)"); ax.set_ylabel("fraction recovered >=1 visit (Kepler disc)")
ax.set_title("Kepler secondary-screen recovery", fontsize=10); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.suptitle("Injections into ensemble light curves (frozen screens; sinusoid semi-amplitude / box depth)", fontsize=10)
fig.tight_layout()
fig.savefig(f"{FIGS}/injection_recovery.png", dpi=130)
plt.close(fig)
say(f"figures written to {FIGS}")

# ---------- tables bundle ----------
def df_txt(df, name):
    return f"### {name}\n" + df.to_string(index=False) + "\n"
tab_parts = []
tab_parts.append(df_txt(tg.groupby(["tier", "role"]).size().reset_index(name="n"), "targets.csv (tier,role counts)"))
if os.path.exists(f"{OUT}/epoch_inventory.csv"):
    tab_parts.append(df_txt(pd.read_csv(f"{OUT}/epoch_inventory.csv"), "epoch_inventory.csv (COSMOS)"))
tab_parts.append(df_txt(jit, "jitter.csv"))
tab_parts.append(df_txt(offs.groupby(["source", "action"]).size().reset_index(name="n_cells"), "offsets.csv summary by action"))
prim_t = gs[gs.primary_pass & gs.tier.isin(TGT)]
tab_parts.append(df_txt(prim_t if len(prim_t) else pd.DataFrame([{"note": "no primary-screen passes among K_UCD/C_UCD targets"}]), "screen_passers_primary.csv (targets)"))
sec_t = gs[gs.secondary_pass & gs.tier.isin(TGT)].drop_duplicates(["target_id", "visit", "group"])
tab_parts.append(df_txt(sec_t if len(sec_t) else pd.DataFrame([{"note": "no secondary-screen passes among K_UCD/C_UCD targets"}]), "screen_passers_secondary.csv (targets)"))
tab_parts.append(df_txt(verdf if len(verdf) else pd.DataFrame([{"note": "no target screen passers"}]), "verdicts.csv (per-target-passers)"))
if len(vet):
    tab_parts.append(df_txt(vet, "vetting.csv (catalogue vetting of passers)"))
if len(pix):
    tab_parts.append(df_txt(pix, "vet_pixel.csv (pixel spot-checks)"))
if len(lat):
    tab_parts.append(df_txt(lat.groupby("target_id").agg(max_latent_frac=("latent_frac_of_dev", "max"), n=("latent_frac_of_dev", "size")).reset_index(), "vet_latent.csv summary"))
tab_parts.append(df_txt(inj, "injections.csv"))
if os.path.exists(f"{OUT}/scrambles.csv"):
    scr = pd.read_csv(f"{OUT}/scrambles.csv")
    tab_parts.append(df_txt(pd.DataFrame([dict(n_groups=len(scr), median_real_power=float(scr.real_power.median()), median_scr_max5=float(scr.scr_max5.median()), frac_real_beats_all5=float((scr.scr_frac_ge_real == 0).mean()))]), "scrambles.csv summary"))
with open(f"{SDIR}/tables.txt", "w") as fh:
    fh.write("\n".join(tab_parts))
import shutil
for fn in ["passer_panels.png", "injection_recovery.png"]:
    shutil.copy(f"{FIGS}/{fn}", f"{SDIR}/{fn}")
say("tables.txt and figures copied to skydex dir")
with open(f"{OUT}/summary.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
say("DONE05")
