"""D9 step 17: write the Skydex finding page and copy code, tables and figure for one candidate.
Usage: 17_make_finding.py <tic> <outroot>   (outroot gets findings/<id>.md, findings/code/<id>/, findings/assets/<id>/)"""
import sys, os, json, csv, shutil, numpy as np
tic, root = sys.argv[1], sys.argv[2]; fid = f"tic-{tic}-transit-candidate"
C = json.load(open(f"res_{tic}/candidate.json")); L = {r["tic"]: r for r in csv.DictReader(open("leads_vet.csv"))}[tic]; N = {r["tic"]: r for r in csv.DictReader(open("novelty.csv"))}[tic]
CEN = json.load(open(f"centroid_{tic}.json")); E = list(csv.DictReader(open(f"res_{tic}/epochs.csv")))
code = os.path.join(root, "findings", "code", fid); assets = os.path.join(root, "findings", "assets", fid); os.makedirs(code, exist_ok=True); os.makedirs(assets, exist_ok=True)
P, t0 = C["period_d"], C["t0_btjd"]; secs = C["sectors"]; tr = C["trapezoid"]; sec = C["secondary"]; di = C["difference_image"]; R = C["star"]["radius_rsun"]
rp_j = C["rp_rjup_box"]; rp_e = R * np.sqrt(C["depth_ppt"] / 1e3) * 109.1
mc = CEN["mean_transit"]; cc = CEN["mean_control"]
T = {"24978854": dict(
    name="TIC 24978854 b (candidate)", catnote="NED lists the WISE and 2MASS sources at this position (WISEA J015759.01-072541.3, 2MASS J01575898-0725414) under its default extragalactic class; the Gaia parallax (4.52 mas) shows they are the star. ALeRCE has one ZTF alert object 0.9 arcsec away (ZTF17aadlhxb, a single detection, classed stellar). The repository checker reported no VSX entry within 20 arcsec; that is a dropped answer of the VizieR mirror, since VSX does list the star as ROT (see the known-object check).", claim_extra="The star is a catalogued rotational variable (VSX type ROT, Gaia SOLAR_LIKE); the dip is not catalogued. ", spt="an early M dwarf", size=f"{rp_j:.2f} Rjup",
    short="A flat-bottomed 2 per cent dip every 4.317 d on an early M dwarf, 18 times in 3 TESS sectors; planet candidate",
    origin="It was detected in the sector-97 K/M-dwarf box-least-squares search of the companion finding tic-201816114-transit-candidate (S/N 20.5, SDE 47, 7 epochs, all planet-like rules passed) and dropped there by rule, because the star is listed as a rotational variable. This page asks whether the dip itself is real, on target and uncatalogued.",
    lcsrc="TESS full-frame-image cutouts (TESSCut) of sectors 30 (2020, 10-min), 97 (2025, 200-s) and 108 (2026, 200-s). QLP has a light curve for sector 97 only, so sectors 30 and 108 are independent of the detection.",
    var="VSX lists the star (as Gaia DR3 2466416825501114112) with type ROT and no period. Gaia DR3 flags it VARIABLE with classifier class SOLAR_LIKE (score 0.12) and Gaia DR4 SOLARLIKE (0.98). It is not in Gaia DR3 vari_eclipsing_binary, vari_planetary_transit or vari_rotation_modulation, and has no non-single-star solution in DR3 or DR4. No listed type is eclipsing and no source gives a 4.3 d period.",
    rvtxt="Gaia DR3 gives a mean radial velocity of 24.8 +- 3.2 km/s from 34 transits but no epoch statistics at this magnitude (G = 15.1), so it does not constrain a companion."),
  "154844593": dict(
    name="TIC 154844593 b (candidate)", claim_extra="Gaia resolves a faint co-moving star 1.6 arcsec away that TESS cannot separate from the target; the dip could be on either. ", catnote="NED lists the WISE source at this position (WISEA J230347.50-300812.0) under its default extragalactic class; the Gaia parallax (3.92 mas) shows it is the star. The ExoFOP page of the TIC has no planet parameters, files or observations.", spt="an early M dwarf at 255 pc", size=f"{rp_j:.2f} Rjup",
    short="A flat-bottomed 1.4 per cent dip every 5.031 d on an early M dwarf, 16 times in 5 TESS sectors; planet candidate",
    origin="It was detected in the sector-96 run of the K/M-dwarf box-least-squares search of the companion finding tic-201816114-transit-candidate (S/N 10.6, SDE 13.3, 3 epochs) and dropped there because it failed one rule, P6: the out-of-transit fold was not flat enough (depth 2.3 times the out-of-transit range, threshold 4). This page asks whether the dip is real, on target and uncatalogued.",
    lcsrc="TESS full-frame-image cutouts (TESSCut) of sectors 2 (2018, 30-min), 29 (2020, 10-min), 69 (2023, 200-s), 96 (2025, 200-s) and 106 (2026, 200-s). QLP has light curves for sectors 69 and 96 only. The detection used sector 96, so four of the five sectors are independent of it; sectors 2, 29 and 106 were fetched only after the signal had been seen in 69 and 96.",
    var="VSX has no entry within 42 arcsec. Gaia DR3 has no variability flag for the star (phot_variable_flag NOT_AVAILABLE); Gaia DR4 classifies it SOLARLIKE (score 0.95), a rotational-variability class, with no period. It is not in Gaia DR3 vari_eclipsing_binary or vari_planetary_transit and has no non-single-star solution in DR3 or DR4. SIMBAD has no object within 15 arcsec.",
    rvtxt="Gaia DR3 gives a mean radial velocity of -28.2 +- 6.3 km/s from 9 transits but no epoch statistics at this magnitude (G = 15.2), so it does not constrain a companion."),
  "11650366": dict(
    name="TIC 11650366 b (candidate)", claim_extra="", catnote="NED lists the WISE source at this position (WISEA J012715.02-284233.1) under its default extragalactic class; the Gaia parallax (10.27 mas) shows it is the star.", spt="a late-K / early-M dwarf at 97 pc", size=f"{rp_e:.1f} Earth radii",
    short="A 1.7 ppt dip every 7.093 d on a nearby late-K dwarf, 18 times in 6 TESS sectors; sub-Neptune-size planet candidate",
    origin="It was detected in the sector-97 K/M-dwarf box-least-squares search of the companion finding tic-201816114-transit-candidate (S/N 12.0, SDE 22, 8 epochs) and dropped there because it failed one rule, P6: the out-of-transit fold was not flat enough (depth 3.2 times the out-of-transit range, threshold 4). The star varies by a few ppt on a time scale of days. This page asks whether the dip is real, on target and uncatalogued.",
    lcsrc="QLP light curves of sectors 3 (2018, 30-min), 30 (2020, 10-min), 97 (2025, 200-s) and 104 (2026, 200-s), and aperture photometry on TESSCut cutouts for sectors 106 and 107 (2026), which have no QLP light curve yet. Five of the six sectors are independent of the detection.",
    var="VSX has no entry within 42 arcsec. Gaia DR3 has no variability flag or class for the star (phot_variable_flag NOT_AVAILABLE), Gaia DR4 has no classifier row, and neither release has a non-single-star solution. SIMBAD lists it as the high-proper-motion star GR* 47 with three references (two proper-motion lists and the Gaia Catalogue of Nearby Stars).",
    rvtxt="Gaia DR3 has 24 radial-velocity transits: mean -8.13 +- 0.71 km/s, rv_chisq_pvalue 0.75, rv_renormalised_gof -0.43, i.e. consistent with a constant velocity at the few-km/s level of single epochs. A stellar companion on a 7.09 d orbit would move the star by tens of km/s, so an eclipsing stellar companion of the target itself is disfavoured; a brown dwarf is not excluded.")}[tic]
rows = "\n".join(f"| {e['epoch']} | {float(e['t_mid_btjd']):.4f} | {e['sector']} | {float(e['depth_ppt']):.2f} +- {float(e['err_ppt']):.2f} | {e['n_in_box']} |" for e in E)
psd = "; ".join(f"sector {s}: {C['per_sector_depth_ppt'][str(s)][0]:.2f} +- {C['per_sector_depth_ppt'][str(s)][1]:.2f}" for s in secs)
scan = "; ".join(f"s{s}: S/N {v['snr']} (elsewhere in phase at most {v['next_best_snr_elsewhere']}, flipped flux {v['best_snr_flipped']})" for s, v in C["per_sector_scan_at_detection_period"].items())
dis = "; ".join(f"s{s}: {v['offset_arcsec']} arcsec" for s, v in di.items())
d3 = "; ".join(f"s{s}: {v['depth_in_3x3_ppt']} ({v['control_phase_0p37']['depth_in_3x3_ppt']})" for s, v in di.items())
rot = "; ".join(f"s{s}: {v['P_rot_d']} d, {v['semi_amplitude_ppt']} ppt" for s, v in C["rotation"].items())
# 20-minute bins within 6 h of mid-transit for the viewer
F = list(csv.DictReader(open(f"res_{tic}/fold.csv"))); h = np.array([float(r["hours_from_mid_transit"]) for r in F]); f = np.array([float(r["flux_ppt"]) for r in F]); pts = []
for a in np.arange(-6.0, 6.0 - 1e-9, 1 / 3):
    m = (h >= a) & (h < a + 1 / 3)
    if m.sum() >= 5: pts.append([round(float((a + 1 / 6) / 24 / P), 5), round(float(np.mean(f[m])), 2), round(float(np.std(f[m]) / np.sqrt(m.sum())), 2)])
cen_txt = f" Converted to sky coordinates with each sector's WCS and averaged over sectors, the dip centroid lies {mc['dE']} +- {mc['se_E']} arcsec east and {mc['dN']} +- {mc['se_N']} arcsec north of the star's own image centroid (control phase: {cc['dE']} +- {cc['se_E']}, {cc['dN']} +- {cc['se_N']})."
ontgt = "Difference images (out-of-transit minus in-transit frames) peak on the target in all three sectors." if tic == "24978854" else "Difference images (out-of-transit minus in-transit frames) peak within about half a pixel (11 arcsec) of the target in all five sectors." if tic == "154844593" else "The signal is too shallow for a single-sector difference image (out-of-transit minus in-transit frames) to localise it; the sectors are therefore combined."
cenline = cen_txt if tic != "11650366" else ""
line = "The epoch shifts follow one straight line, i.e. a single slightly different period." if tic != "11650366" else "In sectors 3, 30, 104 and 107 the epoch shifts follow one straight line, i.e. a single slightly different period; in sector 106 the highest box is at an unrelated phase, and at the phase the other sectors predict it shows 0.6 +- 0.5 ppt."
if tic == "24978854":
    ev_extra = f"""**Not a rotation artefact.** The dip lasts 1.9 h and recurs on a strict linear ephemeris for 2,200 days (509 cycles); spots and flares do neither. Lomb-Scargle periods of the out-of-transit flux differ from sector to sector ({rot}) and none equals the orbital period, so TESS does not measure a stable rotation period here and there is no sign that the star rotates synchronously. Transits that fall on the brighter half of the fitted modulation are {C['depth_vs_rotation']['bright_half_ppt'][0]} +- {C['depth_vs_rotation']['bright_half_ppt'][1]} ppt deep, those on the fainter half {C['depth_vs_rotation']['faint_half_ppt'][0]} +- {C['depth_vs_rotation']['faint_half_ppt'][1]} ppt."""
    nb = "Gaia DR3 lists one other source within 42 arcsec: G = 20.70 at 27.5 arcsec. Even a total eclipse of it would give a 4 ppt dip, a fifth of what is seen, so no catalogued neighbour can make the signal."
    fp_nb = "- **Unresolved blend inside about 2 arcsec** that Gaia does not list (a bound companion or a background binary). The pixel centroid cannot see it. RUWE is 0.99 and Gaia reports no multi-peak images, which argues against a bright close companion but does not exclude a faint one."
    conf = "High that a 2 per cent, flat-bottomed dip repeats every 4.317 d on this star or within about 2 arcsec of it: 18 of 18 covered epochs show it, in three sectors spanning six years, two of which the detection never used, and the pixels of all three sectors place it on the star. Moderate that the transiting object is a planet: its radius (about 0.8 Jupiter radii) is equally that of a brown dwarf or a very small star, and only a mass measurement can tell. Giant planets around M dwarfs are rare, which makes both the planet reading interesting and the stellar-companion reading a serious alternative. This is a judgment, not a computed probability."
    left = "- No transit model with limb darkening was fitted; the trapezoid is a shape test only.\n- TESS cutout photometry is not corrected for dilution.\n- The second lead from the same search examined with it, TIC 11650366, is staged as its own page. Leads rejected in the same pass are listed in the staging notes."
elif tic == "154844593":
    span = float(E[-1]["t_mid_btjd"]) - float(E[0]["t_mid_btjd"])
    ev_extra = f"""**Not a rotation artefact.** The dip lasts {tr['T14_h'][1]:.1f} h and recurs on a strict linear ephemeris for {span:,.0f} days ({int(E[-1]['epoch']) - int(E[0]['epoch'])} cycles); spots and flares do neither. Lomb-Scargle periods of the out-of-transit flux differ from sector to sector ({rot}) and none equals the orbital period. Transits that fall on the brighter half of the fitted modulation are {C['depth_vs_rotation']['bright_half_ppt'][0]} +- {C['depth_vs_rotation']['bright_half_ppt'][1]} ppt deep, those on the fainter half {C['depth_vs_rotation']['faint_half_ppt'][0]} +- {C['depth_vs_rotation']['faint_half_ppt'][1]} ppt."""
    nb = "Gaia DR3 lists one other source within 42 arcsec: G = 19.41 at 1.6 arcsec (DR3 6605089814922594944), 4.2 mag fainter than the target, with the same proper motion (22.2, -2.0 against 22.3, -1.0 mas/yr) and a parallax that agrees (4.18 +- 0.41 against 3.92 +- 0.03 mas): very probably a bound companion. It has no Gaia colour. With 2 per cent of the target's flux in G it would need a 72 per cent eclipse to make the dip, less if it is redder than the target, as a fainter companion would be. TESS pixels (21 arcsec) cannot separate the two stars, so every statement here about the position means 'on the pair'."
    fp_nb = "- **The dip is on the 1.6 arcsec companion**, not on the brighter star. That star would then be eclipsed by roughly 40 to 70 per cent, which is an eclipsing binary and not a planet. TESS cannot test this; the flat bottom and the absence of a secondary eclipse at the 3.6 ppt level (in units of the combined light) argue against two similar stars but do not exclude a small star eclipsed by a cooler one. A single ground-based transit at arcsecond resolution would settle it.\n- **Unresolved blend inside about 1 arcsec** that Gaia does not list. RUWE is 0.97 and 2 per cent of Gaia's images are multi-peaked."
    conf = "High that a 1.4 per cent, flat-bottomed dip repeats every 5.031 d on this pair of stars: 16 of 16 covered epochs show it, in five sectors spanning eight years, four of which the detection never used, each at S/N 9 to 12 by itself, and the pixels place it within a few arcsec of the target. Undecided whether it is on the bright star or on its faint companion 1.6 arcsec away; only the first case is a planet candidate. If it is on the bright star, the companion's radius (about 0.7 Jupiter radii) is equally that of a giant planet, a brown dwarf or a very small star, and only a mass measurement can tell. This is a judgment, not a computed probability."
    left = "- No transit model with limb darkening was fitted; the trapezoid is a shape test only.\n- TESS cutout photometry is not corrected for dilution (the 1.6 arcsec companion adds about 2 per cent in G).\n- The sector-96 search output available here lists real-flux detections only, so the number of sign-flipped detections failing only the flatness rule is not known for this sector (in sector 97 it was 6 against 3 real). The candidate rests on the four other sectors, not on that selection.\n- No calibrated injection test of the centroid was made for this star; the per-sector control-phase centroids are given instead.\n- Other sector-96 leads examined in the same pass (one known TOI, three rejected, one left as a lead) are in `rejected_leads.csv`."
else:
    PR = json.load(open(f"prftest_{tic}.json")); PC = json.load(open(f"phasecurve_{tic}.json"))
    OT = json.load(open(f"ontarget_{tic}_b.json")); OT0 = json.load(open(f"ontarget_{tic}.json")); S6 = json.load(open("s106_epochs.json")); OF = json.load(open(f"ontarget_fig_{tic}.json"))
    sn = lambda k: "104 (second orbit)" if k == "1042" else k
    ot_rows = "\n".join(f"| {sn(k)} | {v['emp']['a_target_ppt']:.2f} +- {v['emp']['err_target']:.2f} | {v['emp']['a_neighbour_ppt']:.2f} +- {v['emp']['err_neighbour']:.2f} | {v['emp']['corr']:.2f} | {v['contrast']['observed_ppt']:.2f} +- {v['contrast']['err']:.2f} | {v['contrast']['expected_if_target']:.2f} / {v['contrast']['expected_if_neighbour']:.2f} | {v['centroid_towards_neighbour_arcsec']['observed']:.1f} | {v['centroid_towards_neighbour_arcsec']['injected_on_target_mean_sd'][0]:.1f} / {v['centroid_towards_neighbour_arcsec']['injected_on_neighbour_mean_sd'][0]:.1f} (+- {v['centroid_towards_neighbour_arcsec']['injected_on_neighbour_mean_sd'][1]:.0f}) |" for k, v in OT["per_sector"].items())
    ce, cg = OT["combined"]["emp_all_sectors"], OT["combined"]["gau_all_sectors"]; cc_, ca_ = OT["combined"]["centroid_all_sectors"], OT["combined"]["contrast_all_sectors"]; w2 = ce["two_amplitude_weighted_mean_ppt"]
    loo = [OT["combined"][k]["frac_neighbour_injections_with_delta_ge_observed"] for k in OT["combined"] if k.startswith(("emp_without_", "gau_without_")) and not k.endswith("_104")]
    f104 = OT0["per_sector"]["104"]["emp"]; e402 = S6["s106_e402"]; e404 = S6["s106_e404"]
    pr = "; ".join(f"s{s}: {v['chi2_target']} / {v['chi2_neighbour']}" for s, v in PR.items() if s.isdigit())
    pc = "; ".join(f"s{s}: {v['P']['semi_amp_ppt']} ppt, phase {v['P']['phase_of_max']}" for s, v in PC.items())
    ev_extra = f"""**Leave-one-sector-out.** With the ephemeris fitted on the other five sectors, the held-out sector shows the dip at 4.8 sigma (s3), 3.9 (s30), 11.1 (s97), 5.9 (s104), 1.3 (s106) and 5.2 (s107) (`joint_11650366.txt`). Sector 106 is the weak one: its two epochs give 0.0 +- 0.7 and 1.2 +- 0.8 ppt in cutout photometry.

**The epoch without a dip (402, BTJD 4241.496, sector 106).** It is fully covered ({e402['n_frames_in_box']} frames in the box, no gap larger than {e402['largest_gap_within_0p5d_h']} h within half a day), the background is at the sector median ({e402['bkg_in_box_over_sector_median']}) and flat, and the image centroid does not move ({e402['centroid_shift_in_box_mpix'][0]}, {e402['centroid_shift_in_box_mpix'][1]} millipixel). The depth is {e402['depth_ppt_ap3_win1.0'][0]} +- {e402['depth_ppt_ap3_win1.0'][1]} ppt in the 3x3 aperture, {e402['depth_ppt_ap1_win1.0'][0]} +- {e402['depth_ppt_ap1_win1.0'][1]} in one pixel and {e402['depth_ppt_ap5_win1.0'][0]} +- {e402['depth_ppt_ap5_win1.0'][1]} in 5x5, with either a 1 d or a 0.5 d detrending window. No box of the transit duration within +-9.6 h of the predicted time exceeds S/N {e402['best_box_within_0p4d']['snr']}, so a timing offset does not explain it. It is a clean non-detection, 2.5 sigma below the mean depth; among 18 epochs one that low is expected by chance about 12 per cent of the time. The other sector-106 epoch (404) shows {e404['depth_ppt_ap3_win1.0'][0]} +- {e404['depth_ppt_ap3_win1.0'][1]} ppt. Epoch 407 (3.5 ppt) falls in scattered light (background {S6['s107_e407']['bkg_in_box_over_sector_median']} times the sector median) and its depth is not reliable (`s106_epochs.json`). A transit that is truly missing would count against a strictly periodic transiting companion, so this epoch is the weakest point of the candidate.

**Second reduction.** The TESS-SPOC full-frame light curves of sectors 3 and 30 show the box at the same epoch shifts as QLP to within one scan step, at S/N 4.1 and 5.0 (`lcscan_11650366.txt`); weak, but independent of QLP.

**Not locked to the star's variability.** In sector 97 the out-of-transit flux has a Lomb-Scargle peak near 7.0 d (3 ppt), close to the 7.09 d orbital period, which is why the search's flatness rule failed. A sinusoid at exactly the orbital period fitted sector by sector does not keep its phase ({pc}), so the modulation is spots or systematics, not a companion-induced phase curve. The 2.4 h dip itself is far shorter than any spot feature and keeps a linear ephemeris for 2,900 days."""
    nb = f"""Gaia DR3 lists two other sources within 42 arcsec: G = 18.92 at 21.4 arcsec (20.6 arcsec west, 4.0 north; parallax 0.59 mas, a background star), which would need a 76 per cent eclipse (82 per cent from its z magnitude), and G = 20.16 at 35.5 arcsec, which cannot produce the depth at all. Legacy Survey DR10 (6 to 8 exposures per band) lists no other source within 30 arcsec brighter than z = 21.7; the brightest would need an eclipse 13 times deeper than total. Pan-STARRS1 DR2 lists single-detection objects around the star that Legacy Survey DR10 does not have; they are taken to be artefacts of the bright star (`deepcat_{tic}.csv`). The inner few arcsec, under the star's own image, are not constrained by either survey. The G = 18.9 star is therefore the only catalogued alternative host. It lies about one TESS pixel from the target, so the question is put to three pixel statistics, each calibrated by injection.

*Two-amplitude template fit.* Each sector's difference image is fitted with two free amplitudes, a response-function template at the target position and the same template shifted to the neighbour's position (the star's own out-of-transit image as template; a Gaussian template gives the same answers), in ppt of the target flux. Errors and their correlation come from the same fit on difference images at {len(OT['control_phases'])} control phases. *Injection.* At each control phase a box dip of 1.74 ppt on the target, or the same flux deficit on the neighbour (its 76 per cent eclipse), is subtracted from the cutout frames and the whole chain rerun. *Aperture contrast.* Flux deficit in the 3x3 aperture centred on the neighbour's pixel minus that in the 3x3 aperture centred on the target pixel (shared pixels cancel), with the value each hypothesis predicts from the injections. *Centroid.* Shift of the difference-image centroid along the direction to the neighbour.

| Sector | Amplitude at target (ppt) | Amplitude at neighbour (ppt) | Correlation | Aperture contrast (ppt) | expected if target / neighbour | Centroid towards neighbour (arcsec) | expected if target / neighbour (scatter) |
|---|---|---|---|---|---|---|---|
{ot_rows}

Combined over sectors with the control covariances, the two amplitudes are {w2['target']:.2f} +- {w2['err_target']:.2f} ppt at the target and {w2['neighbour']:.2f} +- {w2['err_neighbour']:.2f} ppt at the neighbour (correlation {w2['corr']:.2f}). With one common amplitude placed on either star, chi-square(neighbour) minus chi-square(target) is {ce['delta_chi2_N_minus_T']:.1f}; injections on the target give {ce['injected_on_target_delta_p16_p50_p84'][1]:.1f} ({ce['injected_on_target_delta_p16_p50_p84'][0]:.1f} to {ce['injected_on_target_delta_p16_p50_p84'][2]:.1f}), injections on the neighbour {ce['injected_on_neighbour_delta_p16_p50_p84'][1]:.1f} ({ce['injected_on_neighbour_delta_p16_p50_p84'][0]:.1f} to {ce['injected_on_neighbour_delta_p16_p50_p84'][2]:.1f}). The observed value is reached by {100 * ce['frac_neighbour_injections_with_delta_ge_observed']:.3g} per cent of 4,000 neighbour-injection draws with the empirical template and {100 * cg['frac_neighbour_injections_with_delta_ge_observed']:.3g} per cent with the Gaussian one, and sits at percentile {100 * ce['frac_target_injections_with_delta_le_observed']:.0f} of the target injections. Leaving out any one sector, the neighbour fraction stays between {100 * min(loo):.3g} and {100 * max(loo):.2g} per cent. The mean centroid shift towards the neighbour is {cc_['observed_mean_towards_neighbour_arcsec']:.1f} arcsec (target injections {cc_['injected_on_target_pct'][2]:.1f}, neighbour injections {cc_['injected_on_neighbour_pct'][2]:.1f}; {100 * cc_['frac_neighbour_injections_le_observed']:.1f} per cent of neighbour draws are as low as observed). The aperture contrast is {ca_['observed_weighted_mean_ppt']:.2f} ppt (target {ca_['injected_on_target_pct'][2]:.2f}, neighbour {ca_['injected_on_neighbour_pct'][2]:.2f}; {100 * ca_['frac_neighbour_injections_le_observed']:.0f} per cent of neighbour draws as low): it points the same way but does not separate the two stars. The three statistics use the same pixels and are not independent (`ontarget_{tic}_b.json`, lower-left panels of the figure).

**Verdict of the pixel tests:** the G = 18.9 neighbour is disfavoured at about the 99.9 per cent level (roughly 3 sigma; 99.3 per cent in the least favourable leave-one-sector-out case) and the data match a dip on the target. That is strong evidence, not proof: the tail probability rests on {len(OT['control_phases'])} control phases per sector resampled, and cannot be resolved below about one in a thousand.

Sector 104 enters these tests with its second orbit only. In its first orbit the in-transit frames of epoch 394 sit beside a 5 h data gap, and the full-sector difference image fits no point source ({f104['a_target_ppt']:.1f} ppt at the target and {f104['a_neighbour_ppt']:.1f} ppt at the neighbour, nine control-sigma from zero); with the full sector the chi-square difference is {OT0['combined']['emp_all_sectors']['delta_chi2_N_minus_T']:.1f}, still against the neighbour, and without the sector {OT0['combined']['emp_without_104']['delta_chi2_N_minus_T']:.1f} (`ontarget_{tic}.json`). This cut was made after seeing the data. The box depth does not grow with aperture (1x1: {C['depth_by_aperture_ppt']['1x1'][0]}, 3x3: {C['depth_by_aperture_ppt']['3x3'][0]}, 5x5: {C['depth_by_aperture_ppt']['5x5'][0]} ppt). An earlier single-amplitude version of the template test is kept in `prftest_{tic}.json`; it is superseded by the calibrated one."""
    fp_nb = "- **The G = 18.9 background star 21.4 arcsec away** eclipsing by 76 per cent. Disfavoured at about the 99.9 per cent level by the calibrated pixel tests above (roughly 3 sigma), not excluded outright. A single ground-based transit observation that resolves the two stars would settle it.\n- **Unresolved blend inside about 2 arcsec** that Gaia does not list. RUWE is 1.02 and Gaia reports no multi-peak images."
    conf = "High that a 1.7 ppt dip repeats every 7.093 d in the TESS photometry of this star: the joint box S/N is 14.5 against 6.3 for the sign-flipped control on the same period grid, and four of the five sectors the detection never used show it at 3.9 to 5.9 sigma at the times the other sectors predict. Fairly high that it is on the target and not on the faint star 21 arcsec away: a two-amplitude fit of the difference images puts the dip at the target position (2.0 +- 0.6 ppt there, -0.3 +- 0.8 ppt at the neighbour), and an injected eclipse on the neighbour reproduces the observed statistic in about one draw in a thousand. One of 18 epochs shows no dip in clean data, which is unexplained beyond noise. If on target, a planet is the likeliest reading: the Gaia velocities are constant, there is no secondary eclipse, and the dip is flat-bottomed. This is a judgment, not a computed probability."
    left = "- No transit model with limb darkening was fitted; the trapezoid is a shape test only.\n- The search that produced the detection found no excess of signals of this kind over its control: among sector-97 detections failing only the flatness rule there are 3 in the real data and 6 in the sign-flipped data. The candidate rests on the other sectors, not on that selection.\n- TESS photometry is not corrected for dilution.\n- The first lead from the same search examined with it, TIC 24978854, is staged as its own page. Leads rejected in the same pass are listed in the staging notes."
DEEP = '    - "Legacy Survey DR10 tractor catalogue (NOIRLab Data Lab) and Pan-STARRS1 DR2 (MAST), 30 arcsec: sources Gaia does not list"\n' if tic == "11650366" else ""
SECW = "none" if sec["at_phase_0p5_ppt"][0] < 2 * sec["at_phase_0p5_ppt"][1] else "not significant"
DETSEC = 96 if tic == "154844593" else 97
CAP = "Left: all sectors folded on the period (grey: 10-minute bins; blue: phase bins). Middle: the transit. Right: difference image (out of transit minus in transit) of each sector; + target, x centroid."
if tic == "11650366": CAP = "Top: all sectors folded on the period; the transit in 20-minute bins; difference image (out of transit minus in transit) of each sector, + target, x centroid. Bottom: amplitudes fitted at the target and at the G = 18.9 neighbour, observed (star, 1 and 2 sigma) against injections on either; the chi-square difference against the same injections; box depth at each predicted transit."
md = f"""---
id: {fid}
name: {T['name']}
batch_count: null
short_description: "{T['short']}"
claim: "TIC {tic}, {T['spt']}, shows a {C['depth_ppt']:.1f} ppt dip of {tr['T14_h'][1]:.1f} h every {P:.5f} d in TESS sectors {', '.join(map(str, secs))} ({C['n_epochs_measured']} epochs), absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, SIMBAD and Gaia eclipsing-binary lists checked on 2026-12-10. {T['claim_extra']}It is a planet candidate of about {T['size']} if on target and undiluted; the false-positive scenarios listed below are not excluded."
claim_type: new discovery
status: candidate
kind: transiting planet candidate
moving: false
discoverer: "Tim Lantin (@timlantin)"
discovered_date: "2026-12-10"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{fid}/tic-{tic}.png
  figure_caption: "{CAP}"
coords:
  ra_deg: {float(L['ra_now']):.6f}
  dec_deg: {float(L['dec_now']):.6f}
  epoch_mjd: 61000.0
identifiers:
  - "TIC {tic}"
  - "Gaia DR3 {L['gaia_dr3']}"
summary_rows:
  - label: period
    value: "{P:.5f} d"
    dim: "+- {C['period_halfwidth_d']:.5f} d (BLS peak half-width, not a fit error)"
  - label: mid-transit
    value: "BTJD {C['t_last_btjd']:.4f}"
    dim: "last observed epoch; BTJD = BJD - 2457000"
  - label: depth
    value: "{C['depth_ppt']:.2f} ppt"
    dim: "+- {C['depth_err_ppt']:.2f} ppt; box depth, undiluted"
  - label: duration
    value: "{tr['T14_h'][1]:.2f} h first to last contact"
    dim: "trapezoid fit; flat part {100 * tr['flat_fraction_T23_over_T14'][1]:.0f} per cent of it"
  - label: transits seen
    value: "{C['n_epochs_measured']} in {len(secs)} sectors"
  - label: host
    value: "Tmag {float(L['Tmag']):.2f}, Teff {float(L['Teff']):.0f} K, {R:.2f} Rsun (TIC 8.2); Gaia G {L['gaia_g']}, parallax {L['gaia_plx']} mas"
  - label: size if on target and undiluted
    value: "{rp_j:.2f} Rjup ({rp_e:.1f} Rearth)"
  - label: secondary eclipse
    value: "{SECW}: {sec['at_phase_0p5_ppt'][0]} +- {sec['at_phase_0p5_ppt'][1]} ppt at phase 0.5"
  - label: status
    value: "planet candidate; unexcluded false positives listed below"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = {P:.5f} d), zoomed to +-6 h around transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC {tic} - TESS sectors {', '.join(map(str, secs))}, 20-minute bins (mean, standard error) within 6 h of mid-transit"
        points: {json.dumps(pts)}
reproduce:
  command: "python3 findings/code/{fid}/04_tesscut.py {tic} {float(L['ra_now']):.6f} {float(L['dec_now']):.6f} && {'QLP=3,30,97,104 ' if tic == '11650366' else ''}python3 findings/code/{fid}/06_vet.py {tic} {float(L['P'])} {float(L['t0'])} 0.0686 {R} {C['star']['mass_msun']} {','.join(map(str, secs))} res && python3 findings/code/{fid}/14_centroid.py {tic} {float(L['ra_now']):.6f} {float(L['dec_now']):.6f} {P} {t0} {C['box_duration_h'] / 24:.4f} {','.join(map(str, secs))}{(' && python3 findings/code/' + fid + '/18b_split104.py && CENFILE=centroid_11650366_b.json TAG=_b python3 findings/code/' + fid + '/18_ontarget.py 11650366 7.092663 1390.2456 0.0671 1.74 -20.6 4.0') if tic == '11650366' else ''}"
  files:
FILES
  repo: null
  data_inputs: "TESS full-frame-image cutouts (TESSCut, MAST) and QLP light curves (MAST HLSP), sectors {', '.join(map(str, secs))}; TIC 8.2; Gaia DR3 and DR4 (ESA archive); all public"
credit:
  observed_by: "NASA TESS"
  measured_by: "Tim Lantin, from TESS full-frame images served by MAST TESSCut and light curves made by the MIT Quick-Look Pipeline (QLP)"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "TESSCut cutouts and QLP light curves of sectors {', '.join(map(str, secs))} as held at MAST on 2026-12-10"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-10"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), downloaded 2026-12-10 15:00 UTC, by TIC and within 42 arcsec; ExoFOP target page for the TIC; read only"
    - "NASA Exoplanet Archive pscomppars, by TIC and within 42 arcsec"
    - "MAST TESS TCE list for the TIC (exo.mast dvdata)"
    - "AAVSO VSX through VizieR (Harvard mirror), 42 arcsec, with type and period"
    - "SIMBAD (CfA mirror), 15 arcsec: object types and titles of linked papers"
    - "Gaia DR3 phot_variable_flag, vari_classifier_result, vari_eclipsing_binary, vari_planetary_transit, vari_rotation_modulation, nss_two_body_orbit; Gaia DR4 vari_classifier_result and nss_two_body_orbit"
    - "arXiv search for the TIC identifier"
    - "Gaia DR4 exoplanet-candidate list (9,595 entries) and ALeRCE, NED, through the repository checker"
{DEEP}    - "Skydex findings (local clone at the 2026-12-10 13:57 UTC commit), GitHub code search, and the diffs of all open pull requests"
  result: "No transit, eclipse or planet-candidate entry for TIC {tic} in any source above. {T['var']} Positive controls passed for every lookup that returned an answer (TOI: pi Men; Exoplanet Archive: TRAPPIST-1; TCE: pi Men against a non-existent TIC; VSX: FU Pup against an empty field; SIMBAD: FU Pup against an empty field; Gaia vari_eclipsing_binary: Gaia DR3 5570310658628027904; arXiv: TIC 470710327 against a non-existent TIC; ExoFOP target page: TOI 929). {'Deep catalogues not checked: DES DR2 and VHS as separate catalogues (Legacy Survey DR10 is built on the same DECam imaging); no high-resolution imaging exists. ' if tic == '11650366' else ''}Not checked: the main CDS VizieR site (unavailable) and the AAVSO VSX API (blocked by a browser challenge), so VSX rests on the Harvard VizieR mirror (catalogue version 2026-10-18), which drops its database connection intermittently: an answer was accepted only when it named the table, and the control star was matched in the same run; NASA ADS full text; papers that name the star only inside a table; candidate lists that are not in ExoFOP, SIMBAD or VizieR B/vsx."
reported_to: "not yet"
---

## Evidence

**Origin.** {T['origin']}

**Data.** {T['lcsrc']} Cutout photometry: 3x3-pixel aperture on the target pixel, per-frame background from the faintest 30 per cent of pixels of a 13x13 cutout, quality flag 0, 1-day running-median detrend, 10-minute bins, symmetric 10-sigma clip.

**The detection period tested sector by sector.** With the period fixed at the sector-{DETSEC} detection value and the epoch left free (the detection ephemeris cannot be extrapolated over years), the best box in each sector is: {scan}. {line}

**Joint ephemeris.** A box-least-squares fit of all sectors on a period grid of +-0.6 per cent around the detection period gives P = {P:.6f} d, with joint depth S/N {C['joint_bls_depth_snr'][0]} against {C['joint_bls_depth_snr'][1]} for the same fit on sign-flipped flux. Depth at each predicted transit time with at least three points in the box:

| Epoch | Mid-transit (BTJD) | Sector | Depth (ppt) | Points in box |
|---|---|---|---|---|
{rows}

{C['epochs_above_2sigma']} of {C['n_epochs_measured']} epochs are above 2 sigma; reduced chi-square of the epoch depths about their mean is {C['epoch_depth_chi2_red']}. Depth by sector (ppt): {psd}. Odd epochs {C['depth_odd_ppt'][0]} +- {C['depth_odd_ppt'][1]} ppt, even epochs {C['depth_even_ppt'][0]} +- {C['depth_even_ppt'][1]} ppt ({C['odd_even_sigma']} sigma apart).

**{'No secondary eclipse' if SECW == 'none' else 'No significant secondary eclipse'}.** At phase 0.5 the box is {sec['at_phase_0p5_ppt'][0]} +- {sec['at_phase_0p5_ppt'][1]} ppt (3-sigma upper limit {sec['upper_3sigma_ppt']} ppt){'' if SECW == 'none' else f"; that is {sec['at_phase_0p5_ppt'][0] / sec['at_phase_0p5_ppt'][1]:.1f} sigma, and a box twice as wide gives {sec['at_phase_0p5_double_width_ppt'][0]} +- {sec['at_phase_0p5_double_width_ppt'][1]} ppt, so it is not counted as a detection, but a shallow secondary is not excluded"}. The deepest box anywhere between phases 0.1 and 0.9 has S/N {sec['deepest_other_snr']} (largest of {sec['n_phases']} trials; the same scan on flipped flux gives {sec['deepest_on_flipped_flux_snr']}).

**Shape and duration.** A trapezoid fitted to the unbinned fold gives first-to-last-contact duration {tr['T14_h'][1]:.2f} h ({tr['T14_h'][0]:.2f} to {tr['T14_h'][2]:.2f}) and a flat part that is {tr['flat_fraction_T23_over_T14'][1]:.2f} ({tr['flat_fraction_T23_over_T14'][0]:.2f} to {tr['flat_fraction_T23_over_T14'][2]:.2f}) of it: flat-bottomed, not V-shaped. A central transit of a star with the TIC density ({C['star']['density_solar']} solar) would last {C['central_circular_duration_h']} h; the measured duration is {C['duration_ratio_T14']} of that.

**On target.** {ontgt} Fractional flux deficit inside the 3x3 aperture in the difference image, in ppt, with the same statistic at phase 0.37 as a control in brackets: {d3}. Offsets of the difference-image centroid from the target: {dis}.{cenline} {nb}

{ev_extra}

**Radial velocity.** {T['rvtxt']}

**Controls of the method.** The same scripts recover the known planet TOI-929 b (TOI 929.01, TIC 175532955; a signal the sector-97 search had detected and failed on its flatness rule) in every available sector, at P = 5.83011 d against the ExoFOP value 5.830149 d and 1.35 ppt against 1.31 ppt (`control_toi929_joint.txt`). They reject two other dropped signals examined in the same pass, TIC 180973424 (difference image 41 arcsec off target in eight sectors, depth growing with aperture) and TIC 119407189 (18 arcsec off target in five sectors, V-shaped, at the position of a catalogued eclipsing binary).

## Measured

Period {P:.6f} d; mid-transit BTJD {t0:.4f} + n x P (last observed epoch n = {C['last_epoch']}, BTJD {C['t_last_btjd']:.4f}); box depth {C['depth_ppt']:.2f} +- {C['depth_err_ppt']:.2f} ppt (S/N {C['snr']}, {C['n_epochs_measured']} epochs, scatter {C['sigma_10min_ppt']} ppt per 10-minute bin); trapezoid depth {tr['depth_ppt'][1]:.2f} ppt; duration {tr['T14_h'][1]:.2f} h. Host: Tmag {float(L['Tmag']):.2f}, Gaia G {L['gaia_g']}, parallax {L['gaia_plx']} mas, RUWE {L['ruwe']}, no Gaia non-single-star solution. TIC 8.2 gives Teff {float(L['Teff']):.0f} K, radius {R:.2f} Rsun and mass {C['star']['mass_msun']:.2f} Msun.

Catalogue notes: {T['catnote']}

## Inferred

- If the dip is on TIC {tic} and undiluted, the box depth corresponds to a companion of {rp_j:.2f} Jupiter radii ({rp_e:.1f} Earth radii).{' Giant planets, brown dwarfs and the smallest stars all have about this radius, so photometry alone cannot tell them apart.' if tic != '11650366' else ' That is the size of a sub-Neptune.'}
- The flat bottom and the duration close to that of a central transit point to a full, non-grazing transit, so the box depth is a fair measure of the radius ratio.

## Unexcluded false-positive scenarios

{f'- **A brown dwarf or very-low-mass star on the target.** Same radius as a giant planet. The secondary-eclipse limit ({sec["upper_3sigma_ppt"]:.1f} ppt, 3 sigma) does not exclude a late-M or brown-dwarf companion, whose eclipse would be about that deep or shallower in the TESS band. No usable radial velocities exist.' if tic != '11650366' else '- **A brown dwarf on the target** is not excluded by the Gaia velocities, but a 2.8 Earth-radius object is far smaller than any brown dwarf, so this needs dilution as well.'}
{fp_nb}
- **Hierarchical or diluted eclipsing binary**: a fainter eclipsing pair bound to the target would be diluted to a shallow, possibly flat-bottomed dip.
- **Twice the period** with equal primary and secondary eclipses is not excluded by odd and even depths that agree.
- **Dilution**: the depth is not corrected for other light in the aperture, so the radius is a lower limit.

## Confidence

{conf}

## Left out

{left}

## Open questions

- Radial velocities: a few spectra would separate a planet from a stellar or brown-dwarf companion.
- A ground-based transit at arcsecond resolution would confirm that the dip is on the star. Predicted mid-transit times: BTJD {C['t_last_btjd']:.4f} + n x {P:.5f} (uncertainty grows by about {C['period_halfwidth_d'] * 1440:.2f} min per cycle on the half-width quoted above).
- Does the depth change with wavelength?

## Reproduce

Code is in `findings/code/{fid}/`. The scripts fetch everything from public archives. `lcm.py`, `tap.py` and `08_novelty.py` are the light-curve, TAP and catalogue-check modules of the K/M-dwarf search described in the finding tic-201816114-transit-candidate, reused unchanged; that search made the sector-{DETSEC} detection and its rules are in that finding's CRITERIA.txt.

This vetting was done after the detection was known, so its choices (aperture, detrending window, period grid) were not fixed in advance; the checks that could have failed are the sectors the detection never used, the sign-flipped control, the control-phase difference image and the positive and negative control stars.

Produced with AI assistance: the vetting, figure and catalogue checks were written and run by Claude Code (Anthropic) under Tim Lantin's direction.

## Corrections

None yet.
"""
labels = {"candidate.json": "Every number on this page", "epochs.csv": "Depth at each predicted transit time", "fold.csv": "Unbinned points within six durations of mid-transit",
          f"centroid_{tic}.json": "Sky-frame centroid of the dip per sector, with control phase", f"novelty_{tic}.csv": "Catalogue lookups for this star", "novelty_controls.json": "Positive and negative controls of each lookup",
          f"vsx_{tic}.csv": "VSX lookup (Harvard VizieR mirror) with type and period", "gaia_neighbours.csv": "Gaia DR3 sources within 42 arcsec and the eclipse depth each would need",
          "control_toi929_joint.txt": "Positive control: TOI 929.01 recovered with the same scripts", "rejected_leads.csv": "Other dropped signals examined in the same pass, with verdicts",
          f"joint_{tic}.txt": "Joint fit on QLP light curves: real against flipped, leave-one-sector-out", f"lcscan_{tic}.txt": "Detection period tested in every archive light curve (QLP, TESS-SPOC)",
          f"ontarget_{tic}_b.json": "Calibrated on-target test: two-amplitude fit, injections, aperture contrast, centroid (sector 104 second orbit)", f"ontarget_{tic}.json": "The same with the full sector 104", f"ontarget_draws_{tic}_b.json": "Every control and injection draw of the on-target test", f"s106_epochs.json": "Coverage, background, centroid and depth of each epoch in sectors 104 to 107", f"deepcat_{tic}.csv": "Legacy Survey DR10 and Pan-STARRS1 sources within 30 arcsec", "deepcat_controls.json": "Control fields of the deep-catalogue lookups", f"prftest_{tic}.json": "Earlier single-amplitude template test (superseded)", f"phasecurve_{tic}.json": "Sinusoid at the orbital period per sector (phase-lock test)",
          "03_fetch.py": "Lists and fetches every QLP / SPOC light curve of a TIC", "04_tesscut.py": "TESSCut cutouts of every sector, reduced to small cubes", "d9lib.py": "Aperture photometry, epoch scan, difference image",
          "06_vet.py": "Multi-sector vetting: scans, joint ephemeris, epochs, odd/even, secondary, shape, apertures, rotation, difference images", "09_fig.py": "Figure", "10_lcscan.py": "Detection period tested in archive light curves",
          "11_joint_lc.py": "Joint fit with flipped control and leave-one-sector-out", "12_vsx.py": "VSX lookups with controls", "13_phasecurve.py": "Phase-lock test of the out-of-transit modulation", "14_centroid.py": "Sky-frame centroid of the dip",
          "15_prftest.py": "Earlier single-amplitude template test", "18_ontarget.py": "Calibrated on-target test with injections", "18b_split104.py": "Second orbit of sector 104 for the on-target test", "19_s106.py": "Epoch-by-epoch check of sectors 104 to 107", "20_deepcat.py": "Deep-catalogue lookups", "21_fig_ontarget.py": "Lower row of the figure", "16_ephem_err.py": "Period half-width and last epoch", "17_make_finding.py": "Writes this page", "01_mine_d2.py": "Selection of dropped signals from the sector-97 search results", "23_mine_s96.py": "Selection of dropped signals from the sector-96 search results", "d2_s96_p6only.csv": "Sector-96 detections failing only the flatness rule", "22_leads_s96.py": "Gaia neighbours of the sector-96 leads",
          "lcm.py": "Light-curve reading, detrending and box statistics (from the K/M-dwarf search)", "tap.py": "TAP helper (from the K/M-dwarf search)", "08_novelty.py": "Catalogue checks (from the K/M-dwarf search)"}
def put(src, name=None):
    if os.path.exists(src): shutil.copy(src, os.path.join(code, name or os.path.basename(src)))
for fn in ("candidate.json", "epochs.csv", "fold.csv"): put(f"res_{tic}/{fn}")
for fn in (f"centroid_{tic}.json", "novelty_controls.json", "control_toi929_joint.txt", f"joint_{tic}.txt", f"lcscan_{tic}.txt", f"prftest_{tic}.json", f"phasecurve_{tic}.json", "rejected_leads.csv",
           "03_fetch.py", "04_tesscut.py", "d9lib.py", "06_vet.py", "09_fig.py", "10_lcscan.py", "11_joint_lc.py", "12_vsx.py", "13_phasecurve.py", "14_centroid.py", "15_prftest.py", "16_ephem_err.py", "17_make_finding.py", "01_mine_d2.py", "lcm.py", "tap.py", "08_novelty.py") + ((f"ontarget_{tic}_b.json", f"ontarget_{tic}.json", f"ontarget_draws_{tic}_b.json", "s106_epochs.json", f"deepcat_{tic}.csv", "deepcat_controls.json", "18_ontarget.py", "18b_split104.py", "19_s106.py", "20_deepcat.py", "21_fig_ontarget.py") if tic == "11650366" else ("23_mine_s96.py", "d2_s96_p6only.csv", "22_leads_s96.py") if tic == "154844593" else ()): put(fn)
w = csv.DictWriter(open(os.path.join(code, f"novelty_{tic}.csv"), "w"), fieldnames=list(N.keys())); w.writeheader(); w.writerow(N)
V = [r for r in csv.DictReader(open("vsx_final.csv")) if r["tic"] == tic]
w = csv.DictWriter(open(os.path.join(code, f"vsx_{tic}.csv"), "w"), fieldnames=["tic", "cfa", "cds", "aavso"]); w.writeheader(); w.writerows(V)
open(os.path.join(code, "gaia_neighbours.csv"), "w").write("tic,gaia_dr3_target,gaia_g,ruwe,n_within_42_arcsec,n_capable,neighbours\n" + ",".join([tic, L["gaia_dr3"], L["gaia_g"], L["ruwe"], L["n_neigh_42"], L["n_capable_42"], '"' + L["neighbours"] + '"']) + "\n")
shutil.copy(f"fig_{tic}.png" if tic == "11650366" else f"res_{tic}/tic-{tic}.png", os.path.join(assets, f"tic-{tic}.png"))
fl = "\n".join(f"    - path: findings/code/{fid}/{fn}\n      label: \"{labels[fn]}\"" for fn in labels if os.path.exists(os.path.join(code, fn)))
open(os.path.join(root, "findings", fid + ".md"), "w").write(md.replace("FILES", fl)); print("wrote", fid, len(md), "chars;", len(os.listdir(code)), "code files")
