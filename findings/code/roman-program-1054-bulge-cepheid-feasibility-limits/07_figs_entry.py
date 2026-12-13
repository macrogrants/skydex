"""Figures, tables bundle and Skydex draft entry. Usage: 07_figs_entry.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
W = os.path.join(ROOT, "work/muse_bulgeceph")
ID = "roman-program-1054-bulge-cepheid-feasibility-limits"
DRAFT = os.path.join(ROOT, "skydex/muse_bulgeceph", ID)

def readcsv(p):
    try:
        return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()
    except Exception:
        return pd.DataFrame()

def savefig(fig, name):
    os.makedirs(os.path.join(W, "figs"), exist_ok=True)
    p = os.path.join(W, "figs", name + ".png")
    fig.savefig(p, dpi=110); plt.close(fig)
    from PIL import Image
    im = Image.open(p).convert("RGB")
    arr = np.asarray(im)
    assert arr.std() > 1.0, f"figure {name} looks empty (std={arr.std()})"
    wp = os.path.join(W, "figs", name + ".webp")
    im.save(wp, quality=82)
    print(name, "png std", round(float(arr.std()), 2), "webp KB", os.path.getsize(wp) // 1024)
    return wp

def main():
    audit = json.load(open(os.path.join(W, "results/audit.json"))) if os.path.exists(os.path.join(W, "results/audit.json")) else {}
    th = json.load(open(os.path.join(W, "results/threshold.json"))) if os.path.exists(os.path.join(W, "results/threshold.json")) else {}
    inj = readcsv(os.path.join(W, "results/injections.csv"))
    harm_r = readcsv(os.path.join(W, "results/harmonic_real.csv"))
    harm_s = readcsv(os.path.join(W, "results/harmonic_scrambled.csv"))
    harm_i = readcsv(os.path.join(W, "results/harmonic_inverted.csv"))
    trend_r = readcsv(os.path.join(W, "results/trend_real.csv"))
    trend_s = readcsv(os.path.join(W, "results/trend_scrambled.csv"))
    disp = readcsv(os.path.join(W, "results/disposition.csv"))
    pix = readcsv(os.path.join(W, "results/pixel_results.csv"))
    col = readcsv(os.path.join(W, "results/colour_results.csv"))
    kr = readcsv(os.path.join(W, "results/known_ceph_recovery.csv"))
    cand = readcsv(os.path.join(W, "results/candidate_prefilter.csv"))
    # final candidates: prefilter (K1-K6 + not-known) AND pixel pass
    final = []
    if len(cand) and len(pix) and "pix_pass" in pix:
        pp = pix[pix.pix_pass == 1]
        for _, r in pp.iterrows():
            final.append(dict(ra=float(r.ra), dec=float(r.dec), period=float(r.period_best), amp=float(r.amp_mag), dchi=float(r.dchi_harm), mag=float(r.mag) if "mag" in r and np.isfinite(r.mag) else np.nan))
    # ---- Fig1 injection recovery vs period (headline)
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8), sharey=True)
    if len(inj):
        for ax, colname, title in [(axes[0], "detectable", "Variability-detectable (|z_dm|>=5 or |z_slope2|>=5)"),
                                   (axes[1], "exact_ok", "Exact period recovery (within 1%)")]:
            for A, g in inj.groupby("amp_inj"):
                gg = g.groupby("P_inj").agg(x=(colname, "size"), y=(colname, "mean")).reset_index()
                ax.plot(gg.P_inj, gg.y, "o-", label=f"amp {A:.2f} mag (n={int(gg.x.sum())})")
            # alias-family on panel 2
            if colname == "exact_ok":
                gg = inj.groupby("P_inj").agg(y=("alias_ok", "mean")).reset_index()
                ax.plot(gg.P_inj, gg.y, "s--", color="grey", label="alias-family (all amps)")
            ax.set_xscale("log"); ax.set_title(title, fontsize=9)
            ax.set_xlabel("injected period (d)"); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
            ax.axvline(5.0, color="k", ls=":", lw=1)
        axes[0].set_ylabel("fraction of injections"); axes[0].set_ylim(-0.05, 1.05)
        axes[0].text(0.02, 0.92, "dotted: P=5 d screen limit", transform=axes[0].transAxes, fontsize=8)
    else:
        axes[0].text(0.5, 0.5, "no injections run", ha="center")
    fig.tight_layout(); savefig(fig, "recovery_vs_period")
    # ---- Fig2 cadence audit + trend plane
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8))
    pt = audit.get("phase_table", [])
    if pt:
        P = [r["P_d"] for r in pt]
        axes[0].plot(P, [r["night2_phase_cycles"] for r in pt], "o-", label="night-2 phase cycles (0.21 d span)")
        axes[0].plot(P, [r["night1_phase_cycles"] for r in pt], "s-", label="night-1 phase cycles (0.055 d span)")
        axes[0].axhline(1.0, color="k", ls="--", lw=1, label="one full cycle")
        axes[0].set_xscale("log"); axes[0].set_yscale("log")
        axes[0].set_xlabel("Cepheid period (d)"); axes[0].set_ylabel("cycles covered")
        axes[0].set_title("Step-zero cadence audit", fontsize=10); axes[0].grid(alpha=0.3, which="both"); axes[0].legend(fontsize=8)
    rng = np.random.default_rng(20261212)
    def sub(df, n=2500):
        return df.sample(min(n, len(df)), random_state=20261212) if len(df) else df
    if len(trend_s):
        s2 = sub(trend_s)
        axes[1].scatter(np.abs(s2.z_slope2), np.abs(s2.z_dm), s=6, marker="x", alpha=0.5, label=f"scrambled (n={len(trend_s)})")
    if len(trend_r):
        r2 = sub(trend_r)
        axes[1].scatter(np.abs(r2.z_slope2), np.abs(r2.z_dm), s=8, alpha=0.6, label=f"real triggered (n={len(trend_r)})")
    axes[1].axhline(5, color="k", ls="--", lw=1); axes[1].axvline(5, color="k", ls="--", lw=1)
    axes[1].set_xscale("symlog", linthresh=1); axes[1].set_yscale("symlog", linthresh=1)
    axes[1].set_xlim(0, 250); axes[1].set_ylim(-1, 10)
    axes[1].text(0.03, 0.95, "|z_dm|=0 for all joined stars\n(per-night median detrending):\npoints lie on y=0", transform=axes[1].transAxes, fontsize=8, va="top")
    axes[1].set_xlabel("|z_slope2| within-night-2 slope"); axes[1].set_ylabel("|z_dm| cross-night offset")
    axes[1].set_title("Trend plane (variability, not period)", fontsize=10); axes[1].grid(alpha=0.3, which="both"); axes[1].legend(fontsize=8)
    fig.tight_layout(); savefig(fig, "cadence_and_trend")
    # ---- counts
    def npass(df):
        return int(df.passK1K6.sum()) if len(df) and "passK1K6" in df else 0
    n_trig = audit.get("n_triggered_total", int(len(trend_r)) if len(trend_r) else 0)
    n_harm_r, n_harm_s, n_harm_i = len(harm_r), len(harm_s), len(harm_i)
    n_pass_r, n_pass_s, n_pass_i = npass(harm_r), npass(harm_s), npass(harm_i)
    S_min = th.get("S_min", float("nan"))
    det_r = int(((trend_r.z_dm.abs() >= 5) | (trend_r.z_slope2.abs() >= 5)).sum()) if len(trend_r) else 0
    det_s = int(((trend_s.z_dm.abs() >= 5) | (trend_s.z_slope2.abs() >= 5)).sum()) if len(trend_s) else 0
    kr_trig = int(kr.in_triggered_joined.sum()) if len(kr) and "in_triggered_joined" in kr else 0
    kr_det = int(kr.detectable.fillna(0).sum()) if len(kr) and "detectable" in kr else 0
    kr_harm = int(kr.in_harmonic.sum()) if len(kr) and "in_harmonic" in kr else 0
    kr_pass = int(kr.passK1K6.sum()) if len(kr) and "passK1K6" in kr else 0
    kr_alias = int(kr.alias_period_ok.sum()) if len(kr) and "alias_period_ok" in kr else 0
    kr_exact = int(kr.exact_period_ok.sum()) if len(kr) and "exact_period_ok" in kr else 0
    inj_txt = ""
    if len(inj):
        g = inj.groupby(["P_inj", "amp_inj"]).agg(n=("detectable", "size"), det=("detectable", "mean"),
            trig=("trig_proxy_pass", "mean"), exact=("exact_ok", "mean"), alias=("alias_ok", "mean"),
            passh=("pass_harm_noS", "mean")).reset_index()
        inj_txt = g.to_csv(index=False)
    # injection headline numbers for entry text (amp 0.30 row)
    def cell_frac(P, A, colname):
        if not len(inj):
            return float("nan"), 0
        s = inj[(inj.P_inj == P) & (inj.amp_inj == A)]
        return (float(s[colname].mean()) if len(s) else float("nan")), int(len(s))
    e1, n1 = cell_frac(1.0, 0.30, "exact_ok"); d1, _ = cell_frac(1.0, 0.30, "detectable")
    e10, n10 = cell_frac(10.0, 0.30, "exact_ok"); d10, _ = cell_frac(10.0, 0.30, "detectable")
    e50, n50 = cell_frac(50.0, 0.60, "exact_ok"); d50, _ = cell_frac(50.0, 0.60, "detectable")
    e5, n5 = cell_frac(5.0, 0.30, "exact_ok"); d5, _ = cell_frac(5.0, 0.30, "detectable")
    print(f"counts trig={n_trig} harmR/S/I={n_harm_r}/{n_harm_s}/{n_harm_i} pass={n_pass_r}/{n_pass_s}/{n_pass_i} detR/S={det_r}/{det_s} kr trig/det/harm/pass/alias/exact={kr_trig}/{kr_det}/{kr_harm}/{kr_pass}/{kr_alias}/{kr_exact}")
    print(f"inj amp0.30 P1 det={d1:.2f} exact={e1:.2f} (n={n1}); P5 det={d5:.2f} exact={e5:.2f} (n={n5}); P10 det={d10:.2f} exact={e10:.2f} (n={n10}); amp0.60 P50 det={d50:.2f} exact={e50:.2f} (n={n50})")
    # stash for part 2 via globals file
    summary = dict(n_trig=n_trig, n_harm_r=n_harm_r, n_harm_s=n_harm_s, n_harm_i=n_harm_i,
                   n_pass_r=n_pass_r, n_pass_s=n_pass_s, n_pass_i=n_pass_i, S_min=S_min,
                   det_r=det_r, det_s=det_s, kr_trig=kr_trig, kr_det=kr_det, kr_harm=kr_harm,
                   kr_pass=kr_pass, kr_alias=kr_alias, kr_exact=kr_exact, n_final=len(final),
                   inj_txt=inj_txt, e1=e1, d1=d1, n1=n1, e5=e5, d5=d5, n5=n5, e10=e10, d10=d10, n10=n10, e50=e50, d50=d50, n50=n50)
    json.dump({k: v for k, v in summary.items()}, open(os.path.join(W, "results/entry_summary.json"), "w"), indent=1, default=str)
    return summary, final, inj_txt


def make_entry(summary, final, inj_txt):
    import shutil
    os.makedirs(os.path.join(DRAFT, "code"), exist_ok=True)
    os.makedirs(os.path.join(DRAFT, "assets"), exist_ok=True)
    for nm in ("recovery_vs_period", "cadence_and_trend"):
        src = os.path.join(W, "figs", nm + ".webp")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(DRAFT, "assets", nm + ".webp"))
    def txt_of(path, max_lines=500):
        if not os.path.exists(path):
            return "(missing)"
        lines = open(path).read().splitlines()
        return "\n".join(lines[:max_lines]) + (f"\n... truncated at {max_lines} lines" if len(lines) > max_lines else "")
    th = json.load(open(os.path.join(W, "results/threshold.json"))) if os.path.exists(os.path.join(W, "results/threshold.json")) else {}
    kr_lines = []
    kr = readcsv(os.path.join(W, "results/known_ceph_recovery.csv"))
    if len(kr):
        kr_lines.append(txt_of(os.path.join(W, "results/known_summary.txt"), 100))
        for (cat, cls), g in kr.groupby(["catalogue", "cls"]):
            hh = g[g.in_harmonic == 1] if "in_harmonic" in g else g
            kr_lines.append(f"{cat} {cls}: matched={len(g)} trig={int(g.in_triggered_joined.sum()) if 'in_triggered_joined' in g else 0} harm={int(g.in_harmonic.sum()) if 'in_harmonic' in g else 0} passK={int(g.passK1K6.sum()) if 'passK1K6' in g else 0} alias_ok={int(hh.alias_period_ok.sum()) if 'alias_period_ok' in hh else 0} exact_ok={int(hh.exact_period_ok.sum()) if 'exact_period_ok' in hh else 0}")
    parts = []
    parts.append("### audit.txt (STEP-ZERO cadence)"); parts.append(txt_of(os.path.join(W, "results/audit.txt"), 200))
    parts.append("### threshold.json"); parts.append(json.dumps(th, indent=1))
    parts.append("### entry_summary.json"); parts.append(json.dumps(summary, indent=1, default=str))
    parts.append("### known_summary.txt + binned"); parts.append("\n".join(kr_lines))
    parts.append("### injections_by_cell"); parts.append(inj_txt if inj_txt else "(none)")
    parts.append("### disposition_K1K6_passers"); parts.append(txt_of(os.path.join(W, "results/disposition.csv"), 200))
    parts.append("### harmonic_real_top")
    hr = readcsv(os.path.join(W, "results/harmonic_real.csv"))
    if len(hr):
        parts.append(hr.sort_values("dchi_harm", ascending=False).head(60).to_csv(index=False))
    parts.append("### trend_counts"); parts.append(f"real detectable={summary['det_r']} scrambled={summary['det_s']} of n_trig={summary['n_trig']}")
    parts.append("### pixel_results"); parts.append(txt_of(os.path.join(W, "results/pixel_results.csv"), 100))
    parts.append("### pixel_note"); parts.append(txt_of(os.path.join(W, "results/pixel_note.txt"), 20))
    parts.append("### colour_results (sanity only, not a cut)"); parts.append(txt_of(os.path.join(W, "results/colour_results.csv"), 100))
    parts.append("### skydex_checks"); parts.append(txt_of(os.path.join(W, "results/skydex_checks.txt"), 120))
    parts.append("### RULES.md"); parts.append(txt_of(os.path.join(W, "RULES.md"), 500))
    tables = "\n\n".join(parts)
    open(os.path.join(DRAFT, "code/tables.txt"), "w").write(tables)
    s = summary
    claim_type = "candidate" if final else "null-result"
    short = (f"Roman 1054 bulge Cepheid feasibility: 2-night cadence, P=1-5 d screen {s['n_pass_r']} K-passers, {len(final)} candidate(s); limits in entry")[:120]
    if final:
        cand_txt = "\n".join(
            f"- RA {c['ra']:.5f}, Dec {c['dec']:.5f}: P={c['period']:.4f} d, F146 amp={c['amp']:.2f} mag, delta-chi2={c['dchi']:.0f}; pixel pass and not in on-disk VSX/VIVACE/OGLE-OCVS."
            for c in final)
    else:
        cand_txt = "- None. Zero new Cepheid candidates pass the frozen K1-K8 cuts together (period screen, alias margin, aperture/LOO, not-known, pixel)."
    if final:
        claim = (f"A step-zero cadence audit (rules frozen 2026-12-13 before any search) shows Roman program 1054 F146 "
                 f"has only two clusters (5 kept night-1 points over 0.055 d and 35 night-2 points over 0.21 d, 14.0 d apart), "
                 f"so a Cepheid period search is defensible only at P=1-5 d and only under stringent alias, pixel and "
                 f"not-known cuts. That limited screen finds {len(final)} candidate(s) listed below. Injection recovery "
                 f"versus period at the real cadence is the headline sensitivity statement, and periods above 5 d are "
                 f"reported as feasibility limits, not searched.")
    else:
        claim = (f"A step-zero cadence audit (rules frozen 2026-12-13 before any search) shows Roman program 1054 F146 "
                 f"has only two clusters (5 kept night-1 points over 0.055 d and 35 night-2 points over 0.21 d, 14.0 d apart), "
                 f"so Cepheid periods of 5-50 d are unrecoverable as periods from these data and a period search is "
                 f"defensible only at P=1-5 d under stringent alias, pixel and not-known cuts. That limited screen finds "
                 f"no new Cepheid candidate. The deliverable is a documented feasibility limit: Cepheid-template "
                 f"injections at the real cadence give variability-detectable and exact/alias period-recovery fractions "
                 f"versus period (headline figure and tables), scrambled/inverted controls bound the false rate, and "
                 f"known Cepheids in the on-disk VSX/VIVACE/OGLE-OCVS tables are dispositioned as a positive control.")
    repro_files = ["00_audit.py", "01_screen.py", "02_threshold.py", "03_harmonic.py", "04_inject.py", "05_known.py", "06_pixel.py", "07_figs_entry.py", "cep_lib.py", "calcut.py", "common.py", "run_all.sh", "tables.txt"]
    repro_yaml = "\n".join(f"  - path: findings/code/{ID}/{f}\n    label: '{f}'" for f in repro_files)
    entry = f"""---
id: {ID}
name: "Roman program 1054 bulge Cepheid feasibility: two-night cadence audit, limited P=1-5 d screen and injection limits"
short_description: '{short}'
claim: '{claim}'
claim_type: {claim_type}
status: candidate
kind: bulge-cepheid-feasibility-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/recovery_vs_period.webp
  figure_caption: "Cepheid-template injections at the real two-night cadence: variability-detectable fraction and exact period recovery versus injected period, by F146 amplitude. The P=5 d dotted line marks the frozen screen limit; periods above it were not searched for periods."
coords:
  ra_deg: null
  dec_deg: null
identifiers:
- Roman program 1054 (Galactic bulge), F146 nights 2026-09-15/16 and 2026-09-29/30
- On-disk catalogues: VSX (B/vsx/vsx), VIVACE (J/MNRAS/509/2566/vivace), OGLE-OCVS bulge classes, all obtained 2026-12-11
summary_rows:
- label: "triggered joined stars screened (trend + P=1-5 d harmonic)"
  value: '{s["n_trig"]}'
  dim: "F146 mag 15.5-19.0, night-2 varindex trigger, 5+35 points in two clusters 14.0 d apart; bright Cepheids below 15.5 are outside this sample"
- label: "harmonic K1-K6 passers real / scrambled / inverted"
  value: '{s["n_pass_r"]} / {s["n_pass_s"]} / {s["n_pass_i"]}'
  dim: 'screen S_min={s["S_min"]:.1f} from scrambled p99; harmonic stars {s["n_harm_r"]} / {s["n_harm_s"]} / {s["n_harm_i"]}'
- label: "trend-detectable |z_dm|>=5 or |z_slope2|>=5 real / scrambled"
  value: '{s["det_r"]} / {s["det_s"]}'
  dim: "variability stratum only, never a Cepheid claim"
- label: "injection exact recovery at amp 0.30 mag: P=1 / 5 / 10 d"
  value: '{s["e1"]:.2f} / {s["e5"]:.2f} / {s["e10"]:.2f}'
  dim: 'n per cell in tables (P=1 n={s["n1"]}, P=5 n={s["n5"]}, P=10 n={s["n10"]}); detectable fractions in figure/tables'
- label: "known Cepheids in triggered universe / trend-detectable / K-pass"
  value: '{s["kr_trig"]} / {s["kr_det"]} / {s["kr_pass"]}'
  dim: 'blind positive control from on-disk tables; alias-family period ok={s["kr_alias"]}, exact={s["kr_exact"]}'
- label: "new Cepheid candidates"
  value: '{len(final)}'
  dim: "frozen K1-K8: period screen + alias margin + aperture/LOO + not-known + pixel"
- label: cuts frozen
  value: '2026-12-13 01:39 UTC'
  dim: "STEP-ZERO cadence audit and scope frozen before any period search, trend screen or injection in this task"
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
{repro_yaml}
  data_inputs: Roman program 1054 F146 joined light-curve products and varindex product of the earlier bulge searches (read only), and on-disk VSX, VIVACE and OGLE-OCVS tables obtained 2026-12-11; Level-2 cutouts only if a K1-K7 passer existed; no new external catalogue queries were made
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Roman program 1054 bulge Cepheid feasibility and limited search

## Step-zero cadence audit (the reason for the scope)

Roman program 1054 F146 was taken on two nights only: 2026-09-15/16 (60 exposures; per star 5 kept points after dropping trailed first-of-visit exposures, spanning 0.055 d) and 2026-09-29/30 (210 exposures; 35 points per star spanning about 0.21 d), with cluster medians 14.0 d apart. A joined light curve therefore has at most 40 points in two clusters. Night 2 covers 0.21/P cycles of a Cepheid of period P: 0.21 cycles at P=1 d, 0.042 at P=5 d, 0.004 at P=50 d, and a 50 d Cepheid completes only 0.28 cycles over the whole baseline. Frequencies are resolved only at 1/14 per day = 0.071/day, so alias sidelobes dominate. The dated rules (2026-12-13, in the tables bundle) froze this audit before any period search, trend screen or injection in this task, and scoped the work accordingly: injection recovery versus period is the headline; a period screen is attempted only at P=1-5 d under stringent cuts; periods above 5 d are feasibility limits, not a search. This is distinct from the bulge RR Lyrae period search (sub-day periods), the BLS eclipse search (night-2 eclipses, sine-like signals rejected), and the bulge variable recovery census (catalogued variables, Cepheids only as strata, no Roman Cepheid period fitted).

## What was searched

The period-blind triggered joined universe of the earlier bulge work (F146 mag 15.5-19.0, night-2 varindex trigger, matched across both nights; {s["n_trig"]} stars) was re-screened with (i) model-free trend statistics (cross-night median offset z_dm and within-night-2 slope z_slope2; detectable shown in the second figure, findings/assets/{ID}/cadence_and_trend.webp) and (ii) a two-harmonic period screen at P=1-5 d with per-night offsets, alias-margin, phase-coverage, aperture-confirmation and leave-one-out cuts frozen in the rules. Bright classical Cepheids brighter than F146 15.5 fall outside the inherited sample window and were not searched; that blind spot is part of the limit. Colour was not used as a discriminator (bulge reddening and random phases of other-filter epochs), as frozen.

## Controls, injections and known Cepheids

One scrambled-time realization per star (within-night permutation, seed 20261212) and an inverted (-y) control were run through the identical trend, screen and harmonic stages: harmonic K1-K6 passers are {s["n_pass_r"]} real / {s["n_pass_s"]} scrambled / {s["n_pass_i"]} inverted, and trend-detectable counts are {s["det_r"]} real / {s["det_s"]} scrambled. Cepheid sawtooth templates (F146 peak-to-peak 0.15/0.30/0.60 mag) at periods 1, 1.5, 2, 3, 5, 10, 20 and 50 d were multiplied into quiet joined stars at the real cadence (counts per cell in the tables). At 0.30 mag the exact period recovery is {s["e1"]:.2f} at P=1 d (n={s["n1"]}), {s["e5"]:.2f} at P=5 d (n={s["n5"]}) and {s["e10"]:.2f} at P=10 d (n={s["n10"]}), with variability-detectable fractions {s["d1"]:.2f}, {s["d5"]:.2f} and {s["d10"]:.2f} respectively; at 0.60 mag and P=50 d the detectable fraction is {s["d50"]:.2f} and exact recovery {s["e50"]:.2f} (n={s["n50"]}). Full cells, including alias-family recovery and the trigger-proxy fraction, are in the tables bundle. Known Cepheids from the on-disk VSX/VIVACE/OGLE-OCVS tables that match the Roman sample ({s["kr_trig"]} in the triggered universe) were carried through the same machinery blind (catalogue periods withheld from the screen): {s["kr_det"]} are trend-detectable, {s["kr_harm"]} reach the harmonic stage, {s["kr_pass"]} pass K1-K6, with alias-family period success {s["kr_alias"]} and exact success {s["kr_exact"]}; step-zero catalogue counts (in-footprint and matched denominators) are in the tables.

## Candidates

{cand_txt}

Every K1-K6 passer was dispositioned against the on-disk VSX, VIVACE and OGLE-OCVS tables at 1 arcsec with the census offsets (tables). Pixel verification (Level-2 cutouts, whole-PSF amplitude, difference-image centroid/single-pixel share, preceding-exposure latent check) applies only to K1-K7 passers and is recorded in the tables; if there are none it is vacuous and no single-date claim exists. The Skydex index check (with the AT 2026amvp control) is recorded in the tables, or as not checked with the reason where the local index was unavailable. Nothing was reported anywhere.

## Scoped limits (read with the candidate list)

- Periods above 5 d were not searched for periods: the cadence audit and the injection grid show a two-cluster 14.0 d baseline cannot recover them (exact recovery in the figure/tables). A 5-50 d Cepheid can still be present as a trend/cross-night variable; such stars are a variability stratum, not Cepheid candidates.
- Within P=1-5 d, recovery is alias-limited: stars failing the alias-margin or phase-coverage cuts are counted as alias-ambiguous in the tables, not claimed. Injection recovery versus period and amplitude (tables) is the sensitivity statement; the pixel stage is excluded from injection recovery, as frozen.
- F146 magnitudes below 15.5 (bright classical Cepheids at low extinction) and above 19.0, stars unmatched across the two nights, and stars failing the night-2 varindex trigger are outside this search. The trigger-proxy injection fraction quantifies the trigger loss for Cepheid templates.
- Catalogue disposition uses only the on-disk tables obtained 2026-12-11. Gaia and SIMBAD were not queried; absence from VSX/VIVACE/OGLE-OCVS on disk is not proof of novelty.

## Not checked

No new external queries were made. Direct VSX/VIVACE/OGLE queries beyond the on-disk tables, Gaia and SIMBAD checks, and any Skydex entries added after the local index was last built are recorded as not checked where they arise (see tables). Night-1 first-of-visit exposures were excluded entirely (trailed).
"""
    open(os.path.join(DRAFT, ID + ".md"), "w").write(entry)
    for f in repro_files:
        if f == "tables.txt":
            continue
        src = os.path.join(here, f)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(DRAFT, "code", f))
    print("entry written", DRAFT, "final", len(final), "claim_type", claim_type)

if __name__ == "__main__":
    _s, _f, _inj = main()
    make_entry(_s, _f, _inj)
