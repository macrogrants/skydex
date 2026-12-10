#!/usr/bin/env python3
"""Write findings/<id>.md from the package tables (numbers are read from the tables, not typed)."""
import sys, json, yaml, datetime, pandas as pd, numpy as np
pkg, out = sys.argv[1], sys.argv[2]
ID = "ztf-cluster-dimming-1843141341993171968"; SID = 1843141341993171968; CODE = f"findings/code/{ID}"
V = json.load(open(f"{pkg}/verify_output.json")); S = json.load(open(f"{pkg}/search_summary.json")); C = pd.read_csv(f"{pkg}/catalog.csv")
K = pd.read_csv(f"{pkg}/known_object_recovery.csv"); L = pd.read_csv(f"{pkg}/published_dipper_list_recovery.csv"); BR = json.load(open(f"{pkg}/gaia_dr4_variability_base_rate.json"))
lead = C[C.gaia_dr3 == SID].iloc[0]; ev = V["event"]; nw = V["neowise_target"]["in_event"][0]; nb = V["neowise_neighbour_11p7as"]["in_event"][0]
def d(mjd): return (datetime.date(1858, 11, 17) + datetime.timedelta(days=int(np.floor(mjd)))).isoformat()
pct = lambda dm: round(100 * 10 ** (-0.4 * dm), 1)
N = pd.read_csv(f"{pkg}/ztf_dr24_nightly_{SID}.csv"); r = N[N.oid == lead.ztf_oid_r]; g = N[N.oid == lead.ztf_oid_g]
W = pd.read_csv(f"{pkg}/neowise_visits_{SID}.csv")
mem = S["members_searched"]; fc = S["field_control"]; hits = S["member_hits"]; inj = S["injection"]
kf = K[K.in_footprint]; cand = C[C.status.str.startswith("candidate")]; drop = C[C.status.str.startswith("dropped")]
fl = BR["flag_random400"]; nfl = sum(fl.values())
fm = dict(
 id=ID, name="Gaia DR3 1843141341993171968 (Alessi 12)",
 short_description=f"Quiet red dwarf in a ~120-Myr star cluster faded {100-pct(ev['depth_r']):.0f}% for two months in 2020 while brightening in the mid-infrared",
 claim=(f"Candidate: a single asymmetric {ev['duration_d']:.0f}-day dimming of {ev['depth_r']:.2f} mag (ZTF r) in late 2020 of a high-probability member of the open cluster Alessi 12, "
        f"with a simultaneous mid-infrared brightening in NEOWISE; no earlier report of the event was found."),
 claim_type="new discovery", kind="candidate dimming event (dust occultation candidate) in an open-cluster member", moving=False,
 discoverer="Tim Lantin (@timlantin)", discovered_date="2026-12-09", viewer="data-plot",
 images=dict(cutout=None, cutout_label=None, fov_arcsec=60, survey="auto", blink_surveys=["ps1", "unwise"], scale_label=None, figure=None, figure_caption=None),
 coords=dict(ra_deg=float(lead.ra_deg), dec_deg=float(lead.dec_deg), epoch_mjd=float(ev["min_mjd"])),
 identifiers=["Gaia DR3 1843141341993171968", f"ZTF DR24 object {lead.ztf_oid_r} (r)", f"ZTF DR24 object {lead.ztf_oid_g} (g)", "ZTF alert object ZTF20achzbbs", "Alessi 12 member (Hunt & Reffert 2023, probability 1.0)"],
 summary_rows=[
  dict(label="event", value=f"{d(ev['start_mjd'])} to {d(ev['end_mjd'])}", dim=f"MJD {ev['start_mjd']}-{ev['end_mjd']}, {ev['duration_d']:.0f} d"),
  dict(label="depth", value=f"{ev['depth_r']:.2f} mag r, {ev['depth_g']:.2f} mag g", dim=f"baseline scatter {V['r']['sigma']:.3f} mag (r)"),
  dict(label="shape", value=f"{ev['ingress_d']:.0f} d fade, {ev['egress_d']:.0f} d recovery", dim="minimum " + d(ev["min_mjd"])),
  dict(label="colour", value=f"dg/dr = {V['colour']['dg_over_dr']:.2f}", dim=f"± {V['colour']['err']:.2f}, {V['colour']['same_night_pairs']} same-night pairs"),
  dict(label="mid-infrared", value=f"W1 {nw['dW1']:+.2f}, W2 {nw['dW2']:+.2f} mag", dim=f"NEOWISE {d(nw['mjd_first'])} to {d(nw['mjd_last'])}, during the fade"),
  dict(label="other events", value="none in 7.5 yr", dim=f"{V['outside_event']['r_nights']} other r nights, largest offset {V['outside_event']['r_max_offset']:.2f} mag"),
  dict(label="search", value=f"{mem['dims']['members_fully_searched']:,} cluster members", dim=f"{hits['stars_with_dim_event']} flagged, {len(drop)} dropped, {len(cand)} remains"),
 ],
 viewer_data=dict(export_pill=f"{ev['depth_r']:.2f} mag r fade over {ev['duration_d']:.0f} d · W2 {nw['dW2']:+.2f} mag at the same time",
  plot=dict(mode="timeseries", x_label="MJD", y_label="Brightness (% of each band's median)", y_suffix="%", x_min=59050, x_max=59270, y_min=30, y_max=170, y_ref=100, legend_pos="bottom-left",
   highlight_x=[ev["start_mjd"], ev["end_mjd"]],
   annotations=[dict(x=59179, y=38, text=f"minimum {d(ev['min_mjd'])}: {pct(ev['depth_r']):.0f}% in r", align="right", color="#b45309"),
                dict(x=59146, y=160, text=f"NEOWISE W2 {pct(nw['dW2']):.0f}%, W1 {pct(nw['dW1']):.0f}%", align="center", color="#6b7280")],
   series=[dict(label=f"ZTF r, nightly median ({len(r)} nights 2018-2025)", color="#b45309", style="points", points=[[round(a, 3), pct(b)] for a, b in zip(r.mjd, r.dmag)]),
           dict(label=f"ZTF g, nightly median ({len(g)} nights)", color="#3f7f6b", style="points", points=[[round(a, 3), pct(b)] for a, b in zip(g.mjd, g.dmag)]),
           dict(label="NEOWISE W1 (3.4 µm), per visit", color="#6b7280", style="line+points", points=[[round(a, 2), pct(b)] for a, b in zip(W.mjd, W.dW1)]),
           dict(label="NEOWISE W2 (4.6 µm), per visit", color="#374151", style="line+points", points=[[round(a, 2), pct(b)] for a, b in zip(W.mjd, W.dW2)])])),
 reproduce=dict(command=f"python3 {CODE}/verify.py",
  files=[dict(path=f"{CODE}/verify.py", label="Offline check of every number quoted for the lead candidate"),
         dict(path=f"{CODE}/catalog.csv", label="The candidate and the 4 flagged stars that were dropped, with status"),
         dict(path=f"{CODE}/search_summary.json", label="Counts: sample, coverage, controls, injection recovery"),
         dict(path=f"{CODE}/ztf_dr24_lightcurve_{SID}.csv", label="ZTF DR24 epochs of the lead candidate (IRSA)"),
         dict(path=f"{CODE}/neowise_single_exposures_{SID}.csv", label="NEOWISE single exposures of the lead candidate (IRSA)"),
         dict(path=f"{CODE}/known_object_recovery.csv", label="Blind recovery of 43 known dimming stars"),
         dict(path=f"{CODE}/published_dipper_list_recovery.csv", label="Blind recovery of two published dipper lists"),
         dict(path=f"{CODE}/field_star_events.csv", label="Field-star control: every flagged event"),
         dict(path=f"{CODE}/NOVELTY_LOG.md", label="Prior-report check: every lookup, its control and its result"),
         dict(path=f"{CODE}/pipeline/dipsearch.py", label="Detection rule (cuts fixed before the search)"),
         dict(path=f"{CODE}/pipeline/README.md", label="Order and purpose of the pipeline scripts")],
  repo=None,
  data_inputs="Hunt & Reffert 2023 cluster and member tables (VizieR J/A+A/673/A114); ZTF DR24 objects table, light curves and science images (IRSA; light curves for the bulk search from the SNAD DR24 mirror); NEOWISE-R single-exposure source table (IRSA neowiser_p1bs_psd); Gaia DR3 and DR4 (ESA archive). All accessed 2026-12-09."),
 credit=dict(observed_by="Zwicky Transient Facility (Palomar 48-inch); NEOWISE (NASA); Gaia (ESA)",
  measured_by="ZTF Science Data System at IPAC (DR24 PSF photometry); WISE/NEOWISE pipeline at IPAC; Gaia DPAC; cluster membership by Hunt & Reffert (2023)",
  found_by="Tim Lantin (@timlantin), with AI assistance (Claude, Anthropic) for the search code, the vetting and this write-up"),
 data=dict(survey="ZTF public survey; NEOWISE Reactivation; Gaia", release="ZTF DR24; NEOWISE-R single exposures (2014-2024); Gaia DR3 and DR4",
  usage_rules="All public. ZTF: acknowledge ZTF and IPAC as described at ztf.caltech.edu. NEOWISE: acknowledge NASA/JPL-Caltech and IRSA. Gaia: acknowledge ESA/Gaia/DPAC. VizieR, SIMBAD and VSX should be cited if this is used."),
 known_check=dict(date="2026-12-09",
  sources=["AAVSO VSX", "SIMBAD (objects and references)", "Gaia DR3 and DR4 variability tables (ESA)", "Gaia Science Alerts (archived index of 2026-12-05)", "TNS", "ALeRCE", "Fink",
           "ASAS-SN variables (II/366)", "ATLAS variables (J/AJ/156/241)", "Chen+ 2020 ZTF periodic variables (J/ApJS/249/18)", "Tzanidakis+ 2025 (partial list) and JoHantgen+ 2025 dipper lists",
           "Skydex findings and pull requests", "arXiv and OpenAlex full text by Gaia identifier"],
  result=(f"No earlier report of the dimming was found. No entry in VSX, TNS, Gaia Science Alerts, the ASAS-SN, ATLAS and Chen+ 2020 variable catalogues, Gaia DR3 variability, the two dipper lists or Skydex; SIMBAD has it as a plain star with 6 references, all cluster or stellar-group membership catalogues (confirmed by title); arXiv and OpenAlex full-text searches for the Gaia identifier return nothing. "
   f"Gaia DR4 marks it VARIABLE with no class, as it does {100*fl['VARIABLE']/nfl:.0f}% of random sample members, and DR4 ends before the event. The ZTF alert stream holds the fade as ZTF20achzbbs (ALeRCE, Fink) with no classification or report. "
      "Not checked: NASA ADS full text (not searched), the live Gaia Science Alerts site (archived index of 2026-12-05 used), 52 of the 81 rows of the Tzanidakis+ 2025 list, and the Rappaport+ and Schmidt lists. Every lookup and its positive control is in NOVELTY_LOG.md.")),
 reported_to="not yet")
body = f"""
This entry is a **candidate**. It was found with AI assistance (Claude, Anthropic): the search code, the checks and this text were produced by an AI system working under the discoverer's direction, and have not yet been checked by a second person.

## Evidence

**What was searched.** {S['sample']['n_members']:,} stars that Hunt & Reffert (2023) list as members (probability ≥ 0.7, G = 13-18, Dec > −28°) of {S['sample']['n_clusters']:,} open clusters with catalogue ages of 30-300 Myr. {S['ztf_coverage']['n_with_gr_pair']:,} of them have both a g and an r light curve in one ZTF DR24 field, and all of those were searched. The rule, fixed before any light curve was looked at: at least 3 consecutive nights (gaps ≤ 40 d) spanning ≥ 10 days on which the r-band nightly median is fainter than the star's own median by ≥ 0.3 mag and ≥ 4 times its robust scatter, with the g band also faint on ≥ 66% of its nights in the same window.

**What came out.** {hits['stars_with_dim_event']} member stars were flagged. {len(drop)} were dropped and {len(cand)} remains. The dropped stars are a 1.003-day eclipsing binary, a star Gaia DR4 classifies as a young stellar object, a star in the ATLAS variable-star catalogue, and a known candidate young stellar object (SPICY) with irregular repeated dimmings, kept out as low confidence. All five are in `catalog.csv` with their status. The remaining candidate is a quiet star: its r-band scatter outside the event is {V['r']['sigma']:.3f} mag over {V['r']['nights']} nights from 2018 to 2025, and the event is the only excursion.

**Checks on the lead candidate** (all reproduced by `verify.py`):

- *Both bands.* {ev['r_nights']} r nights and {ev['g_nights']} g nights fall inside the event; {ev['r_nights_ge_0p3']} and {ev['g_nights_ge_0p3']} of them are ≥ 0.3 mag down.
- *Neighbours.* {V['neighbours_r']['n']} stars of similar brightness on the same CCD quadrant stay within {V['neighbours_r']['max_abs_median_offset_in_event']:.2f} mag of their medians (median over the deepest 12 days of the event) (largest single-night offset {V['neighbours_r']['max_offset_in_event']:.2f} mag).
- *Split half.* Odd and even exposure numbers inside the event both show the fade (largest offset {V['split_half_r']['odd_expid']['max_offset']:.2f} and {V['split_half_r']['even_expid']['max_offset']:.2f} mag).
- *Image quality.* Median chi, sharpness, limiting magnitude and airmass inside the event ({V['quality_r']['chi']['inside']}, {V['quality_r']['sharp']['inside']}, {V['quality_r']['limitmag']['inside']}, {V['quality_r']['airmass']['inside']}) match those outside ({V['quality_r']['chi']['outside']}, {V['quality_r']['sharp']['outside']}, {V['quality_r']['limitmag']['outside']}, {V['quality_r']['airmass']['outside']}). {V['quality_r']['flagged_epochs_inside']} of {V['quality_r']['epochs_inside']} r epochs inside the event carry a quality flag and were not used.
- *Pixels.* Aperture sums on 8 ZTF science-image cutouts (6 inside the event, 2 after) follow the catalogue magnitudes (`ztf_cutout_photometry_{SID}.csv`).
- *Blending.* Gaia DR3 has no other source within 5″. The nearest is 11.7″ away (G = 15.37) and is flat in ZTF and in NEOWISE through the event.
- *Independent instrument.* NEOWISE visited on {d(nw['mjd_first'])} to {d(nw['mjd_last'])}, during the fade. The {nw['n_exp']} single exposures are brighter than the star's other 20 visits by {abs(nw['dW1']):.2f} mag in W1 and {abs(nw['dW2']):.2f} mag in W2, which is {abs(nw['dW1_in_quiet_scatter']):.0f} and {abs(nw['dW2_in_quiet_scatter']):.0f} times the visit-to-visit scatter. {nw['n_exp_brighter_than_quiet_w1']} of the {nw['n_exp']} exposures are individually brighter than the quiet median in W1 and {nw['n_exp_brighter_than_quiet_w2']} of {nw['n_exp']} in W2; {nw['n_exp_clean_cc_flags']} have clean contamination flags and the rest carry a W1 ghost flag. No other visit departs like this, including the visits six months before and after. The neighbour 11.7″ away changes by {nb['dW1']:+.2f} and {nb['dW2']:+.2f} mag in the same exposures.
- *Alerts.* The public ZTF alert stream holds 39 negative-difference detections at this position (object ZTF20achzbbs) between MJD 59131 and 59189, so the image-subtraction pipeline saw the same fade. No classification or report is attached to that object.

- *Gaia.* Gaia DR4 marks the star VARIABLE, as it does {fl['VARIABLE']} of {nfl} sample members drawn at random ({100*fl['VARIABLE']/nfl:.0f}%). Its DR4 classifier scores are highest for "solar-like" variability ({dict(BR['classifier'][str(SID)]['top'])['prob_solarlike']:.2f}), no best class is assigned, and it is in none of the DR4 tables for specific variable types. DR4 photometry ends in January 2020, nine months before the event, so the flag cannot refer to it. Gaia DR3 has no variability entry.

**Controls on the search.**

- *Field stars.* The same code run on every star of r = 13-18 in {fc['quadrants']} ZTF CCD quadrants flagged {fc['non_members']['stars_dim']} of {fc['non_members']['n']:,} non-members. Members in those same quadrants: {fc['members_same_quadrants']['stars_dim']} of {fc['members_same_quadrants']['n']:,}, where the field rate predicts {fc['member_dims_expected_at_field_rate']:.2f}.
- *Flux-inverted light curves.* The mirrored search (brightenings) flagged {hits['stars_with_brightening_event']} member stars against {hits['stars_with_dim_event']} for dimmings (all {S['members_searched']['brightenings']['members_fully_searched']:,} stars processed both ways). The count of dimmings is therefore not in excess of this control; the case for each candidate rests on its own checks, not on the count.
- *Known objects.* Of {len(K)} known dimming stars chosen before the run, {len(kf)} are in the footprint, {int(kf.gr_pair.sum())} have a g and r light curve, and {int((kf.n_dn>0).sum())} were flagged (ASASSN-24fw, KH 15D, V1184 Tau, ZTF J185259.31+124955.2, Gaia21bcv, PV Cep). Of {len(L)} stars in the footprint from two published dipper lists, {int(L.gr_pair.sum())} have both bands and {int((L.n_dn>0).sum())} were flagged. The search is conservative and misses most published dippers, which are shorter or shallower than its thresholds.
- *Injected events.* Synthetic Gaussian dips added to {inj['n']:,} field-star light curves were recovered {100*inj['depth_ge_0p5_fwhm_ge_50_all']:.0f}% of the time for depth ≥ 0.5 mag and width ≥ 50 d.

## Measured

Lead candidate, Gaia DR3 {SID}: RA {lead.ra_deg:.5f}°, Dec +{lead.dec_deg:.5f}° (ICRS), G = {lead.G:.2f}, BP−RP = {lead.bp_rp:.2f}, parallax {lead.parallax_mas:.2f} mas.

| Quantity | Value |
|---|---|
| ZTF r baseline (median of {V['r']['nights']} nights) | {V['r']['baseline']:.3f} mag, robust scatter {V['r']['sigma']:.3f} |
| ZTF g baseline (median of {V['g']['nights']} nights) | {V['g']['baseline']:.3f} mag, robust scatter {V['g']['sigma']:.3f} |
| Last normal night before | MJD {ev['last_normal_before']} ({d(ev['last_normal_before'])}) |
| First night ≥ 0.10 mag down | MJD {ev['start_mjd']} ({d(ev['start_mjd'])}) |
| Minimum | MJD {ev['min_mjd']} ({d(ev['min_mjd'])}), {ev['depth_r']:.3f} mag below baseline in r |
| Deepest g night | {ev['depth_g']:.3f} mag below baseline |
| Last night ≥ 0.10 mag down | MJD {ev['end_mjd']} ({d(ev['end_mjd'])}) |
| First normal night after | MJD {ev['first_normal_after']} ({d(ev['first_normal_after'])}) |
| Duration (≥ 0.10 mag down) | {ev['duration_d']:.1f} d: {ev['ingress_d']:.1f} d to minimum, {ev['egress_d']:.1f} d back |
| g offset / r offset, same nights | {V['colour']['dg_over_dr']:.2f} ± {V['colour']['err']:.2f} ({V['colour']['same_night_pairs']} nights) |
| NEOWISE W1, W2 outside the event | {V['neowise_target']['quiet_w1']:.2f}, {V['neowise_target']['quiet_w2']:.2f} mag (W1−W2 = {V['neowise_target']['quiet_W1_minus_W2']:+.2f}) |
| NEOWISE during the event (MJD {nw['mjd_first']}-{nw['mjd_last']}) | W1 {nw['dW1']:+.3f} mag, W2 {nw['dW2']:+.3f} mag, W1−W2 = {nw['W1_minus_W2']:+.2f} |
| Largest r offset on the {V['outside_event']['r_nights']} nights outside the event | {V['outside_event']['r_max_offset']:.3f} mag |

The search rule itself flagged only the deepest run, MJD {lead.flagged_t0_mjd}-{lead.flagged_t1_mjd}. The longer span above is measured afterwards on the same light curve. The algorithm's dates depend on the sampling: ZTF has no data for this star between MJD {ev['end_mjd']} and {ev['first_normal_after']}.

## Inferred

- At the parallax distance (about {1000/lead.parallax_mas:.0f} pc) the star has an absolute G magnitude near {lead.G - 5*np.log10(1000/lead.parallax_mas) + 5:.1f} before any extinction correction, which with its colour is consistent with a late-K or early-M dwarf. The cluster age and distance are those of Hunt & Reffert (2023): log age {lead.hr23_cluster_logage:.2f}, {lead.hr23_cluster_dist_pc:.0f} pc.
- The fade is redder in g than in r by a factor {V['colour']['dg_over_dr']:.2f}, less than the roughly 1.3-1.4 expected for interstellar-like small grains. That is consistent with extinction by larger grains, or with partial covering of the star by opaque material. It is not consistent with a grey eclipse by a solid body alone.
- The mid-infrared brightening during the optical fade is consistent with warm dust near the star, as would follow a dust-producing event (for example a collision between large bodies) whose debris then crossed the line of sight. This is an interpretation of one NEOWISE visit and one ZTF event; it has not been modelled.
- The star shows no mid-infrared excess outside the event at W1 and W2, so a long-lived warm inner disc of the kind that drives classical dippers is not indicated by these two bands.

## Confidence

That the star faded in late 2020: high. Two ZTF bands, the pixels, the alert stream and an unrelated space telescope agree, and the neighbours do not move. This is a judgment from those checks, not a computed probability.

That the cause is circumstellar dust: moderate. An eclipse by a companion with a disc, or an unusual activity episode, has not been excluded.

That the event is unreported: moderate. See the prior-report check; some lookups could not be completed and the published dipper list of Tzanidakis et al. (2025) was only partly obtainable.

## Left out

- {S['sample']['n_members'] - S['ztf_coverage']['n_with_gr_pair']:,} sample members without a g and r light curve in a common ZTF field were not searched.
- Epochs with a non-zero ZTF quality flag were not used.
- Events that fill a large part of a sparse light curve, events where the star falls below the detection limit, and events in fields with few epochs are largely missed; the injection test puts overall recovery of deep, long events near one half.
- {len(drop)} flagged stars were dropped (known, already listed, or low confidence) and are kept in `catalog.csv` for the record.
- The bulk search used light curves from the SNAD mirror of ZTF DR24 because the IRSA light-curve service was timing out on the day; on 34 objects the epoch counts matched IRSA and on the 16 compared point by point the magnitudes were identical. The lead candidate's light curve in this entry is from IRSA.
- ZTF field 1638 also covers the lead candidate but has no epoch inside the event, so the event is seen in one field only.
- **Prior-report limits.** NASA ADS full text was not searched. The Tzanidakis et al. (2025) dipper list was only partly checked (29 of its 81 rows could be obtained). The Rappaport et al. and Schmidt lists were not obtained. The live Gaia Science Alerts site timed out; an archived index dated 2026-12-05 was used.
- **SIMBAD references.** The six papers SIMBAD attaches to the star were read by title and all are cluster or stellar-group membership catalogues; none concerns variability: 2019AJ....158..122K (Untangling the Galaxy. I. Local structure and star formation history of the Milky Way), 2020A&A...633A..99C (Clusters and mirages: cataloguing stellar aggregates in the Milky Way), 2020A&A...640A...1C (Painting a portrait of the Galactic disc with its stellar clusters), 2022ApJS..262....7H (A Blind All-sky Search for Star Clusters in Gaia EDR3: 886 Clusters within 1.2 kpc of the Sun), 2022A&A...659A..59T (Structural parameters of 389 local open clusters), 2024A&A...691A..28K (Tidal tails of open clusters).
- Gaia DR4 epoch photometry ends in early 2020, before the event, and the DR4 light-curve service returned errors on the day, so Gaia adds nothing here.

## Open questions

- Does ATLAS or Pan-STARRS forced photometry show the same fade, and any earlier or later one?
- What do the NEOWISE visits six months either side imply for how fast the infrared excess appeared and vanished? (Both neighbouring visits are at the quiet level.)
- A spectrum would settle spectral type, lithium and activity, and so the star's membership and youth.
- Did the star dim again after ZTF DR24 ends (late 2025)?

## Reproduce

`python3 {CODE}/verify.py` recomputes every number for the lead candidate from the CSV files next to it (numpy and pandas only) and writes `verify_output.json`. The full search is in `{CODE}/pipeline/` (see its `README.md` for the order of the scripts, the exact catalogue selection and the archive queries); it needs network access to VizieR, IRSA, the SNAD ZTF mirror and the ESA Gaia archive, and took about three hours on four cores. All data were retrieved on 2026-12-09.

## Corrections

None yet.
"""
txt = "---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=200, default_flow_style=None) + "---\n" + body
open(out, "w").write(txt); print(len(txt))
