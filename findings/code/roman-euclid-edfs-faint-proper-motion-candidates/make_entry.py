"""Assemble the draft Skydex batch entry for the Euclid Deep Field South proper-motion candidates from body.md and the
files written by make_tables.py. usage (from the project root): python skydex/pm/edfs-pm-batch/make_entry.py"""
import json, yaml, os
ID = "roman-euclid-edfs-faint-proper-motion-candidates"
D = "skydex/pm/edfs-pm-batch/"
series = json.load(open(D + "plot_series.json"))
A = "findings/assets/%s/" % ID
front = dict(
    id=ID, name="Faint moving stars in Euclid Deep Field South: Euclid 2024 to Roman 2026", batch_count=10,
    short_description="10 faint stars moving 41 to 73 mas/yr between Euclid 2024 and Roman 2026, each also displaced in 2012-2019 images",
    claim=("Comparing Roman positions of 2026 with Euclid Q1 positions of 2024 in Euclid Deep Field South (0.62 deg2, a baseline of only 2.08 years, floor 7 to 15 mas/yr per axis) finds 10 stars without a Gaia proper motion that move at 41 to 73 mas/yr. "
           "Each is displaced by the predicted amount in DECam images of about 2016 to 2019, and the 8 red ones also in VISTA images of 2012. "
           "Two are white-dwarf candidates (VIS 22.1 and 22.7), three are either halo subdwarfs or cool white dwarfs, and five are M dwarfs. Motions below about 40 mas/yr are not detectable with this baseline."),
    claim_type="new discovery", status="candidate", kind="proper-motion-catalog", moving=False,
    discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-11", viewer="data-plot",
    images=dict(cutouts=[dict(src=A + "lead_decam_griz_2016.webp", label="Lead white-dwarf candidate · DECam g+r+i+z coadd (Legacy Surveys DR10) · about 2016 · the star is north-east of the cross-hair"),
                         dict(src=A + "lead_euclid_vis_2024.webp", label="Lead white-dwarf candidate · Euclid VIS · 2024-09"),
                         dict(src=A + "lead_roman_f106_2026.webp", label="Lead white-dwarf candidate · Roman WFI F106 · median of 3 exposures, 2026-09/10 · the star is in the cross-hair")],
                cutout_label="Roman J035529.39-492212.9 · N up, E left, 8 arcsec across · cyan cross-hair: position in 2026 in every panel · orange ticks: DR10 catalogue position", crosshair=False, fov_arcsec=8.0,
                scale_label='0.77" moved in about 10 yr'),
    coords=dict(ra_deg=58.872464, dec_deg=-49.370254, epoch_mjd=61318.5),
    identifiers=["Roman J035529.39-492212.9 (lead object, white-dwarf candidate)", "Roman J035605.09-492712.5 (second white-dwarf candidate)", "Euclid Deep Field South, Roman program 1062"],
    summary_rows=[
        dict(label="baseline", value="2.08 yr", dim="Euclid VIS 2024-09-05/06 to Roman 2026-09-29 and 10-11"),
        dict(label="noise floor", value="7 to 15 mas/yr", dim="per axis, from galaxies; 5 sigma needs 42 to 76 mas/yr"),
        dict(label="Gaia control", value="slope 0.98 and 1.00, scatter 3.9 mas/yr", dim="1,074 stars"),
        dict(label="recovered at 60 to 400 mas/yr", value="0.87 to 0.95", dim="injections into clean stars; 0.38 at 40 to 50 mas/yr"),
        dict(label="candidates", value="2 white dwarfs, 3 ambiguous, 5 M dwarfs", dim="each on track in DECam pixels; 8 also in VISTA VHS 2012"),
        dict(label="lead white-dwarf candidate", value="72.7 ± 5.0 mas/yr", dim="VIS 22.09; 5,100 K blackbody; about 310 pc if 0.6 solar masses")],
    viewer_data=dict(export_pill="10 faint moving stars · Euclid 2024 to Roman 2026",
                     plot=dict(mode="scatter", x_label="VIS − F158 (AB)", y_label="Reduced proper motion H = VIS + 5 log μ + 5", invert_y=True, legend_pos="bottom-left", series=series)))
F = "findings/code/%s/" % ID
files = [("edfs_candidates.csv", "The 10 candidates, 2 further movers outside the pre-registered list and 3 rejected objects: positions, the motion from each pair of epochs, photometry, tests, inferred distances"),
         ("edfs_epochs.csv", "Position of each object at each epoch, relative to its Roman position"),
         ("final_summary.txt", "Final table as text, with counts"),
         ("RULES_preregistered_2026-12-11.txt", "Rules written before any displacement was computed, with dated amendments (field B: A8 to A10d)"),
         ("summary.txt", "Baseline, galaxy scatter, Gaia control, thresholds"), ("cutflow.txt", "Cut flow: stars and galaxy control"), ("noise_model.csv", "Galaxy displacement scatter against magnitude"),
         ("injection_efficiency.txt", "Injection through the matching: recovered fraction against motion and magnitude"),
         ("recovery.txt", "Blind recovery of Gaia stars above threshold and of SIMBAD objects"), ("gaia_recovery.csv", "The 102 Gaia stars above threshold, one row each"), ("simbad_recovery.csv", "SIMBAD objects in the field, one row each"),
         ("band_test.txt", "Band test: motions with Roman positions from one filter group"), ("nisp_epoch.txt", "Same-band test with Euclid NISP"),
         ("third_epoch.txt", "DR10 catalogue test"), ("third_epoch_null.txt", "DR10 catalogue test, enlarged galaxy control"),
         ("decam_pixel.txt", "DECam pixel test, with the Gaia and galaxy controls"), ("decam_pixel_null.txt", "DECam pixel test, enlarged galaxy control"),
         ("epochs_fit_candidates.txt", "All epochs and a straight-line fit for the 10"), ("epochs_fit_others.txt", "The same for the 5 other objects"), ("vhs_gaia_control.txt", "VISTA VHS epoch tested on 12 Gaia stars"),
         ("cand_known.csv", "SIMBAD, CatWISE, Gaia and Skydex checks for the 10 (first run)"), ("cand_known_controls.txt", "Controls of that run"),
         ("final_known.csv", "The same checks repeated for 12 objects (SIMBAD did not answer)"), ("final_known_controls.txt", "Controls of the repeat"), ("ten_vizier.txt", "VizieR mirror checks (unreliable answers; treated as not checked)"),
         ("run_all.sh", "Command sequence (field B part)"), ("make_tables.py", "Tables of this page"), ("make_entry.py", "Assembles this entry")] + \
        [(f, l) for f, l in [("pmlib.py", "Shared helpers"), ("pmcore.py", "Frame tie, noise model, significance"), ("euclid_first.py", "First-epoch catalogue from Euclid Q1"), ("02_fetch_gaia.py", "Gaia DR3"), ("03_roman_master.py", "Roman master catalogue"),
                             ("20_fetch_euclid_q1.py", "Euclid Q1 MER catalogue"), ("20b_euclid_dates.py", "Euclid observation dates"), ("21_euclid_pm.py", "Measurement, cut flow, controls"),
                             ("22_euclid_third_epoch.py", "DR10 catalogue test"), ("25_euclid_products.py", "First candidate table"), ("26_euclid_inject.py", "Injections"), ("27_euclid_recovery.py", "Blind recovery"),
                             ("28_euclid_band.py", "Band test"), ("29_euclid_epochs.py", "VHS, DR10, Gaia, CatWISE epochs and fit"), ("30_decam_cutouts.py", "DECam, Euclid and Roman cutouts"), ("31_decam_cutout_batch.sh", "Cutout commands"),
                             ("32_decam_pixel_epoch.py", "DECam pixel test"), ("33_euclid_vizier.py", "VizieR mirror checks"), ("34_euclid_null_control.py", "Enlarged zero-motion control"), ("35_nisp_epoch.py", "NISP same-band test"),
                             ("36_euclid_final.py", "Final table"), ("37_vhs_control.py", "VHS control on Gaia stars"), ("12_known_checks.py", "Known-object checks")]]
front["reproduce"] = dict(command="sh %srun_all.sh" % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs="Roman WFI program 1062 L4 per-exposure catalogues and L2 calibrated images (STScI public bucket, stpubdata/roman/public/1062); Euclid Q1 MER catalogue and VIS and NISP mosaics (IRSA); Legacy Surveys DR10 catalogue and coadd cutouts (Legacy Surveys viewer); VISTA VHS (ESO catalogue service); Gaia DR3 (ESA); CatWISE2020 (IRSA); SIMBAD")
front["credit"] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1062 'CAR-915: Early Demonstration of HLTDS observation strategy and performance' (PI Rebekah Hounsell), data processed and served by the Roman Science Operations Center at STScI (MAST); ESA Euclid Quick Release Q1 (VIS and NISP), via IRSA; DECam imaging (Dark Energy Survey and others) as processed by the DESI Legacy Imaging Surveys DR10; VISTA Hemisphere Survey (ESO); Gaia DR3 (ESA)",
                       measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products",
                       found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
front["data"] = dict(survey="Roman Space Telescope WFI commissioning data, program 1062 (Euclid Deep Field South), with Euclid Q1 as the first epoch", release="First public Roman commissioning release; bucket listing of 2026-12-11",
                     usage_rules="Public, non-proprietary data. Cutouts are derived from the public Roman L2 images, the public Euclid Q1 mosaics and the public Legacy Surveys DR10 coadds.")
front["known_check"] = dict(date="2026-12-12", sources=[
    "SIMBAD (Harvard mirror), 2026-12-11 22:56 UTC: cone of 6 to 7 arcsec around each of the 10 (control position returned rows): no object",
    "SIMBAD field query of all proper-motion stars, white dwarfs, brown dwarfs and low-mass stars (26 objects, 12 in the footprint): none is one of the 10; the recoveries are described under Evidence",
    "Gaia DR3 (ESA archive, control returned a row): 9 of the 10 have no source; Roman J035632.75-485409.6 has source 4831328141979312640 (G 20.95) without a proper motion or parallax",
    "CatWISE2020 (IRSA, control returned a row): 8 of the 10 have a source within the search radius (not the two white-dwarf candidates); the CatWISE motions have errors of 23 to 129 mas/yr and decide nothing",
    "Hubble Source Catalog v3 (MAST): no detections within 3.6 arcsec of any of the 10",
    "Skydex position index (commit 1be0beb, 463 findings, refreshed 2026-12-12 00:12 UTC): none of the 10, nor of the two further movers, within 30 arcsec of an entry. Entries in this field (roman-j035439-492257-transient, roman-pfac-sn149014, roman-wfi-lens-candidates-hendrik, roman-wfi-transients-hendrik, roman-dark-remnant-4829970416919005824) are other objects. The entry euclid-roman-edfn-white-dwarf-candidates is in the northern deep field; its method is compared in the text",
    "NOT CHECKED: the NOIRLab Data Lab tables (NOIRLab Source Catalog DR2, DELVE DR2, DES DR2) returned database connection errors; VizieR at CDS returned 'Page unavailable' and its CfA mirror gave inconsistent answers between repeats (DES DR2 rows once, for one object, agreeing with the DR10 position to 12 mas; white-dwarf and ultracool-dwarf catalogue cones returned no rows but their control cones were not stable), so no VizieR result is claimed; a repeat of the SIMBAD cones at 23:55 UTC, extended to the two further movers, timed out; the Montreal White Dwarf Database; published lists not indexed by SIMBAD; the Transient Name Server (refuses scripted requests; not relevant to stars with decade-long detections)"],
    result="None of the 10 is in SIMBAD, and none has a Gaia DR3 proper motion. One has a Gaia DR3 position. Literature not indexed by SIMBAD was not searched.")
front["reported_to"] = "not yet"
open(D + ID + ".md", "w").write("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + "---\n\n" + open(D + "body.md").read())
print(len(front["short_description"]), os.path.getsize(D + ID + ".md"))

# attach: every file named in reproduce.files goes to code/
import shutil
os.makedirs(D + "code", exist_ok=True)
for a, _ in files:
    src = D + a if os.path.exists(D + a) else ("work/pm/" + a if os.path.exists("work/pm/" + a) else "code/pm/" + a)
    shutil.copy(src, D + "code/" + a)
print(len(files), "files attached; largest:", max((os.path.getsize(D + "code/" + a), a) for a, _ in files))
