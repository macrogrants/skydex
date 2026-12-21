---
id: vultur-tidal-dark-companion-candidates
name: "31 tidally distorted giant + dark-companion candidates from Gaia DR4 SB1 giants rejected by the VCC cuts (Project VULTUR)"
batch_count: 31
short_description: "31 SB1 giants, 1 BH-grade clean, 1 known EB, 1 disc, 1 SB2 second light detected; XP 29/31, 4 unresolved FLAGs"
claim: "Thirty-one Gaia DR4 NSS single-lined spectroscopic binary giants outside the vari_compact_companion (VCC), bh_two_body_orbit and vari_eclipsing_binary tables, drawn from the side of the VCC cuts that rejects red giants, show TESS QLP SAP ellipsoidal double-waves phase-locked to the Gaia conjunction (A2 9,988-118,209 ppm after correction below, conjunction distance 0.002-0.096 cycle, A2>=1.2*A1, shuffle A2<0.33*A2, narrow dip <=3*A2) with minimum companion masses M2_min 1.20-4.07 Msun from the mass function and ap_xp primary masses. One system remains a clean BH-grade candidate after the corrections below: 2009208966914852096 (TIC 318522357, P 43.748 d, f 1.756, M2_min 3.44, A2 76,114 ppm, conj 0.003, M2_min 3.08 at M1=1, no ASAS-SN record in a 21 arcsec cone). Correction 2026-12-20: 5643252161241163392 (TIC 56411257, P 43.045 d, f(M) 1.949 Msun, M2_min 3.68, A2 118,209 ppm, conj 0.007) is a known eclipsing binary, ASAS-SN J082756.98-310842.3 (VizieR II/366, Type EB, P 43.036 d, separation 1.04 arcsec, Gaia DR3 and TIC identifiers exact), not a catalogue-empty system; our earlier ASAS-SN bulk-file check missed the catalogue row. Its companion identity remains unmeasured and a luminous companion is not excluded, so it no longer supports clean BH-grade or novelty wording. A positional ASAS-SN (VizieR II/366) recheck of all 31 systems finds 1 known EB, 22 known variables of other types (mostly rotational, period at half the orbital period), and 8 with no ASAS-SN record (attached ledger). Correction (carpati360 follow-up PR #2146, independently verified 2026-12-18): 30 of the 31 tidal signals are confirmed in Gaia DR4 G epoch photometry (published/Gaia amplitude ratio 0.46-1.39, median 0.76, weakest 5.1 sigma). The former top system 5867731646316305536 (TIC 210071950, P 29.445 d) is reclassified a disc system: its published A2 552,068 ppm was wrong as a physical amplitude, averaging QLP sectors 99-102 magnified 21-29x; early TESS sectors 11/38 give A2 29.6/34.9 ppt and Gaia G gives 37.8+-1.0 ppt (full range 0.125 mag, about 3.7 percent not 55 percent). PR #2146 finds broad Ca II emission from glowing gas, probably a disc around a companion of about 5 Msun (95 percent 3.9-7.5), a hot star hidden by the disc simplest, black hole not excluded; that reading is plausible, not independently rerun here. 5833927367482437120 (TIC 79909350, P 49.362 d, f 0.825, M2_min 3.06, A2 35,888 ppm, conj 0.034) was demoted as a probable ordinary second star (SB2), unproven; update 2026-12-21: archival GALAH DR4 spectra detect second-star light, without settling whether that star is the 49.362 d companion. The peak at RV -62 km/s sits 6 km/s outside the frozen dark-companion window [-100,-68] km/s, so the frozen in-window SB2-PROVEN gate was not met and SB2-PROVEN is not claimed. Single-epoch spectrum 190614003101387 (MJD 58648.51, near primary RV maximum on the Gaia DR4 orbit) contains second-star light at RV -62 km/s with flux fraction f=0.26 +-0.03 sys, template-dependent (cool 4595 K template; 0.21 at 5912 K, 0.15 at 7804 K; delta-chi2 5698/2289/1066 error-rescaled, per-CCD f 0.21-0.40, Balmer-window f 0.24, jackknife leave-one-CCD-out 0.230-0.323), consistent with GALAH allspec rv_comp_nr 2, rv_comp_2 -58.0, sb2_rv_50 -63.2. Independent CCF confirmation (no two-component fit): epoch1 local peak at RV -62 km/s, r=0.433, prominence 0.322, in 4/4 CCDs; wrong-RV sideband prominence at most 0.030, negative-control analogue prominence 0, epoch2 prominence 0, positive controls at -32 (catalogue -34) and -30 (catalogue -30); CCF prominence (find_peaks over the full grid) is not GALAH rv_comp_2_p (0.120) and the two are not interchangeable; the CCF shares the spectra and (main run) template star with the fit and measures neither f nor Teff. The conjunction-epoch spectrum 230314003801387 cannot separate the secondary: no positive-f peak in -80..-60 km/s, global fit peak on the primary at -40 km/s (f=0.545, blend degeneracy), expected RV2 ~-44 km/s only ~4 km/s from the primary. Controls: two known GALAH SB2s recovered at catalogue RV2 exactly (-34, f 0.45; -30, f 0.50); single-star negative controls give template-mismatch grid-edge peaks at -170 km/s for all three templates on the cool_neg target, f=0.069/0.091/0.094 (cool2-as-target tested only with mid/hot secondaries, no positive f), so template-mismatch systematics reach f up to 0.094 and the measured 0.26 is well above that; wrong-RV offsets -80/-40/+40 km/s give delta-chi2 9-229 vs 5698, and the +80 km/s offset (RV2=+14, on the primary, delta-chi2 570) is excluded as primary degeneracy. Whether the luminous secondary is the 49.362 d companion or a third body / blend remains open: RV1 +14.27, RV2 -62 and gamma -42.81 imply M1/M2=0.336 (M2/M1=2.98), so if it is the companion and gamma holds, M2~8.7 Msun at catalogue M1=2.92 or M1~1.03 at M2=3.06, and a cool f~0.26 star at 8.7 Msun is not plausible; third body, Gaia gamma blending bias, or ap_xp M1 error is a real fork. A dark-only companion reading is no longer tenable without a triple-system argument, but no companion identity is claimed. Secondary Teff/mass are not measured and GALAH templates cap at Teff 8000 K, so a hotter secondary is not excluded by the template ladder. The GALAH allstar row differs from the single-epoch rows (SNR 136.2, rv_comp -12.98/-71.98); the allstar row was excluded and only single-epoch spectra were used. Clean BH-grade count is therefore 1, not 2 (and not the original 4). Selection disclosed: the 28 headline candidates from the top-80 TESS-measured pool plus the 3 BH-grade headline candidates from ranks 81-160 under identical frozen gates; the other 31 headline candidates from ranks 81-160 are not in this batch. Funnel: 7,563 SB1 with f>=0.30, 6,971 after VCC/BH/VEB removal, 1,805 frozen pool, top-160 by predicted ellipsoidal proxy TESS-measured (151 with QLP sectors), 76 pass TESS gates, 14 killed as catalogue EB, 62 headline; canary 5262470153293287040 reproduced A2=64,847 ppm exactly. A frozen-gate SED blue-excess test of all 31 (Gaia/2MASS/WISE colours vs a 583 field-giant locus, GALEX AIS UV) flags zero impostors and zero dark-consistent: verdicts 16 J-Ks outside locus, 12 control-unproven, 3 inconclusive; GALEX field coverage 5/31, none of 5643252161241163392, 2009208966914852096 or 5833927367482437120 has GALEX field coverage; the stripped-impostor positive controls do not pass the frozen optical flag, so dark claims are barred. These are candidates, not confirmed neutron stars or black holes: the stripped-giant plus luminous accretor impostor channel (V723 Mon class) cannot be closed with Gaia+TESS+SED colours alone and is stated for every system. Flip tests: one UV measurement or blue spectrum for the sole clean BH-grade system 2009208966914852096; one blue spectrum for known EB 5643252161241163392 tests companion identity (secondary lines), not novelty; a blue spectrum (He lines) for disc system 5867731646316305536; one opposite-quadrature spectrum (predicted RV1 ~-97, RV2 ~-25 km/s under the ratio implied by epoch1) or full SB2 orbit fit for 5833927367482437120 to test whether the luminous secondary is the 49.362 d companion or a third body."
claim_type: candidate
status: candidate
kind: tidally distorted star compact companion candidate
moving: false
discoverer: "Gilang Adam (@bO-05)"
discovered_date: "2026-12-17"
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 126
  survey: auto
  blink_surveys: []
  scale_label: null
  cutouts:
    - src: findings/assets/vultur-tidal-dark-companion-candidates/headline6_folded.webp
      label: "Top 6 by M2_min: TESS SAP folds at Gaia period, ellipsoidal double-wave"
    - src: findings/assets/vultur-tidal-dark-companion-candidates/sed_figure.webp
      label: "SED locus test: first 12 candidates vs prior-7 and field-giant locus"
    - src: findings/assets/vultur-tidal-dark-companion-candidates/headline6_next40_folded.webp
      label: "Next-40 top 6 folds; 5867731646316305536 panel includes faulty magnified QLP sectors 99-102, see correction"
    - src: findings/assets/vultur-tidal-dark-companion-candidates/sed_figure_new16.webp
      label: "SED locus test: new 16 candidates vs prior-7 and field-giant locus"
    - src: findings/assets/vultur-tidal-dark-companion-candidates/bh3_folded.webp
      label: "Ranks 81-160 systems as originally selected: TESS SAP folds; 5643252161241163392 now known EB, see 2026-12-20 correction"
    - src: findings/assets/vultur-tidal-dark-companion-candidates/sed_figure_bh_new3.webp
      label: "SED locus test: ranks 81-160 systems vs prior-7 and field-giant locus; see 2026-12-20 correction"
    - src: findings/assets/vultur-tidal-dark-companion-candidates/galah_5833_sb2_fit.webp
      label: "5833927367482437120 GALAH DR4 single-epoch spectrum two-component fit: second-star light at RV -62 km/s, flux fraction f=0.26 +-0.03 sys (cool template, template-dependent); companion vs third body open"
  figure: findings/assets/vultur-tidal-dark-companion-candidates/headline6_folded.webp
  figure_caption: "Ellipsoidal double-waves phase-locked to Gaia conjunction; candidates, impostor channel open; 5643252161241163392 known EB, sole BH-grade clean 2009208966914852096 (2026-12-20 correction)"
coords:
  ra_deg: 211.4566551560594
  dec_deg: -59.382862367652
  epoch_mjd: null
identifiers: ["Gaia DR4 5867731646316305536", "TIC 210071950", "Gaia DR4 5643252161241163392", "TIC 56411257", "Gaia DR4 2009208966914852096", "TIC 318522357", "Gaia DR4 5833927367482437120", "TIC 79909350", "Gaia DR4 505042597305538944", "TIC 445557487", "Gaia DR4 5834384803087158144", "TIC 77392161", "Gaia DR4 537833573089452416", "TIC 407424333", "Gaia DR4 2012091405364776576", "TIC 444240916", "Gaia DR4 3356997707582630656", "TIC 307129037", "Gaia DR4 2175993439058578560", "TIC 316717567", "Gaia DR4 5939515741176469760", "TIC 235417057", "Gaia DR4 281712406800236416", "TIC 321680728", "Gaia DR4 5596599333122845440", "TIC 144631173", "Gaia DR4 5253045174019339520", "TIC 378413483", "Gaia DR4 2010823496662909056", "TIC 319080174", "Gaia DR4 4055067366503517952", "TIC 105442084", "Gaia DR4 5880902940982272768", "TIC 413221826", "Gaia DR4 5876574468584250112", "TIC 39411493", "Gaia DR4 5335309942483241088", "TIC 304158706", "Gaia DR4 5926029509515346816", "TIC 212651500", "Gaia DR4 5851262684494603008", "TIC 327748649", "Gaia DR4 2061375330473497984", "TIC 12248288", "Gaia DR4 3099477756350259840", "TIC 123546246", "Gaia DR4 5639218534110612352", "TIC 186055149", "Gaia DR4 6132401829045472256", "TIC 398982226", "Gaia DR4 3155317755733917952", "TIC 264692528", "Gaia DR4 4097122341930020224", "TIC 204346184", "Gaia DR4 5512392891500765184", "TIC 60374011", "Gaia DR4 4199385616330509440", "TIC 123000033", "Gaia DR4 5909427944741017984", "TIC 380833520", "Gaia DR4 6065622268792453760", "TIC 261214911"]
summary_rows:
  - label: Sample
    value: "Gaia DR4 SB1 giants f>=0.30, not VCC/BH/VEB; frozen pool 1,805, top-160 TESS-measured, 28 top-80 + 3 BH-grade ranks 81-160"
  - label: Headline
    value: "31 candidates, 1 BH-grade clean, 1 known EB, 1 disc system, 1 SB2 second light detected; 30/31 Gaia-confirmed (PR #2146)"
  - label: Top system
    value: "2009208966914852096 M2_min 3.44 sole BH-grade clean; 5643252161241163392 known ASAS-SN EB, companion unmeasured; 5867731646316305536 disc system"
  - label: SED test
    value: "0 impostor flags, 0 dark-consistent on all 31; GALEX field 5/31, controls unproven"
  - label: Status
    value: "Candidates only; stripped-giant impostor channel open for all 31"
viewer_data: {}
reproduce:
  command: "python3 findings/code/vultur-tidal-dark-companion-candidates/reproduce.py"
  files:
    - path: findings/code/vultur-tidal-dark-companion-candidates/reproduce.py
      label: Ledger check
    - path: findings/code/vultur-tidal-dark-companion-candidates/ledger.csv
      label: 31 candidates with SED verdicts
    - path: findings/code/vultur-tidal-dark-companion-candidates/GATES.md
      label: Frozen hunt gates
    - path: findings/code/vultur-tidal-dark-companion-candidates/SED_GATES.md
      label: Frozen SED gates
  repo: null
  data_inputs: "Gaia DR4 NSS/VCC/BH/VEB via ESA TAP; TESS QLP SAP; VSX local bulk; ASAS-SN VizieR II/366 positional cones 2026-12-20; Gaia DR3/2MASS/WISE/GALEX positional cones"
credit:
  observed_by: "Gaia, TESS, GALEX, 2MASS, WISE archives"
  measured_by: "Gilang Adam (@bO-05), Project VULTUR"
  found_by: "This entry"
data:
  survey: "Gaia DR4, TESS QLP, GALEX AIS, 2MASS, AllWISE"
  release: "DR4 NSS; QLP sectors per ledger"
  usage_rules: "Public archive data"
known_check:
  date: "2026-12-20"
  sources: ["carpati360 follow-up PR #2146 merged 2026-12-17, independently verified 2026-12-18: 30/31 Gaia-confirmed, 5867731646316305536 amplitude/disc, 5833927367482437120 probable SB2", "VSX local bulk 2026-12-11 positional 21 arcsec, canary recovered; live cone not-done (VizieR 404, HEASARC timeout)", "ASAS-SN VizieR II/366 positional cone 21 arcsec all 31, 2026-12-20, second read reproduced for every identity match: 1 known EB (5643252161241163392), 22 known variable-other, 8 no record; supersedes ASAS-SN south bulk local", "Zenodo API ID search 0 hits all 16 TESS passers", "web ID search no candidate report", "Skydex local clone grep 0 hits; open-PR/merged delta not-done, submission-hour recheck owed"]
  result: "5643252161241163392 is a known ASAS-SN EB, demoted out of BH-grade clean (2 -> 1); 22 systems are known variables of other types, mostly ROT at P/2, disclosed, no further BH-grade demotion; 8 no ASAS-SN record including sole clean 2009208966914852096. Two possible triples disclosed in body."
reported_to: "not yet"
---

## Evidence
Gaia VCC cuts reject red giants, so SB1 giants with high mass function sit outside the compact-companion catalogue by construction, and below the Jayasinghe DR3 evolved threshold. This lane measured that rejected side in TESS under gates frozen before measurement (attached GATES.md). Ellipsoidal amplitude phase-locked to conjunction tests tidal distortion by the unseen companion; the mass function sets M2_min.

## Measured
| source_id | TIC | P d | f Msun | M2_min | A2 ppm | conj | SED verdict |
|---|---|---|---|---|---|---|---|
| 5867731646316305536 | 210071950 | 29.445 | 1.587 | 4.07 | ~32,300 early TESS / 37,800 Gaia (was 552,068, faulty sectors) | 0.054 | DISC SYSTEM, hot-star simplest (PR #2146) |
| 5643252161241163392 | 56411257 | 43.045 | 1.949 | 3.68 | 118,209 | 0.007 | KNOWN EB (ASAS-SN J082756.98-310842.3); SED INCONCLUSIVE |
| 2009208966914852096 | 318522357 | 43.748 | 1.756 | 3.44 | 76,114 | 0.003 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5833927367482437120 | 79909350 | 49.362 | 0.825 | 3.06 | 35,888 | 0.034 | SB2 SECOND LIGHT DETECTED in GALAH spectrum 2026-12-21 (was probable SB2, PR #2146) |
| 505042597305538944 | 445557487 | 22.42 | 0.726 | 2.74 | 66,918 | 0.018 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 5834384803087158144 | 77392161 | 37.96 | 1.1 | 2.42 | 57,478 | 0.038 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 537833573089452416 | 407424333 | 41.619 | 0.976 | 2.37 | 77,988 | 0.009 | INCONCLUSIVE |
| 2012091405364776576 | 444240916 | 22.854 | 1.101 | 2.32 | 50,884 | 0.005 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 3356997707582630656 | 307129037 | 8.597 | 1.001 | 2.27 | 54,379 | 0.058 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 2175993439058578560 | 316717567 | 30.61 | 0.487 | 2.24 | 61,173 | 0.013 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5939515741176469760 | 235417057 | 12.288 | 0.923 | 2.06 | 59,409 | 0.068 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 281712406800236416 | 321680728 | 30.92 | 0.92 | 2.05 | 41,559 | 0.014 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 5596599333122845440 | 144631173 | 21.579 | 0.788 | 2.02 | 53,150 | 0.096 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 5253045174019339520 | 378413483 | 60.594 | 0.823 | 1.98 | 54,783 | 0.027 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 2010823496662909056 | 319080174 | 28.974 | 0.936 | 1.93 | 58,338 | 0.037 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 4055067366503517952 | 105442084 | 29.493 | 0.366 | 1.85 | 34,026 | 0.005 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5880902940982272768 | 413221826 | 20.119 | 0.704 | 1.69 | 104,837 | 0.063 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5876574468584250112 | 39411493 | 19.318 | 0.618 | 1.67 | 49,678 | 0.048 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5335309942483241088 | 304158706 | 25.173 | 0.656 | 1.64 | 62,493 | 0.034 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 5926029509515346816 | 212651500 | 24.556 | 0.604 | 1.62 | 50,584 | 0.016 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5851262684494603008 | 327748649 | 29.542 | 0.41 | 1.53 | 28,577 | 0.074 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 2061375330473497984 | 12248288 | 14.083 | 0.434 | 1.52 | 57,148 | 0.009 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 3099477756350259840 | 123546246 | 29.115 | 0.394 | 1.48 | 54,474 | 0.027 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5639218534110612352 | 186055149 | 24.783 | 0.518 | 1.47 | 33,765 | 0.014 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 6132401829045472256 | 398982226 | 17.342 | 0.464 | 1.47 | 37,920 | 0.008 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 3155317755733917952 | 264692528 | 20.63 | 0.413 | 1.4 | 41,845 | 0.002 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 4097122341930020224 | 204346184 | 38.227 | 0.315 | 1.35 | 9,988 | 0.012 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5512392891500765184 | 60374011 | 15.108 | 0.381 | 1.29 | 29,156 | 0.04 | INCONCLUSIVE_CONTROL_UNPROVEN |
| 4199385616330509440 | 123000033 | 26.185 | 0.362 | 1.23 | 41,615 | 0.047 | INCONCLUSIVE_JK_OUTSIDE_LOCUS |
| 5909427944741017984 | 380833520 | 7.269 | 0.385 | 1.22 | 28,389 | 0.015 | INCONCLUSIVE |
| 6065622268792453760 | 261214911 | 8.999 | 0.384 | 1.2 | 53,056 | 0.021 | INCONCLUSIVE_CONTROL_UNPROVEN |

All 31: A2>=1.2*A1, at least 60% of sectors conjunction distance <0.12, shuffle A2<0.33*A2, narrow dip <=3*A2. Ranks 41-160 measured under identical frozen gates, no retuning; this batch is the 28 top-80 headline plus the 3 BH-grade (M2_min>=3.0) headline from ranks 81-160, the other 31 headline from ranks 81-160 are left out (existence claim, not completeness). BH-grade M1 sensitivity: sole clean system 2009208966914852096 stays above 3.0 at M1=1 Msun (3.08); known EB 5643252161241163392 would give 3.31 at M1=1 but is demoted out of clean as a known EB with unmeasured companion identity. Gaia confirmation (PR #2146, spot-checked with own Gaia DR4 epoch-photometry fits matching theirs): 30/31 tidal signals confirmed, ratio median 0.76, weakest 5.1 sigma; TIC 79909350 row fetch failed in our spot-check, not-done for that row only. Three systems carry long-period Orbital NSS solutions (5834384803087158144 P1990 d, 5880902940982272768 P1102 d, 4055067366503517952 P40.61 d), possible triples, inner SB1 unchanged. Two E-type neighbours at 12.76/14.83 arcsec with unrelated 0.44/0.50 d periods are disclosed in the lane ledger, not kills. SED test under frozen gates (SED_GATES.md) on all 31: 0 impostor flags, 0 dark-consistent; 5643252161241163392 (now known EB) J-Ks 0.927 in locus, residual -0.162 mag (-1.61 sigma), no GALEX field coverage; 2009208966914852096 J-Ks 1.184 and 5833927367482437120 J-Ks 1.011 outside locus, residuals +0.305/+0.056 mag redward, no GALEX field coverage; new-16 in-locus residuals -0.089 to +0.035 mag, none reaches the -0.25 mag flag depth; disc system 5867731646316305536 J-Ks 0.495 just outside locus, residual +0.146 mag redward, no GALEX coverage; 537833573089452416 GALEX NUV-G 9.16 is low-SNR (e_nuv 0.46) and contaminated, settles nothing; 5909427944741017984 NUV-G 7.46 intermediate.

## Inferred
Each giant is tidally distorted by a companion of at least the stated minimum mass if the ap_xp primary mass holds. No neutron-star or black-hole identity is inferred; a stripped giant with a luminous accretor produces the same ellipsoidal signal.

## Confidence
TESS phase-lock plus shuffle controls and exact canary reproduction support the ellipsoidal measurement. M2_min inherits unreliable ap_xp giant masses. SED colours neither flag nor clear any system; that limit is in the claim.

## Left out
Pool beyond the top-160 TESS cap not measured, and 31 non-BH-grade headline candidates from ranks 81-160 are not in this batch; existence claim, not completeness. Pool A system 6761776097414511488 not-done (eclipsing identity, no QLP fetched). PS1, GALEX MIS, spectra not-done. Live ASAS-SN cone done 2026-12-20 (VizieR II/366, 21 arcsec, attached ledger asassn_recheck_20261220_ledger.csv): 1 known EB, 22 known variables of other types, 8 no record; the earlier local bulk check missed the 5643252161241163392 EB row and is superseded. 2061375330473497984 has an EA neighbour at 3.56 arcsec with period equal to the NSS period; neighbour contamination not yet capability-checked, no class change asserted.

## Open questions
One UV measurement (GALEX MIS, Swift UVOT) or blue spectrum per system flips impostor vs dark-consistent, priority sole clean BH-grade 2009208966914852096; blue spectrum for known EB 5643252161241163392 tests companion identity, not novelty; blue spectrum (He) for disc system 5867731646316305536; one opposite-quadrature spectrum (predicted RV1 ~-97, RV2 ~-25 km/s under the ratio implied by epoch1) or full SB2 orbit fit for 5833927367482437120 to test whether the luminous secondary is the 49.362 d companion or a third body. Secondary lines in high-resolution spectra would kill; their absence with vsini/abundances would strengthen.

## Reproduce
Attached reproduce.py checks the ledger (31 rows, M2_min range, SED verdict counts, top system). Raw sector measurements and fetch scripts are in the Project VULTUR lane record; archive routes are named in data_inputs.

## Corrections
2026-12-18, after carpati360 follow-up PR #2146 (merged 2026-12-17), independently verified from own per-sector ledger and Gaia DR4 epoch photometry: (1) 5867731646316305536 A2 552,068 ppm withdrawn as a physical amplitude; QLP sectors 99-102 are magnified 21-29x, early sectors give 29.6/34.9 ppt, Gaia G 37.8+-1.0 ppt, about 3.7 percent not 55 percent; reclassified disc system, companion about 5 Msun (PR #2146), hot star hidden by disc simplest, BH not excluded. (2) 5833927367482437120 demoted probable SB2, unproven. (3) Clean BH-grade count 4 -> 2. (4) Strengthening: 30/31 tidal signals Gaia-G confirmed (PR #2146). Candidates only throughout; no confirmed NS/BH claim was made or is made now.

2026-12-20 correction: Gaia 5643252161241163392 is a known eclipsing binary (ASAS-SN J082756.98-310842.3, VizieR II/366 recno 508632, Type EB, P = 43.036 d vs NSS 43.045 d, separation 1.04 arcsec, Gaia DR3 and TIC identifiers exact, second read reproduced), not a catalogue-empty system; our earlier ASAS-SN bulk-file check missed the catalogue row. BH-grade-clean count for this batch is therefore 1 (2009208966914852096, no ASAS-SN record in a 21 arcsec cone), not 2. A positional ASAS-SN recheck of all 31 systems finds 1 known EB, 22 known variables of other types (mostly rotational, period at half the orbital period), and 8 with no ASAS-SN record; attached ledger asassn_recheck_20261220_ledger.csv (31 rows). Companion identity for 5643252161241163392 remains unmeasured and a luminous companion is not excluded; candidates are not confirmed compact objects.

2026-12-21 update: 5833927367482437120 second-star light detected in archival GALAH DR4 single-epoch spectrum 190614003101387 at RV -62 km/s, flux fraction f=0.26 +-0.03 sys, template-dependent, for a cool 4595 K template (delta-chi2 5698 error-rescaled), confirmed by an independent CCF peak at -62 km/s (r=0.433, prominence 0.322, 4/4 CCDs; controls in claim above). The peak is 6 km/s outside the frozen window [-100,-68] km/s, so SB2-PROVEN is not claimed; whether the luminous secondary is the 49.362 d companion or a third body / blend remains open (implied M1/M2=0.336, M2/M1=2.98; see claim), and a dark-only reading needs a triple-system argument. Headline BH-grade clean count unchanged at 1 (2009208966914852096). Candidates only.

## XP hot-light screen update 2026-12-19

Gaia XP composite hot-light screen (control-median primary plus blackbody 8000-20000 K, 336-700 nm, gates frozen pre-measurement, canaries reproduced exactly: disc 5867731646316305536 a=0.090 FLAG, canary 5262470153293287040 a=0.070 FLAG, BH-grade pair a=0.020/0.020 no-flag) now covers 29 of 31 systems; 3099477756350259840 and 3155317755733917952 have no XP spectrum, not-done, absence is not dark evidence. Four new FLAGs among 26 newly measured: 2010823496662909056 a=0.050, 505042597305538944 a=0.040, 4199385616330509440 a=0.035, 5851262684494603008 a=0.030, none at canary strength. Kill-test then held all four unresolved, none quotable as hot light and none cleanly explained away: neighbour and matching-offset kills pass for 2010823496662909056 and 505042597305538944 but excess shape is slope-like (flat low-temperature profiles, like the BH pair, unlike the disc system); 4199385616330509440 and 5851262684494603008 clear only under a colour-blind neighbour ceiling their neighbour colours contradict, so in substance also unresolved. Discordant 4097122341930020224 (prior 2-band FLAG, composite no-flag) stays discordant. No system is demoted or struck on this screen; FLAGs are unresolved impostor-consistent excesses pending one blue spectrum each. Earlier 2-band XP screen (29/31, 3 FLAG, 0 dark-consistent, canary gate failed so absences not-done) is consistent in direction only. Injection audit downgrade: the composite bound for the BH-grade pair is NOT-DONE, not a clean upper limit; target-noise-matched differential injection gives null false-flag 5.4% against a 5% cap and 71.5% detection at a=0.05/8000 K against an 80% gate, honest 95% upper limit about 0.065 to over 0.07, not 0.030. Support only against canary-strength hot light (a about 0.07). Cool, faint or disc-hidden companions escape; XP starts at 336 nm. BH-grade pair wording superseded by the 2026-12-20 correction above (5643252161241163392 known EB, sole clean 2009208966914852096); XP measurements unchanged, candidates only, flip one blue/UV spectrum for the sole clean system. Ledgers attached: xp_composite_31_ledger.csv, xp_flagvet_ledger.csv.
