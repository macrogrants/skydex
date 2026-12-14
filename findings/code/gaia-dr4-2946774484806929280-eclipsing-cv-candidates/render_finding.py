#!/usr/bin/env python3
"""Write the Skydex finding page from results.json and lightcurves.csv (no number is typed by hand).

usage: python -I render_finding.py <results_dir> <out.md>
"""
import json
import pathlib
import sys

import pandas as pd
import yaml

FID = "gaia-dr4-2946774484806929280-eclipsing-cv-candidates"
ASSETS = f"findings/assets/{FID}"
CODE = f"findings/code/{FID}"

d = pathlib.Path(sys.argv[1])
R = json.loads((d / "results.json").read_text())
LC = pd.read_csv(d / "lightcurves.csv")
A, B = R["targets"]["A"], R["targets"]["B"]


def f(x, n=2):
    return f"{x:.{n}f}"


def fold_points(T, key, band, nmax=None):
    P, t0 = T["ephemeris"]["P_d"], T["ephemeris"]["T0_mjd"]
    x = LC[(LC.target == key) & (LC.band == band)]
    ph = (((x.mjd - t0) / P) + 0.5) % 1 - 0.5
    dm = x.mag - x.mag.median()
    pts = sorted([[round(float(p), 4), round(float(m), 3)] for p, m in zip(ph, dm)])
    return pts


NON_CATALOGUE = ("Frostbyrne", "arXiv")


def known_line(T):
    """(all zero, number of catalogue cones with a positive control, number of other searches)."""
    k = {n: v for n, v in T["known"].items() if not n.startswith("_")}
    zero = all(v[0] == 0 for v in k.values())
    n_cat = sum(1 for n in k if not n.startswith(NON_CATALOGUE))
    return zero, n_cat, len(k) - n_cat


def alerce_line(T):
    """One sentence on ALeRCE broker classifications of the ZTF alert object(s) at the position."""
    parts = []
    for o in T["known"]["_alerce"]:
        tc = o["top_classes"]
        if not tc:
            parts.append(f"{o['oid']} ({o['ndet']} alerts, not classified)")
            continue
        cl = "; ".join(f"{n} {v['version']}: {v['class']} ({v['prob']:.2f})" for n, v in tc.items())
        parts.append(f"{o['oid']} ({o['ndet']} alerts; {cl})")
    return ", ".join(parts) if parts else "no ALeRCE object within 3\""


def gaia_best_class(T):
    rows = [r for r in T["vari_classifier"] if r["classifier_name"] == "Ovr"]
    r = rows[0] if rows else T["vari_classifier"][0]
    return r["classifier_best_class_name"], r["classifier_best_class_prob"], r["prob_cv"]


# ------------------------------------------------------------------ derived strings
PA_h, PA_d, PA_e = A["period"]["period_h"], A["period"]["period_d"], A["period"]["period_d_err_bootstrap"]
PB_h = B["eclipse_search"]["period_h"]
best_alias = min(A["alias_comb"], key=lambda a: a["gaia_shuffle_p"])
runner = sorted(A["alias_comb"], key=lambda a: a["gaia_shuffle_p"])[1]
z_alias = [a for a in A["alias_comb"] if abs(a["period_h"] - 3.8786) < 0.01]
ha = A["ap_xp_halpha"]
nullB = B["eclipse_search"]["null"]
clsA, pA, pcvA = gaia_best_class(A)
clsB, pB, pcvB = gaia_best_class(B)
zeroA, nkA, noA = known_line(A)
zeroB, nkB, noB = known_line(B)
assert nkA == nkB
assert zeroA and zeroB, "a known-object catalogue returned a match; the write-up must change"
assert not R["skydex"]["hits"]["A"] and not R["skydex"]["hits"]["B"], "Skydex already lists one of the targets"
assert not A["bright_neighbour_6arcsec"] and not B["bright_neighbour_6arcsec"]
assert best_alias["gaia_shuffle_p"] < 0.01 and abs(best_alias["period_h"] - PA_h) < 1e-3
sedA, sedB = A["sed"]["with_uv"], B["sed"]["with_uv"]
Rhot = A["sed"]["implied_radius_rsun"]["hot"]
RhotA_nouv = A["sed"]["implied_radius_rsun"]["hot_without_uv_fit"]
RhotB = B["sed"]["implied_radius_rsun"]["hot"]
p_alias_corr = A["alias_comb_trials_corrected_p"]
esB = B["eclipse_search"]
depthB = max(v["min_mag_minus_median"] for k, v in B["eclipse"].items() if k in ("zg", "zr"))
depthB_band = max(("zg", "zr"), key=lambda k: B["eclipse"][k]["min_mag_minus_median"])
nights_pairs = len(set(int(p[0]) for p in B["faint_points_in_two_ztf_fields_within_1h"]))
xr_line = {k: "; ".join(f"{n}: {v[0] if isinstance(v[0], str) else str(v[0]) + ' matches'}" for n, v in T["xray"].items()) for k, T in (("A", A), ("B", B))}
secA = [s["faintest_bin_phase"] for s in A["season_phase_stability"]]

short = f"Two uncatalogued eclipsing cataclysmic-variable candidates with {f(PA_h, 2)} h and {f(PB_h, 2)} h orbits"
claim = (f"Candidates: Gaia DR4 {A['source_id']} and Gaia DR4 {B['source_id']} are uncatalogued eclipsing "
         f"cataclysmic variables (white dwarfs accreting from a low-mass companion). A shows a {f(A['eclipse']['zr']['depth_mag'], 2)}-mag "
         f"ZTF r eclipse every P = {PA_h:.5f} h (confirmed against the n ± 1 c/d aliases by Gaia's non-daily sampling, "
         f"shuffle p ≤ {best_alias['gaia_shuffle_p']:.4f}, {p_alias_corr:.3f} after correcting for the {len(A['alias_comb'])} periods tested), Gaia XP H-alpha emission (EW {f(ha['ew_espels_halpha'], 2)} ± "
         f"{f(ha['ew_espels_halpha_uncertainty'], 2)} nm, probability {f(ha['ew_espels_halpha_probability'], 2)}), a GALEX "
         f"far-UV detection and an SED that needs a {sedA['two_bb']['T_hot_K']:.0f} K plus {sedA['two_bb']['T_cool_K']:.0f} K pair; "
         f"B shows eclipses up to {f(depthB, 1)} mag deep recurring at P = {PB_h:.4f} h "
         f"(cadence-preserving null p = {nullB['p']:.3f}) with flickering between eclipses. Both are absent from "
         f"{nkA} variable-star, CV, hot-subdwarf and spectroscopic catalogues; Gaia DR4's classifier labels both '{clsA}', "
         "while the ALeRCE broker's automated ZTF classifiers already rank A as CV/Nova and give B mixed CV/Nova and "
         "eclipsing-binary labels, without a period, eclipse measurement or spectrum.")

meta = {
    "id": FID,
    "name": f"Gaia DR4 {A['source_id']}",
    "batch_count": 2,
    "short_description": short,
    "subtitle": f"Eclipsing CV candidates · P = {f(PA_h, 4)} h and {f(PB_h, 4)} h · Gaia DR4 + ZTF + GALEX + PS1 + WISE",
    "claim": claim,
    "claim_type": "new discovery",
    "status": "candidate",
    "kind": "cataclysmic-variable-candidate",
    "moving": False,
    "discoverer": "Andrew Montague (@montnyc)",
    "discovered_date": R["generated_utc"][:10],
    "viewer": "data-plot",
    "coords": {"ra_deg": round(A["ra_deg"], 6), "dec_deg": round(A["dec_deg"], 6), "epoch_mjd": round(A["ephemeris"]["T0_mjd"], 4)},
    "identifiers": [f"Gaia DR4 {A['source_id']}", f"Gaia DR3 {A['source_id']}" if (A["dr3_same_id_sep_arcsec"] or 9) < 1 else None, f"PS1 {A['ps1']['objID']}",
                    f"WISEA {A['allwise']['AllWISE'].strip()}" if A["allwise"] else None,
                    f"Gaia DR4 {B['source_id']}", f"Gaia DR3 {B['source_id']}" if (B["dr3_same_id_sep_arcsec"] or 9) < 1 else None, f"PS1 {B['ps1']['objID']}",
                    f"WISEA {B['allwise']['AllWISE'].strip()}" if B["allwise"] else None],
    "images": {
        "cutouts": [
            {"src": f"{ASSETS}/cutout_A.webp", "label": f"A · Gaia DR4 {A['source_id']} · Pan-STARRS1 gri stack ({A['cutout']['fov_arcsec']}\", N up, E left)"},
            {"src": f"{ASSETS}/cutout_B.webp", "label": f"B · Gaia DR4 {B['source_id']} · Pan-STARRS1 gri stack ({B['cutout']['fov_arcsec']}\", N up, E left)"},
        ],
        "cutout_label": "Pan-STARRS1 DR2 gri stacks (N up, E left)",
        "fov_arcsec": A["cutout"]["fov_arcsec"],
        "scale_label": f"{A['cutout']['fov_arcsec']}\" field",
    },
    "summary_rows": [
        {"label": "A: orbital period", "value": f"{PA_h:.5f} h ({PA_d:.7f} ± {PA_e:.7f} d)",
         "dim": f"ZTF g/r + Gaia G · Gaia breaks the 1 c/d alias (p = {p_alias_corr:.3f} after trials correction)"},
        {"label": "A: eclipse depth", "value": f"{f(A['eclipse']['zr']['depth_mag'])} mag (ZTF r) · {f(A['eclipse']['zg']['depth_mag'])} (g) · {f(A['eclipse']['gaiaG']['depth_mag'])} (Gaia G)",
         "dim": f"same eclipse phase (to within one 0.05-phase bin of {min(secA):+.3f}) in {len(A['season_phase_stability'])} ZTF seasons"},
        {"label": "A: accretion signs", "value": f"H-alpha EW {f(ha['ew_espels_halpha'])} ± {f(ha['ew_espels_halpha_uncertainty'])} nm · FUV {f(A['galex']['fuv_mag'])}",
         "dim": f"Gaia XP emission probability {f(ha['ew_espels_halpha_probability'])} · GALEX AIS"},
        {"label": "A: SED", "value": f"{sedA['two_bb']['T_hot_K']:.0f} K + {sedA['two_bb']['T_cool_K']:.0f} K",
         "dim": f"chi2 {f(sedA['two_bb']['chi2'], 1)} / {sedA['two_bb']['dof']} vs one blackbody {f(sedA['one_bb']['chi2'], 1)} / {sedA['one_bb']['dof']}"},
        {"label": "B: eclipse period", "value": f"{PB_h:.4f} h",
         "dim": f"{esB['faint_within_0p075_phase']} of {esB['n_faint']} deep-fade points within ±0.075 phase · null p = {nullB['p']:.3f}"},
        {"label": "B: eclipse depth", "value": f"up to {f(depthB, 1)} mag (ZTF {depthB_band[1]})",
         "dim": f"faint points seen in ZTF fields {B['ztf_fields'][0]} and {B['ztf_fields'][1]} within an hour"},
        {"label": "catalogues", "value": f"0 matches ({nkA} catalogue cones, each with a positive control)",
         "dim": f"plus Frostbyrne, arXiv, Skydex main and {R['skydex']['open_prs_checked']} open PRs · ALeRCE labels disclosed"},
    ],
    "viewer_data": {
        "export_pill": f"Two eclipsing CV candidates · P = {f(PA_h, 3)} h and {f(PB_h, 3)} h · Gaia DR4 + ZTF",
        "plot": {
            "mode": "phase",
            "x_label": f"Orbital phase (A: P = {f(PA_h, 4)} h, T0 = MJD {f(A['ephemeris']['T0_mjd'], 4)}; B: P = {f(PB_h, 4)} h, T0 = MJD {f(B['ephemeris']['T0_mjd'], 4)})",
            "y_label": "Magnitude minus band median",
            "invert_y": True,
            "x_min": -0.5, "x_max": 0.5,
            "series": [
                {"label": f"A · ZTF r ({A['n_points']['zr']})", "color": "#ea580c", "style": "points", "points": fold_points(A, "A", "zr")},
                {"label": f"A · ZTF g ({A['n_points']['zg']})", "color": "#16a34a", "style": "points", "points": fold_points(A, "A", "zg")},
                {"label": f"A · Gaia G ({A['n_points']['gaiaG']})", "color": "#111827", "style": "points", "points": fold_points(A, "A", "gaiaG")},
                {"label": f"B · ZTF g+r and Gaia G ({B['n_points']['zg'] + B['n_points']['zr'] + B['n_points']['gaiaG']})", "color": "#7c3aed", "style": "points",
                 "points": sorted(fold_points(B, "B", "zg") + fold_points(B, "B", "zr") + fold_points(B, "B", "gaiaG"))},
            ],
        },
    },
    "reproduce": {
        "command": f"uv run --no-project --with requests --with numpy --with pandas --with astropy --with h5py --with matplotlib --with pillow python -I {CODE}/reproduce.py {CODE} {ASSETS}",
        "files": [
            {"path": f"{CODE}/reproduce.py", "label": "Fetches every input live, runs all checks and controls, writes results.json, figures and cutouts"},
            {"path": f"{CODE}/render_finding.py", "label": "Writes this page from results.json"},
            {"path": f"{CODE}/results.json", "label": "Every number quoted on this page"},
            {"path": f"{CODE}/lightcurves.csv", "label": "ZTF g/r (catflags = 0) and Gaia DR4 G epoch photometry for both stars"},
        ],
        "data_inputs": ("Gaia DR4 TAP (gaia_source, vari_summary, vari_classifier_result, ap_xp); Gaia DR4 epoch photometry via the Flatiron "
                        "Bhumi per-source mirror; IRSA ZTF light curves; MAST GALEX and Pan-STARRS1 DR2; VizieR AllWISE, eRASS1 and catalogue "
                        "cones; HEASARC 4XMM and 2RXS; IRSA dust maps; SIMBAD; arXiv API; Frostbyrne/gaia-dr4-fading-stars at a pinned commit; Skydex."),
    },
    "credit": {"observed_by": "ESA Gaia DR4, ZTF (Palomar 48-inch), GALEX, Pan-STARRS1, WISE",
               "measured_by": "Andrew Montague (@montnyc)", "found_by": "Andrew Montague (@montnyc)"},
    "data": {"survey": "Gaia DR4, ZTF, GALEX AIS, Pan-STARRS1 DR2, AllWISE",
             "release": "Gaia DR4; ZTF public light curves (IRSA); GALEX GR6/7; PS1 DR2; AllWISE",
             "usage_rules": "Public archival data; derived photometry tables and compressed Pan-STARRS1 cutouts."},
    "known_check": {
        "date": R["generated_utc"][:10],
        "sources": [k for k in A["known"] if not k.startswith("_")] + ["ALeRCE ZTF broker objects and light-curve classifications (3\")"]
                   + [f"Gaia DR4 {t}" for t in A["dr4_tables"]] + [f"Skydex main @ {R['skydex']['main_commit'][:8]} and {R['skydex']['open_prs_checked']} open PRs (source_id and 10\" position)"]
                   + [k for k in A["xray"]],
        "result": (f"0 matches for both stars in the {nkA} catalogue cones (each first returned its positive-control object), Frostbyrne, arXiv and Skydex. "
                   f"X-ray, A: {xr_line['A']}. X-ray, B: {xr_line['B']}. "
                   f"Gaia DR4 tables (each control returned a row): A {', '.join(f'{t} {n}' for t, n in A['dr4_tables'].items())}; B {', '.join(f'{t} {n}' for t, n in B['dr4_tables'].items())}. "
                   f"The vari_short_timescale entries give frequencies of {', '.join(f'{v:.1f}' for v in A['short_timescale_frequencies'].values() if v)} and {', '.join(f'{v:.1f}' for v in B['short_timescale_frequencies'].values() if v)} c/d, not the orbital periods; no Gaia table gives a period for either star. "
                   f"Prior machine labels exist: ALeRCE A: {alerce_line(A)}. ALeRCE B: {alerce_line(B)}. "
                   f"Manual check {R['generated_utc'][:10]} (not in reproduce.py): NED holds only the AllWISE catalogue entry at A's position, with no object type or redshift. "
                   f"Gaia DR4 classifies A as '{clsA}' (p = {f(pA, 3)}, prob_cv = {f(pcvA, 3)}) and B as '{clsB}' (p = {f(pB, 3)}, prob_cv = {f(pcvB, 3)})."),
    },
    "reported_to": "not yet",
}
meta["identifiers"] = [i for i in meta["identifiers"] if i]

# ------------------------------------------------------------------ body
gA, gB = A["gaia"], B["gaia"]
S = R["selection"]
body = f"""
## Evidence

**How they were found.** A Gaia DR4 search for strongly variable stars that sit below the main sequence (`phot_variable_flag = {S['phot_variable_flag']}`, parallax over error > {S['parallax_over_error_min']}, G < {S['G_max']}, BP−RP {S['bp_rp_range'][0]} to {S['bp_rp_range'][1]}, M_G fainter than {S['M_G_below']}, RUWE < {S['ruwe_max']}, trimmed G range > {S['trimmed_range_G_min_mag']} mag, G–BP and G–RP correlation > {S['pearson_G_BP_and_G_RP_min']}). Candidates then needed a GALEX far-UV or X-ray counterpart and no Gaia neighbour within {S['no_brighter_neighbour_within_arcsec']}" brighter than the target G + 2. Most stars passing these cuts are already catalogued; these two are not.

**Prior machine labels (disclosed).** No catalogue, paper or Skydex entry lists either star, but automated classifiers have looked at them. The ALeRCE broker's ZTF light-curve classifiers rank A's alert object as CV/Nova ({alerce_line(A)}) and give B's mixed labels ({alerce_line(B)}). Gaia DR4's own variability classifier (Ovr) gives both its class '{clsA}' (p = {f(pA, 2)} and {f(pB, 2)}; prob_cv = {f(pcvA, 3)} and {f(pcvB, 3)}); the DR4 tables do not expand this label. What is new here is the physical case: the orbital periods, the eclipses, A's H-alpha emission, the far-UV detections and the two-component SEDs.

### A · Gaia DR4 {A['source_id']}

- **Period, and why not its alias.** ZTF Lomb–Scargle (frequency step finer than 1/(10 × baseline)) peaks at {f(24 / A['lomb_scargle_top']['zr'][0][0], 4)} h in ZTF r and {f(24 / A['lomb_scargle_top']['zg'][0][0], 4)} h in ZTF g, with the 1 c/d alias at {f(z_alias[0]['period_h'], 4) if z_alias else 'n/a'} h almost as strong (ZTF r power {f(best_alias['ztf_zr_power'], 3)} vs {f(z_alias[0]['ztf_zr_power'], 3) if z_alias else 'n/a'}). Gaia does not sample on a daily rhythm, so it separates them: Gaia G power at {f(best_alias['period_h'], 4)} h has shuffle p ≤ {best_alias['gaia_shuffle_p']:.4f} (none of 2000 shuffles reached it), against p = {runner['gaia_shuffle_p']:.2f} for the next best alias ({f(runner['period_h'], 4)} h); allowing for the {len(A['alias_comb'])} candidate periods tested, p = {p_alias_corr:.3f}. An eclipse-window search over 1.5–6 h (no Lomb–Scargle; points more than {A['eclipse_search_crosscheck']['faint_cut_mag']} mag below the median count as in-eclipse) independently returns {f(A['eclipse_search_crosscheck']['best_period_h'], 4)} h with score {A['eclipse_search_crosscheck']['best_score']}, against {A['eclipse_search_crosscheck']['score_at_alias_minus_1cpd']} at the {f(A['eclipse_search_crosscheck']['alias_minus_1cpd_period_h'], 4)} h alias and {A['eclipse_search_crosscheck']['score_at_alias_plus_1cpd']} at {f(A['eclipse_search_crosscheck']['alias_plus_1cpd_period_h'], 4)} h. Bootstrap error on the period: {PA_e:.7f} d.
- **Eclipse.** Folded at P = {PA_d:.7f} d (T0 = MJD {f(A['ephemeris']['T0_mjd'], 4)}), the eclipse is {f(A['eclipse']['zr']['depth_mag'])} mag deep in ZTF r, {f(A['eclipse']['zg']['depth_mag'])} mag in ZTF g and {f(A['eclipse']['gaiaG']['depth_mag'])} mag in Gaia G. In each of {len(A['season_phase_stability'])} ZTF seasons ({', '.join(str(s['year']) for s in A['season_phase_stability'])}) the faintest 0.05-wide phase bin is centred between {min(secA):+.3f} and {max(secA):+.3f}, so the eclipse phase is stable{'' if abs(sum(secA) / len(secA)) < 0.02 else '; the mean offset of ' + f(sum(secA) / len(secA), 3) + ' means the eclipse is asymmetric or T0 is slightly off'}. The binned ZTF r eclipse has a full width at half depth of {f(A['eclipse']['fwhm_phase_zr'], 2)} in phase (about {A['eclipse']['fwhm_min_zr']:.0f} min), with a gradual fade before ingress. Folding at twice the period gives odd and even eclipses of {f(A['odd_even'][0]['median'], 3)} ± {f(A['odd_even'][0]['err'], 3)} and {f(A['odd_even'][1]['median'], 3)} ± {f(A['odd_even'][1]['err'], 3)} mag (ZTF r medians). Equal dips are consistent with P being the orbit but do not exclude an orbit of 2P with two equal eclipses; P is preferred because a {f(2 * PA_h, 1)} h binary of two similar stars would not sit this far below the main sequence or show H-alpha emission and far-UV flux.
- **Accretion signatures.** Gaia DR4 XP gives H-alpha pseudo-equivalent width {f(ha['ew_espels_halpha'])} ± {f(ha['ew_espels_halpha_uncertainty'])} nm (negative = emission; emission probability {f(ha['ew_espels_halpha_probability'])}, flag {int(ha['flags_espels_halpha'])}). GALEX AIS detects it in the far-UV at FUV = {f(A['galex']['fuv_mag'])} ± {f(A['galex']['fuv_magerr'])} ({f(A['galex']['sep'])}" from the Gaia position, artifact flag {int(A['galex']['fuv_artifact'])}); the tile had no NUV exposure.
- **Two-component SED.** GALEX FUV, PS1 ({', '.join(b for b in A['sed']['with_uv']['bands'] if b in 'grizy')}; {', '.join(A['sed']['ps1_bands_dropped']) or 'none'} dropped because PS1 averaged too few or too scattered epochs: {A['sed']['ps1_drop_rule']}) and AllWISE W1/W2, dereddened with SFD E(B−V) = {A['sed']['ebv_used']}: one blackbody gives chi2 = {f(sedA['one_bb']['chi2'], 1)} for {sedA['one_bb']['dof']} degrees of freedom; a hot {sedA['two_bb']['T_hot_K']:.0f} K plus cool {sedA['two_bb']['T_cool_K']:.0f} K pair gives chi2 = {f(sedA['two_bb']['chi2'], 1)} for {sedA['two_bb']['dof']}. Without the UV point the two fits cannot be distinguished (chi2 {f(A['sed']['without_uv']['two_bb']['chi2'], 1)} vs {f(A['sed']['without_uv']['one_bb']['chi2'], 1)} for two extra parameters), and the hot temperature is then unconstrained (the fit runs to the {A['sed']['without_uv']['two_bb']['T_hot_K']:.0f} K edge of the grid): the {sedA['two_bb']['T_hot_K']:.0f} K value rests on the single FUV point.

### B · Gaia DR4 {B['source_id']}

- **Deep eclipses.** {B['faint_point_quality']['n_faint_ztf']} ZTF points are more than 1 mag below the median and at least 0.3 mag brighter than their image limiting magnitude ({B['ztf_near_limit_faint_points_dropped']} fainter points near the limit are dropped everywhere). Faint points appear in both ZTF fields {B['ztf_fields'][0]} and {B['ztf_fields'][1]} within an hour of each other on {nights_pairs} nights, so they are not single-image artefacts. The deepest kept point is {f(depthB, 1)} mag below the median (ZTF {depthB_band[1]}).
- **Period.** Lomb–Scargle finds nothing above noise in this sparse, flickering light curve, so the period comes from an eclipse-window search on the {B['eclipse_search']['n_faint']} deep-fade points ({B['eclipse_search']['faint_definition']}) across {esB['n_freqs']} trial periods from 1.5 to 6 h ({esB['grid']}). The score is fade points minus other points inside the best 0.1-phase window. Best: P = {PB_h:.4f} h, score {esB['score_on_grid']} on the search grid ({esB['score_refined']} after refining the period: {esB['faint_inside']} fade and {esB['other_inside']} other points in the window); the best period more than 1% away scores {esB['second_best_score_outside_1pct']}. At this period {esB['faint_within_0p075_phase']} of the {esB['n_faint']} fade points, from {esB['faint_nights']} nights, fall within ±0.075 in phase. A cadence-preserving null (each night shifted by a random 0–1 d, same-night points kept together, same grid; {nullB['n_trials']} trials) reaches at most {nullB['null_max']} against the real {nullB['real_best']}, so p = {nullB['p']:.3f} (the smallest value {nullB['n_trials']} trials can give if none matches).
- **Flickering between eclipses.** Out-of-eclipse scatter is {f(B['eclipse']['zr']['out_of_eclipse_rms'])} mag rms in ZTF r and {f(B['eclipse']['gaiaG']['out_of_eclipse_rms'])} mag in Gaia G.
- **UV and SED.** GALEX AIS: FUV = {f(B['galex']['fuv_mag'])} ± {f(B['galex']['fuv_magerr'])}, NUV = {f(B['galex']['nuv_mag'])} ± {f(B['galex']['nuv_magerr'])} (NUV artifact flag {int(B['galex']['nuv_artifact'])}). With the UV, a {sedB['two_bb']['T_hot_K']:.0f} K plus {sedB['two_bb']['T_cool_K']:.0f} K pair is preferred (chi2 {f(sedB['two_bb']['chi2'], 1)} for {sedB['two_bb']['dof']} vs {f(sedB['one_bb']['chi2'], 1)} for {sedB['one_bb']['dof']}), but only {sedB['n_points']} points remain ({', '.join(sedB['bands'])}) after PS1 {', '.join(B['sed']['ps1_bands_dropped']) or 'none'} are dropped by the same rule, so this fit is weak; without the UV one blackbody is enough (chi2 {f(B['sed']['without_uv']['one_bb']['chi2'], 1)} for {B['sed']['without_uv']['one_bb']['dof']}). The hot component's implied radius, {f(RhotB, 3)} R☉, is white-dwarf sized, and in this fit it supplies only {100 * B['sed']['hot_fraction_r']:.0f}% of the r-band light, so eclipsing it completely would dim the system by at most {f(B['sed']['max_depth_if_hot_component_fully_eclipsed_mag'], 2)} mag. The observed {f(depthB, 1)} mag eclipse therefore needs the eclipsed light to come from something larger and brighter in the optical, such as an accretion disc. This rests on a 5-point, 4-parameter fit, so it is suggestive, not decisive; the flickering points the same way. ALeRCE's latest classifier calls B an Algol-type eclipsing binary (EA), which this alternative would match. Gaia XP gives no H-alpha measurement for B.

### Blends and astrometry

Neither star has a Gaia DR4 neighbour within 6" brighter than its own G + 2 (other Gaia sources within 10": {len(A['neighbours_10arcsec'])} for A, {len(B['neighbours_10arcsec'])} for B, none brighter than G + 2 within 6"). RUWE = {f(gA['ruwe'], 3)} (A) and {f(gB['ruwe'], 3)} (B); `ipd_frac_multi_peak` = {gA['ipd_frac_multi_peak']} and {gB['ipd_frac_multi_peak']}. All ZTF points used lie within {f(max(A['ztf_max_sep_arcsec'], B['ztf_max_sep_arcsec']), 2)}" of the Gaia position.

## Measured

| | A | B |
|---|---|---|
| Gaia DR4 source_id | {A['source_id']} | {B['source_id']} |
| RA, Dec (deg, ICRS) | {f(A['ra_deg'], 6)}, {f(A['dec_deg'], 6)} | {f(B['ra_deg'], 6)}, {f(B['dec_deg'], 6)} |
| l, b (deg) | {f(A['l_deg'], 2)}, {f(A['b_deg'], 2)} | {f(B['l_deg'], 2)}, {f(B['b_deg'], 2)} |
| G (mean), BP−RP | {f(gA['phot_g_mean_mag'], 3)}, {f(gA['bp_rp'], 3)} | {f(gB['phot_g_mean_mag'], 3)}, {f(gB['bp_rp'], 3)} |
| parallax (mas) | {f(gA['parallax'], 3)} ± {f(gA['parallax_error'], 3)} | {f(gB['parallax'], 3)} ± {f(gB['parallax_error'], 3)} |
| proper motion (mas/yr) | {f(gA['pmra'], 2)}, {f(gA['pmdec'], 2)} | {f(gB['pmra'], 2)}, {f(gB['pmdec'], 2)} |
| period (h) | {PA_h:.5f} | {PB_h:.4f} |
| T0 (MJD, mid-eclipse) | {f(A['ephemeris']['T0_mjd'], 4)} | {f(B['ephemeris']['T0_mjd'], 4)} |
| GALEX FUV / NUV | {f(A['galex']['fuv_mag'])} / no exposure | {f(B['galex']['fuv_mag'])} / {f(B['galex']['nuv_mag'])} |
| Gaia XP H-alpha EW (nm) | {f(ha['ew_espels_halpha'])} ± {f(ha['ew_espels_halpha_uncertainty'])} | not measured |
| E(B−V) SFD / S&F 2011 | {A['ebv']['sfd_1998']} / {A['ebv']['schlafly_finkbeiner_2011']} | {B['ebv']['sfd_1998']} / {B['ebv']['schlafly_finkbeiner_2011']} |
| Gaia DR4 Ovr class | {clsA} (p = {f(pA, 3)}, prob_cv = {f(pcvA, 3)}) | {clsB} (p = {f(pB, 3)}, prob_cv = {f(pcvB, 3)}) |
| photometry used | ZTF g {A['n_points']['zg']}, r {A['n_points']['zr']}, Gaia G {A['n_points']['gaiaG']} | ZTF g {B['n_points']['zg']}, r {B['n_points']['zr']}, Gaia G {B['n_points']['gaiaG']} |

## Inferred

- **Distance and luminosity** (assuming 1/parallax, no zero-point correction, and the full Schlafly & Finkbeiner map reddening in front of the star, A_G = {f(A['cmd']['A_G_assumed'] / A['ebv']['schlafly_finkbeiner_2011'], 2)} E(B−V)): A at about {A['cmd']['distance_pc_1_over_plx'] / 1000:.1f} kpc with dereddened M_G ≈ {f(A['cmd']['M_G_median_dereddened'], 1)} and BP−RP ≈ {f(A['cmd']['bp_rp_dereddened'], 2)}; B at about {B['cmd']['distance_pc_1_over_plx'] / 1000:.1f} kpc with M_G ≈ {f(B['cmd']['M_G_median_dereddened'], 1)} and BP−RP ≈ {f(B['cmd']['bp_rp_dereddened'], 2)}. They sit {f(A['cmd']['M_G_median_dereddened'] - A['cmd']['main_sequence_cut_M_G'], 1)} mag (A) and {f(B['cmd']['M_G_median_dereddened'] - B['cmd']['main_sequence_cut_M_G'], 1)} mag (B) below the main-sequence cut, between the white-dwarf and main-sequence tracks where CVs live.
- **What the hot light is.** For A, the {sedA['two_bb']['T_hot_K']:.0f} K component implies a radius of about {f(Rhot, 2)} R☉ at that distance, about {Rhot / 0.0125:.0f} times a typical 0.0125 R☉ white dwarf; the UV-free fit, pinned at the {A['sed']['without_uv']['two_bb']['T_hot_K']:.0f} K grid edge, gives {f(RhotA_nouv, 3)} R☉. Because the temperature rests on one FUV point, this is a range, not a measurement. At the cooler end the hot light is far too extended for a bare white dwarf and fits an accretion disc (or a hot subdwarf); with the H-alpha emission and the eclipse this favours a CV over a detached white-dwarf + M-dwarf binary, but does not exclude it.
- **Not a hot subdwarf binary (sdB + dM, HW Vir type) as far as these data go.** That would also give a ~3 h eclipsing binary with a ~0.1 R☉ hot star, but sdB stars have M_G of about 4–5, brighter than A's dereddened {f(A['cmd']['M_G_median_dereddened'], 1)}, and HW Vir systems do not usually show H-alpha in emission at this strength. A spectrum settles it.
- **Distance caveat.** Gaia GSP-Phot gives {gA['distance_gspphot'] / 1000:.1f} kpc for A and {gB['distance_gspphot'] / 1000:.1f} kpc for B, against 1/parallax of {A['cmd']['distance_pc_1_over_plx'] / 1000:.1f} and {B['cmd']['distance_pc_1_over_plx'] / 1000:.1f} kpc; GSP-Phot assumes a single normal star, which these are not, so the parallax distance is used.
- **Not an active star.** Gaia's '{clsA}' label does not explain a narrow eclipse that keeps the same phase for {len(A['season_phase_stability'])} seasons, nor far-UV flux of this strength.
- **Class.** Eclipsing CVs with 3–4 h periods sit just above the 2–3 h period gap, where nova-like systems (often SW Sex stars) dominate. A spectrum is needed to say which subclass either star belongs to.

## Confidence

Judgment call, not a computed probability. A: high confidence it is an accreting eclipsing binary, since the period, eclipse, H-alpha emission, far-UV flux and two-component SED come from four independent instruments. B: moderate. The eclipses are real (two ZTF fields, plus Gaia), but the period rests on {esB['n_faint']} deep-fade points (null p = {nullB['p']:.3f}), its UV evidence is one GALEX visit with an NUV artifact flag, and its SED is also consistent with a detached white dwarf + K/M dwarf.

## Left out

- ZTF points with `catflags` ≠ 0, and ZTF deep-fade points of B within 0.3 mag of the image limiting magnitude.
- PS1 mean magnitudes are averages over random eclipse phases: their standard deviation is used as the SED error, and bands with {A['sed']['ps1_drop_rule']} are left out ({', '.join(A['sed']['ps1_bands_dropped']) or 'none'} for A, {', '.join(B['sed']['ps1_bands_dropped']) or 'none'} for B).
- The selection cuts are recorded in results.json; reproduce.py does not rerun the all-sky search, only confirms each star's values.
- ZTF times are heliocentric (HJD); Gaia times are barycentric. The difference (seconds) is negligible here.
- TNS and Gaia Science Alerts (not queried), Fink and Lasair broker classifications (Fink was unreachable when checked; Lasair needs an account), Swift 2SXPS (no working positive control), SDSS spectra (the SDSS server was not reachable when checked), and H-alpha surveys (both stars are outside the IPHAS/VPHAS latitude range).

## Open questions

- An optical spectrum of each: Balmer and He II emission would confirm CV status and the subclass.
- Time-resolved photometry of A's eclipse to measure its width and shape and test for a white-dwarf ingress.
- A refined ephemeris for B from denser photometry (for example ATLAS or a dedicated night), and a search for its outbursts.

## Reproduce

`{meta['reproduce']['command']}` fetches every input live and rewrites `results.json` and `lightcurves.csv` (in the code folder) and the cutouts and figures (`fold_A.webp`, `fold_B.webp`, `sed.webp`, in the assets folder); `python -I {CODE}/render_finding.py {CODE} findings/{FID}.md` regenerates this page (needs `--with pandas --with pyyaml`). Random seed {R['seed']}. Results generated {R['generated_utc']}.

## Corrections

None yet.
"""

out = "---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=120) + "---\n" + body
pathlib.Path(sys.argv[2]).write_text(out)
print("wrote", sys.argv[2], len(out), "bytes")
