"""Assemble the draft Skydex batch entry for the Roman T-dwarf candidates from body.md, the tables written by
code/ucd/60_products.py and the files gathered by make_assets.py.
usage (from the project root): python skydex/ucd/roman-wfi-t-dwarf-candidates/make_entry.py"""
import json, yaml, os, glob, shutil
import pandas as pd
ID = "roman-wfi-t-dwarf-candidates"; D = "skydex/ucd/roman-wfi-t-dwarf-candidates/"; W = "work/ucd/"; Fn = W + "final/"
A = "findings/assets/%s/" % ID; F = "findings/code/%s/" % ID
C = pd.read_csv(Fn + "catalog.csv"); FT = pd.read_csv(Fn + "fields.csv"); series = json.load(open(Fn + "plot_series.json"))
N = json.load(open(D + "numbers.json"))                      # numbers quoted in the front matter; written by entry_numbers.py from the tables
new = C[C.status != "known"]; lead = new.sort_values("m_f129").iloc[0]; nnew = len(new)
P = pd.read_csv(D + "code/panels_index.csv"); S = pd.read_csv(D + "code/sheets_index.csv")
fmt_types = lambda r: "%s (T%s to T%s)" % (r.type_best, ("%g" % (r.spt_lo - 20)), ("%g" % (r.spt_hi - 20)))
cut = [dict(src=A + p.file, label="No. %d · %s · F129 %.2f · best type %s · Roman WFI, median of all exposures per filter%s · N up, E left, 4.4 arcsec per panel"
            % (p.no, p["name"], p.m_f129, p.type_best, " · bottom row: Euclid Y, J, H (2024)" if p.field in ("edfs1062", "nep_p00", "nep_p01") else "")) for _, p in P.iterrows()]
for sh, g in S.groupby("sheet"):
    cut.append(dict(src=A + "sheet_%02d.webp" % sh, label="Candidates no. %d to %d (one per row) · columns F062, F087, F106, F129, F158, F184; grey cell = filter not observed · N up, E left, 3.4 arcsec per cell" % (g.number.min(), g.number.max())))
front = dict(
    id=ID, name="%d T-dwarf candidates from six-band Roman photometry" % nnew, batch_count=int(nnew),
    short_description=N["short_description"], claim=N["claim"],
    claim_type="new discovery", status="candidate", kind="brown-dwarf-candidates", moving=False,
    discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-12", viewer="data-plot",
    images=dict(cutouts=cut, cutout_label="Roman WFI commissioning images · grey scale inverted · ticks mark the catalogue position", crosshair=False, fov_arcsec=4.4, scale_label="4.4 arcsec per panel"),
    coords=dict(ra_deg=round(float(lead.ra), 6), dec_deg=round(float(lead.dec), 6), epoch_mjd=round(float(lead.mjd), 2)),
    identifiers=["%s (brightest new candidate, F129 %.2f)" % (lead["name"], lead.m_f129)] + N["identifiers"],
    summary_rows=N["summary_rows"],
    viewer_data=dict(export_pill="%d T-dwarf candidates · Roman six-band colours" % nnew,
                     plot=dict(mode="scatter", x_label="F106 − F129 (AB)", y_label="F129 − F158 (AB)", legend_pos="top-left", series=series)))
tables = [("catalog.csv", "The catalogue: every kept candidate (new and known), position, six- or seven-band Roman photometry with limits, type range, distance range, chi-square margins, shape, Euclid photometry and motion where available, and what each catalogue check returned"),
          ("stageA_all.csv", "Every stage-A candidate of every field with its outcome at each pixel-stage rule (nothing is silently dropped)"),
          ("fields.csv", "Per field: area, exposures, depth, stage-A count, noise control, pixel-stage counts, completeness and expected numbers"), ("fields.txt", "The same as text, with totals"),
          ("completeness_all.csv", "Injection test: recovered fraction against type and F129 magnitude, per field"),
          ("expected.txt", "Expected number of T4 to T8 dwarfs: densities, scale heights, areas and the calculation's result"),
          ("RULES_preregistered_2026-12-11.txt", "Selection rules written before any candidate was looked at, with six dated amendments that say what had been seen"), ("RULES.json", "The thresholds read by the code"),
          ("visual_checks.csv", "Notes from the visual check of every stage-B survivor (verdict and reason)"),
          ("minor_tables.txt", "Bundle: areas and overlap, local densities, expected counts by magnitude, known-dwarf recovery, contaminant control, catalogue-check controls, CatWISE motions and neighbours, Euclid proper motions and noise model, synthetic colours and absolute magnitudes by type, Euclid flux-scale checks, program titles"),
          ("cutflows_per_field.txt", "Bundle: stage-A cut flow with its noise control, and the pixel-stage summary with the blank-position control, for every field"),
          ("panels_index.csv", "Which object is in which nine-panel cutout"), ("sheets_index.csv", "Which object is in which row of which contact sheet"), ("colour_colour.png", "Colour-colour diagrams of the candidates against the synthetic dwarf sequence"),
          ("numbers.json", "The numbers quoted at the top of this page, as produced by entry_numbers.py"), ("entry_numbers.py", "Derives those numbers from the tables"), ("make_assets.py", "Builds the cutouts and gathers the tables"), ("make_entry.py", "Assembles this entry")]
code = [("run_all.sh", "Command sequence"), ("ucdlib.py", "Shared helpers (queries with a generic User-Agent, logging, projections)"), ("ghtree.py", "Lists files of public GitHub repositories"), ("01_fetch_filters.py", "Roman, Euclid and other filter curves from the SVO Filter Profile Service"),
        ("02_fetch_templates.py", "SpeX Prism Library spectra, galaxy, quasar and star templates"), ("02b_fetch_models_svo.py", "ATMO 2020 and BT-Settl model spectra from the SVO theory server"), ("synlib.py", "Synthetic photometry"), ("03_synth.py", "Template colours and absolute magnitudes through the Roman filters"),
        ("05_known.py", "Known ultracool dwarfs in the footprints"), ("05b_simbad_footprint.py", "SIMBAD query of every field for T and Y dwarfs (control)"), ("09_pointings.py", "Groups exposures into fields"), ("09b_program_info.py", "Program titles from the image metadata"), ("10_master.py", "Master catalogue per field from the per-exposure catalogues"),
        ("11_select.py", "Stage A: catalogue selection and noise control"), ("pixlib.py", "Row-limited reads of the calibrated images, local astrometric tie, aperture photometry"),
        ("20_forced.py", "Stage B: forced photometry and cutouts at candidate and blank positions"), ("shell_wrappers.txt", "Bundle: the shell wrappers that run the steps field by field under a load gate"),
        ("sedfit.py", "Template fit"), ("stageb.py", "Stage B rules"), ("21_assess.py", "Applies the stage B rules"), ("24_montage.py", "Visual-check pages"),
        ("22_completeness.py", "Injection test"), ("23_known_recovery.py", "Known dwarfs against the selection"), ("25_contaminant_control.py", "Gaia stars and Euclid galaxies against the selection"),
        ("30_pm_euclid.py", "Euclid 2024 to Roman 2026 proper motions with a local galaxy tie and a null control"), ("33_euclid_scale.py", "Euclid aperture fluxes on the Roman scale and their real noise"), ("34_euclid_coverage.py", "Which fields Euclid covers"),
        ("32_novelty.py", "Catalogue checks with a control for each source"), ("32c_skydex_recheck.py", "Repeats the Skydex-index and proper-motion-list checks for all objects against the latest index"), ("32b_novelty_recheck.py", "Repeats VizieR checks whose control had failed"), ("35_catwise_motion.py", "CatWISE2020 to Roman motions of the brightest candidates; CatWISE neighbours of the fainter ones"), ("31_characterise.py", "Types, distances, Euclid joint fit, final table"), ("40_expected.py", "Expected numbers from the local density"), ("41_overlap.py", "Area searched twice by overlapping fields"), ("37_latent.py", "Latent-image test: what sat on the same detector pixel in the preceding exposures"), ("38_exposure_consistency.py", "Latent-image signature: is the source present in every exposure that should show it"), ("36_external_list.py", "Positions from another search of this project checked under the same rules"),
        ("50_panels.py", "Nine-panel cutouts"), ("51_sheets.py", "Contact sheets"), ("60_products.py", "Catalogue, per-field table, plot data")]
files = tables + code
front["reproduce"] = dict(command="sh %srun_all.sh" % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None, data_inputs=N["data_inputs"])
front["credit"] = dict(observed_by=N["observed_by"],
                       measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products",
                       found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
front["data"] = dict(survey=N["survey"], release="First public Roman commissioning release; bucket listing of 2026-12-11",
                     usage_rules="Public, non-proprietary data. Cutouts are derived from the public Roman L2 images and, in the Euclid row, from the public Euclid Q1 mosaics served by IRSA.")
front["known_check"] = dict(date="2026-12-12", sources=N["known_sources"], result=N["known_result"])
front["reported_to"] = "not yet"


class Q(str): pass
yaml.add_representer(Q, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", v, style='"'))
for k in ("short_description", "discoverer", "reported_to"): front[k] = Q(front[k])
open(D + ID + ".md", "w").write("---\n" + yaml.dump(front, sort_keys=False, allow_unicode=True, width=200) + "---\n\n" + open(D + "body.md").read())
print("short_description:", len(front["short_description"]), "chars; entry", os.path.getsize(D + ID + ".md"), "bytes")
for a, _ in files:
    if a == "shell_wrappers.txt": continue
    if os.path.exists(D + "code/" + a) and not os.path.exists("code/ucd/" + a) and a not in ("numbers.json", "entry_numbers.py", "make_assets.py", "make_entry.py"): continue      # table already placed by make_assets.py
    src = "code/ucd/" + a if os.path.exists("code/ucd/" + a) else D + a
    shutil.copy(src, D + "code/" + a)
extra = sorted(set(os.listdir(D + "code")) - set(a for a, _ in files)); missing = [a for a, _ in files if not os.path.exists(D + "code/" + a)]
print(len(files), "files listed; not listed but present:", extra, "; listed but missing:", missing)
n = 1 + len(glob.glob(D + "*.webp")) + len(os.listdir(D + "code")); tot = os.path.getsize(D + ID + ".md") + sum(os.path.getsize(f) for f in glob.glob(D + "*.webp") + glob.glob(D + "code/*"))
print("entry would stage %d files, %d bytes" % (n, tot))
