"""Assemble the T03 follow-up (prism null result, class fits, RAPID correction) from followup_body.md and the small tables
next to it.  Run from the project root:  .venv/bin/python skydex/t03/followup/make_followup.py
Writes skydex/t03/followup/prism-null-and-classification.md.  No measurement is made here; the plot is the attached table."""
import csv, yaml

P = "roman-j035439-492257-transient"; SL = "prism-null-and-classification"; D = "skydex/t03/followup/"
C = "findings/followups/%s/code/%s/" % (P, SL); A = "findings/followups/%s/assets/%s/" % (P, SL)

front = dict(
    parent=P, id=SL,
    title="No prism spectrum or redshift; class still open; RAPID reported eight transients in this field, not three",
    kind="follow-up", author="@pmcao, Anna Cao, Alex Cao", date="2026-12-11",
    summary=("Twelve Roman prism exposures show only the neighbouring galaxy's continuum: no line, no redshift, and the candidate is too "
             "faint to extract. Fits allow Type Ia, II or stripped-envelope. RAPID reported eight transients in this field, not three; "
             "all eight brightened."))
front["credit"] = dict(
    observed_by=("Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1062 'CAR-915: Early Demonstration of HLTDS "
                 "observation strategy and performance' (PI Rebekah Hounsell); data processed and served by the Roman Science Operations "
                 "Center at STScI (MAST). RAPID transient reports: Transient Name Server, read through the Fink broker's public copy. "
                 "Rubin alerts: ALeRCE broker. Galaxy redshift estimates: Euclid (ESA) via IRSA, Legacy Surveys."),
    measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products",
    found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
front["evidence"] = [
    dict(label="Prism data", value="12 exposures of 303 s (6 on 2026-09-29, 6 on 2026-10-11), public only as Level-1 ramps; reduced here from the raw reads"),
    dict(label="Candidate in the prism", value="expected signal-to-noise 0.4 to 0.6 per resolution element; trace 0.4 to 2.5 px from the galaxy's; date difference consistent with zero in four bands"),
    dict(label="Neighbouring galaxy in the prism", value="continuum at signal-to-noise 9.7 per resolution element in 3636 s; highest line peak 2.5 sigma (80 percent of blank spectra are higher); no break; no redshift"),
    dict(label="Photometry, measured again", value="within +0.08 to -0.04 mag of the parent entry in six filters; 2026-09-29 flux 13.0 ± 3.2 nJy is 2.1 sigma against ring positions"),
    dict(label="Class fits", value="Ia, II and stripped-envelope allowed with or without the galaxy's photo-z; IIn and superluminous excluded or disfavoured; label: unclassified"),
    dict(label="RAPID in this field", value="8 transients with discovery date 2026-10-11, at 374 to 1700 arcsec; all brightened in 6 of 6 filters (22 to 306 sigma); 7 on a galaxy"),
    dict(label="Blind re-search, frozen cuts", value="recovers the candidate (tier 1, four filters) and 4 of 12 known transients in the field; 7 of the 8 missed have no usable catalogue row, 1 fails row-quality cuts"),
    dict(label="Alert and name checks", value="Transient Name Server (Fink mirror, 30 arcsec) and Rubin alerts (ALeRCE, 5 arcsec): nothing at the position; controls returned"),
]
front["images"] = dict(figure=A + "spec_prism_spectrum.webp",
                       figure_caption="Prism spectrum of the neighbouring galaxy per visit and combined, and the date difference against the candidate's imaging fluxes")

files = [  # (file name in the code directory, label of at most 120 characters)
    ("spec_run_all.sh", "Prism: commands in the order they were run"),
    ("cls_run.sh", "Photometry and class fits: commands in the order they were run"),
    ("make_followup.py", "Assembles this follow-up from followup_body.md and the tables"),
    ("followup_body.md", "Text of this follow-up before the front matter is added"),
    ("spec_prism_exposures.csv", "The 12 prism exposures covering the position"),
    ("spec_prism_bands.csv", "Band averages of the blended galaxy and candidate spectrum per visit"),
    ("spec_prism_epoch_difference.csv", "Date difference of the blend against the same difference for field galaxies"),
    ("spec_host_prism_spectrum.csv", "Prism spectrum of the neighbouring galaxy: all visits, before, after, difference"),
    ("spec_host_line_limits.csv", "Line statistic and 5 sigma limits at the published redshift candidates"),
    ("t03_prism_summary.txt", "Prism analysis log: trace offsets, flux controls, noise, line search, continuum shape"),
    ("cls_photometry.csv", "Forced photometry of the candidate on both dates against the parent entry's values"),
    ("cls_ring_test.csv", "Same photometry at 12 positions on a ring around the neighbouring galaxy"),
    ("cls_class_table.csv", "Class fits with the galaxy's photo-z as a prior and with free redshift"),
    ("cls_class_table_variants.csv", "Class fits under six other redshift and error assumptions"),
    ("cls_chi2_vs_z.csv", "Chi-square of each class against redshift"),
    ("cls_decam_2013_2014_entries.csv", "The three DECam single-exposure entries of 2013-2014 and the CCD pixel of the feature"),
    ("RULES_classification.txt", "Classification rules fixed before the fits, with dated amendments"),
    ("sim_C.csv", "Simulated objects with the candidate's sampling: fit results per class"),
    ("rapid1062_photometry.csv", "Forced photometry of the eight RAPID transients on both dates, six filters, with nearest extended source"),
    ("rapid_2026_tns_mirror.csv", "RAPID entries in the Fink copy of the Transient Name Server (11 objects; 8 in this field)"),
    ("known_recovery_1062.csv", "Recovery of known transients by the catalogue-level search with frozen cuts"),
    ("akho_forced.csv", "Forced photometry of AT 2026akho on both dates"),
    ("rubin_cone_t03.csv", "Rubin alert query at the position and at the control position"),
    ("CUTS_v2_2026-12-11.txt", "Search cuts frozen on 2026-12-11, with dated amendments"),
    ("spec_uncal_rate.py", "Reduce a Level-1 prism ramp to a count-rate image"),
    ("spec_lib.py", "Combine rate images, rectify a trace, apply the prism sensitivity"),
    ("spec_t03_trace.py", "Trace geometry of the prism from field stars"),
    ("spec_t03_cal.py", "Trace position, wavelength anchor and flux scale per visit, from stars"),
    ("spec_t03_extract.py", "Extraction of the blend with blank-sky, known-flux and galaxy-difference controls"),
    ("spec_t03_report.py", "Combination, expected signal-to-noise, line search, figures"),
    ("spec_t03_followup.py", "Writes the prism tables and figures"),
    ("spec_probe_1062.py", "Finds the program 1062 prism exposures missing from the MAST observation table"),
    ("spec_coverage.py", "Which prism or grism exposures cover a position"),
    ("spec_build_index.py", "Index of dispersed exposures in the public bucket, with footprints"),
    ("spec_caom_dump.py", "MAST observation table rows for prism and grism"),
    ("spec_calio.py", "Range reader for arrays of dispersed Level-2 files"),
    ("spec_hf_fetch.py", "Prism images of another known transient (listed in the run script; not used in this follow-up)"),
    ("spec_hf_extract.py", "Prism spectrum of another known transient (not used in this follow-up)"),
    ("cls_cover.py", "Which imaging detector-exposures contain a position"),
    ("cls_lightcurve.py", "Forced-photometry light curves at fixed positions from Level-2 images"),
    ("cls_measure.py", "Measurement stage of the light-curve builder"),
    ("cls_host.py", "Nearest extended source and host rule in the Roman catalogues"),
    ("cls_hostz.py", "Host redshift table from external look-ups"),
    ("cls_redshift.py", "Redshift look-ups through public table services"),
    ("cls_rapid.py", "Two-date verdict table (brightened, faded, constant) for forced photometry"),
    ("cls_t03_ring.py", "Ring test of the flux at the position before detection"),
    ("cls_t03_decam.py", "DECam exposures behind the three 2013-2014 catalogue entries"),
    ("cls_fit.py", "Class fits: models, luminosity ranges, verdict rules"),
    ("cls_classify.py", "Driver for the class fits"),
    ("cls_t03.py", "Fits of the candidate under other redshift and error assumptions"),
    ("cls_sim.py", "Simulated objects for testing the rules"),
    ("cls_sim_summary.py", "Summary of the simulation test"),
    ("cls_objects.py", "Object list for the fits"),
    ("cls_objects_all.py", "Combined object list"),
    ("cls_table.py", "Classification table"),
    ("cls_validate.py", "Validation of the light-curve builder on known objects"),
    ("cls_t03_followup.py", "Writes the photometry and class tables and figures"),
    ("calio.py", "Range reader for arrays of Level-2 images in the public bucket"),
    ("t2lib.py", "Shared library of the catalogue-level search"),
    ("17_rubin_cone.py", "Rubin alert objects near a position, through ALeRCE"),
    ("tns_mirror.py", "Reader for the Fink copy of the Transient Name Server"),
]
front["reproduce"] = dict(command=None, files=[dict(path=C + f, label=l) for f, l in files],
                          data_inputs=("Roman Level-1 prism ramps of program 1062 from MAST; Roman Level-2 images and Level-4 catalogues from the public "
                                       "bucket; Transient Name Server through the Fink broker's public copy; Rubin alerts through ALeRCE; "
                                       "NED, SIMBAD, DESI DR1, Euclid catalogues at IRSA, Legacy Surveys viewer"))

# plot: the attached four-visit spectrum of the neighbouring galaxy, sample by sample, plus imaging fluxes already quoted in the text
rows = [r for r in csv.DictReader(open(D + "spec_host_prism_spectrum.csv")) if 800 <= float(r["wl_nm"]) <= 1780]
series = [("Neighbouring galaxy, prism, four visits (3636 s), per wavelength sample", "#334155", "points",
           [[round(float(r["wl_nm"]) / 1000, 4), round(float(r["all_ujy"]), 2), round(float(r["all_err"]), 2)] for r in rows]),
          ("Neighbouring galaxy, imaging catalogue (Kron)", "#dc2626", "points", [[0.869, 0.58], [1.06, 1.46], [1.293, 2.17], [1.577, 3.10]]),
          ("Candidate, imaging on 2026-10-11", "#2563eb", "points", [[0.869, 0.17], [1.06, 0.19], [1.293, 0.18], [1.577, 0.15]]),
          ("Prism noise per resolution element, six exposures of 2026-10-11", "#94a3b8", "line",
           [[0.9, 0.54], [1.1, 0.36], [1.3, 0.32], [1.5, 0.32], [1.7, 0.34]])]
plot = "plot:\n  mode: spectrum\n  x_label: Wavelength (micron; zero point not verified against lines)\n  y_label: Flux density (micro-Jy)\n  y_ref: 0\n  legend_pos: top-left\n  series:\n"
for lab, col, sty, pts in series:
    plot += "  - label: '%s'\n    color: '%s'\n    style: %s\n    points:\n" % (lab, col, sty) + "".join("    - %s\n" % str(p) for p in pts)

for k in ("title",): assert 8 <= len(front[k]) <= 120, (k, len(front[k]))
assert 24 <= len(front["summary"]) <= 280, len(front["summary"])
assert len(front["images"]["figure_caption"]) <= 140
for f, l in files: assert len(l) <= 120, (f, len(l))
for e in front["evidence"]: assert len(e["label"]) <= 120
txt = "---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + plot + "---\n\n" + open(D + "followup_body.md").read()
meta = yaml.safe_load(txt.split("---\n")[1]); assert len(meta["plot"]["series"][0]["points"]) == len(rows) and meta["reproduce"]["files"][0]["path"].startswith(C)
open(D + SL + ".md", "w").write(txt)
print("wrote", D + SL + ".md", len(txt), "bytes; title", len(front["title"]), "summary", len(front["summary"]), "files", len(files), "plot points", len(rows))
