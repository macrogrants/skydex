#!/usr/bin/env python
"""Build Skydex draft entry (candidate if UNKNOWN>=1 else limits) from results. No thresholds here."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, glob, shutil
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "work", "muse_m13flare", "results")
FIG = os.path.join(ROOT, "work", "muse_m13flare", "figs")
SKY = os.path.join(ROOT, "skydex", "muse_m13flare")
CODE = os.path.join(ROOT, "code", "muse_m13flare")

def q(s):
    return "'" + str(s).replace("'", "''") + "'"

def shrink(path, maxb=150000):
    try:
        from PIL import Image
        if os.path.getsize(path) <= maxb:
            return
        im = Image.open(path).convert("RGB")
        for scale in (0.8, 0.65, 0.5, 0.4):
            im2 = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))))
            im2.save(path, optimize=True)
            if os.path.getsize(path) <= maxb:
                break
    except Exception as e:
        print("shrink fail", path, e, flush=True)

def main():
    agg = json.load(open(os.path.join(RES, "aggregate.json")))
    tot = agg["tot"]; A = agg["agg"]
    unk = pd.read_csv(os.path.join(RES, "unknown.csv")) if os.path.exists(os.path.join(RES, "unknown.csv")) else pd.DataFrame()
    n_unk = int(len(unk))
    pix = pd.read_csv(os.path.join(RES, "pixel_check.csv")) if os.path.exists(os.path.join(RES, "pixel_check.csv")) else pd.DataFrame()
    disp = pd.read_csv(os.path.join(RES, "dispositions.csv")) if os.path.exists(os.path.join(RES, "dispositions.csv")) else pd.DataFrame()
    eff = pd.read_csv(os.path.join(RES, "injection_efficiency.csv")) if os.path.exists(os.path.join(RES, "injection_efficiency.csv")) else pd.DataFrame()
    n_pixpass = int(pix.pixel_pass.sum()) if len(pix) and "pixel_pass" in pix else 0
    ID = "roman-m13-short-flare-candidates" if n_unk >= 1 else "roman-m13-short-flare-search-limits"
    S = os.path.join(SKY, ID); Cdir = os.path.join(S, "code")
    os.makedirs(Cdir, exist_ok=True)
    code_files = ["00_gated_run.py", "01_screen.py", "02_inject.py", "03_pixel_latent.py", "04_catalogues.py", "05_summary.py", "06_make_entry.py", "run_all.sh"]
    for f in code_files:
        shutil.copy(os.path.join(CODE, f), os.path.join(Cdir, f))
    shutil.copy(os.path.join(ROOT, "work", "muse_m13flare", "RULES.md"), os.path.join(Cdir, "RULES.md"))
    parts = []
    def addtab(name, df):
        parts.append("### " + name + "\n" + (df.to_string(index=False) if df is not None and len(df) else "(empty)\n"))
    parts.append("### aggregate\n" + json.dumps(agg, indent=1, sort_keys=True) + "\n")
    addtab("injection_efficiency.csv", eff)
    addtab("pixel_check.csv", pix)
    addtab("dispositions.csv", disp)
    addtab("unknown.csv (HEADLINE UNKNOWN-OBJECTS)", unk)
    try:
        parts.append("### summary.txt\n" + open(os.path.join(RES, "summary.txt")).read())
    except Exception:
        pass
    for extra in ("simbad_canary.txt", "gaia_canary.txt", "pixel_summary.json", "disposition_counts.json"):
        p = os.path.join(RES, extra)
        if os.path.exists(p):
            parts.append("### " + extra + "\n" + open(p).read() + "\n")
    open(os.path.join(Cdir, "tables.txt"), "w").write("\n".join(parts) + "\n")
    fig_files = {}
    for src, dst in [("counts.png", "counts.png"), ("efficiency.png", "efficiency.png")]:
        p = os.path.join(FIG, src)
        if os.path.exists(p):
            shrink(p); shutil.copy(p, os.path.join(S, dst)); fig_files[src] = dst
    stamp_srcs = []
    if len(pix):
        # stamps for unknowns first, else first two vetted as failure examples
        chosen = []
        if n_unk >= 1 and len(unk):
            for _, r in unk.iterrows():
                m = pix[(pix.sid == int(r.sid)) & (pix.det == r.det) & (pix.date == int(r.date))]
                if len(m):
                    jj = int(m.j.iloc[0])
                    g = sorted(glob.glob(os.path.join(FIG, "stamp_sid%d_%s_d%d_j%d.png" % (int(r.sid), r.det, int(r.date), jj))))
                    if g:
                        chosen.append(g[0])
            stamp_srcs = chosen
        else:
            stamp_srcs = sorted(glob.glob(os.path.join(FIG, "stamp_*.png")))[:2]
    stamps = []
    for p in stamp_srcs:
        shrink(p); b = os.path.basename(p); shutil.copy(p, os.path.join(S, b)); stamps.append(b)
    counts_str = ("real screen/after-simultaneity/stageB %s/%s/%s (L1 %s, L2 %s); inverted %s/%s/%s; scrambled %s/%s/%s" % (
        A.get("real/screen"), A.get("real/after_simult"), A.get("real/stageB"), A.get("real/stageB_L1"), A.get("real/stageB_L2"),
        A.get("inv/screen"), A.get("inv/after_simult"), A.get("inv/stageB"),
        A.get("scr/screen"), A.get("scr/after_simult"), A.get("scr/stageB")))
    eff_str = ""
    if len(eff):
        eff_str = "; ".join("A=%g th=%g recB=%.2f (L1 %.2f, L2 %.2f, run>=3 %.2f)" % (r.A, r.th_cad, r.recB, r.recB_L1, r.recB_L2, r.frac_run3plus) for r in eff.itertuples())
    sh = tot["star_hours"]; ul = agg.get("ul95_events", 3.0); raw_ul = (ul / sh) if sh else float("nan")
    if n_unk >= 1:
        claim_type = "new discovery"; kind = "stellar-flare-candidates"
        short = "M13 F146 1-2 exposure flare slice: %d UNKNOWN candidate(s) pass screen, pixel PSF-growth and latent tests" % n_unk
        batch = ("batch_count: %d\n" % n_unk) if n_unk >= 2 else ""
        unk_lines = []
        for _, r in unk.iterrows():
            unk_lines.append("sid %d RA %.6f Dec %.6f %s date %d L=%d Gaia %s SIMBAD %s" % (int(r.sid), float(r.ra), float(r.dec), r.det, int(r.date), int(r.run_len), r.gaia, r.simbad))
        unk_text = "; ".join(unk_lines)
        claim = ("A frozen search (RULES frozen 2026-12-13 before screening) for maximal one- and two-exposure brightenings "
                 "(run at 2.5 sigma of length exactly 1 or 2; L=1 needs z>=10 and r>=0.06, L=2 needs min z>=5, max z>=8, max r>=0.04; "
                 "per-exposure systematics floors sexp<=1.5 and magnitude-binned sigma-floor z>=4-5; simultaneity and aperture second-way cuts) "
                 "was applied with PR636-identical detrending to M13 program 1055 F146 series (720 exposures 2026-10-02 plus 728 exposures "
                 "2026-11-04/05, 36 detector-date sets, %d quality star-set curves, %.3e star-hours). This slice is disjoint from "
                 "PR636 roman-commissioning-stellar-flare-candidates, which required runs of at least three exposures. Counts: %s. "
                 "Pixel PSF-growth vetting (capped at 24, cosmic-ray rejection by peak-pixel share and aperture growth on the excess image) plus the "
                 "latent-predecessor test leave %d UNKNOWN candidate(s) with no Gaia DR4 variable counterpart, no SIMBAD hit within 5 arcsec and no "
                 "Skydex match within 5 arcsec: %s. No flare claim is made for any event failing pixel PASS. Injections: %s") % (
                 tot["nqual"], sh, counts_str, n_unk, unk_text, eff_str)
    else:
        claim_type = "null-result"; kind = "short-flare-search-limits"
        short = "M13 F146 1-2 exposure flare slice: 0 UNKNOWN pass frozen screen, pixel PSF-growth and latent tests; limits only"
        batch = ""
        claim = ("A frozen search (RULES frozen 2026-12-13 before screening) for maximal one- and two-exposure brightenings "
                 "(run at 2.5 sigma of length exactly 1 or 2; L=1 needs z>=10 and r>=0.06, L=2 needs min z>=5, max z>=8, max r>=0.04; "
                 "per-exposure systematics floors sexp<=1.5 and magnitude-binned sigma-floor z>=4-5; simultaneity and aperture second-way cuts) "
                 "was applied with PR636-identical detrending to M13 program 1055 F146 series (720 exposures 2026-10-02 plus 728 exposures "
                 "2026-11-04/05, 36 detector-date sets, %d quality star-set curves, %.3e star-hours). This slice is disjoint from "
                 "PR636 roman-commissioning-stellar-flare-candidates, which required runs of at least three exposures. Counts: %s. "
                 "Pixel PSF-growth vetting was capped at 24 real aperture passers (%d pixel PASS); zero events satisfy screen plus pixel PASS "
                 "plus latent PASS plus Gaia DR4/SIMBAD/Skydex UNKNOWN disposition, so no new flare candidate is claimed. The 95 percent Poisson upper limit is "
                 "%.2f events, i.e. %.3e per star-hour before injection-efficiency correction; per-cell injection efficiencies (which bound "
                 "the corrected limit) are in tables.txt: %s. No flare claim is made for any event failing pixel PASS.") % (
                 tot["nqual"], sh, counts_str, n_pixpass, ul, raw_ul, eff_str)
    if len(short) > 120:
        short = short[:117] + "..."
    staged_code = sorted(os.listdir(Cdir))
    staged_assets = sorted(fig_files.values()) + sorted(stamps)
    repro_files = ["findings/code/%s/%s" % (ID, f) for f in staged_code] + ["findings/assets/%s/%s" % (ID, f) for f in staged_assets]
    repro = ("bash findings/code/%s/run_all.sh (steps in order: %s; large per-set event tables are rebuilt by 01_screen.py and are not bundled; "
             "bundled tables in findings/code/%s/tables.txt)" % (ID, ", ".join(repro_files), ID))
    cutouts_yaml = ""
    for b in stamps:
        cutouts_yaml += "  - src: findings/assets/%s/%s\n    label: %s\n" % (ID, b, q("Pixel stamps (event, baseline and excess) for " + b + "; see tables.txt for the per-exposure PSF-growth numbers"))
    if n_unk == 1 and len(unk):
        r = unk.iloc[0]; coords_lines = ["  ra_deg: %.6f" % float(r.ra), "  dec_deg: %.6f" % float(r.dec)]
    else:
        coords_lines = ["  ra_deg: null", "  dec_deg: null"]
    ident = ["- Roman WFI program 1055 (M13 F146, 2026-10-02 and 2026-11-04/05)"]
    if n_unk >= 1:
        for _, r in unk.iterrows():
            ident.append("- sid %d RA %.6f Dec %.6f (%s date %d)" % (int(r.sid), float(r.ra), float(r.dec), r.det, int(r.date)))
    name = "Roman commissioning images: ultra-short one- and two-exposure brightenings in M13 program 1055 F146 series" if n_unk >= 1 else "Roman commissioning images: one- and two-exposure brightening search limits in M13 program 1055 F146 series"
    inferred = "Candidates listed as UNKNOWN pass every frozen gate including pixel PASS and latent PASS; they are candidates, not confirmed flares." if n_unk >= 1 else "Zero events pass all frozen gates together with pixel PASS, so this entry reports a scoped null result with the stated sensitivity, not a flare candidate."
    md_lines = []
    md_lines.append("---")
    md_lines.append("id: " + ID)
    md_lines.append("name: " + q(name))
    md_lines.append("short_description: " + q(short))
    md_lines.append("claim: " + q(claim))
    md_lines.append("claim_type: " + claim_type)
    md_lines.append("status: candidate")
    md_lines.append("kind: " + kind)
    if batch:
        md_lines.append(batch.rstrip("\n"))
    md_lines.append("moving: false")
    md_lines.append("discoverer: '@pmcao, Anna Cao, Alex Cao'")
    md_lines.append("discovered_date: '2026-12-13'")
    md_lines.append("viewer: figure")
    md_lines.append("images:")
    md_lines.append("  cutout: null")
    md_lines.append("  cutout_label: null")
    md_lines.append("  fov_arcsec: 36")
    md_lines.append("  survey: auto")
    md_lines.append("  blink_surveys: []")
    md_lines.append("  scale_label: null")
    md_lines.append("  figure: findings/assets/%s/counts.png" % ID)
    md_lines.append("  figure_caption: " + q("Real vs inverted vs scrambled screen counts by stage (log scale); staged files: " + ", ".join(staged_assets)))
    if cutouts_yaml:
        md_lines.append("  cutouts:"); md_lines.append(cutouts_yaml.rstrip("\n"))
    md_lines.append("  crosshair: false")
    md_lines.append("coords:")
    md_lines.extend(coords_lines)
    md_lines.append("  epoch_mjd: null")
    md_lines.append("identifiers:")
    md_lines.extend(ident)
    md_lines.append("summary_rows:")
    md_lines.append("- label: Searched")
    md_lines.append("  value: " + q("%d quality star-set curves, 36 sets, %d exposures summed over sets, %.3e star-hours" % (tot["nqual"], tot["nexp"], sh)))
    md_lines.append("  dim: 'PR636-identical detrending; quality cuts and floors in RULES sections 1-2'")
    md_lines.append("- label: Real vs controls")
    md_lines.append("  value: " + q(counts_str))
    md_lines.append("  dim: 'identical frozen screen for real, inverted and scrambled modes'")
    md_lines.append("- label: Pixel and latent")
    md_lines.append("  value: " + q("capped pixel vetting of up to 24 stageB passers; %d pixel PASS; UNKNOWN=%d" % (n_pixpass, n_unk)))
    md_lines.append("  dim: 'PSF-growth cosmic-ray rejection on L2 excess images; latent predecessor test sec.5'")
    md_lines.append("- label: Injections")
    md_lines.append("  value: " + q(eff_str if eff_str else "see tables.txt"))
    md_lines.append("  dim: 'Davenport templates into raw fluxes, wfi01/02/03/10 x 2 dates; run>=3 injections are PR636-domain'")
    md_lines.append("- label: UNKNOWN-OBJECTS")
    md_lines.append("  value: " + q("%d unknown(s); see tables.txt dispositions for Gaia DR4, SIMBAD, Skydex and PR636 dedupe" % n_unk))
    md_lines.append("  dim: 'headline table in tables.txt; no claim without pixel PASS'")
    md_lines.append("credit:")
    md_lines.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13); data processed and served by the Roman Science Operations Center at STScI (MAST). Light-curve matrices and detrending reused read-only from the earlier M13/flare searches in this repository.'")
    md_lines.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
    md_lines.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
    md_lines.append("data:")
    md_lines.append("  survey: Roman Space Telescope WFI commissioning data, program 1055")
    md_lines.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
    md_lines.append("reproduce:")
    md_lines.append("  command: " + q(repro))
    md_lines.append("  data_inputs: 'Read-only M13 1055 F146 light-curve matrices and PR636 detrending (code/flare, code/exoplanet/tlib.py, code/m13); public Roman bucket L2/L4 ranged reads for pixel candidates only; Gaia DR4 M13 cone caches from muse_gaiadr4m13 (read-only reuse); Skydex index in this repository'")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## Evidence")
    md_lines.append("")
    md_lines.append("Rules frozen 2026-12-13 before screening (bundled RULES.md). Novelty: PR636 roman-commissioning-stellar-flare-candidates searched these same M13 F146 series (720 plus 728 exposures) with a Davenport matched filter requiring at least three-point runs, so maximal one- and two-exposure runs are the disjoint slice searched here; LMC/PFAC/1007/1043/1061 flare searches cover other fields. Per-exposure systematics floors (sexp at most 1.5 and a magnitude-binned sigma floor) are applied in the screen. Cosmic rays are the stated background for single exposures and are rejected at pixel level by PSF-growth vetting on L2 excess images (peak-pixel share and r=3 to r=1 growth), capped at 24 vetted passers; the latent-predecessor test is applied to every vetted candidate. Event-exposure DQ jump counts in the 2-pixel core are tabulated for every vetted candidate (the UNKNOWNs have 3 to 8 jump-flagged core pixels in the event exposure against 0 in baseline); jump counts were recorded but not gated in the frozen rules, so a cosmic-ray origin is not excluded for these single-exposure candidates, and the real stage-B count is comparable to the scrambled control, so no population excess is claimed.")
    md_lines.append("")
    md_lines.append("## Measured")
    md_lines.append("")
    md_lines.append("- Counts by stage (screen / after simultaneity / after aperture): real %s/%s/%s (L1 %s, L2 %s); inverted %s/%s/%s; scrambled %s/%s/%s." % (A.get("real/screen"), A.get("real/after_simult"), A.get("real/stageB"), A.get("real/stageB_L1"), A.get("real/stageB_L2"), A.get("inv/screen"), A.get("inv/after_simult"), A.get("inv/stageB"), A.get("scr/screen"), A.get("scr/after_simult"), A.get("scr/stageB")))
    md_lines.append("- Injections (stage-B recovery): " + (eff_str if eff_str else "see tables.txt"))
    md_lines.append("- Pixel, latent, Gaia DR4, SIMBAD, Skydex and PR636-dedupe dispositions for every vetted finalist, and the headline UNKNOWN-OBJECTS table, are in the bundled tables file named in the reproduce block.")
    md_lines.append("")
    md_lines.append("## Inferred")
    md_lines.append("")
    md_lines.append(inferred)
    md_lines.append("")
    md_lines.append("## Confidence")
    md_lines.append("")
    md_lines.append("Per-candidate pixel and latent numbers are in the bundled tables file; single-filter (F146) candidates throughout, so no colour confirmation exists.")
    md_lines.append("")
    md_lines.append("## Left out")
    md_lines.append("")
    md_lines.append("- Runs of three or more points (PR636 domain), stars failing the frozen quality cuts, and stage-B passers beyond the capped 24 pixel-vetted set (truncation counted in the tables file).")
    md_lines.append("- Catalogue checks that failed are recorded as not checked in the tables file (SIMBAD/Gaia canaries there). Nothing sent to TNS, MPC, VSX or GCN.")
    md_lines.append("")
    md_lines.append("## Open questions")
    md_lines.append("")
    md_lines.append("- Whether the surviving ultra-short events are dominated by cosmic-ray plus persistence artefacts, correlated detrending noise, or genuine sub-two-minute flares; the pixel growth numbers in the tables file carry the per-candidate evidence.")
    md_lines.append("")
    open(os.path.join(S, ID + ".md"), "w").write("\n".join(md_lines))
    print("entry built", ID, "unknown", n_unk, "staged_code", staged_code, "assets", staged_assets, flush=True)

if __name__ == "__main__":
    main()
