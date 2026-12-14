import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Entry generator. Frozen RULES.md 2026-12-14T14:39Z. House credit EXACT.
import sys, json, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import pandas as pd, numpy as np
from common import ROOT, WORK, stamp

ID = "roman-kepler-gaia-dr4-apclass-dsc-candidates"
S = os.path.join(ROOT, "skydex/muse_gaiadr4kepapclass", ID)
os.makedirs(S, exist_ok=True)
for f in ["fig_sky.png", "fig_pm.png", "fig_tiers.png"]:
    src = os.path.join(WORK, "figs", f)
    if os.path.exists(src): shutil.copy(src, os.path.join(S, f))
pc = os.path.join(WORK, "pixel_contact.png")
has_pc = os.path.exists(pc)
if has_pc: shutil.copy(pc, os.path.join(S, "pixel_contact.png"))

def loadj(name):
    p = os.path.join(WORK, name)
    return json.load(open(p)) if os.path.exists(p) else {}

def loadcsv(name):
    p = os.path.join(WORK, name)
    if not os.path.exists(p) or os.path.getsize(p) < 10: return pd.DataFrame()
    try: return pd.read_csv(p, dtype={"source_id": str})
    except Exception: return pd.DataFrame()

summ = loadj("match_summary.json"); ded = loadj("dedupe_summary.json")
cones = loadj("cones_summary.json"); taps = loadj("tap_summary.json")
U = loadcsv("unknown_objects.csv"); V = loadcsv("verdicts_all.csv")
not_checked = os.path.exists(os.path.join(WORK, "NOT_CHECKED.txt"))
endpoint = taps.get("endpoint", "unknown"); gate = taps.get("gate", "unknown")
n_unk = int(len(U))
n_hq = int(summ.get("tiers", {}).get("HIGH-QSO", 0)) if summ else 0
n_hg = int(summ.get("tiers", {}).get("HIGH-GALAXY", 0)) if summ else 0
shifts = summ.get("shifts", {})
def shmean(key):
    vals = [v.get(key, 0) for v in shifts.values()]
    return f"{np.mean(vals):.2f} ({min(vals) if vals else 0}-{max(vals) if vals else 0})" if vals else "n/a"
planted = summ.get("planted", {})
date = stamp()[:10]

if not_checked:
    short = "Gaia DR4 ap_class/DSC x Roman Kepler 1087: NOT CHECKED (TAP unavailable, no DSC counts)"
    claim = ("Frozen rules were dated 2026-12-14T14:39Z before any ap_class tier count by this search. "
             "Gaia TAP was unavailable at both the ESA sync endpoint and the AIP partner async mirror "
             "after frozen canaries and a spaced waiter, so no ap_class, qso_candidates or "
             "galaxy_candidates rows were fetched for the Kepler tile matched sample and every DSC "
             "tier count is NOT CHECKED. No object is claimed, catalogued or described as "
             "uncatalogued from this search; the headline table is empty by construction. "
             "SIMBAD and NED canary outcomes and all other frozen gates attempted are recorded in the tables.")
else:
    short = f"Gaia DR4 ap_class/DSC x Roman Kepler 1087: {n_unk} classified-but-uncatalogued associations pass frozen gates"
    if len(short) > 120: short = f"Gaia DR4 ap_class/DSC x Kepler 1087: {n_unk} associations pass all frozen gates"
    claim = (f"Frozen rules were dated 2026-12-14T14:39Z before any ap_class tier count by this search. "
             f"Own by-id TAP fetch (endpoint {endpoint}; identical-row mirror gate {gate}) of gaiadr4.ap_class "
             f"(primary), gaiadr4.qso_candidates and gaiadr4.galaxy_candidates (cross-checks) for the "
             f"{summ.get('master', 'n/a')} unique Gaia DR4 sources matched within 1arcsec (propagated) to the "
             f"frozen bright Roman program-1087 sample (F146 at most 20, at least 3 detections; read-only "
             f"muse_kepgaia4new match, disclosed). Frozen HIGH tiers: HIGH-QSO {n_hq}, HIGH-GALAXY {n_hg}. "
             f"After PM-XGAL, foreground, RUWE, Roman nearest-neighbour, prior-selection dedupe, L2 pixel "
             f"vetting (cap 15 per family) and fresh SIMBAD/NED/Skydex disposition, {n_unk} "
             f"classified-but-uncatalogued associations remain. These are DR4 DSC-classified associations "
             f"with a pixel-verified Roman counterpart, not confirmed quasars or galaxies and not new AGN: "
             f"no class claim is made beyond the DR4 DSC tier labels and the frozen gates. Shifted "
             f"(+/-60arcsec) controls: headline-gate mean {shmean('headline_gate')} per shift against "
             f"{int(summ.get('headline_gate', 0))} real (pre-dedupe). Rows checked clean only in one of "
             f"SIMBAD/NED are labelled NOT CHECKED for the other service and never enter the headline table.")

code_files = ["run_all.sh", "RULES.md", "common.py", "taplib.py", "00_audit.py", "01_tap.py",
              "02_match.py", "03_dedupe.py", "04_pixel.py", "05_cones.py", "06_figs_tables.py", "07_entry.py"]
labels = {
    "run_all.sh": "Full chain in order (1 worker, load gates per dated rules)",
    "RULES.md": "Dated frozen rules; amendments recorded there",
    "common.py": "Shared helpers (thread limits, paths, arcsec unit sanity)",
    "taplib.py": "ESA TAP sync with one-way switch to the AIP partner async mirror (eclipticxp precedent)",
    "00_audit.py": "Step-zero aggregates on read-only sibling caches; arcsec unit sanity",
    "01_tap.py": "TAP_SCHEMA inventory, 3C273/Barnard canaries, identical-row mirror gate, by-id DSC fetch, cached",
    "02_match.py": "DSC tiers, PM/parallax gates, shifted controls, planted test, radial nn strata",
    "03_dedupe.py": "Prior-selection dedupe lists and Skydex 5arcsec gate on the H1-H6 pool",
    "04_pixel.py": "L2 F146 pixel vetting (growth, centroid, neighbour, wedge) for ranked finalists",
    "05_cones.py": "Fresh SIMBAD and NED cones with canaries and honesty labels; final verdicts",
    "06_figs_tables.py": "Figures (viewed) and tables/query-cache bundles",
    "07_entry.py": "This entry generator",
}
fig_files = ["fig_sky.png", "fig_pm.png", "fig_tiers.png"] + (["pixel_contact.png"] if has_pc else [])
fig_labels = {"fig_sky.png": "Sky map of ap_class HIGH tiers and headline rows over the Kepler tile matched sample",
              "fig_pm.png": "Proper-motion plane coloured by PM tier at the zero-motion reference; HIGH rows marked",
              "fig_tiers.png": "HIGH-tier counts per Roman nn stratum (shifted means in tables)",
              "pixel_contact.png": "Pixel contact sheet of vetted finalist L2 F146 stamps (red cross at catalogue position)"}

def q(s):
    return "'" + str(s).replace("'", "''") + "'"

y = []
y.append("---")
y.append(f"id: {ID}")
y.append(f"name: {q('Gaia DR4 ap_class/DSC classifications in the Kepler tile x Roman (program 1087)')}")
y.append(f"short_description: {q(short)}")
y.append(f"claim: {q(claim)}")
y.append("claim_type: candidate")
y.append("status: candidate")
y.append("kind: kepler-gaia-dr4-apclass-dsc-classifications")
y.append("moving: false")
y.append("discoverer: '@pmcao, Anna Cao, Alex Cao'")
y.append(f"discovered_date: {q(date)}")
y.append("viewer: figure")
y.append("images:")
y.append("  cutout: null")
y.append("  cutout_label: null")
y.append("  cutouts:")
for f in fig_files:
    y.append(f"  - src: findings/assets/{ID}/{f}")
    y.append(f"    label: {q(fig_labels[f])}")
y.append("  crosshair: false")
y.append("  fov_arcsec: null")
y.append("  survey: auto")
y.append("  blink_surveys: []")
y.append("  scale_label: null")
y.append(f"  figure: findings/assets/{ID}/fig_tiers.png")
y.append(f"  figure_caption: {q('HIGH-tier counts per Roman nn stratum; see tables for per-stratum denominators and shifted-control means.')}")
y.append("coords:")
y.append("  ra_deg: null")
y.append("  dec_deg: null")
y.append("  epoch_mjd: null")
y.append("identifiers:")
y.append("- Roman WFI program 1087 (Kepler tile)")
y.append("- Gaia DR4 gaiadr4.ap_class (primary), gaiadr4.qso_candidates, gaiadr4.galaxy_candidates by-id for matched sources")
y.append("summary_rows:")
if not_checked:
    y.append(f"- label: {q('Gaia TAP fetch')}")
    y.append(f"  value: {q('NOT CHECKED at ESA and AIP after frozen canaries and spaced waiter')}")
    y.append(f"  dim: {q('No DSC counts exist; headline table empty by construction; see tables for canary log.')}")
else:
    y.append(f"- label: {q('Cone inventory (matched bright sample)')}")
    y.append(f"  value: {q('unique matched Gaia sources ' + str(summ.get('master','n/a')) + '; ap_class present ' + str(summ.get('ap_present','n/a')))}")
    dq90v = summ.get("dq90", "n/a"); gal90v = summ.get("gal90", "n/a")
    y.append(f"  dim: {q('HIGH-QSO ' + str(n_hq) + ', HIGH-GALAXY ' + str(n_hg) + '; DQ90 ' + str(dq90v) + ', GAL90 ' + str(gal90v) + ' (cross-check tiers only).')}")
    y.append(f"- label: {q('Headline-family pool (pre-disposition)')}")
    y.append(f"  value: {q('H1-H6 gate ' + str(summ.get('headline_gate','n/a')) + '; after prior-selection dedupe and Skydex ' + str(ded.get('pool_pre','n/a')))}")
    y.append(f"  dim: {q('Pixel cap 15 per family; fresh SIMBAD/NED cones only for pixel-PASS rows; UNKNOWN requires both services checked clean.')}")
    y.append(f"- label: {q('UNKNOWN-OBJECTS headline')}")
    y.append(f"  value: {q(str(n_unk) + ' classified-but-uncatalogued associations pass all frozen gates')}")
    y.append(f"  dim: {q('Shifted (+/-60arcsec) headline-gate mean per shift: ' + shmean('headline_gate') + '. Planted recovery ' + str(planted.get('rec_le1','n/a')) + '/20 at 0.15arcsec.')}")
y.append("credit:")
y.append(f"  observed_by: {q('Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087; Gaia DR4 via ESA TAP with AIP partner async mirror fallback logged per run. Parent bright sample and DR4 match are read-only muse_kepgaia4new products; SIMBAD and NED were queried read-only with must-return canaries.')}")
y.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
y.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
y.append("data:")
y.append(f"  survey: {q('Roman Space Telescope WFI commissioning data, program 1087; Gaia DR4')}")
y.append(f"  release: {q('First public commissioning release (bucket listing of 2026-12-09); Gaia DR4 released 2026-12-02')}")
y.append("reproduce:")
y.append(f"  command: {q('sh findings/code/' + ID + '/run_all.sh')}")
y.append("  files:")
y.append(f"  - path: findings/code/{ID}/tables.txt")
y.append(f"    label: {q('Concatenated result tables (audit, TAP log summary, tier/PM funnels, strata, shifted controls, planted test, dedupe, pixel verdicts, cone disposition, verdicts, UNKNOWN-OBJECTS table)')}")
y.append(f"  - path: findings/code/{ID}/query_caches.txt")
y.append(f"    label: {q('Manifest of cached TAP/SIMBAD/NED query texts and logs in the work raw and cones folders (rebuilt by the scripts)')}")
for f in code_files:
    y.append(f"  - path: findings/code/{ID}/{f}")
    y.append(f"    label: {q(labels[f])}")
for f in fig_files:
    y.append(f"  - path: findings/assets/{ID}/{f}")
    y.append(f"    label: {q(fig_labels[f])}")
y.append("---")
y.append("")

def fmt(v, nd=3):
    try:
        v = float(v)
        return f"{v:.{nd}f}" if np.isfinite(v) else "n/a"
    except Exception:
        return "n/a"

body = []
body.append("## Evidence")
body.append("")
body.append("Frozen rules are dated 2026-12-14T14:39Z in the attached RULES.md, written "
            "after the novelty gate recorded there and before any ap_class tier count by this search: "
            "muse_gaiadr4kepqso is a qso_candidates-primary Kepler-tile search (its first run sent zero "
            "tile queries during the ESA outage and claimed no DSC counts; its rerun uses the same AIP "
            "mirror precedent); muse_kepxp4 fetched ap_class by id only as a supporting column for XP "
            "classes x the same bright sample, with no DSC tier census (its cache is used here only as "
            "the identical-row cross-check); muse_kepleragn is vari_agn-primary; muse_m13apclass "
            "(PR1371) and muse_bulgeapclass (PR1374) are the DSC tier precedents in the M13 and bulge "
            "footprints. Gaia retrieval: ESA TAP sync first, switching once per run to the AIP partner "
            "async mirror on failure (endpoint and identical-row gate outcome are in the tables); if both "
            "endpoints fail the frozen canaries after a spaced waiter, the search takes the NOT CHECKED "
            "path and no DSC count is reported. The Roman parent is the frozen bright program-1087 sample "
            "(F146 at most 20, at least 3 detections) with the read-only muse_kepgaia4new DR4 match "
            "(PM-propagated, within 1arcsec); DSC statements apply only to that bright matched subset.")
body.append("")
body.append("## Measured")
body.append("")
if not_checked:
    body.append("- **Gaia fetch NOT CHECKED.** Both TAP endpoints failed the frozen canaries; no ap_class, "
                "qso_candidates or galaxy_candidates rows exist, so tier counts, matches, controls and "
                "planted recovery are NOT CHECKED rather than zero. See the TAP log in the tables bundle.")
else:
    body.append(f"- **Tiers (unique matched Gaia sources, n={summ.get('master','n/a')}).** ap_class-present "
                f"{summ.get('ap_present','n/a')}; HIGH-QSO {n_hq}, HIGH-GALAXY {n_hg}, MID-QSO "
                f"{summ.get('tiers',{}).get('MID-QSO',0)}, MID-GALAXY {summ.get('tiers',{}).get('MID-GALAXY',0)}, "
                f"HIGH-STAR {summ.get('tiers',{}).get('HIGH-STAR',0)}, AP-MISSING "
                f"{summ.get('tiers',{}).get('AP-MISSING',0)}. Cross-check tiers (never headline gates): "
                f"DQ90 {summ.get('dq90','n/a')}, DQ50 {summ.get('dq50','n/a')}, GAL90 {summ.get('gal90','n/a')}, "
                f"GAL50 {summ.get('gal50','n/a')}. Counts per Roman nn stratum (nn<2, nn2-5, nn>=5 arcsec) are "
                f"in the tables; headline requires nn>=2 arcsec.")
    body.append(f"- **Controls.** Shifted matching (+/-60arcsec in RA and Dec, four shifts, identical tiers "
                f"and gates): headline-gate mean {shmean('headline_gate')} per shift "
                f"(HIGH-QSO {shmean('high_q')}, HIGH-GALAXY {shmean('high_g')}) against "
                f"{summ.get('headline_gate','n/a')} real pre-dedupe. Planted test: "
                f"{planted.get('rec_le1','n/a')}/20 recovered at 0.15arcsec offset within 1arcsec; "
                f"{planted.get('rec_shift60','n/a')}/20 recovered after a +60arcsec shift (guide at most 5/20).")
    body.append("- **Pixel vetting.** Ranked finalists (cap 15 per family, tier probability desc, separation "
                "asc, source_id asc) received L2 F146 aperture-growth/centroid/bright-neighbour/wedge "
                "vetting against a same-exposure unsaturated reference star (kepxp4 method). The numeric "
                "predecessor-pixel latent test was NOT RUN; headline rows rest on the at-least-3-detection "
                "multi-exposure sample (n_det/n_dates per row in the tables), not a single visit. A pixel "
                "pass verifies a Roman point-like counterpart; it does not confirm a quasar or galaxy class.")
    body.append("- **Disposition.** Fresh SIMBAD and NED 10arcsec cones (2arcsec identity) were run only for "
                f"pixel-PASS rows (canaries: SIMBAD Sirius pass={cones.get('simbad_canary','n/a')}, NED ULAS "
                f"pass={cones.get('ned_canary','n/a')}). UNKNOWN-OBJECTS requires BOTH services checked "
                "clean; a row clean in one service and NOT CHECKED in the other is labelled as such and "
                "never called uncatalogued. Skydex 5arcsec and the prior-selection lists in RULES.md "
                "(kepleragn unknowns, kepxp4 claimed-unusual, kepgaia4new new candidates, and a runtime "
                "scan of kepqso headline/pool id files) were applied before the pixel stage; hits per list "
                "are in the tables.")
body.append("")
body.append("## UNKNOWN-OBJECTS table (classified-but-uncatalogued associations)")
body.append("")
if not_checked or n_unk == 0:
    body.append("None. No row passes all frozen gates" + (" (Gaia TAP NOT CHECKED; see above)" if not_checked else "") +
                ". Per-row failing gates for every HIGH-tier row are in the tables bundle (verdicts_all.csv).")
else:
    cd = loadcsv("cone_disposition.csv").set_index("source_id") if os.path.exists(os.path.join(WORK, "cone_disposition.csv")) else pd.DataFrame()
    pv = loadcsv("pixel_verdicts.csv").set_index("source_id") if os.path.exists(os.path.join(WORK, "pixel_verdicts.csv")) else pd.DataFrame()
    for _, r in U.iterrows():
        sid = str(r.source_id)
        pix = pv.loc[sid] if sid in pv.index else {}
        con = cd.loc[sid] if sid in cd.index else {}
        body.append(f"- [{r.tier}] RA {fmt(r.ra,6)}, Dec {fmt(r.dec,6)}; Gaia {sid}, G {fmt(r.get('phot_g_mean_mag'),2)}, "
                    f"BP-RP {fmt(r.get('bp_rp'),3)}, ap ps/pg/pq {fmt(r.get('ps'))}/{fmt(r.get('pg'))}/{fmt(r.get('pq'))}; "
                    f"PM tier {r.get('pm_tier')} (D_ZERO {fmt(r.get('D_ZERO'),1)}), parallax {fmt(r.get('parallax'),3)} mas, "
                    f"FG {r.get('FG')}, RUWE {fmt(r.get('ruwe'),2)}; Roman F146 {fmt(r.get('mag_f146'),2)}, sep {fmt(r.get('gaia_sep'),3)}as, "
                    f"nn {fmt(r.get('nn_arcsec'),2)}as, n_det {r.get('n_det')}, n_dates {r.get('n_dates')}; "
                    f"pixel status {pix.get('pixel_status','n/a')} growth {fmt(pix.get('growth'),2)}/{fmt(pix.get('growth_star'),2)} "
                    f"centroid_off {fmt(pix.get('centroid_off_arcsec'),2)}as; SIMBAD nearest {con.get('simbad_nearest','n/a')} "
                    f"at {fmt(con.get('simbad_sep'),1)}as, NED nearest {con.get('ned_nearest','n/a')} at {fmt(con.get('ned_sep'),1)}as; "
                    f"disposition {con.get('disposition','n/a')}.")
body.append("")
body.append("## Inferred")
body.append("")
body.append("A headline row is an association between a Gaia DR4 ap_class HIGH-QSO or HIGH-GALAXY DSC "
            "classification, a pixel-verified Roman program-1087 counterpart within 1arcsec, zero-consistent "
            "proper motion, no significant positive parallax, no RUWE flag, Roman nn at least 2arcsec, no "
            "prior-selection or Skydex hit, and clean fresh SIMBAD and NED cones. That combination is the "
            "frozen operational definition of a classified-but-uncatalogued association; it is not a "
            "confirmed quasar, galaxy or AGN, and no redshift is claimed.")
body.append("")
body.append("## Confidence")
body.append("")
body.append("Confidence in the tier counts is conditional on the TAP endpoint actually used (logged per "
            "run, with the identical-row mirror gate when AIP was used) and on the read-only sibling DR4 "
            "match. The shifted controls bound the chance-match floor for the bright sample only. "
            "Confidence that any individual headline row is extragalactic is low-to-moderate by "
            "construction and is not claimed: spectroscopy or space-based morphology beyond the Roman "
            "pixel stamps would be needed.")
body.append("")
body.append("## Left out")
body.append("")
body.append("- Sources fainter than the frozen bright sample (F146 at most 20, at least 3 detections) and "
            "Roman tile sources with no DR4 counterpart: not searched; DSC statements do not extend to them.")
body.append("- HIGH rows beyond the pixel cap (15 per family) and pixel-PASS rows are cone-checked; every "
            "other HIGH row carries its frozen verdict (NOT-PIXEL-VETTED-CAP, PIXEL-FAIL, KNOWN-*, or a "
            "SIMBAD/NED NOT CHECKED label) in the tables. A NOT CHECKED service is never read as a clean "
            "result, and no row is called uncatalogued unless both SIMBAD and NED were checked clean.")
body.append("- The numeric L2 predecessor-pixel latent test was not run (multi-detection sample; stated "
            "per RULES.md). DSC probability variants beyond the frozen combmod tiers were cached where "
            "fetched but no tier or gate uses them.")
body.append("")
body.append("## Open questions")
body.append("")
body.append("- Do the headline associations show extended Roman morphology or quasar-like point profiles "
            "at higher signal-to-noise (deeper stacks)? The pixel vetting here is single-exposure F146.")
body.append("- Would a cone-based (rather than matched-sample by-id) DSC census of the full tile find "
            "HIGH rows whose Roman counterparts are below the bright-sample cut? Out of scope here.")
body.append("")
body.append("## Reproduce")
body.append("")
body.append("The attached code bundle contains the dated frozen rules, the step-zero audit, the controlled "
            "TAP inventory/canaries/by-id fetch with cached query texts, the tier/PM/control/planted "
            "pipeline, prior-selection dedupe and Skydex gate, L2 pixel vetting, fresh SIMBAD/NED "
            "disposition with honesty labels, and the figure/table/entry generators. run_all.sh lists "
            "the commands in order (1 worker, load gates). Parent catalogues (bright sample, DR4 match, "
            "prior-selection lists) are read-only project products; every number in the entry is in the "
            "attached tables bundle.")
body.append("")

md = "\n".join(y) + "\n".join(body)
assert len(short) <= 120, short
open(os.path.join(S, ID + ".md"), "w").write(md)
print(f"entry written {ID}.md bytes={len(md)} short={len(short)} unknown={n_unk} not_checked={not_checked}")
print("DONE07")
