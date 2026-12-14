import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import re, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
W = "work/muse_1007pmroman"
os.makedirs(W + "/figs", exist_ok=True)
def readtxt(p):
    try: return open(p).read()
    except Exception: return "(missing %s)" % p
F = pd.read_csv(W + "/pm_all.csv")
pas = pd.read_csv(W + "/passers_gaia.csv")
sig = pd.read_csv(W + "/sigma_model.csv")
s02 = readtxt(W + "/02_summary.txt"); s03 = readtxt(W + "/03_summary.txt")
s04 = readtxt(W + "/04_summary.txt"); s05 = readtxt(W + "/05_summary.txt"); s06 = readtxt(W + "/06_summary.txt")
m = re.search(r"within-1007 pooled ([0-9.]+)", s03); diag1007 = float(m.group(1)) if m else np.nan
# figures
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
lim = np.nanpercentile(np.abs(np.r_[F.pmE.values, F.pmN.values]), 99.5) if len(F) else 2000
lim = float(np.clip(lim, 800, 6000))
if len(pas):
    _hp = pas[pas.headline] if "headline" in pas else pas.iloc[0:0]
    if len(_hp): lim = float(np.clip(max(lim, float(np.nanmax(np.abs(np.r_[_hp.pmE.values, _hp.pmN.values]))) * 1.15), 800, 6000))
axes[0].scatter(F.pmE, F.pmN, s=3, c="0.75", rasterized=True)
h = pas[pas.headline] if "headline" in pas else pas
axes[0].scatter(h.pmE, h.pmN, s=28, c="red", edgecolors="k", linewidths=0.3)
axes[0].set_xlim(-lim, lim); axes[0].set_ylim(-lim, lim); axes[0].axhline(0, color="k", lw=0.6); axes[0].axvline(0, color="k", lw=0.6)
th = np.linspace(0, 2 * np.pi, 200); axes[0].plot(250 * np.cos(th), 250 * np.sin(th), "--", color="blue", lw=0.8)
axes[0].set_xlabel("pmE (mas/yr)"); axes[0].set_ylabel("pmN (mas/yr)"); axes[0].set_title("Roman-only PM plane (red=headline passers, blue circle mu=250)")
axes[1].scatter(F.mu, F.S, s=3, c="0.75", rasterized=True)
axes[1].scatter(h.mu, h.S, s=28, c="red", edgecolors="k", linewidths=0.3)
axes[1].set_xscale("log"); axes[1].set_yscale("log"); axes[1].axhline(6, color="blue", ls="--", lw=0.8); axes[1].axvline(250, color="blue", ls="--", lw=0.8)
axes[1].set_xlabel("mu (mas/yr)"); axes[1].set_ylabel("S"); axes[1].set_title("Significance vs motion (dashed = frozen gates)")
fig.tight_layout(); fig.savefig(W + "/figs/fig_pm_plane.png", dpi=110); plt.close(fig)
fig, ax = plt.subplots(figsize=(7, 4))
sigp = sig[sig.n_e >= 200]
xc = (sigp.bin_lo.values + sigp.bin_hi.values) / 2
ax.errorbar(xc, sigp.sigE.values, fmt="o-", label="sigma E (mas)", ms=4)
ax.errorbar(xc, sigp.sigN.values, fmt="s-", label="sigma N (mas)", ms=4)
if np.isfinite(diag1007):
    ax.axhline(diag1007, color="green", ls=":", lw=1.2, label="within-1007 pooled %.1f mas" % diag1007)
ax.set_xlabel("median F146 (AB)"); ax.set_ylabel("per-detection sigma (mas)"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax.set_title("Repeat-scatter error model (residuals about own epoch-group mean)")
fig.tight_layout(); fig.savefig(W + "/figs/fig_sigma.png", dpi=110); plt.close(fig)
try:
    P = pd.read_parquet(W + "/detections_fit.parquet", columns=["prog", "group", "exp", "fit_use"])
    U = P[P.fit_use]
    tab = U.groupby(["prog", "group"]).size().reset_index(name="dets")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    labels = ["%d %s" % (a, b) for a, b in zip(tab.prog, tab.group)]
    ax.barh(labels, tab.dets.values, color="steelblue")
    for i, v in enumerate(tab.dets.values): ax.text(v, i, " %d" % v, va="center", fontsize=8)
    ax.set_xlabel("fit-use detections"); ax.set_title("Epoch coverage by program and group (F146)")
    fig.tight_layout(); fig.savefig(W + "/figs/fig_epoch_coverage.png", dpi=110); plt.close(fig)
    cov_txt = tab.to_string(index=False)
except Exception as e:
    cov_txt = "coverage figure failed: %r" % e
    fig, ax = plt.subplots(figsize=(6, 2)); ax.text(0.1, 0.5, "epoch coverage unavailable"); fig.savefig(W + "/figs/fig_epoch_coverage.png", dpi=110); plt.close(fig)
print("figs done", flush=True)
# verdicts merge
checks = pd.read_csv(W + "/checks.csv") if os.path.exists(W + "/checks.csv") else pd.DataFrame(columns=["cluster", "simbad_sep", "skydex"])
pix = pd.read_csv(W + "/pixel_log.csv") if os.path.exists(W + "/pixel_log.csv") else pd.DataFrame()
pixpass = {}
if len(pix):
    for cl, gg in pix.groupby("cluster"):
        ok = gg.verdict.values
        pixpass[int(cl)] = "PASS" if all(v == "PASS" for v in ok) and len(ok) >= 1 else ("NOT_CHECKED" if any(v == "FETCH_FAILED" for v in ok) and not any(v == "FAIL" for v in ok) else "FAIL")
chk = {int(r.cluster): r for r in checks.itertuples()} if len(checks) else {}
def final_verdict(r):
    if not r.headline: return "BELOW-HEADLINE-ISO-OR-N"
    if r.gaia_verdict == "CONSISTENT": return "CONSISTENT-KNOWN"
    if r.gaia_verdict == "INCONSISTENT": return "INCONSISTENT-SYSTEMATIC"
    if r.gaia_verdict == "AMBIGUOUS": return "AMBIGUOUS-GAIA"
    if r.gaia_verdict == "NOPM": return "NOPM-UNRESOLVED"
    # ABSENT
    if np.isfinite(r.pm_sep) and r.pm_sep < 2.0: return "KNOWN-PMLIST"
    if np.isfinite(r.kep_sep) and r.kep_sep < 2.0: return "KNOWN-KEPPMROMAN"
    c = chk.get(int(r.cluster))
    if c is not None:
        if np.isfinite(c.simbad_sep) and c.simbad_sep <= 10.0: return "KNOWN-SIMBAD"
        if str(c.skydex).startswith("HIT"): return "KNOWN-SKYDEX"
    pv = pixpass.get(int(r.cluster), "NOT-PIXEL-VETTED-CAP")
    if pv == "FAIL": return "ABSENT-PIXEL-FAIL"
    if pv == "NOT-PIXEL-VETTED-CAP": return "ABSENT-NOT-PIXEL-VETTED-CAP"
    return "UNKNOWN-" + pv
pas["final_verdict"] = pas.apply(final_verdict, axis=1)
pas["pixel"] = pas.cluster.map(lambda c: pixpass.get(int(c), "NOT-PIXEL-VETTED-CAP"))
unk = pas[pas.final_verdict.str.startswith("UNKNOWN")].sort_values("S", ascending=False)
print("unknowns", len(unk), "headline", int(pas.headline.sum()), flush=True)
print(pas.final_verdict.value_counts().to_dict(), flush=True)
# numbers for claim
m4 = re.search(r"shuffle20 \[([0-9, ]+)\] mean ([0-9.]+)", s04)
shuf_counts = [int(x) for x in m4.group(1).split(",")] if m4 else []
shuf_mean = float(m4.group(2)) if m4 else np.nan
real_head = int(pas.headline.sum())
inj = {}
for line in s04.splitlines():
    mm = re.match(r"inj (\S+) (\d+)/(\d+)", line)
    if mm: inj[float(mm.group(1))] = (int(mm.group(2)), int(mm.group(3)))
acc = int((pas.final_verdict == "CONSISTENT-KNOWN").sum())
verdict_counts = pas.gaia_verdict.value_counts().to_dict()
dtmed = float(F.dt_yr.median()) if len(F) else np.nan
excess = len(shuf_counts) > 0 and real_head > max(shuf_counts)
NUNK = len(unk)
ID = "roman-1007-pointings-roman-only-proper-motion-candidates" if NUNK > 0 else "roman-1007-pointings-roman-only-proper-motion-search-limits"
Sdir = "skydex/muse_1007pmroman/" + ID
os.makedirs(Sdir, exist_ok=True)
for fn in ("fig_pm_plane.png", "fig_sigma.png", "fig_epoch_coverage.png"):
    import shutil; shutil.copy(W + "/figs/" + fn, Sdir + "/" + fn)
# tables.txt
def df_txt(df, cols):
    return df[cols].to_string(index=False) if len(df) else "(empty)"
cols_pas = ["cluster", "ra_c", "dec_c", "mag_med", "nE", "nL", "nM", "nn_as", "pmE", "pmN", "mu", "S", "group_mad_max", "mid_zmax", "headline", "gaia_verdict", "dr4_d1", "dr3_d1", "pm_sep", "kep_sep", "final_verdict", "pixel"]
for c in cols_pas:
    if c not in pas.columns: pas[c] = np.nan
tab = []
tab.append("### 00_audit.txt\n" + readtxt(W + "/audit.txt"))
tab.append("### 02_summary.txt\n" + s02)
tab.append("### sigma_model.csv\n" + sig.to_string(index=False))
tab.append("### 03_summary.txt\n" + s03)
tab.append("### 04_summary (epoch shuffles + injections)\n" + s04)
tab.append("### injections.csv summary\n" + readtxt(W + "/injections.csv").split("\n")[0] + "\n" + str(inj))
tab.append("### 05_summary (Gaia verdicts + positive control)\n" + s05)
tab.append("### 06_summary (SIMBAD canary + Skydex + SIMBAD per target)\n" + s06)
tab.append("### pixel_log.csv\n" + (pix.to_string(index=False) if len(pix) else "(no pixel targets)"))
tab.append("### epoch coverage (fit-use detections by program/group)\n" + cov_txt)
tab.append("### all gate passers with verdicts\n" + df_txt(pas.sort_values("S", ascending=False), cols_pas))
tab.append("### UNKNOWN-OBJECTS table\n" + df_txt(unk, cols_pas))
open(Sdir + "/tables.txt", "w").write("\n\n".join(tab) + "\n")
# claim text (double-quoted YAML; no internal double quotes)
if NUNK > 0 and excess:
    claim = ("Roman-only proper motions in the program 1007 pointings (at least one program 1007 F146 detection, "
             "plus overlapping Roman programs 1043 and 1087 F146 epochs; median early-late baseline %.0f days) were measured for %d fitted sources. "
             "%d pass the frozen headline gates (S>=6, mu>=250 mas/yr, isolation and per-epoch counts), above the epoch-shuffle range %s (mean %.1f). "
             "%d Gaia-absent, dedupe-clean pixel-passed sources are listed as unresolved unknown-object candidates, not confirmed movers. Gaia DR4 verdicts for all passers: %s."
             % (dtmed * 365.25, len(F), real_head, ("%d-%d" % (min(shuf_counts), max(shuf_counts))) if shuf_counts else "n/a", shuf_mean, NUNK, verdict_counts))
    ctype = "candidate detection"
elif NUNK > 0:
    claim = ("Roman-only proper motions in the program 1007 pointings (at least one program 1007 F146 detection, "
             "plus overlapping Roman programs 1043 and 1087 F146 epochs; median early-late baseline %.0f days) were measured for %d fitted sources. "
             "%d pass the frozen headline gates (S>=6, mu>=250 mas/yr, isolation and per-epoch counts); epoch shuffles give %s passers (mean %.1f), so no excess over the shuffled null is claimed. "
             "%d Gaia-absent unresolved candidates are listed in the unknown-objects table (most plausibly centroid or mismatch systematics). Gaia DR4 verdicts for all passers: %s."
             % (dtmed * 365.25, len(F), real_head, ("%d-%d" % (min(shuf_counts), max(shuf_counts))) if shuf_counts else "n/a", shuf_mean, NUNK, verdict_counts))
    ctype = "null-result"
else:
    claim = ("Roman-only proper motions in the program 1007 pointings (at least one program 1007 F146 detection, "
             "plus overlapping Roman programs 1043 and 1087 F146 epochs; median early-late baseline %.0f days) were measured for %d fitted sources. "
             "%d pass the frozen headline gates (S>=6, mu>=250 mas/yr, isolation and per-epoch counts); epoch shuffles give %s passers (mean %.1f). "
             "No source survives all frozen gates plus Gaia-absent, dedupe and pixel requirements, so the unknown-objects table is empty and no mover is claimed. Gaia DR4 verdicts for all passers: %s. "
             "Within program 1007 alone the 0.568-day span gives no usable baseline; the measurement uses the overlapping Roman programs as the other epochs."
             % (dtmed * 365.25, len(F), real_head, ("%d-%d" % (min(shuf_counts), max(shuf_counts))) if shuf_counts else "n/a", shuf_mean, verdict_counts))
    ctype = "null-result"
name = "Roman-only proper motions in the 1007 pointings: %d headline passers vs shuffle mean %.1f, %d unknown candidates" % (real_head, shuf_mean if np.isfinite(shuf_mean) else -1, NUNK)
short = "Roman-only PMs in 1007 pointings: %d headline passers vs shuffle mean %.1f; %d Gaia-absent unknowns" % (real_head, shuf_mean if np.isfinite(shuf_mean) else -1, NUNK)
if len(short) > 120: short = short[:117] + "..."
batch_n = max(NUNK, real_head)
batch_line = ("batch_count: %d\n" % batch_n) if batch_n >= 2 else ""
repro_files = [("run_all.sh", "Gated pipeline driver (load gate, nice/ionice, single-threaded)"),
               ("RULES.md", "Frozen rules dated 2026-12-13 with amendments A1-A3"),
               ("HANDOFF.md", "Agent handover with status and final numbers"),
               ("00_audit.py", "Epoch/program audit: keys listing, 1043 wcs times, epoch groups"),
               ("01_fetch.py", "Extract F146 detections: 1087 pm cache, 1007 and 1043 bucket cats (deleted after use)"),
               ("02_build.py", "Clustering, Roman-only frame tie, exposure QC"),
               ("03_pmfit.py", "PM fit, repeat-scatter sigma model, frozen gates"),
               ("04_controls.py", "Epoch-shuffle controls and catalogue-level injections"),
               ("05_gaia.py", "Gaia DR4/DR3 verdicts, pm-list dedupe, positive control"),
               ("06_checks.py", "Skydex index cones and SIMBAD Harvard TAP dispositions"),
               ("07_pixel.py", "L2 F146 pixel stamps (range reads) for capped finalists"),
               ("08_figs_entry.py", "Figures, tables.txt and this entry generator"),
               ("calio.py", "Range-read L2 cal reader (copied from muse_1007varnative, UA changed)")]
asset_files = [("tables.txt", "All counts, sigma model, shuffle/injection summaries, every passer with verdicts, unknown-objects table, pixel log, SIMBAD dispositions"),
               ("fig_pm_plane.png", "PM plane and significance-motion diagram"),
               ("fig_sigma.png", "Repeat-scatter sigma versus magnitude"),
               ("fig_epoch_coverage.png", "Fit-use detections by program and epoch group")]
repro_txt = ""
for fn, lab in repro_files:
    repro_txt += "    - path: findings/code/%s/%s\n      label: \"%s\"\n" % (ID, fn, lab)
for fn, lab in asset_files:
    repro_txt += "    - path: findings/assets/%s/%s\n      label: \"%s\"\n" % (ID, fn, lab)
unk_table_md = "(empty - no source passes every frozen gate plus Gaia-absent, dedupe and pixel requirements)"
if NUNK:
    rows_md = []
    for r in unk.itertuples():
        c = chk.get(int(r.cluster))
        sim = ("NOT CHECKED" if c is None else (("no object within 30as" if not np.isfinite(c.simbad_sep) else "%s %s sep %.1fas" % (c.simbad_main, c.simbad_type, c.simbad_sep))))
        rows_md.append("| %d | %.6f | %.6f | %.2f | %.0f | %.0f | %.0f | %.1f | %d/%d | %.1f (DR4 %.1f, DR3 %.1f) | %s | %s |" %
                       (r.cluster, r.ra_c, r.dec_c, r.mag_med, r.pmE, r.pmN, r.mu, r.S, r.nE, r.nL, r.pm_sep, r.dr4_d1, r.dr3_d1, sim, r.pixel))
    unk_table_md = "| cluster | RA | Dec | F146 | pmE | pmN | mu | S | nE/nL | pm-list sep as (DR4, DR3 dist as) | SIMBAD | pixel |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n" + "\n".join(rows_md)
entry = """---
id: %s
name: "%s"
%sclaim: "%s"
claim_type: %s
status: candidate
kind: roman-only-proper-motion-search
moving: false
short_description: "%s"
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1007 (17-pointing mosaic, 2026-11-14/15), 1043 (long stare, 2026-09-20 to 2026-12-06) and 1087 (Kepler tile, 2026-10-09/10 and 2026-11-03), public L4 F146 catalogues; Gaia DR4 and DR3 caches used only for cross-check verdicts, positive control and dedupe"
reproduce:
  command: "sh findings/code/%s/run_all.sh"
  files:
%s  data_inputs: "Program 1007, 1043 and 1087 public L4 F146 catalogues (bucket and pm cache read-only); Gaia DR4 cone cache and DR3 merged cache read-only for verdicts; L2 F146 range-read stamps for pixel checks. Frozen RULES dated 2026-12-13 with amendments A1-A3 (A3 is a positive-control refinement, gates unchanged)."
discovered_date: "2026-12-13"
viewer: figure
images:
  cutouts:
    - src: findings/assets/%s/fig_pm_plane.png
      caption: "Roman-only proper-motion plane and significance-motion diagram for all fitted sources (grey) and frozen-gate headline passers (red)."
    - src: findings/assets/%s/fig_sigma.png
      caption: "Repeat-scatter per-detection sigma versus F146 magnitude, with the within-1007-night pooled scatter as a dotted diagnostic."
    - src: findings/assets/%s/fig_epoch_coverage.png
      caption: "Fit-use F146 detections by program (1007, 1043, 1087) and epoch group (EARLY, MID, LATE)."
  figure: findings/assets/%s/fig_pm_plane.png
  figure_caption: "Roman-only PM plane (left) and S versus mu (right): headline passers against the fitted bulk, with frozen gate lines."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1007, 1043 and 1087 (F146)
- Gaia DR4 and DR3 caches, cross-check only
- pm Kepler list and muse_keppmroman passers (dedupe)
summary_rows:
- label: headline result
  value: "%d headline passers; %d unknown-object candidates (see table)"
  dim: "Epoch shuffles: %s passers, mean %.1f. Gaia verdict counts in claim."
- label: samples
  value: "%d fitted sources with at least one 1007 detection and both epoch groups; median baseline %.1f days"
  dim: "Per-detection sigma from repeat scatter is in tables.txt (sigma_model); within-1007 alone (0.568 d) is unusable and is reported, not fitted."
- label: controls
  value: "Injections recover %s"
  dim: "Positive control and SIMBAD/Skydex/pixel dispositions per passer are in tables.txt."
---
# Roman-only proper motions in the 1007 pointings

## Evidence

Frozen rules (RULES.md, 2026-12-13; amendments A1-A2 mechanics recorded before the pixel stage, A3 a later positive-control refinement with gates unchanged) define the footprint by detection: a fitted source must have at least one program 1007 F146 detection, at least one EARLY detection (MJD < 61340: programs 1043 and 1087, September-October 2026) and at least one LATE detection (MJD >= 61358: program 1007 on 2026-11-14/15 plus program 1043 to 2026-12-06). Program 1007 alone spans 0.568 days, which gives no usable proper-motion baseline; that scoped fact is the starting audit result, and the measurement is Roman-only in the wider sense that every epoch is a Roman F146 catalogue (Gaia enters only as verdicts, positive control and dedupe). Detections are cut at S/N>=10, F146<=21.5, sharpness 0.3-1.3, not extended, with no image-flags cut. Sources are clustered at 0.5 arcsec, tied across exposures by per-detector median frame offsets computed from Roman detections alone, and exposures with residual MAD above 40 mas are dropped by the frozen QC. The estimator is (mean late position - mean early position)/dt; errors come from repeat scatter about own-epoch-group means in 0.5-mag bins (tables.txt, sigma_model). This is disjoint from the pm Kepler batch (PS1 2012 to Roman 2026 baseline) and from diff1007 (1043 pixel-difference transients; 1007 not searched there); overlaps with the pm list and with muse_keppmroman passers are recorded per passer.

## Measured

%d fitted sources; %d pass the frozen headline gates (S>=6, mu>=250 mas/yr, isolation at least 2 arcsec, at least 2 detections per epoch group, group scatter at most 60 mas). Epoch-label shuffles (20 per source, labels permuted preserving per-group counts, frame corrections not recomputed) give %s passers, mean %.1f. Catalogue-level injections through the same estimator and gates: %s. The frozen Gaia DR4 positive control (mu>=300 mas/yr) matched no source because the cone cache contains none in this box (maximum 290 mas/yr); a supplementary mu>=150 mas/yr control (Amendment A3) matched one eligible source and agrees within 17 mas/yr per axis (positive_control150.csv in the work tables). Gaia DR4 verdicts for every passer, pm-list and keppmroman dedupe separations, SIMBAD dispositions (Harvard TAP, must-return canary in tables.txt; NOT CHECKED where a query failed) and L2 pixel stamps for capped finalists are per object in tables.txt. Pixel PASS means a real point source in both epochs; at these displacements a stamp cannot confirm motion, and that limitation is stated wherever a pixel result is quoted.

## Headline unknown-objects table

Gaia-absent (DR4, with DR3 distance recorded) headline passers outside the pm list and keppmroman passers, with SIMBAD and pixel dispositions. These are unresolved candidates, not discoveries, unless the shuffle counts above show a real excess.

%s

## What was checked and what was not

Checked: epoch shuffles (20), injections, Gaia DR4 and DR3 verdicts for every gate passer (propagated matches), positive control, pm-list and keppmroman dedupe, Skydex index cones and SIMBAD cones for the capped finalist set (per-object outcomes in tables.txt), and L2 F146 pixel stamps for capped finalists. Not checked or limited: program 1007 alone has no usable baseline (0.568 days, measured and reported); MID-date program 1043 catalogues were not fetched and no MID detections survive in the fitted footprint (no program 1087 November-03 detections fall inside it after cuts), so the recorded MID diagnostic is empty; motions large enough to split 0.5-arcsec clusters over the full baseline are blind by construction; 1+1-detection sources are fitted but never headline; frame corrections are not recomputed under shuffles; NED was not checked; SIMBAD queries that failed are recorded NOT CHECKED, never as absence. The latent (persistence) predecessor test is not applicable as a single-visit test here because every fitted source has detections on at least two dates in at least two programs by construction; stamps were inspected for broad latent footprints instead. Full per-object tables are in the attached tables file.
""" % (ID, name, batch_line, claim, ctype, short, ID, repro_txt, ID, ID, ID, ID, real_head, NUNK, ("%d-%d" % (min(shuf_counts), max(shuf_counts))) if shuf_counts else "n/a", shuf_mean, len(F), dtmed * 365.25, str(inj), len(F), real_head, ("%d-%d" % (min(shuf_counts), max(shuf_counts))) if shuf_counts else "n/a", shuf_mean, str(inj), unk_table_md)
open(Sdir + "/" + ID + ".md", "w").write(entry)
pas.to_csv(W + "/passers_final.csv", index=False)
print("ENTRY DONE id", ID, "unknowns", NUNK, flush=True)
