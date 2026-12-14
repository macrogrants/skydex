import os, sys, json, shutil
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Figures + Skydex draft entry from 03_match/04_planted/05_pixel outputs (no new measurements).
# NOT CHECKED branch if endpoint failed / no catalogue (frozen RULES endpoint rule).
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_gaiadr41043spec"); SRC = os.path.join(ROOT, "skydex/muse_gaiadr41043spec")
CODE = os.path.join(ROOT, "code/muse_gaiadr41043spec")
ID = "roman-gaia-dr4-spec-search-1043"
os.makedirs(os.path.join(SRC, "attach"), exist_ok=True)

endpoint = "MISSING"
if os.path.exists(os.path.join(W, "endpoint_verdict.txt")):
    endpoint = open(os.path.join(W, "endpoint_verdict.txt")).read().strip().splitlines()[0].strip()
counts = {}
if os.path.exists(os.path.join(W, "counts.json")):
    try:
        counts = json.load(open(os.path.join(W, "counts.json")))
    except Exception:
        counts = {}
notchecked = (not endpoint.startswith("PASS")) or len(counts) == 0
matched = pd.DataFrame()
novelty = pd.DataFrame()
if os.path.exists(os.path.join(W, "matched.csv")):
    try:
        matched = pd.read_csv(os.path.join(W, "matched.csv"), dtype={"source_id": str}, low_memory=False)
        if len(matched) and "novelty_pass" in matched:
            novelty = matched[matched.novelty_pass == True].sort_values("roman_mag_f158")
    except Exception:
        matched = pd.DataFrame()
pix = pd.DataFrame()
if os.path.exists(os.path.join(W, "pixel_verdicts.csv")):
    try:
        pix = pd.read_csv(os.path.join(W, "pixel_verdicts.csv"), dtype={"source_id": str}, low_memory=False)
    except Exception:
        pix = pd.DataFrame()
pix_pass_ids = set(pix[pix.pixel_pass == True].source_id.astype(str)) if len(pix) and "pixel_pass" in pix else set()
claimed = novelty[novelty.source_id.astype(str).isin(pix_pass_ids)] if len(novelty) else novelty
planted_txt = open(os.path.join(W, "planted_summary.txt")).read().strip() if os.path.exists(os.path.join(W, "planted_summary.txt")) else "planted test not run (NOT CHECKED)"
match_summary = open(os.path.join(W, "match_summary.txt")).read() if os.path.exists(os.path.join(W, "match_summary.txt")) else "match not run (NOT CHECKED)"
meta = {}
if os.path.exists(os.path.join(W, "match_meta.json")):
    try:
        meta = json.load(open(os.path.join(W, "match_meta.json")))
    except Exception:
        meta = {}

# ---- figure ----
def save_fig(fig, path):
    fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)
    if os.path.getsize(path) > 145000:
        fig2 = plt.figure()
        plt.close(fig2)
        # re-save at lower dpi via PIL-free path: caller figs are small; shrink with matplotlib dpi param on same fig is gone, so just warn
        print("WARNING figure over 145KB: %s %d bytes" % (path, os.path.getsize(path)), flush=True)

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
classes = [c for c in ("GALAXY", "QSO", "BOTH/AMBIG", "GUM") if isinstance(counts.get("real"), dict) and c in counts["real"]]
if not notchecked and classes:
    x = np.arange(len(classes)); wdt = 0.27
    axes[0].bar(x - wdt, [counts["real"].get(c, 0) for c in classes], wdt, label="real <=1arcsec")
    axes[0].bar(x, [counts.get("shifted_dec60", {}).get(c, 0) for c in classes], wdt, label="+60arcsec Dec control")
    axes[0].bar(x + wdt, [counts.get("shifted_ra60", {}).get(c, 0) for c in classes], wdt, label="+60arcsec RA control")
    axes[0].set_xticks(x); axes[0].set_xticklabels(classes, fontsize=8)
    axes[0].set_title("Roman parent -> DR4 spec matches by class"); axes[0].legend(fontsize=8)
    q = matched[(matched.dr4_class == "QSO") & (matched.sep_arcsec <= 1.0)] if len(matched) else matched
    if len(q):
        axes[1].scatter(q.roman_mag_f158, q.dr4_z, s=14, label="QSO matches <=1arcsec")
    if len(claimed):
        axes[1].scatter(claimed.roman_mag_f158, claimed.dr4_z, s=60, marker="*", label="novelty pixel-pass")
    axes[1].set_xlabel("Roman mag F158"); axes[1].set_ylabel("Gaia DR4 redshift_qsoc"); axes[1].legend(fontsize=8)
    axes[1].set_title("DR4 QSO redshift vs Roman magnitude")
else:
    axes[0].text(0.5, 0.5, "NOT CHECKED\nno DR4 catalogue\n(endpoint / tiles failed)", ha="center", va="center", fontsize=13)
    axes[0].set_title("Roman parent -> DR4 spec matches by class"); axes[0].set_xticks([]); axes[0].set_yticks([])
    axes[1].text(0.5, 0.5, "NOT CHECKED\nrerun waiter when\nESA or AIP TAP passes controls", ha="center", va="center", fontsize=13)
    axes[1].set_title("DR4 QSO redshift vs Roman magnitude"); axes[1].set_xticks([]); axes[1].set_yticks([])
save_fig(fig, os.path.join(SRC, "fig_main.png"))

# pixel montage cutout (optional)
cutouts = []
mont = os.path.join(W, "pixel_montage.png")
if os.path.exists(mont) and len(pix) and int(pix.pixel_pass.sum() if "pixel_pass" in pix else 0) >= 0 and os.path.exists(os.path.join(W, "pixel_set.csv")):
    ps = pd.read_csv(os.path.join(W, "pixel_set.csv"), dtype={"source_id": str}) if os.path.exists(os.path.join(W, "pixel_set.csv")) else pd.DataFrame()
    if len(ps):
        shutil.copy(mont, os.path.join(SRC, "pixel_montage.png"))
        if os.path.getsize(os.path.join(SRC, "pixel_montage.png")) > 145000:
            os.remove(os.path.join(SRC, "pixel_montage.png"))
        else:
            cutouts.append("findings/assets/%s/pixel_montage.png" % ID)

# ---- tables bundle ----
bundle = []
bundle.append("### counts.json"); bundle.append(json.dumps(counts, indent=1, default=str))
bundle.append("### match_summary.txt"); bundle.append(match_summary)
bundle.append("### planted_summary.txt"); bundle.append(planted_txt)
bundle.append("### endpoint_verdict.txt"); bundle.append(endpoint)
bundle.append("### match_meta.json (prior dedupe inventory + supporting fetch status)")
bundle.append(json.dumps(meta, indent=1, default=str))
if len(matched):
    head = matched[matched.sep_arcsec <= 1.0].sort_values(["dr4_class", "sep_arcsec"]).head(200)
    cols = [c for c in ["source_id", "dr4_class", "table_src", "ra_prop", "dec_prop", "sep_arcsec", "ring_1_2", "dr4_z", "z_qsoc", "z_qsoc_prob", "prob_qso", "prob_gal", "mag_g", "roman_sid", "roman_mag_f158", "roman_mag_f062", "roman_n_dates", "roman_nn_med", "propagated", "novelty_pass", "skydex_minsep", "prior_minsep", "apclass_star", "vari_agn"] if c in head.columns]
    bundle.append("### matched_le1arcsec_head200.csv (real matches <=1arcsec, first 200 by class/sep; full table rebuilt by run_all.sh)")
    bundle.append(head[cols].to_csv(index=False))
if len(pix):
    bundle.append("### pixel_verdicts.csv"); bundle.append(pix.to_csv(index=False))
for fn in ("raw/inventory_log.txt", "raw/tiles_log.txt"):
    p = os.path.join(W, fn)
    bundle.append("### " + fn + " (tail)"); bundle.append(open(p).read()[-4000:] if os.path.exists(p) else "absent (NOT CHECKED)")
if os.path.exists(os.path.join(W, "audit.json")):
    bundle.append("### audit.json")
    # bundle hygiene: strip the absolute project-root prefix (audit globs are absolute)
    bundle.append(open(os.path.join(W, "audit.json")).read().replace(ROOT + os.sep, "").replace(ROOT, "."))
open(os.path.join(SRC, "attach/tables_bundle.txt"), "w").write("\n".join(bundle))

# copy code into attach (every staged file must be named in reproduce)
code_files = ["gate.py", "taplib.py", "00_audit.py", "01_inventory.py", "02_tiles.py", "03_match.py", "04_planted.py", "05_pixel.py", "06_figs_entry.py", "30_stage.py", "run_all.sh", "wait_esa_chain.sh", "RULES.md"]
for fn in code_files:
    srcf = os.path.join(CODE, fn)
    if os.path.exists(srcf):
        shutil.copy(srcf, os.path.join(SRC, "attach", fn))
handoff_src = os.path.join(W, "HANDOFF.md")
if os.path.exists(handoff_src):
    shutil.copy(handoff_src, os.path.join(SRC, "attach", "HANDOFF.md"))
    code_files.append("HANDOFF.md")
attach_now = sorted(os.listdir(os.path.join(SRC, "attach")))

real_counts = counts.get("real", {}) if isinstance(counts.get("real"), dict) else {}
shift_counts = counts.get("shifted_dec60", {}) if isinstance(counts.get("shifted_dec60"), dict) else {}
def cc(d, k):
    try:
        return int(d.get(k, 0))
    except Exception:
        return 0

if notchecked:
    claim = ("NOT CHECKED search. The frozen Gaia DR4 galaxy/quasar footprint query for the Roman program 1043 cone did not complete in this run (endpoint verdict: %s; tile caches are resumable and the waiter script is staged). Zero is not a result here: no catalogue count, match count, or limit is claimed from this run. Rerun run_all.sh when ESA TAP sync or the Gaia@AIP async TAP passes the frozen must-return controls C1-C4. Dedup and Roman parent inventory are in the tables bundle (audit.json)." % endpoint.replace("'", ""))
    body_extra = "## Not checked\n\nEndpoint controls did not pass in this run (see endpoint_verdict in the bundle). No DR4 spec table is MATCH-READY from this run, no match was trusted, and this draft is explicitly not a null result. The staged waiter (wait_esa_chain.sh) probes both endpoints every 10 minutes and runs the gated chain on recovery.\n"
    batch_line = ""
    nc_extra = body_extra
    body_extra = ""
else:
    ncat = counts.get("n_dr4", 0); nrom = counts.get("n_roman", 0)
    claim = ("Catalogue cross-identification in the Roman program 1043 cone only (box RA 293.60-295.05, Dec +45.80 to +46.82). Gaia DR4 galaxy_candidates (redshift_ugc) and qso_candidates (redshift_qsoc) were retrieved by tiled cones joined to gaiadr4.gaia_source, with gum_galaxy/gum_qso supporting boxes and ap_class/vari_agn/grav_lens_redshift supporting joins for matched rows (TAP_SCHEMA inventory and must-return controls C1-C4 passed on endpoint %s, 2026-12-14; HTML outage bodies rejected, never parsed). The union DR4 spec catalogue has %d entries in the box (GALAXY %d, QSO %d, BOTH/AMBIG %d). Matched within 1 arcsec to the 60,266-row Roman program 1043 deepvar parent (PM-propagated where |pm|>10 mas/yr; Roman-to-DR4 nearest counts here, DR4-to-Roman head table in bundle): GALAXY %d, QSO %d, BOTH/AMBIG %d, against +60 arcsec Dec-shifted controls GALAXY %d, QSO %d, BOTH/AMBIG %d (2 arcsec ring in bundle). Frozen novelty criterion (qso_candidates prob>=0.5, finite redshift_qsoc and qsoc prob>=0.5, Roman mag_f158 19-25 within 1 arcsec, no Skydex within 5 arcsec, not within 2 arcsec of prior 1043 lists): %d candidates pass pre-pixel screens. Pixel vet froze a cap of 5 brightest; pixel-passed novelty cross-ids claimed here: %d. DR4 redshifts are catalogue facts; no new redshift is measured. GALAXY matches are catalogue cross-identifications only, with no novelty claim."
             % (endpoint.replace("'", ""), ncat, cc(real_counts, "GALAXY"), cc(real_counts, "QSO"), cc(real_counts, "BOTH/AMBIG"),
                cc(real_counts, "GALAXY"), cc(real_counts, "QSO"), cc(real_counts, "BOTH/AMBIG"),
                cc(shift_counts, "GALAXY"), cc(shift_counts, "QSO"), cc(shift_counts, "BOTH/AMBIG"),
                int(len(novelty)), int(len(claimed))))
    # fix class count wording: use catalogue class_counts if present
    ccnt = counts.get("class_counts", {})
    if isinstance(ccnt, dict) and ccnt:
        claim = claim.replace("GALAXY %d, QSO %d, BOTH/AMBIG %d" % (cc(real_counts, "GALAXY"), cc(real_counts, "QSO"), cc(real_counts, "BOTH/AMBIG")),
                              "GALAXY %s, QSO %s, BOTH/AMBIG %s" % (ccnt.get("GALAXY", 0), ccnt.get("QSO", 0), ccnt.get("BOTH/AMBIG", 0)), 1)
    batch_line = ("batch_count: %d\n" % int(len(claimed))) if int(len(claimed)) >= 2 else ""
    rows = []
    for _, r in claimed.iterrows():
        rows.append("| %s | %.6f | %+.6f | %.3f | %.3f | %s | %.3f |" % (r.source_id, r.ra_prop, r.dec_prop, float(r.z_qsoc), float(r.prob_qso), r.roman_sid, float(r.sep_arcsec)))
    pix_rows = []
    if len(pix):
        for _, r in pix.iterrows():
            pix_rows.append("| %s | %s | %s | %s |" % (r.source_id, r.pixel_status, ("PASS" if r.pixel_pass == True else "FAIL/NOT-CHECKED"), r.get("note", "")))
    body_extra = ("## Novelty candidates (frozen criterion; pixel-passed only are claimed)\n\n"
                  + ("\n".join(rows) if rows else "No novelty candidate passes all frozen pre-pixel criteria; the UNKNOWN table is empty and this entry is a catalogue/limits draft.")
                  + "\n\n## Pixel vet (5 brightest novelty by Roman F158 mag; cap frozen)\n\n"
                  + ("\n".join(pix_rows) if pix_rows else "Pixel vet not triggered (zero novelty candidates).")
                  + "\n\n## Planted test\n\n" + planted_txt + "\n")
    if len(novelty) > len(claimed):
        body_extra += "\nNovelty candidates without a pixel PASS (failed pixel, pixelless, or beyond the frozen cap of 5) are listed in the bundle pixel/novelty tables and are not claimed rows.\n"
    nc_extra = ""

short = "Gaia DR4 spec search in Roman 1043 cone: catalogue cross-ids vs shifted controls; NOT CHECKED if TAP down" if notchecked else "Gaia DR4 galaxy/quasar spec cross-match in Roman 1043 cone vs shifted controls; novelty pixel-passed only"
assert len(short) <= 120, len(short)
cutout_yaml = ""
if cutouts:
    cutout_yaml = "  cutouts:\n" + "".join("    - %s\n" % c for c in cutouts)
else:
    cutout_yaml = "  cutouts: []\n"
repro_files = "\n".join("    - path: findings/code/%s/%s\n      label: \"staged pipeline file %s\"" % (ID, fn, fn) for fn in attach_now)
entry = """---
id: %s
name: "Gaia DR4 galaxy/quasar spectroscopic classifications in the Roman program 1043 cone"
short_description: "%s"
claim: '%s'
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-search-1043
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
%scoords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1043 (public products via STScI; deepvar parent catalogue read-only); Gaia DR4 via ESA TAP sync with Gaia@AIP async TAP fallback (logged per run)"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman WFI commissioning program 1043 + Gaia DR4
  release: First public Roman commissioning release (program 1043 as listed 2026-12-13 in sibling cache); Gaia DR4 as served 2026-12-14
images:
%s  figure: findings/assets/%s/fig_main.png
  figure_caption: "Left: Roman parent to DR4 spec matches within 1 arcsec by class, real against plus-60-arcsec shifted controls in Dec and RA. Right: DR4 qso_candidates redshift against Roman F158 magnitude for matched QSO rows, stars mark pixel-passed novelty cross-ids."
reproduce:
  command: "sh findings/code/%s/run_all.sh"
  files:
%s
---

## What was searched

The frozen 1043 cone box RA 293.60-295.05, Dec +45.80 to +46.82 (parent extent expanded; RULES.md), Gaia DR4 `galaxy_candidates`, `qso_candidates`, `gum_galaxy`, `gum_qso` (MATCH-READY only after TAP_SCHEMA inventory and controls C1-C4 passed on the endpoint used), matched at 1 arcsec (2 arcsec ring in the bundle) to the 60,266-row Roman program 1043 deepvar parent catalogue, with PM propagation to epoch 2026.82 where |pm| exceeds 10 mas/yr. Endpoint rule frozen before queries: ESA TAP sync first, Gaia@AIP partner async TAP fallback on HTML outage (the eclipticxp/1061xp precedent), one endpoint per run once chosen; if neither passes controls the run is NOT CHECKED, explicitly not a null.

## Measured

%s

## Dedup

Own folders were absent before this agent; no 1043 sibling RULES file on the host mentions `qso_candidates`/`galaxy_candidates`; the Skydex program-1043 list contains no DR4 spec cross-match (8 entries, none this observable). The sibling `muse_gaiadr41043xp` search is AP-XP stellar classification, a different observable, and is a prior-overlap list here (2 arcsec) when its tables exist. Per-candidate Skydex 5-arcsec screening is criterion (3) of the frozen novelty rule. Missing prior lists are recorded NOT CHECKED in the bundle, never silently passed.

## Not checked and limits

%s
- Full per-tile raw TAP caches and the full matched catalogue are rebuilt by run_all.sh and kept in the project work folder; only the head table and summaries are staged here (staging limits).
- Roman parent is a point-source multi-date (8+ dates) catalogue: no extended-source/sharpness cut exists in it, so galaxy counterparts are positional cross-ids, not morphological measurements. nn_med is carried per row.
- ap_class, vari_agn, grav_lens_redshift are supporting joins for matched rows only; a table failing there is NOT CHECKED in the bundle and no verdict rests on it alone.
- Pixel vet rests on the multi-date parent position (one L2 stamp for verification, image deleted after use); the single-date latent test is inapplicable as frozen and is stated, not skipped silently.
- No submission to any outside service was made; queries were read-only sequential TAP with a generic client name.

## Reproduce

Run `sh findings/code/%s/run_all.sh` from the project root (gated: wait while 1-minute load >= 40, never start at >= 48; 1 worker; nice/ionice; single-threaded numeric env set in every script). Steps in order: 00_audit (dedup/inventory, no Gaia query), 01_inventory (TAP_SCHEMA + controls C1-C4), 02_tiles (tiled cones + gum boxes, cached), 03_match (union catalogue, matching, shifted controls, novelty + Skydex screen), 04_planted (offline planted matcher test), 05_pixel (L2 stamp vet, cap 5), 06_figs_entry (this draft). Staging is by 30_stage.py with limits enforced (at most 95 files, under 4 MB total, at most 500 KB per file, at most 150 KB per image) and an offline validator run in a scratch checkout.
""" % (ID, short, claim, batch_line, cutout_yaml, ID, ID, repro_files, body_extra if not notchecked else "No DR4 catalogue count is claimed from this run; see Not checked below and the bundle endpoint verdict.", nc_extra, ID)
open(os.path.join(SRC, ID + ".md"), "w").write(entry)
print("entry written bytes=%d claimed=%d novelty=%d notchecked=%s attach=%d" % (len(entry), int(len(claimed)), int(len(novelty)), notchecked, len(attach_now)))
print("fig bytes", os.path.getsize(os.path.join(SRC, "fig_main.png")))
if os.path.exists(os.path.join(SRC, "pixel_montage.png")):
    print("montage bytes", os.path.getsize(os.path.join(SRC, "pixel_montage.png")))
print("bundle bytes", os.path.getsize(os.path.join(SRC, "attach/tables_bundle.txt")))
