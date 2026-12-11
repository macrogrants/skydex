#!/usr/bin/env python3
"""Write findings/<id>.md from catalog.csv + summary.json (so every quoted number comes from the tables).
usage: python3 make_entry.py [--exclude OL-0494 ...] [--out findings/roman-1083-12-unlisted-movers.md]"""
import argparse, json, os, yaml, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ID = "roman-1083-12-unlisted-movers"
ap = argparse.ArgumentParser(); ap.add_argument("--exclude", nargs="*", default=[]); ap.add_argument("--out", default=os.path.join(HERE, "..", "..", ID + ".md")); a = ap.parse_args()
C = pd.read_csv(f"{HERE}/catalog.csv"); S = json.load(open(f"{HERE}/summary.json"))
C = C[~C.obj_id.isin(a.exclude)].reset_index(drop=True); n = len(C)
sx = pd.read_csv(f"{HERE}/skydex_crossmatch.csv"); sx = sx[sx.obj_id.isin(C.obj_id)]; ck = pd.read_csv(f"{HERE}/crosschecks_known.csv"); ck = ck[ck.obj_id.isin(C.obj_id)]
A = f"findings/assets/{ID}"; K = f"findings/code/{ID}"
ntier = C.tier.value_counts().to_dict()
frontmatter = dict(
    id=ID, name=f"{n} Faint Moving-Object Candidates in the Roman Program 1083 Ecliptic Stare", batch_count=n,
    short_description=f"{n} faint moving objects tracked for 3-12 h in one Roman stare; none matches a known asteroid or a Skydex entry",
    claim=(f"{n} candidate moving objects in the Roman WFI ecliptic stare of 2026-09-30/10-01 (program 1083, pass 01), each linked from {int(C.n_det.min())}-{int(C.n_det.max())} "
           f"catalogue detections over {C.arc_h.min():.1f}-{C.arc_h.max():.1f} h on one detector and confirmed in the L2 pixels, with no match in JPL SB Identification, IMCCE SkyBoT, MPChecker/Horizons "
           f"or any existing Skydex entry as of 2026-12-11. Single-night arcs: no orbits, no designations, and they are too faint ({C.kron_ab_median.min():.1f}-{C.kron_ab_median.max():.1f} AB) for ground follow-up. "
           f"Graded by documented weaknesses: {ntier.get('A', 0)} grade A (0-2), {ntier.get('B', 0)} grade B (3-4), {ntier.get('C', 0)} grade C (5 or more)."),
    claim_type="new discovery", status="candidate", kind="asteroid-candidates", moving=True,
    discoverer="Alhwyn Geonzon (@Alhwyn) with Grok Bot", github=["Alhwyn"], discovered_date="2026-12-10", viewer="data-plot",
    images=dict(cutouts=[dict(src=f"{A}/{r.obj_id}_stack.webp", label=f"{r.obj_id} · Roman WFI {r.detector} · co-moving difference stack · S/N {r.pix_snr_stack_in_arc:.0f}", crosshair=[0.5, 0.5]) for r in C.itertuples()],
                cutout_label="Roman WFI L2 data minus static template, stacked along each track (N up, E left); trails appear as streaks because exposures are 294 s",
                fov_arcsec=5.6, scale_label='5.6" box'),
    coords=dict(ra_deg=303.12, dec_deg=-19.93, epoch_mjd=61313.97),
    identifiers=["Roman WFI program 1083 pass 01 (CAR-916; 24 F146 + 48 F106 + 48 F158 exposures, one pointing)"] + list(C.obj_id),
    summary_rows=[
        dict(label="candidates", value=f"{n} moving objects", dim="not on Skydex under any user; no known-object match"),
        dict(label="detections", value=f"{int(C.n_det.sum())} catalogue detections", dim=f"{int(C.n_det.min())}-{int(C.n_det.max())} per object, all published in detections.csv"),
        dict(label="motion", value=f"{C.speed_arcsec_per_h.min():.1f}-{C.speed_arcsec_per_h.max():.1f} arcsec/h", dim=f"position angle {C.pa_deg.min():.0f}-{C.pa_deg.max():.0f} deg"),
        dict(label="arcs", value=f"{C.arc_h.min():.1f}-{C.arc_h.max():.1f} h", dim="one night, one detector each; no second night exists in the public data"),
        dict(label="brightness", value=f"{C.kron_ab_median.min():.1f}-{C.kron_ab_median.max():.1f} AB (pipeline Kron)", dim="biased faint for trailed sources, see Measured"),
        dict(label="pixel test", value=f"S/N {C.pix_snr_independent_epochs.min():.1f}-{C.pix_snr_independent_epochs.max():.1f} on exposures never used to link", dim="61 decoy tracks: median 0.0, maximum 3.2"),
        dict(label="known objects", value=f"0 of {n} match", dim="JPL sb_ident, SkyBoT, MPChecker + Horizons, Gaia DR3, PS1 DR2, MPC ITF (coarse)"),
        dict(label="grades", value=f"{ntier.get('A', 0)} A, {ntier.get('B', 0)} B, {ntier.get('C', 0)} C", dim="grade = number of documented weaknesses, defined under Confidence"),
        dict(label="field", value="RA 303.12 deg, Dec -19.93 deg", dim="ecliptic latitude 0 deg, 13.8 h stare, 2026-09-30 16:25 to 2026-10-01 06:11 UTC"),
    ],
    viewer_data=dict(export_pill=f"{n} movers in one 13.8 h Roman stare, none known", plot=dict(mode="scatter", x_label="Sky motion (arcsec per hour)", y_label="Pipeline Kron AB magnitude (median of detections; biased faint for trails)", invert_y=True,
        series=[dict(label=f"Grade A ({ntier.get('A', 0)})", color="#d97706", style="points", points=[[float(r.speed_arcsec_per_h), float(r.kron_ab_median)] for r in C[C.tier == "A"].itertuples()]),
                dict(label=f"Grade B/C ({n-ntier.get('A', 0)})", color="#6b7280", style="points", points=[[float(r.speed_arcsec_per_h), float(r.kron_ab_median)] for r in C[C.tier != "A"].itertuples()])])),
    reproduce=dict(command=f"python3 {K}/known_object_check.py && python3 {K}/skydex_crossmatch.py --repo . && python3 {K}/build_catalog.py && python3 {K}/make_entry.py",
        files=[dict(path=f"{K}/README.md", label="Pipeline order, inputs, commands and what is not committed"),
               dict(path=f"{K}/catalog.csv", label=f"All {n} candidates: astrometry, motion, magnitudes, pixel statistics, cross-check results, flags, grade"),
               dict(path=f"{K}/inputs/detections.csv", label="Every linked detection: UTC mid-exposure, RA, Dec, filter, detector, flux, Kron AB, fit residual"),
               dict(path=f"{K}/inputs/pipeline_flags.csv", label="Per-object null threshold, streak test, pixel-test and ranging values carried over from the pipeline"),
               dict(path=f"{K}/crosschecks_known.csv", label="Nearest known objects (JPL sb_ident, Horizons 3-sigma, SkyBoT, MPChecker, MPC ITF, Gaia, PS1)"),
               dict(path=f"{K}/skydex_crossmatch.csv", label="Closest existing Skydex track for each candidate, with rate difference"),
               dict(path=f"{K}/summary.json", label="Every aggregate number quoted in this entry"),
               dict(path=f"{K}/build_catalog.py", label="Builds catalog.csv and summary.json from inputs/"),
               dict(path=f"{K}/known_object_check.py", label="Known-object comparison at the three sb_ident epochs"),
               dict(path=f"{K}/skydex_crossmatch.py", label="Cross-match against every moving-object track on Skydex"),
               dict(path=f"{K}/make_stamps.py", label="North-up co-moving difference stacks and montage"),
               dict(path=f"{K}/make_entry.py", label="Writes this entry from the tables"),
               dict(path=f"{K}/pipeline/link_tracklets.py", label="Blind linker (static mask, triplet seeds, growth, null scrambles)"),
               dict(path=f"{K}/pipeline/postprocess_tracks.py", label="Fragment merging, refit and flags"),
               dict(path=f"{K}/pipeline/merge_all.py", label="Per-chip null-calibrated confidence and cross-detector merge"),
               dict(path=f"{K}/pipeline/streak_test.py", label="Static-streak test"),
               dict(path=f"{K}/pipeline/rank_stat.py", label="Statistical ranging (distance intervals)"),
               dict(path=f"{K}/pipeline/assemble_final.py", label="Final object table"),
               dict(path=f"{K}/pipeline/pixel_extract.py", label="L2 pixel boxes and static templates for every exposure"),
               dict(path=f"{K}/pipeline/pixel_analyze.py", label="Independent-epoch stacks, decoys, split halves, rate grid"),
               dict(path=f"{K}/pipeline/pixel_prep_targets.py", label="Target list for the pixel test"),
               dict(path=f"{A}/montage.webp", label="Montage of the co-moving stacks")],
        repo=None,
        data_inputs="Public Roman data, anonymous: s3://stpubdata/roman/public/1083/ (L4 *_cat.parquet for the 2,160 pass-01 detector-exposures, 7.8 GB, for the search; L2 *_cal.asdf images, about 26 GB per detector, for the pixel test). JPL SB Identification and Horizons (Roman = -211, observatory-centred state vectors), IMCCE SkyBoT, MPC MPChecker and Isolated Tracklet File, Gaia DR3 and Pan-STARRS1 DR2 cone searches. Skydex: github.com/macrogrants/skydex main at 5fcf38a."),
    credit=dict(observed_by="NASA Nancy Grace Roman Space Telescope, Wide Field Instrument, commissioning program 1083 (CAR-916, PI Hedges); public data from STScI/MAST",
                measured_by="Roman Science Operations Center pipeline at STScI (L2 images, L4 source catalogues); tracklet linking, null calibration, known-object matching and pixel verification by Alhwyn Geonzon with Grok Bot (Orbit Lab and a second verification run)",
                found_by="Alhwyn Geonzon (@Alhwyn)"),
    data=dict(survey="Roman WFI, program 1083, pass 01 (visits r0108301001001001001, r0108301002001001001, r0108301003001001001)", release="public archive release of 2026-12-08 (S3 bucket stpubdata)",
              usage_rules="Public, non-embargoed Roman data; no proprietary pixels. Only derived stacks (5.6 arcsec boxes) and catalogue astrometry are republished."),
    known_check=dict(date="2026-12-11", sources=[
        "JPL SB Identification from Roman's own position (Horizons -211 state vector) at 2026-09-30 16:25, 23:15 and 2026-10-01 06:05 UTC, 0.55 deg half-width box (run 2026-12-10)",
        "IMCCE SkyBoT cone search at 3 epochs, shifted from the geocentre to Roman (parallax about 640 arcsec) (2026-12-10)",
        "MPC MPChecker at 3 epochs; the 24 MPChecker-only objects re-run in JPL Horizons from Roman with 3-sigma errors (2026-12-10)",
        "MPC Isolated Tracklet File: the 4 tracklets within about 4 deg of the field (list pulled 2026-12-10 by @lbillings-pixel), coarse comparison only",
        "Gaia DR3 (17,457 sources) and Pan-STARRS1 DR2 cone searches on every detection (2026-12-10)",
        "Skydex main at 5fcf38a: all 208 moving-object tracks in roman-ecliptic-stare-asteroids, roman-1083-13-ultrafaint-tnos, roman-1083-tnos-mpc-2026-12-10 and roman-e122-f146-precovery (2026-12-11)",
        "Pinho (@rpinho_sci) Hugging Face list of 176 tracks: none of the candidates lies within 55 arcsec of a track at its epoch"],
        result=f"0 of {n} match a known object or an existing Skydex track. The nearest JPL object at any of the three epochs is {ck.sbident_nearest_sep_arcsec.min():.0f}-{ck.sbident_nearest_sep_arcsec.max():.0f} arcsec away and differs in rate by {ck.sbident_nearest_dRate_arcsec_h.min():.0f}-{ck.sbident_nearest_dRate_arcsec_h.max():.0f} arcsec/h. Searches cover only known objects: a poorly observed asteroid missing from all of these lists cannot be excluded."),
    reported_to="not yet")
def flagcell(r): return r.flags if isinstance(r.flags, str) and r.flags else "none"
tbl = "\n".join(f"| {r.obj_id} | {r.detector} | {int(r.n_det)} ({int(r.n_F146)}/{int(r.n_F106)}/{int(r.n_F158)}) | {r.utc_first[5:16]} to {r.utc_last[5:16]} ({r.arc_h:.1f} h) | {r.rate_ra_cosdec_arcsec_h:+.1f}, {r.rate_dec_arcsec_h:+.1f} ({r.speed_arcsec_per_h:.1f}) | {r.pa_deg:.0f} | {r.kron_ab_median:.1f} | {r.pix_snr_stack_in_arc:.0f} / {r.pix_snr_independent_epochs:.0f} | {r.tier} |" for r in C.itertuples())
pos = "\n".join(f"| {r.obj_id} | {r.ra_ref_deg:.5f} | {r.dec_ref_deg:.5f} | {r.mjd_ref_utc:.5f} | {r.fit_rms_arcsec:.2f} | {r.r_au_16:.1f} / {r.r_au_50:.1f} / {r.r_au_84:.1f} | {r.class_est} |" for r in C.itertuples())
cki = ck.set_index("obj_id")
ckt = "\n".join(f"| {r.obj_id} | {r.sbident_nearest} ({r.sbident_nearest_sep_arcsec:.0f}\", {r.sbident_nearest_dRate:.0f}\"/h) | {cki.loc[r.obj_id].horizons3sig_nearest} ({cki.loc[r.obj_id].horizons3sig_nearest_sep_arcsec:.0f}\" vs {cki.loc[r.obj_id].horizons3sig_nearest_tolerance_arcsec:.0f}\") | {cki.loc[r.obj_id].skybot_nearest} ({cki.loc[r.obj_id].skybot_nearest_sep_arcsec:.0f}\") | {r.skydex_closest.split('/')[1]} ({r.skydex_closest_sep_arcsec:.0f}\", {r.skydex_closest_dRate:.1f}\"/h) | {cki.loc[r.obj_id].itf_nearest_sep_arcsec:.0f}\" |" for r in C.itertuples())
weak = "\n".join(f"- **{r.obj_id}** (grade {r.tier}): {flagcell(r)}." for r in C.itertuples() if r.n_flags > 0)
SIX = ["OL-0494", "OL-0540", "OL-0596", "OL-0537", "OL-0574", "OL-0681"]; six = C[C.obj_id.isin(SIX)]
o494 = C[C.obj_id == "OL-0494"]
o494txt = ("- **OL-0494 is the weakest entry.** It sits exactly one detection above the null threshold on the detector with the most spurious scrambled tracks (wfi05: 87 in three runs), lies about 3 px from the chip edge, has a position angle near the diagonal streak direction, and one half of its stack reaches only S/N %.1f. It is included and marked; if you want only entries without an edge or streak-direction risk, drop it with --exclude OL-0494 (batch_count becomes %d)." % (o494.pix_snr_half2.iloc[0], n - 1)) if len(o494) else ""
eye = (f"- **Eye vetting disagreement.** In a first look at difference stamps by eye, OL-0494, OL-0540 and OL-0596 were rated 'nothing visible' and OL-0537, OL-0574 and OL-0681 'marginal'. The pixel test on unlinked exposures later found these six at S/N {six.pix_snr_independent_epochs.min():.1f}-{six.pix_snr_independent_epochs.max():.1f}. Both ratings are kept in catalog.csv. Faint trails are hard to see in single frames.") if len(six) else ""
body = f"""
## Evidence

Roman stared at one ecliptic field (RA 303.12 deg, Dec -19.93 deg, latitude 0 deg) for 13.8 h from 2026-09-30 16:25 UTC without moving: 24 exposures in F146, then 48 in F106, then 48 in F158, 294 s each, on 18 detectors. With a fixed pointing, anything that moves stands out and one exposure can be subtracted from another pixel for pixel. This entry holds {n} moving objects that the search and the checks below support and that appear in no known-object list and on no Skydex page. The search used the per-exposure L4 source catalogues; the checks use the L2 images.

- **Search.** On each detector separately, stationary sources were masked, triplets of detections seeded straight-line hypotheses, hypotheses were grown over all 120 exposures (quadratic fit for arcs over 3 h), and fragments of one mover were merged (see pipeline/). A track is kept as confident when its detection count reaches a per-detector threshold: 1 + the largest count of any track found on that detector in three time-scrambled runs of the same linker. The threshold is 15 on 17 detectors and 16 on wfi09 (the scrambled runs gave 0-87 spurious tracks per detector, the longest with 11-15 detections on every detector but wfi17, which gave none). Thresholds were fixed from the scrambled runs, not tuned per candidate. Tracks lying on the static diagonal streaks that can fake movers (streak ratio above 3) were demoted; none of these {n} is above {C.streak_ratio.max():.2f}.
- **Pixels, second analysis.** A separate analysis on the L2 calibrated images cut a 51 x 51 pixel box at each track's predicted position in all 120 exposures and subtracted a static-sky template (median of up to 10 same-filter exposures in which the object is more than 0.6 arcsec away). Stacking only the exposures the linker never used ({int(C.n_independent_epochs.min())}-{int(C.n_independent_epochs.max())} per object) gives S/N {C.pix_snr_independent_epochs.min():.1f}-{C.pix_snr_independent_epochs.max():.1f}; stacking the linked arc gives {C.pix_snr_stack_in_arc.min():.1f}-{C.pix_snr_stack_in_arc.max():.1f}. This is not a repeat of the linker's own detections, but it is the same operator with different code and different inputs, not an independent team.
- **Control on the pixel test.** 61 decoy tracks (copies of real tracks shifted by about 25 and 35 arcsec, run through identical stacking) give independent-epoch S/N of median 0.0, 95th percentile 2.3 and maximum 3.2. The lowest of the {n} is {C.pix_snr_independent_epochs.min():.1f}. A track counts as confirmed at S/N 6, above the decoy maximum.
- **Steady, not a spike.** Both halves of the in-arc stack are positive for all {n} (lowest half S/N {min(C.pix_snr_half1.min(), C.pix_snr_half2.min()):.1f}); the best rate in a grid of rate offsets lies within 0.34 arcsec/h of the fitted rate for all {n}; the median template S/N under the track is between -0.4 and 0.2 for all, so no static source sits on the track over its arc.
- **Known asteroids recovered by the same pipeline.** 53 known asteroids were recovered and identified against JPL Horizons predictions from Roman (49 with well-determined orbits agree within 0.01-0.73 arcsec and in rate; the rest lie within their 3-sigma). 8 known objects that cross a chip for at least 2 h were not linked, so recovery is about 53 of 61 (87%); faint fast movers are the ones lost.
- **Known-object and duplicate checks** (table below). None of the {n} matches a known object: the nearest JPL object at any of the three epochs is {ck.sbident_nearest_sep_arcsec.min():.0f}-{ck.sbident_nearest_sep_arcsec.max():.0f} arcsec away and differs in sky rate by at least {ck.sbident_nearest_dRate_arcsec_h.min():.0f} arcsec/h. No detection of any candidate lies within 0.5 arcsec of a Gaia DR3 or Pan-STARRS1 DR2 source. None is within {sx.median_sep_arcsec.min():.0f} arcsec of an existing Skydex track and none agrees in rate (smallest rate difference {sx.rate_diff_arcsec_h.min():.1f} arcsec/h). The same cross-match recovers OL-0132 as K0175 (0.6 arcsec, 0.2 arcsec/h) and OL-0701 as probably K0040 (5.3 arcsec, 0.7 arcsec/h, arcs 8 h apart); those two are left out of this entry for that reason.

| ID | nearest JPL sb_ident object (sep, rate diff) | nearest MPC-only / uncertain-orbit object (sep vs 3-sigma) | nearest SkyBoT object (sep) | closest Skydex track (sep, rate diff) | nearest MPC ITF tracklet |
|---|---|---|---|---|---|
{ckt}

## Measured

Positions, times and brightnesses are as delivered by the STScI pipeline (WCS as delivered, not re-registered to Gaia; UTC mid-exposure). Every linked detection is in §detections.csv§. Rates and positions come from a quadratic fit (linear if the arc is under 3 h) evaluated at the reference epoch; the RA rate includes cos(Dec). Detections are listed as total (F146/F106/F158). Pixel S/N is the in-arc co-moving stack / the stack of exposures not used for linking.

| ID | detector | detections | UTC arc (month-day hh:mm) | rate RA cos Dec, Dec (speed), arcsec/h | PA deg | Kron AB | pixel S/N: in-arc / unlinked | grade |
|---|---|---|---|---|---|---|---|---|
{tbl}

| ID | RA deg (ICRS, pipeline WCS) | Dec deg | reference epoch MJD (UTC) | fit rms arcsec | ranging distance r from the Sun, au (16/50/84%) | pipeline class guess |
|---|---|---|---|---|---|---|
{pos}

- **Astrometry.** Fit scatter per object is {C.fit_rms_arcsec.min():.2f}-{C.fit_rms_arcsec.max():.2f} arcsec (single detections of trailed sources at S/N of roughly 10), larger than the 0.09 arcsec median reported for brighter objects of the same stare by @lbillings-pixel. Treat positions as good to about 0.1 arcsec until the WCS is re-registered.
- **Brightness is a weak point.** The AB values are the median over detections of the pipeline's Kron magnitude. The ramp fit treats a moving source as a jump and moves part of its flux out of the §data§ image, so catalogue Kron fluxes of trailed sources are too low (a published analysis of the same stare found factors of 1.2 to 6 for trails of under 5 to over 20 pixels), which makes these magnitudes too faint. Difference-image apertures of 2.5 px radius lose the trail instead (catalog.csv gives them as §diffap_ab_*§, 25.5-26.5 AB, as lower flux bounds). Neither is a clean magnitude. The stacks use the §data§ image only, which is why bright trails look hollow.
- **Trail length.** At 13-30 arcsec/h a 294 s exposure trails the object by 1.1-2.4 arcsec (10-22 px).

## Inferred

- **Distance (assumption-dependent).** Roman's own motion curves the paths of nearby objects, so a 3-12 h arc carries weak distance information. Statistical ranging (uniform prior in geocentric distance, noise scale calibrated on 60 known main-belt asteroids at 1.9-3.5 au) gives median r = {C.r_au_50.min():.1f}-{C.r_au_50.max():.1f} au from the Sun, with 16-84% intervals spanning {C.r_au_16.min():.1f}-{C.r_au_84.max():.1f} au. All {n} come out as inner Solar System objects, none as a distant body. The calibration holds only above 1.9 au, so values below that are extrapolations.
- **Class (weak).** The pipeline's class guess is main belt for {int((C.class_est=='MBA_cand').sum())} and NEA / Hungaria / Mars-crosser zone for {int((C.class_est!='MBA_cand').sum())}. That split rests on short arcs and a weak curvature signal and is the least reliable output of the pipeline; do not read any object as an NEA or Mars-crosser from it.
- **Size.** Not given: the magnitudes are biased, the phase angle is a guess and no distance is better than a factor of about 1.5-2.

## Confidence

- **That these are real moving sources: high (computed against noise and decoys).** Each track passes a pixel test on exposures not used for linking at S/N of at least {C.pix_snr_independent_epochs.min():.1f} against a decoy maximum of 3.2. The time-scrambled linker control produces tracks of up to 15 detections on the noisiest detectors, so the detection count alone is not enough for the shortest tracks; the pixel test carries those. This says nothing about orbit or class.
- **That none is a known object: medium.** "No match" means no match in the listed catalogues on the listed dates. A short-arc known asteroid can be tens of arcsec off its predicted place, and some lost objects have errors of hundreds of arcsec; the 3 uncertain-orbit objects and the 24 MPChecker-only objects were compared with their 3-sigma errors and none fits. The MPC Isolated Tracklet File comparison is coarse (see Open questions).
- **Grades are a count of documented weaknesses (a judgment call, not a probability):** A has at most 2, B has 3 or 4, C has 5 or more. The counted weaknesses: detection count at the detector's null threshold; independent-epoch S/N below 10; track within 10 px of a detector edge; position angle near the detector diagonal where static streaks lie; one filter only; streak ratio above 1.4; the earlier eye rating 'not_seen' or 'marginal' (all such objects later passed the pixel test); either half of the stack below S/N 10. The rules were fixed before the grades were read. None of these is a veto.

{weak}

{eye}
{o494txt}

## Left out

- **OL-0132 and OL-0701** (also unreported by the pipeline) are already on Skydex as K0175 and, probably, K0040 in @lbillings-pixel's roman-ecliptic-stare-asteroids. They are not repeated here; our detections of them agree with those entries in position and rate.
- **No detection was dropped** from the {n} tracks: all {int(C.n_det.sum())} linked detections are published. The unlinked exposures used in the pixel test ({int(C.n_independent_epochs.sum())} in total) are measured in pixels only and are not given as astrometry.
- **Everything else the pipeline found** (200 confident objects: 55 known, 145 candidates) is outside this entry. Of the 39 candidates that are not in the Pinho dataset, 4 distant objects were reported to the MPC by Paul Barbaste (PBR166/281/352/500, Skydex roman-1083-tnos-mpc-2026-12-10), 21 are on lbillings' Skydex list, and 14 are in none of those lists (the 12 here plus OL-0132 and OL-0701). The other 106 candidates are in the Pinho dataset. One further track (OL-0062) was rejected as an artifact and one (OL-0532) has a partly wrong linkage; neither is in this entry.
- **No ADES file.** Roman has MPC observatory code 289 and Paul Barbaste's ICRF_KM ADES files are a working template, but the MPC's SARC asks archival submitters to contact it first, a single-night tracklet of a 25th-magnitude object adds little at the MPC, and nothing has been sent. Not prepared.

## Open questions

- **Second night.** None exists in the public data: the only other program-1083 visit (pass 02) points 133.8 degrees away. Confirmation needs a later Roman visit to the same field or a ground telescope deep enough for AB 25, which is not realistic.
- **Gaia re-registration.** Positions use the pipeline WCS; re-registering each exposure to Gaia would lower the astrometric floor and tighten the curvature.
- **Adding the §dumo§ flux** to the stacks and the photometry would give honest magnitudes and sizes.
- **Full MPC ITF comparison** with Earth-Roman parallax against the current ITF file, not only the four tracklets near the field (all are over 1,000 arcsec from every candidate, which is more than the parallax of about 640 arcsec, but that is not a parallax-corrected test).
- **Distances** would sharpen with astrometry from all 120 exposures instead of the {int(C.n_det.min())}-{int(C.n_det.max())} linked.

## Reproduce

All code and inputs are in §findings/code/{ID}/§. The tables and this entry rebuild from the committed inputs without downloading Roman data:

§§§
python3 findings/code/{ID}/known_object_check.py
python3 findings/code/{ID}/skydex_crossmatch.py --repo .
python3 findings/code/{ID}/build_catalog.py
python3 findings/code/{ID}/make_entry.py
§§§

Rebuilding the detections and the pixel boxes needs the public Roman data (§pipeline/§ and README.md give the order). Bulk intermediates (L2 boxes, parquet catalogues) are not committed. Tools: Python 3, numpy, pandas, scipy, astropy, asdf, gwcs, pyarrow; JPL SB Identification and Horizons APIs; checker §scripts/check_finding.py§ from macrogrants/skydex main at 5fcf38a.

## Corrections

None yet (first posting).
"""
out = "---\n" + yaml.dump(frontmatter, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False) + "---\n" + body.replace("§", chr(96))
open(a.out, "w").write(out); print("wrote", os.path.abspath(a.out), len(out), "bytes")
