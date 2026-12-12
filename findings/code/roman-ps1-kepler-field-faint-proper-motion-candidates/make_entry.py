"""Assemble the draft Skydex batch entry for the Kepler-field proper-motion candidates from body.md and the files written by
make_tables.py. Counts in the front matter are computed from the attached table.
usage (from the project root): python skydex/pm/kepler-pm-batch/make_entry.py"""
import json, yaml, os, shutil, pandas as pd, numpy as np
ID = "roman-ps1-kepler-field-faint-proper-motion-candidates"
D = "skydex/pm/kepler-pm-batch/"
series = json.load(open(D + "plot_series.json")); C = pd.read_csv(D + "kepler_candidates.csv"); N = len(C); new = int((C.new == "yes").sum()); cls = C["class"].value_counts().to_dict()
wd = int(cls.get("white dwarf candidate", 0)); wds = int(cls.get("white dwarf or extreme subdwarf candidate", 0)); ucd = int(cls.get("ultracool dwarf candidate", 0)); halo = int(cls.get("halo subdwarf candidate", 0)); disc = int(cls.get("disc dwarf", 0))
nfast = int((C.channel == "fast").sum()); lead = C[C.name == "Roman J195611.88+404730.9"].iloc[0]
A = "findings/assets/%s/" % ID
CUT = [("wd133", "r", "Roman J195611.88+404730.9 · white-dwarf candidate, 133 mas/yr, no published motion"),
       ("wd95", "r", "Roman J193244.42+492411.3 · white-dwarf candidate, 95 mas/yr, no published motion"),
       ("wdpair", "r", "Roman J190116.26+381809.4 and J190116.41+381812.0 · pair of white-dwarf candidates 3.1 arcsec apart with a common motion of 68 mas/yr"),
       ("wd67", "r", "Roman J191154.48+470743.1 · white-dwarf candidate, 67 mas/yr"),
       ("wd64", "r", "Roman J192031.20+403033.6 · white-dwarf candidate, 64 mas/yr"),
       ("wd160", "r", "Roman J184702.27+481128.4 · white-dwarf candidate, 160 mas/yr; its motion is in USNO-B1.0"),
       ("ucd278", "y", "Roman J192714.38+383749.4 = 2MASS J19271425+3837568 · known high-proper-motion star recovered at 278 mas/yr"),
       ("ucd160", "y", "Roman J192435.41+393936.4 · ultracool-dwarf candidate, 153 mas/yr")]
cut = []
for tag, b, lab in CUT:
    if os.path.exists(D + "%s_ps1_%s_2012.webp" % (tag, b)):
        cut += [dict(src=A + "%s_ps1_%s_2012.webp" % (tag, b), label=lab + " · Pan-STARRS1 %s stack, about 2012 · the star is at the orange ticks" % b),
                dict(src=A + "%s_roman_f146_2026.webp" % tag, label=lab + " · Roman WFI F146, 2026 · the star is in the cyan cross-hair")]
front = dict(
    id=ID, name="Faint moving stars in the Kepler field: Pan-STARRS1 2012 to Roman 2026", batch_count=N,
    short_description="%d faint stars without Gaia motions moving 40 to %d mas/yr, PS1 2012 to Roman 2026; %d have no published motion" % (N, int(C.pm_masyr.max()), new),
    claim=("Comparing Roman F146 positions of October and November 2026 with Pan-STARRS1 DR2 mean positions of about 2012 over the Kepler mega tile (program 1087, about 145 deg2, baseline 13.7 to 15.4 years) "
           "gives %d stars with no Gaia DR3 proper motion that move by 40 mas/yr or more, or that are white-dwarf candidates above 20 mas/yr. Each is confirmed by a third epoch: the Gaia DR3 position of 2016.0 for sources Gaia lists without a motion, "
           "or a UKIRT Hemisphere Survey J-band position of 2012 to 2022. %d have no published proper motion in SIMBAD, GPS1, PPMXL, USNO-B1.0, the Kepler Input Catalog, CatWISE2020 or the Montreal White Dwarf Database; the other %d are confirmations. "
           "By reduced proper motion and colour: %d white-dwarf candidates, %d white-dwarf or extreme-subdwarf candidates, %d halo-subdwarf candidates, %d ultracool-dwarf candidates and %d disc dwarfs. No spectra or parallaxes exist; the classes are inferences. The search is blind to most white dwarfs hotter than about 10,000 K: a colour window between the two epochs, fixed beforehand against chance matches, removes blue stars.") % (N, new, N - new, wd, wds, halo, ucd, disc),
    claim_type="new discovery", status="candidate", kind="proper-motion-catalog", moving=False,
    discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-12", viewer="data-plot",
    images=dict(cutouts=cut, cutout_label="N up, E left; panels are 12 to 20 arcsec across · cyan cross-hair: Roman position of 2026 in both panels · orange ticks: Pan-STARRS1 mean position of about 2012", crosshair=False, fov_arcsec=14.0,
                scale_label='%.1f" moved in %.1f yr' % (lead.pm_masyr * (lead.epoch_roman - lead.epoch_ps1) / 1000., lead.epoch_roman - lead.epoch_ps1)),
    coords=dict(ra_deg=round(float(lead.ra_roman_deg), 6), dec_deg=round(float(lead.dec_roman_deg), 6), epoch_mjd=61346.0),
    identifiers=["Roman J195611.88+404730.9 (lead white-dwarf candidate, 133 mas/yr)", "Roman J190116.26+381809.4 and Roman J190116.41+381812.0 (common-proper-motion pair of white-dwarf candidates)", "Kepler mega tile, Roman program 1087"],
    viewer_data=dict(export_pill="%d faint moving stars · PS1 2012 to Roman 2026" % N,
                     plot=dict(mode="scatter", x_label="i − z (Pan-STARRS1, AB)", y_label="Reduced proper motion H_i = i + 5 log μ + 5", invert_y=True, legend_pos="bottom-left", series=series)))
exec(open(D + "entry_text.py").read())          # summary_rows, known_check and the file list: text with the numbers of the final run
front["summary_rows"] = summary_rows
F = "findings/code/%s/" % ID
front["reproduce"] = dict(command="sh %srun_all.sh" % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs="Roman WFI program 1087 L4 per-exposure catalogues and L2 calibrated images (STScI public bucket, stpubdata/roman/public/1087); Pan-STARRS1 DR2 mean and stack catalogues and stack images (MAST); Gaia DR3 (IRSA and ESA); UKIRT Hemisphere Survey DR3 (WFCAM Science Archive, ROE); CatWISE2020 (IRSA); SIMBAD (Harvard mirror); GPS1, PPMXL, USNO-B1.0, Kepler Input Catalog (VizieR, CfA mirror); Montreal White Dwarf Database table file")
front["credit"] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 'CAR-916.4: Kepler mega tile' (PI Christina Hedges), data processed and served by the Roman Science Operations Center at STScI (MAST); Pan-STARRS1 Surveys DR2 (MAST); UKIRT Hemisphere Survey DR3 (WFCAM Science Archive); Gaia DR3 (ESA)",
                       measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products",
                       found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
front["data"] = dict(survey="Roman Space Telescope WFI commissioning data, program 1087 (Kepler mega tile, F146), with Pan-STARRS1 DR2 as the first epoch", release="First public Roman commissioning release; bucket listing of 2026-12-12",
                     usage_rules="Public, non-proprietary data. Cutouts are derived from the public Roman L2 images and the public Pan-STARRS1 stack images.")
front["known_check"] = known_check
front["reported_to"] = "not yet"
body = open(D + "body.md").read()
for k, v in NUM.items(): body = body.replace("{{%s}}" % k, str(v))
import re
assert "{{" not in body, "unfilled: %s" % sorted(set(re.findall(r"{{(\w+)}}", body)))
open(D + ID + ".md", "w").write("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + "---\n\n" + body)
print(len(front["short_description"]), os.path.getsize(D + ID + ".md"), len(cut), "cutouts")
assert len(front["short_description"]) <= 120
# attach: every file named in reproduce.files goes to code/
shutil.rmtree(D + "code", ignore_errors=True); os.makedirs(D + "code")
for a, _ in files:
    src = next(p for p in (D + a, "work/pm/kepler1087/" + a, "work/pm/kepler1087/cut/" + a, "work/pm/" + a, "code/pm/" + a) if os.path.exists(p))
    shutil.copy(src, D + "code/" + a)
print(len(files), "files attached; largest:", max((os.path.getsize(D + "code/" + a), a) for a, _ in files))
