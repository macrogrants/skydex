#!/usr/bin/env python3
"""Write NOTES.md for the staged finding from the package tables."""
import sys, json, pandas as pd
pkg, out, nov = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
S = json.load(open(f"{pkg}/search_summary.json")); C = pd.read_csv(f"{pkg}/catalog.csv"); K = pd.read_csv(f"{pkg}/known_object_recovery.csv"); L = pd.read_csv(f"{pkg}/published_dipper_list_recovery.csv")
BR = json.load(open(f"{pkg}/gaia_dr4_variability_base_rate.json")); fc = S["field_control"]; inj = S["injection"]; kf = K[K.in_footprint]
def novrow(c):
    r = nov[c]; ch = [p for p, v in r.items() if v["status"] == "checked"]; nc = [p for p, v in r.items() if v["status"] != "checked"]; hit = [f"{p} ({r[p]['n']})" for p in ch if r[p]["n"]]
    return f"- **Gaia DR3 {c[1:]}**: {len(ch)} lookups checked, {len(nc)} not checked. Matches: {'; '.join(hit) if hit else 'none'}. Not checked: {'; '.join(nc) if nc else 'none'}."
T = f"""# NOTES: cluster-dimming-events (staged 2026-12-09, not published)

Staged only. Nothing was pushed, posted or sent. The finding file is `findings/ztf-cluster-dimming-1843141341993171968.md`; its code and tables are in `findings/code/ztf-cluster-dimming-1843141341993171968/`. It passes `scripts/check_finding.py` in a scratch clone (see the end of this file).

## Result in one paragraph

{S['ztf_coverage']['n_with_gr_pair']:,} members of {S['sample']['n_clusters']:,} open clusters (30-300 Myr, Hunt & Reffert 2023) were searched in ZTF DR24 for dimmings of ≥ 0.3 mag lasting ≥ 10 days in both g and r. {S['member_hits']['stars_with_dim_event']} stars were flagged; {int(C.status.str.startswith('dropped').sum())} were dropped; one remains and is staged as a single-object finding (Gaia DR3 1843141341993171968, Alessi 12). The coordinator re-fetched the ZTF and NEOWISE data independently and reproduced the fade and the infrared visit before this revision.

## Decisions a reviewer should look at

1. **What counted as "already known".** A star was dropped if any catalogue lists it as a variable of a type that accounts for the dimming, or reports the event. That removed the eclipsing binary and the Gaia DR4 YSO; a third star was dropped because a variable-star catalogue already lists it, whatever the class; a fourth (Gaia DR3 4280702545677588736) because it is a known candidate YSO with irregular repeated dimmings and low confidence. It did not remove the lead, although Gaia DR4 marks it VARIABLE: DR4 marks {BR['flag_random400']['VARIABLE']} of {sum(BR['flag_random400'].values())} random sample members VARIABLE, gives this star no class (top score "solar-like"), and its photometry ends nine months before the event. If the owner reads "known" more strictly (any Gaia DR4 VARIABLE flag), nothing survives and the result is the bounded null below.
2. **Gaia DR3 4280702545677588736 (HSC 338) was moved to the dropped list on review.** It is SIMBAD `Y*?` (SPICY candidate YSO), so it is probably younger than the catalogue cluster age or not a member. Gaia DR4 gives it a YSO score of 0.58 without assigning a class. It has W1 ≈ 8.8, very bright for r ≈ 17, so a dusty giant is not excluded; its NEOWISE match was not checked for confusion. Its ZTF light curve came from the SNAD mirror, without the per-epoch quality columns. Its neighbour in the same cluster, Gaia DR3 4280744911231881216, was dropped: it is in the ATLAS variable catalogue (Heinze+ 2018, class "dubious"), has a G = 18.55 Gaia companion at 1.17″, and a DR4 YSO score of 0.72. Published variability studies of SPICY candidates were not searched beyond the lookups listed below.
3. **The flux-inverted control is not smaller than the signal.** {S['member_hits']['stars_with_brightening_event']} member stars have brightening events against {S['member_hits']['stars_with_dim_event']} with dimmings. The brightening stars were not vetted.
4. **Recovery of known dippers is low.** {int((kf.n_dn>0).sum())} of {len(kf)} in-footprint known objects ({int(kf.gr_pair.sum())} with both bands) and {int((L.n_dn>0).sum())} of {len(L)} from the two published lists ({int(L.gr_pair.sum())} with both bands). ASASSN-24fw is in both sets. The Tzanidakis star that is also a sample member (Gaia DR3 2174227726473890176, ASCC 114) was not flagged (4 dim r nights, deepest 0.51 mag). Reasons for the first-list misses were worked out after the run and are post hoc: no ZTF dimming in the survey window (Gaia17bpp), event filling a sparse light curve (V718 Per), too faint or too few epochs (the two Skydex objects: 2MASS J22572702 fails the pre-filter at r ≈ 18.9, and Gaia DR3 6847340813826419200 has one ZTF object with 7 epochs), saturated or absent in ZTF (AA Tau, UX Ori, WW Vul, RZ Psc and others).
5. **The NEOWISE brightening rests on one visit** (15 exposures over 4.4 days). It is the only deviant visit of 21 and the neighbour is flat, but there is no second epoch.
6. **One ZTF field only.** Field 1638 covers the lead but has no epoch inside the event.

## Bounded null (if the candidates are rejected)

- Searched: {S['ztf_coverage']['n_with_gr_pair']:,} members ({S['sample']['n_members']:,} selected; {S['ztf_coverage']['n_matched_any']:,} matched to any ZTF object) in {S['members_searched']['dims']['clusters']:,} clusters.
- Reach: ≥ 0.3 mag and ≥ 4σ, ≥ 3 consecutive nights over ≥ 10 days, in g and r. Injection recovery through the whole pipeline ({inj['n']:,} injections): {100*inj['depth_ge_0p5_fwhm_ge_50_all']:.0f}% for depth ≥ 0.5 mag and FWHM ≥ 50 d; {100*inj['depth_ge_1_fwhm_ge_50_all']:.0f}% for ≥ 1 mag and ≥ 50 d; near zero below 10 d FWHM (full grid in `search_summary.json`).
- Field-star control: {fc['non_members']['stars_dim']} of {fc['non_members']['n']:,} non-members flagged for dimming and {fc['non_members']['stars_bright']} for brightening, in {fc['quadrants']} CCD quadrants. Members in the same quadrants: {fc['members_same_quadrants']['stars_dim']} of {fc['members_same_quadrants']['n']:,}.
- Flux-inverted control on members: {S['member_hits']['stars_with_brightening_event']} stars.

## Prior-report check (2026-12-09)

Full table with every control: `findings/code/ztf-cluster-dimming-1843141341993171968/NOVELTY_LOG.md`. A lookup counts only if its positive control matched in the same run on the same host; lookups were run from two hosts because some services refused one of them.

{chr(10).join(novrow(c) for c in nov)}

Also checked by hand: Skydex pull requests (`gh pr list --state all --search` for "dipper", "dimming", "Alessi 12", the Gaia ID, "open cluster"; control: the unfiltered list returned PRs 61-65): no overlap. Skydex findings directory (grep for the identifiers and a 60″ cone): no overlap. Gaia DR4 specific-type tables (one query per `vari_*` table, control source returned from `vari_rotation_modulation`): results in `gaia_dr3_dr4_variability.json`. In that run the `vari_rotation_modulation` query failed (HTTP 408) and is recorded as FAILED in the file; a retry minutes later succeeded and returned the control source and none of the five stars.

**Not checked, and why** (none of these is a non-match):

- NASA ADS full text: not searched (no API token). arXiv full-text and OpenAlex searches by Gaia identifier stood in for it.
- SIMBAD's six references for the lead (2019AJ....158..122K, 2020A&A...633A..99C, 2020A&A...640A...1C, 2022ApJS..262....7H, 2022A&A...659A..59T, 2024A&A...691A..28K) were confirmed by title to be cluster or stellar-group membership catalogues; the titles are in the finding.
- "VizieR all tables" cone: its control never passed, so its zero is not counted.
- Gaia Science Alerts live site: timed out. An archived copy of the alerts index dated 2026-12-05 was used, so alerts issued after that date are not covered. The event is from 2020.
- Gaia DR4 `vari_summary` filtered by source: timed out (HTTP 408) on every candidate query, although one early query for Gaia DR3 3108637650283074560 succeeded. The per-table queries replaced it.
- Tzanidakis et al. (2025) list: 29 of 81 rows obtained. Rappaport et al. and Schmidt (Boyajian-star analogue) lists: not obtained.
- Gaia DR4 epoch photometry service: HTTP 500 on the day.
- ASAS-SN and ATLAS: only their published variable-star catalogues were queried, not their light-curve services.

The ZTF alert stream already contains the lead's fade as object ZTF20achzbbs (39 negative detections, MJD 59131-59189; ALeRCE's automatic classifier labels it periodic or YSO at low probability; no human classification, no TNS entry). This is disclosed in the finding. A reviewer may judge that this makes it "detected but unreported" and not new.

## Data and service caveats

- CDS (VizieR and SIMBAD in Strasbourg) was down all session. Mirrors were used: CfA for VizieR members and SIMBAD, China-VO for the cluster table.
- The IRSA light-curve API degraded to minutes per request. The bulk search used the SNAD mirror of DR24 (clean epochs only, HMJD times); epoch counts matched IRSA on 34 objects and magnitudes on the 16 compared point by point. The lead's light curve, cutouts and neighbour test are from IRSA.
- The pre-filter uses archive statistics; it agreed exactly with the light-curve computation on 254 members read from bulk files.
- The comparison sample of Gaia non-members matched per cluster could not be built (Gaia archive upload joins were truncated), so the control is all field stars of r = 13-18 in whole CCD quadrants that contain members.
- The known-object list of 43 was fixed before the run; the published-list set was added during the run, before its results were seen.
- The event span quoted for the lead (60 d at ≥ 0.10 mag) was measured after the detection with a rule written after seeing the light curve. The detection rule itself flagged a 12-day run.

## Validation

`python3 scripts/check_finding.py findings/ztf-cluster-dimming-1843141341993171968.md` in a scratch copy of the repository (commit 23de1e8) exits 0 with no hard failures, offline and online. Dedup: 0 matches across 61 findings. Viewer schema: 4 series, 1,245 points. Its advisory external checks returned two advisory matches, both expected: ALeRCE ZTF20achzbbs (the alert object disclosed above) and NED WISEA J204416.70+235324.0 (the star's own WISE catalogue entry, which NED files under its default infrared-source type). `verify.py` runs offline on a second machine and reproduces the numbers.

## Still running when this was written

The batch job continues past the defined sample with Hunt & Reffert members of clusters outside the 30-300 Myr cut (queue files `20_other_ages_dn.csv`, then `30_other_ages_up_only.csv`). Those hits are not vetted and are not part of this finding.
"""
open(out, "w").write(T); print(len(T))
