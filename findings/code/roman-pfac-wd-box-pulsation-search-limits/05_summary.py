"""05: summary.txt + figures (screen plane sample vs ensemble; passer light curves)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES = "work/muse_wdpuls/results"; FIG = "work/muse_wdpuls/figs"; os.makedirs(FIG, exist_ok=True)
L = []
def say(s=""): print(s, flush=True); L.append(str(s))

samp = pd.read_csv(f"{RES}/sample_box.csv")
gs = pd.read_parquet(f"{RES}/group_stats.parquet")
vet = pd.read_csv(f"{RES}/vet_passers.csv")
pix = pd.read_csv(f"{RES}/vet_pixel_corrected.csv") if os.path.exists(f"{RES}/vet_pixel_corrected.csv") else pd.DataFrame()
say("NOTE: vet_pixel_summary.csv (first pixel pass, pooled raw-flux medians across filters/detectors) is SUPERSEDED per RULES Amendment A1; corrected per-filter comparison below is the pixel verdict.")
lat = pd.read_csv(f"{RES}/vet_latent.csv") if os.path.exists(f"{RES}/vet_latent.csv") else pd.DataFrame()
inj = pd.read_csv(f"{RES}/injections_summary.csv") if os.path.exists(f"{RES}/injections_summary.csv") else pd.DataFrame()
scr = pd.read_csv(f"{RES}/scramble_survey.csv") if os.path.exists(f"{RES}/scramble_survey.csv") else pd.DataFrame()
build = open(f"{RES}/build_log.txt").read().strip().splitlines()
say("MUSE_WDPULS SUMMARY (RULES frozen 2026-12-13; box = wdseq PFAC Tier A applied to deepvar searchable sample)")
for b in build: say("BUILD: " + b)
pool = gs[gs.kind == "pooled"]
for lab, sub in [("sample(box)", pool[pool.is_sample]), ("ensemble(non-box)", pool[~pool.is_sample])]:
    test = sub[sub.n >= 6]; sec_test = sub[sub.n >= 3]
    say(f"{lab}: pooled groups={len(sub)} testable_primary(n>=6)={len(test)} primary_pass_groups={int(test.primary_pass.sum())} "
        f"primary_rate={test.primary_pass.mean():.4f} stars_with_primary={test.loc[test.primary_pass==1,'rid'].nunique()} "
        f"| secondary testable(n>=3)={len(sec_test)} secondary_pass={int(sec_test.secondary_pass.sum())} secondary_rate={sec_test.secondary_pass.mean():.4f}")
    pf = gs[(gs.is_sample == sub.is_sample.iloc[0]) & (gs.kind != "pooled")] if len(sub) else sub
    pft = pf[pf.n >= 4]
    say(f"  per-filter: groups={len(pf)} testable(n>=4)={len(pft)} primary_pass={int(pft.primary_pass.sum())}")
say(f"sample stars searched={samp.rid.nunique()} (primary sample N, RULES sec.1)")
# multi-epoch diagnostic reuse
try:
    ls = pd.read_csv("work/muse_deepvar/results/ls_all.csv")
    sub = ls[ls.rid.isin(set(samp.rid.astype(int)))]
    say(f"MULTI-EPOCH LS diagnostic (deepvar ls_all reuse, deepvar frozen screen): sample rows={len(sub)} screen_pass={int(sub.screen_pass.sum())}")
    if int(sub.screen_pass.sum()):
        say(sub[sub.screen_pass == 1].to_string(index=False))
except Exception as e:
    say(f"multi-epoch diagnostic FAILED: {e}")
if len(scr):
    say(f"SCRAMBLE SURVEY (ensemble pooled groups, 5 each): n={len(scr)} ls_power max={scr.ls_power_scr.max():.3f} p99={scr.ls_power_scr.quantile(0.99):.3f} median={scr.ls_power_scr.median():.3f}")
if len(inj):
    say("WITHIN-VISIT INJECTIONS (primary pooled screen recovery):")
    for _, r in inj.iterrows(): say(f"  A={r.A} P={r.P} recovery={r['mean']:.3f} n={int(r['count'])}")
say(f"DEEPVAR multi-epoch injections reused for that diagnostic only (RULES sec.5): sine A>=0.20 recovery 98.7-100% (P 0.3-20d), A=0.10 0% pass; invalid for minute scale.")
say("")
say(f"PASSER VETTING (sample primary pooled groups):")
if len(vet):
    cols = ["rid","date","n","semi_range","primary_pass_pooled","n_primary_dates","n_secondary_dates","perfilter_primary_same_date","split_half_ok","flag_ok","uncorr_ok","aper_ratio_bright_faint","aper_ok_flag","ls_power","ls_phase_cov","ls_scramble_p","top_deviants"]
    say(vet[[c for c in cols if c in vet]].to_string(index=False))
if len(pix):
    say(""); say("PIXEL SUMMARY:"); say(pix.to_string(index=False))
if len(lat):
    mx = lat.groupby("rid")["latent_frac_of_dev"].max()
    say(""); say(f"LATENT max frac-of-deviation by rid: {mx.to_dict()}")
say("")
say("CLAIM ASSESSMENT per RULES sec.4 (filled by hand after reading vet/pixel tables; see HANDOFF)")

# figures
pool_t = pool[(pool.n >= 6)]
fig, ax = plt.subplots(figsize=(7, 4.5))
for lab, m, c in [("ensemble non-box", ~pool_t.is_sample, "grey"), ("box sample", pool_t.is_sample, "firebrick")]:
    s = pool_t[m]
    ax.scatter(s.semi_range, -np.log10(np.clip(s.chi2_p, 1e-300, 1)), s=6, alpha=0.5, label=lab, c=c)
ax.axhline(4, color="k", lw=0.8); ax.axvline(0.15, color="k", lw=0.8)
ax.set_xlabel("within-date pooled semi-range (fractional)"); ax.set_ylabel("-log10 chi2_const p")
ax.set_title("muse_wdpuls: within-date pooled screen (box sample vs ensemble)"); ax.legend(); ax.set_xlim(0, 0.6); ax.set_ylim(0, 15)
fig.tight_layout(); fig.savefig(f"{FIG}/screen_plane.png", dpi=130); plt.close(fig)

# passer light curves (pooled points per passing date)
lc = pd.read_parquet(f"{RES}/lightcurves_prepared.parquet")
pass_dates = vet[vet.primary_pass_pooled == 1][["rid", "date"]].drop_duplicates() if len(vet) else pd.DataFrame()
if len(pass_dates):
    fig, axes = plt.subplots(len(pass_dates), 1, figsize=(8, 2.2 * len(pass_dates)), squeeze=False)
    for ax, (_, r) in zip(axes[:, 0], pass_dates.iterrows()):
        g = lc[(lc.rid == r.rid) & (lc.date == r.date)].sort_values("mjd")
        for f, gg in g.groupby("filt"):
            ax.plot((gg.mjd - gg.mjd.min()) * 24, gg.y, ".", ms=4, label=str(f))
        ax.set_title(f"rid {int(r.rid)} {r.date} (primary passer)", fontsize=9)
        ax.set_ylabel("y"); ax.legend(fontsize=7, ncol=5)
    fig.tight_layout(); fig.savefig(f"{FIG}/passer_lightcurves.png", dpi=130); plt.close(fig)
say(f"figures: {sorted(os.listdir(FIG))}")
with open(f"{RES}/summary.txt", "w") as f: f.write("\n".join(L) + "\n")
print("DONE05")
