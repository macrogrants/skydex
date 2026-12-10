"""Step 31: write the Skydex finding page for one candidate from the result tables (nothing is typed by hand except prose).
Usage: 31_make_finding.py <tic> <detection sector(s) text> <stage dir with g94, g102, cand, dr4_rows.json> <out root>"""
import sys, os, csv, json, shutil, glob
tic, S, out = sys.argv[1], sys.argv[3], sys.argv[4]; fid = "tic-%s-transit-candidate" % tic
C = json.load(open(f"{S}/cand/candidate_{tic}.json")); F = json.load(open(f"{S}/cand/fit_{tic}.json")); G = json.load(open(f"{S}/g102/gaia_dr4.json"))["stars"][tic]
R4 = json.load(open(f"{S}/dr4_rows.json")); X = json.load(open(f"{S}/star_{tic}.json")); EXT = json.load(open(f"{S}/extra_{tic}.json"))
D102 = {r["tic"]: r for r in csv.DictReader(open(f"{S}/g102/deep.csv"))}[tic]; D94 = {r["tic"]: r for r in csv.DictReader(open(f"{S}/g94/deep.csv"))}.get(tic)
V102 = {r["tic"]: r for r in csv.DictReader(open(f"{S}/g102/vetted.csv"))}[tic]; V94 = {r["tic"]: r for r in csv.DictReader(open(f"{S}/g94/vetted.csv"))}.get(tic)
N = {r["tic"]: r for r in csv.DictReader(open(f"{S}/g102/novelty.csv"))}[tic]; c94 = json.load(open(f"{S}/g94/tls_counts.json")); c102 = json.load(open(f"{S}/g102/tls_counts.json"))
fold = [r for r in csv.reader(open(f"{S}/cand/fold_{tic}.csv"))][1:]; ep = list(csv.DictReader(open(f"{S}/cand/epochs_{tic}.csv")))
d4 = G["dr4_main"][0]; d3 = G["dr3"][0]; nb = [n for n in G["dr3_neighbours_42as"] if float(n["sep"]) > 1]
P, t0 = C["P"], C["t0"]; secs = sorted({int(e["sector"]) for e in ep}); px = [p for p in C["pixels"] if "error" not in p]
b0, b1 = F["allowed_b"]; r0, r1 = F["allowed_rp_rjup"]; k0, k1 = F["allowed_k"]; best = F["best"]
ra, dec = float(V102["ra"]), float(V102["dec"]); gaia = V102["gaia_source_id"]
m = [e for e in ep if e["depth_ppt"] != ""]
def q(s): return '"' + s.replace('"', "'") + '"'
persec = D102["per_sector"].split(); found = "sectors 94 and 102 (two independent searches)" if V94 else "sector 102"
nbtxt = ("%d other Gaia DR3 sources within 42 arcsec, the brightest G = %.1f at %.0f arcsec; none is bright enough to produce the dip even if fully eclipsed" % (len(nb), min(float(n["phot_g_mean_mag"]) for n in nb), [float(n["sep"]) for n in nb if float(n["phot_g_mean_mag"]) == min(float(x["phot_g_mean_mag"]) for x in nb)][0])) if nb else "no other Gaia DR3 source within 42 arcsec"
short = "A %.1f per cent dip every %.2f days on a %s star, seen in %d TESS sectors; planet candidate, not confirmed" % (C["depth_box_ppt"] / 10, P, X["sptxt"], len(secs))
assert len(short) <= 120, len(short)
claim = ("TIC %s (Tmag %.1f, %s) shows a %.1f ppt, %.1f h dip every %.5f d in TESS QLP sectors %s (%d transits measured), centred on the star in difference images of all %d sectors examined and absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD and Gaia transit and eclipsing-binary lists checked on 2026-12-10. It is a planet candidate (about %.1f to %.1f Rjup if on target and undiluted); a high-impact-parameter eclipse by a brown dwarf or small star and an unresolved blend are not excluded."
         % (tic, float(V102["tmag"]), X["sptxt"], C["depth_box_ppt"], C["T14_h"], P, ", ".join(map(str, secs)), len(m), len(px), r0, r1)) + X.get("claim_extra", "")
rows = [("period", "%.5f d" % P, "straight line through one mid-time per sector; no formal error"), ("mid-transit", "BTJD %.4f" % t0, None),
        ("depth", "%.2f ppt" % C["depth_box_ppt"], "+- %.2f ppt; box depth, undiluted" % C["depth_box_err_ppt"]), ("duration", "%.1f h" % C["T14_h"], "trapezoid, first to last contact"),
        ("transits measured", "%d in %d sectors, %d at 3 sigma or more" % (len(m), len(secs), C["n_transits_3sigma"]), None),
        ("host", "Tmag %.2f, Teff %.0f K, %.2f Rsun, %.2f Msun (TIC 8.2)" % (float(V102["tmag"]), X["Teff"], X["rad"], X["mass"]), None),
        ("impact parameter", "%.2f to %.2f" % (b0, b1), "limb-darkened fit, delta chi-square < 9, TIC density prior"),
        ("size if on target and undiluted", "%.2f to %.2f Rjup" % (r0, r1), "radius ratio %.3f to %.3f" % (k0, k1)),
        ("difference image", "on target in %d of %d sectors: centroid %.1f to %.1f arcsec from the star" % (len(px), len(C["pixels"]), min(p["centroid_minus_target_arcsec"] for p in px), max(p["centroid_minus_target_arcsec"] for p in px)), None),
        ("Gaia", "RUWE %.2f (DR4), %.2f (DR3); DR4 variability flag %s" % (d4["ruwe"], d3["ruwe"], d4["phot_variable_flag"]), None),
        ("status", "planet candidate; a brown-dwarf or stellar companion is not excluded", None)]
if X.get("gaia_row"): rows.insert(-1, ("Gaia DR4 classifier", X["gaia_row"], X.get("gaia_row_dim")))
fm = ["---", "id: " + fid, "name: TIC %s b (candidate)" % tic, "batch_count: null", "short_description: " + q(short), "claim: " + q(claim), "claim_type: new discovery", "status: candidate", "kind: transiting planet candidate", "moving: false",
      'discoverer: "Tim Lantin (@timlantin)"', 'discovered_date: "2026-12-10"', "viewer: data-plot", "images:", "  cutout: null", "  cutout_label: null", "  fov_arcsec: 120", "  survey: auto", "  blink_surveys: []", "  scale_label: null",
      "  figure: findings/assets/%s/tic-%s.png" % (fid, tic), "  figure_caption: " + q("Left: all QLP sectors folded on the period, within 0.5 d of mid-transit. Second panel: the transit with 15-minute median bins. Right: difference images (out of transit minus in transit) of three sectors; + target, x centroid."),
      "coords:", "  ra_deg: %.6f" % ra, "  dec_deg: %.6f" % dec, "  epoch_mjd: 57388.0", "identifiers:", '  - "TIC %s"' % tic, '  - "Gaia DR3 %s"' % gaia, "summary_rows:"]
for a, b, c in rows:
    fm += ["  - label: " + a, "    value: " + q(b)] + (["    dim: " + q(c)] if c else [])
fm += ["viewer_data:", "  plot:", "    mode: phase", "    x_label: " + q("Orbital phase (P = %.5f d), within 6 h of mid-transit" % P), "    y_label: " + q("Relative flux (ppt)"), "    series:",
       "      - label: " + q("TIC %s - QLP sectors %s, 15-minute bins (median)" % (tic, ", ".join(map(str, secs)))), "        points: [" + ", ".join("[%s, %s, %s]" % tuple(r) for r in fold) + "]"]
code = "findings/code/" + fid
files = [("CRITERIA_transits.txt", "Selection rules, written before any search output existed, with dated notes"), ("local_run.py", "Streamed search of one QLP sector: star selection, Transit Least Squares on real and mirrored flux, single-event search"),
         ("tlscore.py", "The Transit Least Squares call and the single-event box search"), ("core.py", "Light-curve cleaning and binning"), ("22_select_stream.py", "Rules T, S and E, mirrored-flux control counts, blind recovery of TOIs"),
         ("proc_sector.sh", "Driver: selection, catalogue triage, pixel vetting for one sector"), ("05_known_hits.py", "Catalogue triage of hits (VizieR variability tables, Gaia DR3 variability and NSS)"), ("05b_wide.py", "Period match against catalogued variables within 150 arcsec"),
         ("05c_kostov.py", "Kostov+ 2025 eclipsing-binary candidate list"), ("08_triage.py", "Combines the triage"), ("06_vet.py", "Pixel vetting: difference image, centroid, own aperture, second sector, Gaia neighbours"), ("vetlib.py", "TESScut and image helpers"),
         ("10_assemble.py", "Pixel rules V1 to V7"), ("24_planet_lists.py", "TOI, CTOI, Exoplanet Archive and TCE lookups with controls"), ("25_deep.py", "All-sector check and grading"), ("09_novelty_final.py", "Novelty check on the day with positive controls"),
         ("novx.py", "Exoplanet Archive and TCE lookups"), ("26_planet_tables.py", "Planet-candidate tables at VizieR, Gaia DR3 planetary transits"), ("27_positional.py", "Positional TOI, CTOI, Exoplanet Archive and SIMBAD check"),
         ("29_gaia_dr4.py", "Gaia DR4 main-table flags, DR4 variability and NSS tables, neighbours"), ("29b_dr4_rows.py", "Rows of the DR4 variability tables that hold the star"), ("28_fit.py", "Limb-darkened fit on a grid of impact parameters"),
         ("30_candidate.py", "Per-transit depths, difference image in every sector, figure"), ("31_make_finding.py", "Writes this page from the tables"), ("tap.py", "TAP helper"),
         ("candidate.json", "Ephemeris, depth, per-sector pixel results"), ("fit.json", "Fit grid: chi-square, radius ratio and density at each impact parameter"), ("epochs.csv", "Depth at every predicted transit time"), ("fold.csv", "The folded bins shown on this page"),
         ("deep_s102.csv", "All-sector check of the sector-102 pixel-clean, unlisted hits, with grade and reason"), ("deep_s94.csv", "The same for sector 94"), ("vetted_s102.csv", "Pixel vetting of every queued sector-102 hit, with verdict"), ("vetted_s94.csv", "The same for sector 94"),
         ("planet_lists_s102.csv", "Planet-list lookups for the sector-102 pixel-clean hits"), ("planet_lists_s94.csv", "The same for sector 94"), ("counts_s102.json", "Counts: selection, control, rule E, TOI recovery (sector 102)"), ("counts_s94.json", "The same for sector 94"),
         ("novelty.csv", "Novelty lookups for the stars that reached the last step"), ("novelty_log.json", "Positive and negative controls of each novelty path"), ("planet_tables.json", "VizieR planet-candidate tables and controls"),
         ("positional.json", "Positional planet-list and SIMBAD check with controls"), ("gaia_dr4.json", "Gaia DR4 and DR3 rows and neighbours"), ("dr4_rows.json", "Rows of the DR4 variability tables"), ("extra.json", "Period error, Gaia radial-velocity scatter and the companion mass it allows"), ("skydex_check.csv", "Skydex repository and pull-request check")]
fm += ["reproduce:", "  command: " + q("python3 %s/local_run.py 102 && bash %s/proc_sector.sh 102 . && python3 %s/24_planet_lists.py clean.csv planet_lists.csv && python3 %s/25_deep.py clean_unlisted.csv deep && python3 %s/28_fit.py %s deep %s %s %s && python3 %s/30_candidate.py %s %.6f %.6f deep %s cand" % (code, code, code, code, code, tic, X["rad"], X["mass"], X["Teff"], code, tic, ra, dec, ",".join(map(str, secs)))), "  files:"]
for f, l in files: fm += ["    - path: %s/%s" % (code, f), "      label: " + q(l)]
fm += ["  repo: null", "  data_inputs: " + q("TESS QLP light curves (HLSP, sectors %s) and TESScut FFI cutouts from MAST; TIC 8.2 (MAST); Gaia DR3 and DR4 (ESA archive); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; all public" % ", ".join(map(str, secs))),
       "credit:", '  observed_by: "NASA TESS; ESA Gaia"', '  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and TESS full-frame images served by MAST TESScut"', '  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"',
       "data:", '  survey: "NASA TESS"', "  release: " + q("QLP sectors %s and TESScut cutouts as held at MAST on 2026-12-10; Gaia DR3 and DR4" % ", ".join(map(str, secs))), '  usage_rules: "Public archive data; no restrictions"',
       "known_check:", '  date: "2026-12-10"', "  sources:"]
src = ["ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), by TIC and within 60 arcsec, and the ExoFOP target page; read only",
       "NASA Exoplanet Archive ps and toi tables, by TIC and within 60 arcsec (control pi Men)", "MAST TESS TCE list for the TIC (control pi Men; negative control TIC 123)",
       "AAVSO VSX live API, 10 and 63 arcsec (control FU Pup)", "SIMBAD (CfA mirror), 10 and 30 arcsec, all object types and linked papers (controls FU Pup, pi Men, an empty field); the Strasbourg server failed its control and was not counted",
       "VizieR (Harvard mirror), 10 arcsec, 20 variability tables each self-tested: VSX, GCVS, ASAS-SN, ASAS-3, ATLAS, ZTF, WISE, Prsa+ 2022 TESS EBs, Gaia DR3 variability tables, OGLE, Kostov+ 2025, IJspeert+ 2021, Fetherolf+ 2023, Catalina and others (list and control results in novelty_log.json)",
       "VizieR planet-candidate tables, 10 arcsec, 7 tables self-tested (J/AJ/167/203, J/MNRAS/498/1726, J/AJ/161/273, J/ApJS/255/6, J/ApJS/254/39, J/ApJS/265/4, J/A+A/619/A97); 5 more table names failed their self-test and were not counted",
       "Villanova TESS eclipsing-binary catalogue page for the TIC (control TIC 185259483)", "Gaia DR3 vari_planetary_transit, variability flag and non_single_star; Gaia DR4 main-table variability flag and 38 DR4 variability, NSS, two-body-orbit and exoplanet-candidate tables",
       "arXiv full-text search for the TIC and Gaia DR3 identifiers (control TIC 470710327)", "Skydex findings, follow-ups, staged batches and pull requests (control TIC 69912980)"]
for s in src: fm.append("    - " + q(s))
hits = ", ".join(k.replace("gaiadr4.", "") for k in G["dr4_table_hits"])
result = ("No entry for TIC %s or within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD, Villanova, VizieR and arXiv lookups; every counted lookup's positive control passed and none returned an error. Gaia: DR3 gives no variability flag and non_single_star = 0. The Gaia DR4 main table flags the star %s (score %.2f, best class %s). DR4 rows exist in %s; there is no row in vari_planetary_transit, vari_eclipsing_binary, any NSS or two-body-orbit table, or gaia_exoplanet_candidates. %s So the star is a catalogued Gaia DR4 variable; the periodic transit is what is not catalogued."
          % (tic, d4["phot_variable_flag"], d4["phot_variable_score"], d4["phot_variable_best_class"] or "none", hits, X["dr4_note"]))
fm += ["  result: " + q(result), 'reported_to: "not yet"', "---", ""]
tb = "| Sector | Box depth (ppt) | Difference-image centroid from star (arcsec) | Target pixel / null scatter | Transits in image |\n|---|---|---|---|---|\n"
ps = {int(x.split(":")[0]): x.split(":")[1] for x in persec}
for p in C["pixels"]:
    tb += "| %d | %s | %s | %s | %s |\n" % (p["sector"], ps.get(p["sector"], "").replace("+-", " +- "), p.get("centroid_minus_target_arcsec", "failed"), p.get("target_pixel_over_null_scatter", ""), p.get("events", ""))
rec = lambda c: c["toi_recovery"]["period_0p6_8p9_not_false_positive"]
body = f"""## Evidence

![Folded light curve and difference images](assets/{fid}/tic-{tic}.png)

**Search.** Transit Least Squares on TESS QLP light curves of dwarfs (TIC radius up to 1.5 Rsun) at galactic latitude |b| > 20 deg, with rules written down before any search output existed (`CRITERIA_transits.txt`): SDE >= 9, S/N >= 8, depth 0.05 to 1 per cent, at least 3 transits, odd/even within 3 sigma, no dip at phase 0.5, duration consistent with the star's density. Sector 102: {c102['n_dwarfs_searched']:,} dwarfs searched. Sector 94: {c94['n_dwarfs_searched']:,}. TIC {tic} was found in {found}; sector-102 detection: P = {float(V102['P']):.4f} d, SDE {float(V102['sde']):.1f}, {int(float(V102['ntr']))} transits.

**All sectors.** Every QLP sector with a 200-second light curve of the star was then joined ({', '.join(map(str, secs))}) and the dip measured at each predicted time: {len(m)} transits measured, {C['n_transits_3sigma']} of them at 3 sigma or more. Chi-square of the individual depths about their weighted mean is {C['per_transit_chi2']} for {C['per_transit_dof']} degrees of freedom{X['chi_note']}. Odd transits {1e3*float(D102['depth_odd']):.2f} ppt, even {1e3*float(D102['depth_even']):.2f} ppt ({float(D102['odd_even_sigma']):.1f} sigma apart). {X['sec_note']} A box of the same width at 2,000 random phases gives at most {C['random_phase_box_max_ppt']} ppt (rms {C['random_phase_box_rms_ppt']} ppt) against {C['depth_box_ppt']} ppt at the transit.

**On target, sector by sector.** Difference image (out-of-transit minus in-transit frames, TESScut 11x11 pixels) with a Gaussian centroid, and the difference at the target pixel compared with the same statistic at 40 other phases. A TESS pixel is 21 arcsec.

{tb}
Gaia DR3 neighbours: {nbtxt}. The first-pass pixel vetting of the detection sector also passed the split-half centroid test and an independent 3x3-pixel aperture light curve from the cutout (depth {1e3*float(V102['ap104_depth']):.1f} ppt, S/N {float(V102['ap104_snr']):.0f}).

**Limb-darkened fit.** Own numerical model (quadratic law, u = {F['u'][0]:.2f}, {F['u'][1]:.2f}, integrated over the exposure; checked against the analytic small-planet depth), {F['n_points']:,} points near transit, circular orbit. For each impact parameter on a grid the radius ratio, stellar density (Gaussian prior on log density from the TIC, 0.2 dex) and mid-time were optimised. Best fit: b = {best['b']}, radius ratio {best['k']}, density {best['rho_solar']} solar (TIC: {F['rho_tic_solar']}), reduced chi-square {F['reduced_chi2']}. Allowed within delta chi-square 9: b = {b0} to {b1}, radius ratio {k0} to {k1}, i.e. {r0} to {r1} Rjup for the TIC radius of {X['rad']:.2f} Rsun. The grid step is {X['bstep']} in b, so the limits are that coarse. The transit is far from central; b + k stays just below 1 in the allowed range, so a fully grazing geometry is not required, but it is close.

**Gaia.** RUWE {d4['ruwe']:.2f} in DR4 and {d3['ruwe']:.2f} in DR3{X['ruwe_note']}. ipd_frac_multi_peak = {d4['ipd_frac_multi_peak']}. DR4 radial velocity {d4['radial_velocity']:.1f} +- {d4['radial_velocity_error']:.1f} km/s from {d4['rv_nb_transits']} transits, not flagged SB2. {EXT['rv_text']}

**Control and blind recovery.** Mirrored-flux control, same rules: sector 102, {c102['rule_T']['real']} real detections against {c102['rule_T']['mirrored']} mirrored; sector 94, {c94['rule_T']['real']} against {c94['rule_T']['mirrored']}. The detection rule alone does not separate real from control. Most hits share one ephemeris across unrelated stars (instrumental); a rule added after seeing this (rule E, stated as post hoc in `22_select_stream.py`) removes hits whose period and epoch are shared by three or more other stars: sector 94 keeps 171 real against 121 mirrored, sector 102 keeps 112 real (the 117 that passed the mirrored-flux exclusion, less 5) against 79 mirrored. What carries this candidate is therefore not the detection statistic but the pixels, the repeat in {len(secs)} sectors and the catalogue checks. Blind recovery of TOIs not dispositioned as false positives, periods 0.6 to 8.9 d, on searched dwarfs: sector 102, period recovered for {rec(c102)['period_recovered_any_sde']} of {rec(c102)['n']} and {rec(c102)['pass_rule_T_and_period']} pass the full rule; sector 94, {rec(c94)['period_recovered_any_sde']} of {rec(c94)['n']} and {rec(c94)['pass_rule_T_and_period']}.

**What happened to the other hits.** Sector 102: 112 periodic hits after rule E; 52 dropped as catalogued or next to a catalogued variable; 60 pixel-vetted, 11 clean; 3 of those are known TOIs; of the 8 left, 5 fail the all-sector check (odd/even, RUWE, depth changing by sector, or a single sector), 1 (TIC 311893194) is a Gaia DR4 spectroscopic binary at the same period and was dropped, and 2 are staged. Sector 94: 171 hits, 87 vetted, 11 clean, 7 known TOIs, 3 fail the all-sector check, 1 is this batch's TIC 355579149 again. Every star and its reason is in `vetted_s*.csv` and `deep_s*.csv`. Single-event hits (rule S) show no excess over the control (sector 94: 183 real, 382 mirrored; sector 102: 199 and 310) and were not followed.

## Numbers

- Period {P:.6f} d; mid-transit BTJD {t0:.4f} (BJD - 2457000). {EXT['p_text']}
- Box depth {C['depth_box_ppt']} +- {C['depth_box_err_ppt']} ppt; by sector: {', '.join(x.replace('+-', ' +- ') for x in persec)} ppt (sector:depth).
- Duration {C['T14_h']} h (trapezoid, flat fraction {D102['trap_flat_fraction']}).
- Star: TIC {tic}, Gaia DR3 {gaia}, RA {ra:.6f}, Dec {dec:.6f} (ICRS, epoch 2016.0), Tmag {float(V102['tmag']):.2f}, G = {d4['phot_g_mean_mag']:.2f}, parallax {d4['parallax']:.2f} mas, Teff {X['Teff']:.0f} K, {X['rad']:.2f} Rsun, {X['mass']:.2f} Msun (TIC 8.2).

## Derived, with assumptions

If the dip is on this star, undiluted, and the TIC radius is right: companion radius {r0} to {r1} Rjup, impact parameter {b0} to {b1}. Radius alone does not separate a hot Jupiter from a brown dwarf or a very low-mass star, which have the same size. No mass is measured.

## False positives not excluded

1. **Brown dwarf or small star instead of a planet.** The radius range fits all three. {EXT['rv_fp']}
2. **High-impact-parameter eclipse of a larger body.** The fit prefers b near {best['b']}; near-grazing fits trade radius against impact parameter, and the upper radius limit depends on the density prior and on the coarse grid.
3. **Unresolved blend.** A fainter eclipsing pair within about 1 arcsec of the star would pass every pixel test here. {X['blend_note']}
4. **Eccentric eclipsing binary with one eclipse hidden, or a secondary away from phase 0.5.** {X['sec_fp']}
5. **Twice the period.** Odd and even depths agree, which argues against two unequal stars, but two equal stars at 2P are not excluded by photometry.
6. **Dilution and stellar radius.** No contamination correction was applied (TIC contamination ratio {X['contratio']}); the TIC radius has not been checked against spectroscopy.
7. **Colour.** TESS is one band; no test that the depth is the same at other wavelengths.

Not used: {X['not_used']}

## Confidence

That a periodic dip of this depth exists on this pixel: high (every sector, every pixel test, {C['n_transits_3sigma']} individual transits). That it is on this star rather than an unresolved neighbour: likely, not shown. That the companion is a planet: not known; this is a judgment, not a computed probability, and a stellar or brown-dwarf companion is a live alternative.

## What would settle it

Two radial-velocity spectra at opposite quadratures (a 1 Mjup planet gives about {X['K1']:.0f} m/s, a 0.1 Msun star about {X['Kstar']:.0f} km/s); high-resolution imaging for a close neighbour; a ground-based transit in a second band. Next transits: BTJD {t0:.4f} + n x {P:.6f}.

## Code

`{code}/`. Python 3, numpy, scipy, astropy, transitleastsquares 2.3.0, matplotlib. The search streams light curves from MAST and is resumable; `proc_sector.sh` expects a `venv` link beside the scripts. Catalogue answers depend on the day.

## Log

- 2026-12-10: staged. Not submitted anywhere; nothing sent to ExoFOP or any other party.
"""
os.makedirs(f"{out}/findings/assets/{fid}", exist_ok=True); os.makedirs(f"{out}/{code}", exist_ok=True)
open(f"{out}/findings/{fid}.md", "w").write("\n".join(fm) + body)
shutil.copy(f"{S}/cand/{tic}.png", f"{out}/findings/assets/{fid}/tic-{tic}.png")
cp = {"candidate.json": f"cand/candidate_{tic}.json", "fit.json": f"cand/fit_{tic}.json", "epochs.csv": f"cand/epochs_{tic}.csv", "fold.csv": f"cand/fold_{tic}.csv", "deep_s102.csv": "g102/deep.csv", "deep_s94.csv": "g94/deep.csv",
      "vetted_s102.csv": "g102/vetted.csv", "vetted_s94.csv": "g94/vetted.csv", "planet_lists_s102.csv": "g102/planet_lists.csv", "planet_lists_s94.csv": "g94/planet_lists.csv", "counts_s102.json": "g102/tls_counts.json", "counts_s94.json": "g94/tls_counts.json",
      "novelty.csv": "g102/novelty.csv", "novelty_log.json": "g102/novelty_log.json", "planet_tables.json": "g102/planet_tables.json", "positional.json": "g102/positional.json", "gaia_dr4.json": "g102/gaia_dr4.json", "dr4_rows.json": "dr4_rows.json", "extra.json": f"extra_{tic}.json", "skydex_check.csv": "skydex_check.csv"}
for a, b in cp.items(): shutil.copy(f"{S}/{b}", f"{out}/{code}/{a}")
for f, _ in files:
    if f not in cp: shutil.copy(f"{S}/code/{f}", f"{out}/{code}/{f}")
print("wrote", fid, len(short))
