import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Build the Skydex draft entry (limits, with tentative 1084 survivors listed) and tables.txt
# from verdicts.csv. Credit: Muse Ember 1.1 only (per progress-muse.md instruction).
import json
import numpy as np, pandas as pd
ID = "roman-commissioning-compact-galaxy-search-limits"
OUT = "skydex/muse_compactgal/" + ID
V = pd.read_csv("work/muse_compactgal/results/verdicts.csv", dtype={"prog": str})
VS = json.load(open("work/muse_compactgal/results/verdict_summary.json"))
v2 = json.load(open("work/muse_compactgal/results/selection_summary_v2.json"))
env = json.load(open("work/muse_compactgal/results/env_summary.json"))
a3 = json.load(open("work/muse_compactgal/results/A3_summary.json"))
Z = pd.read_csv("work/muse_compactgal/results/cluster_centres_z.csv", dtype={"prog": str})
S = V[V.verdict.str.startswith("SURVIVOR")].sort_values("ra").reset_index(drop=True)
PEND = V[V.verdict == "compact_pixel_unknown_pending_latent_test"]
def q(s):
    return "'" + str(s).replace("'", "''") + "'"
def cnt(prog, verdict):
    return int(((V.prog == prog) & (V.verdict == verdict)).sum())
surv_lines = []
for _, r in S.iterrows():
    surv_lines.append("RA %.6f Dec %+.6f; m158_ap %.2f; f106-f158 %.2f; r50 %.3f arcsec; q %.2f; growth %.2f (stars %.2f); conditional Re %.2f kpc, M158 %.1f at z=%.4f (NSC J174254+725319); nsn5_f158 %s, date span %.1f d; nearest SIMBAD %.0f arcsec, nearest NED %.1f arcsec" % (
        r.ra, r.dec, r.m158_ap, (r.m_f106 - r.m_f158) if np.isfinite(r.get("m_f106", np.nan)) else np.nan,
        r.r50_f158, r.q_f158, r.growth, r.star_growth_med, r.re_dec_kpc, r.M158_cond, r.cluster_z,
        r.nsn5_f158, r.date_span_d, r.simbad_minsep_as, r.ned_minsep_as))
claim = ("A search for ultra-compact dwarf / compact elliptical candidates (resolved but compact, red, m158_ap 19-24.5) "
         "in Roman commissioning programs 1049, 1062, 1084 and 1061 finds no established new population. The frozen v2 catalogue cuts pass "
         "21,783 sources (1049: 10,051 against colour-shuffled controls 10,171-10,290, i.e. no excess; 1062: 3,104 vs 1,927-1,961; 1084: 5,865 vs 3,151-3,308; "
         "1061: 2,763 vs 2,189-2,211), dominated by ordinary small galaxies. Restricting to sources within 90 arcsec of a known cluster with a NED redshift "
         "(600 arcsec of Abell 3128 in 1061) and conditional physical sizes 0.03-1.20 kpc at the cluster redshift leaves 713 passers, every one pixel-checked "
         "in Roman L3 F158 coadds. All 183 in 1049 match a known COSMOS galaxy within 5 arcsec. In 1084, 10 sources pass every applicable frozen check "
         "(compact pixel profile, no SIMBAD/NED/Skydex match within 5 arcsec, multi-visit detections so the latent-image test does not apply) and are listed as "
         "tentative apparent-size candidates near NSC J174254+725319; all are consistent with ordinary faint cluster galaxies and no new UCD/cE population is claimed. "
         "In 1061, 175 compact pixel passers have no 5 arcsec catalogue match but rest on a single visit, so the required latent-image test was not run and they are not claimed.")
short = "Compact red search in Roman 1049/1062/1084/1061: no established UCD/cE population; 10 tentative 1084 candidates"
figs = pd.read_csv(OUT + "/figure_manifest.csv")
cut_lines = []
for _, f in figs.iterrows():
    lab = "Program %s RA %.4f Dec %+.4f: L3 F158 stamp (110 px, about 6 arcsec across), red cross at catalogue position; class %s; verdict %s" % (
        f.prog, f.ra, f.dec, f.pixel_class, f.verdict)
    cut_lines.append("  - src: findings/assets/%s/%s\n    label: %s" % (ID, f.file, q(lab)))
surv_fig = "ex_1084_compact-galaxy_can_265.8242_72.9465.webp"
fm = []
fm.append("---")
fm.append("id: " + ID)
fm.append("name: 'Roman commissioning fields: compact galaxy (UCD/compact-elliptical) candidate search and its limits'")
fm.append("short_description: " + q(short))
fm.append("claim: " + q(claim))
fm.append("claim_type: null-result")
fm.append("status: candidate")
fm.append("kind: compact-galaxy-search-limits")
fm.append("moving: false")
fm.append("discoverer: '@pmcao, Anna Cao, Alex Cao'")
fm.append("discovered_date: '2026-12-12'")
fm.append("viewer: figure")
fm.append("images:")
fm.append("  cutout: null")
fm.append("  cutout_label: null")
fm.append("  cutouts:")
fm.extend(cut_lines)
fm.append("  crosshair: false")
fm.append("  fov_arcsec: 6.1")
fm.append("  survey: auto")
fm.append("  blink_surveys: []")
fm.append("  scale_label: about 6 arcsec across")
fm.append("  figure: findings/assets/%s/%s" % (ID, surv_fig))
fm.append("  figure_caption: " + q("Program 1084 tentative candidate at RA 265.824234, Dec +72.946498 in the Roman L3 F158 coadd: resolved fuzzy profile (growth 2.17 against star median 1.33), red cross at the catalogue position, circles at 0.2, 0.4 and 1.0 arcsec"))
fm.append("coords:")
fm.append("  ra_deg: null")
fm.append("  dec_deg: null")
fm.append("  epoch_mjd: null")
fm.append("identifiers:")
for p in ["Roman WFI program 1049", "Roman WFI program 1062", "Roman WFI program 1084", "Roman WFI program 1061"]:
    fm.append("- " + p)
fm.append("summary_rows:")
fm.append("- label: Searched (master sources)")
fm.append("  value: '1,338,573 (1062), 3,285,788 (1084), 353,742 (1049), 495,068 (1061)'")
fm.append("  dim: per-visit L3 sky-cell L4 catalogues linked per cell (seeds at S/N at least 5), F158 aperture photometry")
fm.append("- label: Frozen v2 passers (real / colour-shuffled K1)")
fm.append("  value: '1062: 3,104 / 1,927-1,961; 1084: 5,865 / 3,151-3,308; 1049: 10,051 / 10,171-10,290; 1061: 2,763 / 2,189-2,211 (total 21,783)'")
fm.append("  dim: red, resolved-but-compact (r50 at most 0.30 arcsec, q at most 2.45, ext at least 0.50), 19.0 to 24.5 mag; size-shuffled K2 counts in tables.txt")
fm.append("- label: Cluster-associated A3 passers, all pixel-checked")
fm.append("  value: '713 (1049: 183, 1061: 514, 1084: 16, 1062: 0); centres with NED z: 20 of 130'")
fm.append("  dim: within 90 arcsec of a known cluster with a NED redshift (600 arcsec of Abell 3128, z=0.060141, in 1061) and conditional size 0.03-1.20 kpc, M158 -21 to -11")
fm.append("- label: Pixel verdicts (L3 F158 coadd growth vs same-cell stars)")
fm.append("  value: 'compact-galaxy candidate 619, artefact 88, normal galaxy 6 (of 713)'")
fm.append("  dim: '1049: 164/13/6; 1061: 440/74/0; 1084: 15/1/0'")
fm.append("- label: Known-object matches within 5 arcsec (SIMBAD/NED/Skydex)")
fm.append("  value: '496 of 713 (1049: 183/183, 1061: 308/514, 1084: 5/16)'")
fm.append("  dim: SIMBAD Harvard TAP and NED TAP box queries with Abell 3128 / NGC 1316 controls; Skydex index (639 findings) 24 matches")
fm.append("- label: Tentative survivors")
fm.append("  value: '10 in 1084 (multi-date, latent test not applicable); 175 in 1061 pending the latent test and not claimed'")
fm.append("  dim: conditional on assumed cluster membership; consistent with ordinary faint cluster galaxies")
fm.append("credit:")
fm.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP) and NED (TAP); Skydex index.'")
fm.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
fm.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
fm.append("data:")
fm.append("  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084, 1061")
fm.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
fm.append("viewer_data:")
fm.append("  export_pill: No established UCD/cE population; 10 tentative 1084 candidates, 175 in 1061 pending latent test")
fm.append("reproduce:")
fm.append("  command: 'See attached scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the public bucket catalogues.'")
fm.append("  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues and L3 coadd images (anonymous read-only range requests); SIMBAD Harvard TAP and NED TAP box queries'")
fm.append("---")
body = """
## What was searched

Programs 1062 (Euclid Deep Field South), 1084 (PFAC deep field), 1049 (COSMOS, F062+F158 only) and 1061 (Abell 3128 field). Per-visit L3 sky-cell L4 catalogues were linked per cell exactly as in the high-redshift master build (seeds at aperture S/N at least 5, 3-pixel linking, per-filter inverse-variance fluxes): 1,338,573 master sources in 1062, 3,285,788 in 1084, 353,742 in 1049 and 495,068 in 1061. The frozen target is an ultra-compact dwarf or compact elliptical at apparent level only: measurably resolved compared with stars, still compact, and red. No distance is available for field sources, so no physical size is claimed there; physical sizes below are conditional on assumed membership of a known cluster with a redshift (Amendments A1-A3 in the attached rules file, each written after aggregate counts only and before any individual candidate was examined; A4 is a technical coadd-key fix, see Pixel verification).

## Real against controls

The final (v2) catalogue cuts are: repeated detection (at least two visit coadds, or at least two dates, or - for the single-visit 1061 cells - S/N at least 5 in at least three filters); 19.0 to 24.5 mag in F158 aperture photometry; magnitude-binned star-locus size cuts (r50 above the per-bin star median plus 4 sigma and at most 0.30 arcsec, concentration q above the star locus and at most 2.45, catalogue extended fraction at least 0.50); and a red colour (F106-F158 at least 0.40 with F158-F184 at most 1.00 in 1062/1084; F062-F158 at least 0.90 in 1049/1061). They pass 21,783 sources in total. Colour-shuffled controls (K1, three realisations) give 1,927-1,961 in 1062, 3,151-3,308 in 1084, 10,171-10,290 in 1049 and 2,189-2,211 in 1061, so the 1049 field shows no excess at all and the other fields show an excess of red compact sources that is fully consistent with ordinary small red galaxies at unknown redshift. Size-shuffled controls (K2) give 2,517, 3,740, 10,140 and 2,562 respectively; the star-locus box (K3) contains 539, 419, 5,115 and 4,484 sources, the point-source contaminant reservoir in the same colour/magnitude box. A first version of the cuts (v1) passed 6,041 sources in 1049 alone against similar control counts and was discarded under Amendment A1.

Because an isolated field source in this box cannot be separated from a normal small galaxy without a distance, the claiming branch (Amendment A3) requires association with a known cluster: within 90 arcsec of a wave-1 cluster centre with a NED redshift (20 of 130 centres have one: all 15 in 1049, 5 of 57 in 1084, none of 58 in 1062, so 1062 contributes no candidates), or within 600 arcsec of Abell 3128 (z = 0.060141) in 1061, plus conditional cuts at that redshift (deconvolved half-light radius 0.03-1.20 kpc, conditional M158 between -21 and -11). This leaves 713 passers: 183 in 1049, 514 in 1061 and 16 in 1084.

## Known objects

Checks were run on 2026-12-12 by batched TAP box queries (SIMBAD Harvard mirror and NED), controlled first: a 600 arcsec SIMBAD cone on Abell 3128 returns 300 rows and a NED cone on NGC 1316 returns the NGC 1316 group, so both query paths are confirmed before any box result is used. Within 5 arcsec, 496 of the 713 passers match a catalogued object: all 183 in 1049 (COSMOS2015/NED galaxies, most with redshifts), 308 of 514 in 1061 (NED/WINGS/WISEA galaxies and cluster members), and 5 of 16 in 1084 (three WISEA objects in NED and Skydex table matches). The Skydex index as of 2026-12-12 (639 findings) matches 24 of the 713 within 5 arcsec. No passer matches a catalogued globular cluster, UCD or compact elliptical by type in SIMBAD/NED; matches are galaxies and survey counterparts. "No match within 5 arcsec" means unmatched in these catalogues, not certified new: SIMBAD is very sparse in the PFAC field (8 rows in the 1084 cluster box) and NED completeness at m158 22-24 is limited, so absence of a match is weak evidence.

## Pixel verification

Every one of the 713 A3 passers was measured in the Roman L3 F158 sky-cell coadd covering it (range-read from the public bucket; no images retained): radial growth (flux ratio between 0.4 and 0.2 arcsec apertures) against at least five same-cell catalogue stars, large-radius fraction, moment elongation and position angle, nearest catalogue neighbour, and bright-star spike alignment. Classes: compact-galaxy candidate 619 (1049: 164, 1061: 440, 1084: 15), artefact 88 (a neighbour within 1 arcsec or spike alignment) and normal galaxy 6 (all in 1049). The attached stamps show one example of each class and the 1084 survivors. One technical fault is recorded (Amendment A4): the first 1084 run selected a 4.8 MB partial coadd for one cell, giving NaN growth for its 12 passers; the script was fixed to select the largest F158 coadd per cell (no threshold changed), the cell was rerun (all 12 then classify as compact-galaxy candidates at pixel level), and the superseded first-run table is reported in the attached tables.

## Tentative candidates in program 1084 (10)

Ten sources near NSC J174254+725319 (NED z = 0.1615) pass every applicable frozen check: compact pixel profile, no SIMBAD/NED/Skydex match within 5 arcsec (nearest NED object 5-17 arcsec away), and detections in four F158 visit coadds over a multi-day span, so they rest on multi-visit coadds and the latent-image test for single-visit sources does not apply. Conditional on (unproven) cluster membership their deconvolved half-light radii are 0.43-0.73 kpc and M158 is -16.0 to -17.4, in the compact-elliptical size/luminosity range; they are equally consistent with ordinary faint cluster elliptical galaxies, which is the more likely interpretation for most of them. They are listed as tentative apparent-size candidates only, with no distance, spectrum or class claim:

""" + "\n".join("- " + s for s in surv_lines) + """

## Program 1061: pending, not claimed (175)

All 514 passers in 1061 rest on a single visit coadd per sky cell (detected in at least three filters, one date). Of these, 440 are compact at pixel level and 175 have no catalogue match within 5 arcsec. For single-date/single-visit sources the frozen rules require the predecessor-exposure latent-image test (checking the same detector pixel in the preceding one or two exposures for a saturated star, following the transients2 reference method) before any claim. That test was not run for these coadd-level sources - it requires mapping each coadd position back through the per-exposure WCS and context maps of the visit, which the master catalogue does not carry - so the latent applicability for every 1061 passer is recorded as REQUIRED and none of the 175 is claimed. Multi-filter detection does not remove this requirement: latent images of a saturated star appear at the same sky position in every filter of a visit set. In 1049 (at least two visit coadds, median date span about 19 days) and 1084 (four visit coadds) the latent test is not applicable for the same reason in reverse: a latent persists for one to two exposures, not across visits weeks apart.

## Sensitivity and limitations

Catalogue-level only, as frozen: no pixel-level injection through the L4 extraction was done (that would require L2 reprocessing), and this is stated plainly rather than hidden. The quantitative limit is the star locus: at m158 19-22 the per-bin star r50 scatter is about 0.003-0.006 arcsec and q scatter about 0.01-0.03, so the resolved-size threshold (star median plus 4 sigma) sits near r50 0.15 arcsec; at m158 23-24.5 the scatter grows by an order of magnitude and the locus is unstable, which is why the search stops at 24.5 mag and why most passers are faint galaxies rather than a clean compact population. The search is sensitive only to cluster-associated compact sources with conditional sizes 0.03-1.20 kpc; isolated field compact ellipticals, larger compact ellipticals (catalogue r50 above 0.30 arcsec excluded by Amendment A1), and any source in a field whose cluster centres lack a NED redshift (all of 1062) are out of scope by design. Membership of the 1084 candidates in NSC J174254+725319 is assumed, not measured.

## What was not checked

- The latent-image test for the 514 single-visit 1061 passers (175 compact and catalogue-unmatched): required before any claim, not run, reason above. Those sources are therefore pending, not candidates.
- TNS (via the Fink mirror) was not applicable: these are persistent coadd sources, not transients.
- Gaia and other astrometric catalogues were not queried; SIMBAD/NED/Skydex within 5 arcsec (and cluster types within 120 arcsec) are the known-object checks run, each with a must-return control.
- No spectroscopy or independent distance exists for any passer; conditional sizes assume the nearest NED-redshift cluster centre.
- Pixel-level injection completeness through the L2/L4 extraction was not measured (catalogue-level selection function only, per the frozen rules).

## Reproduce

The attached code bundle contains the master builders, the v2 selection with its three controls, the environment and cluster-redshift (A3) steps, the batched SIMBAD/NED/Skydex known-object checker, the pixel verification script, the verdict merger, the figure converter and this entry generator, plus the rules file with Amendments A1-A4 and the output tables (selection/control counts per field, A3 counts, known-match counts, pixel classes, verdicts, the 10 tentative 1084 candidates and the pending-latent 1061 count). `run_all.sh` lists the commands in order. L3 coadd images are not bundled; the pixel script range-reads only the needed sky cells from the public bucket. One stamp file collided in naming (712 stamp files for 713 passers); the pixel table has all 713 rows.
"""
fm.append(body)
open(OUT + "/" + ID + ".md", "w").write("\n".join(fm) + "\n")
# tables.txt
T = []
def sec(name, text):
    T.append("### " + name + "\n" + text.strip() + "\n")
sec("selection_summary_v2 (per program)", json.dumps(v2, indent=1, default=str)[:12000])
sec("env_summary_A2", json.dumps(env, indent=1))
sec("A3_summary", json.dumps(a3, indent=1))
sec("verdict_summary", json.dumps(VS, indent=1, default=str))
sec("cluster_centres_with_z", Z[np.isfinite(Z.z)].to_csv(index=False))
sec("survivors_1084", S[["prog", "ra", "dec", "cell", "m158_ap", "r50_f158", "q_f158", "ext_f158", "nsn5_f158", "ndet_f158", "date_span_d", "cluster_name", "cluster_z", "re_dec_kpc", "M158_cond", "growth", "star_growth_med", "frac18", "neighbour_min_arcsec", "simbad_minsep_as", "ned_minsep_as"]].to_csv(index=False))
sec("known_log", open("work/muse_compactgal/results/known_log.txt").read())
sec("pixel_counts", V.groupby(["prog", "pixel_class"]).size().to_string())
sec("pending_latent_1061", "compact pixel passers with no 5arcsec catalogue match, single-visit, latent test REQUIRED and not run: %d\nFirst 5 by ra:\n%s" % (len(PEND), PEND.sort_values("ra")[["ra", "dec", "m158_ap", "r50_f158"]].head(5).to_csv(index=False)))
sec("faults", "v1 selection (1049 flood 6041) superseded by A1. First A2 env run (int-prog bug, 4123) superseded by A2a. First A3 run (60arcsec NED cone, 183 passers 1049-only, plus a 1061 NaN bug) superseded by A3a/A3b. First 1084 pixel run (partial 4.8MB coadd for cell 270p72x67y65, 12 NaN growth) superseded by Amendment A4 rerun (largest coadd per cell). 712 stamp PNG files for 713 pixel rows (one filename collision at 4-decimal rounding).")
open(OUT + "/tables.txt", "w").write("\n".join(T))
print("wrote", OUT + "/" + ID + ".md", "survivors", len(S), "pending", len(PEND))
print("short_description chars", len(short))
