import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Generate the measurement entry + bundled tables from result files. No hand-typed result numbers."""
import json
import numpy as np, pandas as pd

W = "work/muse_lmcnonlin"
ID = "roman-lmc-1018-1006-unsaturated-nonlinearity-curvature"
SKY = f"skydex/muse_lmcnonlin/{ID}"
os.makedirs(SKY, exist_ok=True)
R = json.load(open(f"{W}/results.json"))
PL = json.load(open(f"{W}/planted.json"))
PX = json.load(open(f"{W}/pixel_summary.json")) if os.path.exists(f"{W}/pixel_summary.json") else {"n": 0, "n_pixel_pass": 0, "n_errors": 0}
bpf = pd.read_csv(f"{W}/bins_progfilt.csv")
g1018 = bpf[(bpf.prog.astype(str) == "1018")].sort_values("bin_ctr")
bright = g1018[g1018.n > 0].iloc[0] if (g1018.n > 0).any() else None
ks = R["k_progfilt"]
kmin = min(ks, key=lambda r: r["k"]); kmax = max(ks, key=lambda r: r["k"])
c2b_strata = {k: v for k, v in R["C2b"].items() if not k.startswith("_")}
exc_all = all(v["exceedance"] == 0 for v in c2b_strata.values())
n_blocked = sum(1 for v in R["C3"].values() if v["attribution_blocked"])
def q(s): return "'" + str(s).replace("'", "''") + "'"
def f3(v): return f"{v:+.4f}" if np.isfinite(v) else "nan"

short = (f"LMC 1018/1006 unsaturated curvature vs Gaia: pooled k range {kmin['k']:+.4f}..{kmax['k']:+.4f} "
         f"({R['n_headline']} headline units)")[:120]
figs = ["fig1_pooled_bins.png", "fig2_k_groupdet.png", "fig3_colour_split.png",
        "fig4_epoch_split.png", "fig5_calibration.png", "fig6_pixel_peak.png"]
fig_labels = {
 "fig1_pooled_bins.png": "Pooled median differential logR by predicted-mag bin per program/filter (19-20 bin is the reference).",
 "fig2_k_groupdet.png": "Flux-slope k per group (program x filter x epoch) by detector.",
 "fig3_colour_split.png": "Colour-split slopes (control C3): blue vs red halves per program/filter.",
 "fig4_epoch_split.png": "Epoch split (control C4): 1018 E1 vs E2 bin medians and k per group.",
 "fig5_calibration.png": "Wide-transform residuals vs Gaia G and colour for the two largest strata (subsample).",
 "fig6_pixel_peak.png": "Pixel second way: L2 peak pixel vs catalogue mag for the bright 1018 F146 E2 subset."}
code_files = ["run_all.sh", "RULES.md", "00_audit.py", "01_build.py", "02_fetch_slim.py", "03_scan.py",
              "04_fit.py", "05_analyze.py", "06_planted.py", "07_pixels.py", "08_figs.py", "09_entry.py",
              "gated_run.py", "calio.py", "common_fit.py", "tables.txt"]
A = f"findings/assets/{ID}"; C = f"findings/code/{ID}"
claim = (
 f"Frozen dated rules (2026-12-14; Amendments A1-A3, dated in the attached RULES.md, cover the isolation-threshold, matching and pixel-subset mechanics stated there) defined "
 f"unsaturated units in Roman LMC programs 1018 (F146, epochs E1/E2) and 1006 (8 filters, segments 1/2): "
 f"parentS Roman sources matched to Gaia DR4 within 0.3 arcsec propagated (eligible count in tables), scanned "
 f"in a frozen 40-exposure subset (720 detector catalogues, wide slim fetch mag 12-24), units = source x "
 f"program x filter x epoch x detector with no saturated-pixel flag (sat_frac=0). Gaia prediction per "
 f"(program,filter) uses a wide unsaturated transform mag = a + b*(G-17) + c*(bp_rp-1) + d*(bp_rp-1)^2 "
 f"(3-sigma clipped; coefficients in tables; wide fit adopted pre-emptively for the truncation failure "
 f"documented in the Kepler-tile sibling). Headline units: {R['n_headline']} of {R['n_units_total']} units "
 f"({R['n_sat_excluded']} saturated-flagged units excluded and counted). Differential logR is relative to "
 f"each stratum's predicted-mag 19-20 bin. For 1018 F146 pooled, the brightest populated bin "
 f"({bright['bin_lo']:.0f}-{bright['bin_hi']:.0f}) has dlogR {bright['dlogR']:+.4f} dex (n={int(bright['n'])}). "
 f"Per-(program,filter) flux-slope k (logR = alpha - k*x, x=1 at pred mag 19.5) ranges {kmin['k']:+.5f} "
 f"({kmin['prog']} {kmin['filt']}) to {kmax['k']:+.5f} ({kmax['prog']} {kmax['filt']}); full per-detector, "
 f"per-group and per-epoch tables attached. Planted validation: {'PASS' if PL['pass'] else 'FAIL'} "
 f"(increment {PL['increment']:+.5f} for injected 0.005 on the seeded 60,000-unit subsample). LogR-permutation "
 f"control C2b (200 reps within group x detector x colour strata): "
 f"{'no stratum scramble reaches the real pooled |k|' if exc_all else 'see attached C2b table for exceedances'}. "
 f"Colour-split control C3 blocks a pure detector-nonlinearity attribution in {n_blocked} of "
 f"{len(R['C3'])} (program,filter) strata (blue/red k differ by more than 3 combined sigma there); where "
 f"blocked, the curvature is reported as a flux-dependent catalogue-vs-Gaia residual, not detector "
 f"nonlinearity. Pixel second way (1018 F146 E2 bright subset): {PX['n_pixel_pass']} of {PX['n']} PASS, "
 f"{PX['n_errors']} fetch errors. No new celestial object is claimed; UNKNOWN-OBJECTS headline = 0 "
 f"(all units are matched known Gaia DR4/Roman sources)."
)
lines = []
lines.append("---")
lines.append(f"id: {ID}")
lines.append("name: 'Roman LMC programs 1018 and 1006: unsaturated detector nonlinearity curvature vs Gaia prediction'")
lines.append(f"short_description: {q(short)}")
lines.append(f"claim: {q(claim)}")
lines.append("claim_type: measurement")
lines.append("status: candidate")
lines.append("kind: unsaturated-nonlinearity-curvature-measurement")
lines.append("moving: false")
lines.append("discoverer: '@pmcao, Anna Cao, Alex Cao'")
lines.append("discovered_date: '2026-12-14'")
lines.append("viewer: figure")
lines.append("images:")
lines.append("  cutout: null")
lines.append("  cutout_label: null")
lines.append("  cutouts:")
for fn in figs:
    lines.append(f"  - src: {A}/{fn}")
    lines.append(f"    label: {q(fig_labels[fn])}")
lines.append("  crosshair: false")
lines.append("  fov_arcsec: null")
lines.append("  survey: auto")
lines.append("  blink_surveys: []")
lines.append("  scale_label: null")
lines.append(f"  figure: {A}/fig1_pooled_bins.png")
lines.append(f"  figure_caption: {q(fig_labels['fig1_pooled_bins.png'])}")
lines.append("coords:")
lines.append("  ra_deg: null"); lines.append("  dec_deg: null"); lines.append("  epoch_mjd: null")
lines.append("identifiers:")
lines.append("- Roman WFI program 1018")
lines.append("- Roman WFI program 1006")
lines.append("summary_rows:")
lines.append(f"- label: 'Sample (frozen)'")
lines.append(f"  value: {q(f'Headline units {R['n_headline']} of {R['n_units_total']}; 18 groups (1018 F146 E1/E2; 1006 8 filters x 2 segments); 40 exposures / 720 catalogues')}")
lines.append("  dim: 'Unsaturated only (sat_frac=0); wide slim fetch mag 12-24; tight Gaia match <=0.3 arcsec, isolation nn>=0.6 arcsec (Amendment A1)'")
lines.append("- label: 'Curvature (differential to pred-mag 19-20 bin)'")
lines.append(f"  value: {q(f'1018 F146 brightest populated bin dlogR {bright['dlogR']:+.4f} dex; per-(program,filter) k range {kmin['k']:+.5f}..{kmax['k']:+.5f}')}")
lines.append("  dim: 'Per-detector/per-group/per-epoch tables and figures attached; colour-split caveat in claim'")
lines.append("- label: 'UNKNOWN-OBJECTS'")
lines.append("  value: '0 headline (measurement; no object claimed)'")
lines.append("  dim: 'All units are matched known Gaia DR4 and Roman sources'")
lines.append("credit:")
lines.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia DR4 via the cached ESA TAP LMC cone query of the lmcdr4new sibling (read-only reuse).'")
lines.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
lines.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
lines.append("data:")
lines.append("  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006 (LMC); Gaia DR4")
lines.append("  release: First public Roman commissioning release; Roman L4 slim fetched by HTTP range reads; Gaia DR4 cache reused read-only")
lines.append("reproduce:")
lines.append("  command: 'See run_all.sh in the attached code bundle; it lists every step in order (audit, source build, slim fetch, detector scan, wide transform, bins/slopes with controls, planted validation, pixel subset, figures, entry). Per-exposure slim catalogues and unit tables are rebuilt by the fetch/scan steps and are not attached.'")
lines.append("  files:")
for fn in code_files:
    lines.append(f"  - path: {C}/{fn}")
    lines.append(f"    label: 'attached file {fn}'")
for fn in figs:
    lines.append(f"  - path: {A}/{fn}")
    lines.append(f"    label: 'attached figure {fn}'")
lines.append(f"  - path: findings/{ID}.md")
lines.append("    label: 'this entry'")
lines.append("---")
entry = "\n".join(lines) + "\n"
with open(f"{SKY}/{ID}.md", "w") as fh: fh.write(entry)

# tables bundle
parts = []
def add(name, header=None):
    p = f"{W}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + (header or "") + open(p).read().rstrip() + "\n")
def addjson(name):
    p = f"{W}/{name}"
    if os.path.exists(p): parts.append(f"### {name}\n" + open(p).read().rstrip() + "\n")
for nm in ["cutflow.csv", "units_counts.csv", "calibration.csv", "bins_progfilt.csv", "bins_group.csv",
           "k_progfilt.csv", "k_group.csv", "k_groupdet.csv", "c1_faint_offsets.csv", "c2b_perm.csv",
           "c3_colour_split.csv", "c6_diag.csv", "planted.csv"]:
    add(nm)
addjson("results.json"); addjson("planted.json"); addjson("pixel_summary.json"); addjson("calib.json")
add("audit.txt")
with open(f"{SKY}/tables.txt", "w") as fh: fh.write("\n".join(parts))
print("entry chars:", len(entry), "short_description chars:", len(short))
print("tables bytes:", os.path.getsize(f"{SKY}/tables.txt"))
print("DONE 09_entry")
