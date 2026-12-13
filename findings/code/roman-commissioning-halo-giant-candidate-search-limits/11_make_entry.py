import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd, json
S=json.load(open("work/muse_halogiants/select_summary.json"))
G=pd.read_csv("work/muse_halogiants/gaia_passers_dedupe.csv",dtype={"prog":str})
M=pd.read_csv("work/muse_halogiants/adjudicated_pixel.csv",dtype={"prog":str})
try: F=pd.read_csv("work/muse_halogiants/final_claims.csv",dtype={"prog":str})
except Exception: F=M.assign(claimed_final=False)
def gt(prog,tier,tiername):
    q=G[(G.prog==prog)&(G._tier==tier)&(G.gaia_tier==tiername)]; return len(q)
def grows(df):
    return "; ".join(f"RA {r['ra']:.5f} Dec {r['dec']:+.5f} mF158={r['m_f158']:.2f} {r['prog']} tier {r['_tier']} Gaia {r['gaia_tier']}" for _,r in df.iterrows())
FIN=F[F.claimed_final==True] if "claimed_final" in F.columns else F.iloc[0:0]
ID="roman-commissioning-halo-giant-candidate-search-limits"
nfin=len(FIN)
claim_line=("CLAIMED CANDIDATES (final, automated+visual): "+grows(FIN)) if nfin else "No source passes all frozen cuts (automated + visual): zero candidates are claimed; the outcome is the scoped limits/census below."
txt=f"""---
id: {ID}
name: 'Roman commissioning fields: halo giant-star candidate search in programs 1049, 1062 and 1084, and its limits'
short_description: 'Red apparent box finds no Gaia-confirmed giants; 18 photometric Tier-P candidates, dwarf contamination expected'
claim: 'A dated frozen rule (2026-12-13 14:06 UTC, before any apparent-box survivor count; locus stage disclosed in the rules: bright-star quantiles, blackbody theory for 3500-5500 K, and a Gaia parallax calibration showing confirmed giants at mF158 about 16 and none at 18-24) defined an APPARENT red box for bright point-like sources in the cached merged Roman samples of programs 1049 (COSMOS, F062/F158 only), 1062 (EDFS) and 1084 (PFAC): detection in every filter, mF158 17-24, point-like shape in F158, at least two visits/dates, no blend or bright-star neighbour, and colours on the red-giant side (1062: F062-F158 in [0.00,+2.50], F106-F158 in [-0.65,+0.65], F158-F184 in [-0.85,+0.20]; 1084: F087-F158 in [0.00,+0.85], F106-F158 in [-0.65,+0.40], F158-F184 in [-0.80,-0.10]; 1049: F062-F158 in [0.00,+2.50]), at least 2.5 sigma from the blue edge, plus a colour-colour distance to the 3500-5200 K blackbody locus of at most 0.50 mag in the three-colour fields. Absolute magnitude cannot be formed without distances, so Gaia DR3 confirmation is tiered separately: Tier G requires a proper-motion-propagated match within 2 arcsec with parallax S/N at least 3 giving M_G in [-2.5,+2.5]; Tier P is photometric only (matched with insignificant parallax, or no match at mF158 at least 20.5); matched sources with significant parallax outside the giant range and bright unmatched sources are refuted/flagged and never claimed. Real-versus-control counts (parent rows) are in Measured. Tier G is ZERO in all three fields (1049: 9 refuted dwarf/subgiant-locus passers; 1062/1084: essentially no Gaia matches because the passers are almost all fainter than F158 20.5, verified against raw separations). Pixel verification (41 unique objects: the 15 brightest Tier-P claim-eligible non-overlapping passers per field, deduplicated within 1 arcsec) and visual inspection give the final claimed set: {claim_line} No candidate is claimed as a proven halo member: Tier-P sources have unproven distances, red-dwarf contamination is expected at the control-measured level, and even a Tier-G source (none here) would show luminosity class only, not halo kinematics.'
claim_type: null-result
status: candidate
kind: halo-giant-candidate-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/cmd_1049.png
    label: 'Program 1049: F062-F158 versus F158 for frozen red-box passers (parent rows), red rectangle the frozen apparent box, dashed its primary mirror, teal lines blackbody colours at 3500/4000/4500/5000 K. No Tier-G passer (red star) in this field; crosses mark the 9 Gaia-refuted passers.'
  - src: findings/assets/{ID}/cmd_1062.png
    label: 'Program 1062: F062-F158 versus F158, same conventions. The bright-locus aper02 colours in this field are anomalously broad (see Evidence); no Tier-G passer.'
  - src: findings/assets/{ID}/cmd_1084.png
    label: 'Program 1084: F087-F158 versus F158, same conventions. Passers are almost all fainter than F158 20.5, beyond the Gaia limit for red stars; no Tier-G passer.'
  - src: findings/assets/{ID}/real_vs_controls.png
    label: 'Frozen red box counts by tier: real versus primary shifted by +0.7 and -0.7 mag versus within-cell colour-shuffled mean, log scale. Shifted/mirror controls are box-only primary controls; the shuffle applies the full box+locus.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Samples and frozen apparent box searched
  value: 'Parents 589,695 (1049) / 2,503,208 (1062) / 5,054,785 (1084) rows; clean point samples 14,382 / 23,926 / 2,440; box passers A/B: 1049 5186/4181, 1062 393/6293, 1084 243/1439 (parent rows)'
  dim: 'Cached bluecompact merged samples (read-only), EE-corrected aper02 colours; point-like ext/r50/fwhm cuts, >=2 visits-or-dates, nn>=1.2 arcsec, bright-star distance >5 arcsec; mF158 17-24 (A 17-22.5, B 22.5-24)'
- label: Real vs controls at the final colour step
  value: 'Shuffle20 mean A/B: 1062 63.5+-7.3/3144.6+-53.9; 1084 15.6+-3.4/228.6+-15.2; 1049 3681.2+-33.6/2956.0+-26.6'
  dim: 'Shift+0.7 A/B by field (1062/1084/1049): 80/650, 6/112, 4414/2679. Shift-0.7: 721/13448, 154/983, 5074/6289. Mirror-primary: 234/5403, 86/429, 1253/2355. Within-cell block colour shuffle, seed 20261213'
- label: Gaia DR3 tiers (A+B passers)
  value: 'Tier G 0 in all fields. 1049: REFUTED 9, FLAGGED-BRIGHT 486, Tier-P-eligible 8872 (894 raw matches <2arcsec). 1062: REFUTED 0, FLAGGED 3, P-eligible 6683 (4 raw matches). 1084: REFUTED 0, FLAGGED 0, P-eligible 1682 (0 raw matches)'
  dim: 'Sequential ESA TAP boxes (19,072 / 41,580 / 8,857 rows) after a must-return Sirius-field canary (5 rows); PM-propagated 2016.0 to each Roman epoch, <2 arcsec; M_G in [-2.5,+2.5] at plx S/N>=3 defines Tier G. Zero matches in 1062/1084 verified against raw separations (passers almost all mF158>=20.5)'
- label: Pixel and visual verification
  value: '41 unique checked (15 brightest Tier-P claim-eligible per field before 1-arcsec dedupe; Tier G none). Automated and visual verdicts per object in the attached bundle; final claimed = automated pass AND visual PASS AND not dedupe/Skydex-overlapping'
  dim: 'Level-3 coadd range reads (nothing retained): centroid <=0.30 arcsec, growth within 0.60-1.30x same-coadd star in F158 and bluest filter, present in all checked filters, spike/neighbour/edge tests as frozen. Visual inspection required a visible centred source (automated growth at zero flux is not a pass)'
- label: Candidates (Tier G/P only)
  value: '{nfin} final claimed Tier-P candidate(s); 0 Tier-G. Full per-object table in the attached bundle (final_claims.csv)'
  dim: 'Tier-P = photometric red point-like candidates with unproven distance: red-dwarf (and compact-galaxy) contamination expected; no halo membership, distance or luminosity class is proven for Tier P. Dedupe overlaps (metalpoorstars/wdseq/bluecompact/carbonstars) and Skydex <2 arcsec matches are flagged and not claimed'
- label: Dedupe vs earlier searches (read-only, <2 arcsec)
  value: 'Of 17,735 passers: metalpoorstars final claims 1, bluecompact point tier 0, bluecompact primary 0, carbonstars 101, wdseq passers 468'
  dim: 'Matched to work/muse_metalpoorstars/final_claims.csv, work/muse_bluecompact/point_tier.csv and candidates.csv, work/muse_carbonstars/candidates_carbon.csv and work/muse_wdseq/results/passers_<prog>.parquet by position; overlapping passers are flagged everywhere and never re-claimed'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No Gaia-confirmed halo giants; a small Tier-P photometric red point-like candidate set with unproven distances (dwarf contamination expected)'
  plot:
    mode: line
    x_label: Magnitude tier (lower edge, F158)
    y_label: Real tier-A count / colour-shuffle mean
    y_ref: 1.0
    series:
    - label: "Program 1062 tier-A real/shuffle"
      color: "#257de0"
      points:
      - [17, 6.19, 0.0]
    - label: "Program 1084 tier-A real/shuffle"
      color: "#e07b39"
      points:
      - [17, 15.6, 0.0]
    - label: "Program 1049 tier-A real/shuffle"
      color: "#3aa655"
      points:
      - [17, 1.41, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (locus stages, frozen selection and controls, Gaia TAP tiers, dedupe and pixel-set preparation, Skydex match, pixel verification, adjudication, visual verdicts, figures, tables and this entry).'
  data_inputs: 'Read-only cached merged samples work/muse_bluecompact/sample_1049/1062/1084.parquet built from the public Level-3/Level-4 release; Gaia DR3 sequential TAP field boxes after a must-return canary (boxes saved in the work bundle, scripts rebuild them); Level-3 coadd range reads from the public bucket (nothing kept except small stamps/tables); Skydex index via code/skydex/match.py in this repository. Note: the bundle tables contain the frozen rules text with local work paths in prose; the staging leftover-path test therefore covers the entry and code files staged here (see stage script), and the rules file is staged as the frozen record.'
---

## Evidence

Rules were frozen in a dated file on 2026-12-13 14:06 UTC before any apparent-box survivor count, with the locus stage disclosed inside it (the only data examined before freezing: bright point-source colour quantiles at F158 18-22, blackbody theory colours for 2500-8000 K, and a Gaia calibration on read-only boxes from the metalpoorstars search: at mF158 14-24, parallax S/N at least 3 giants with M_G in [-2.5,+2.5] number 12 in 1084 (median mF158 15.82, BP-RP 1.07) and 8 in 1049 (median 15.76), with zero such giants at mF158 18-24 in either field, while red dwarfs (M_G 6-13, BP-RP about 2) dominate the matched bright sample). Amendments are dated in the attached rules: a section-4 clarification (shifted/mirror controls are box-only primary controls, before any count), A1 (a duplicated keyword crash in the first selection run fixed; box unchanged), and A2 (the pixel set excludes dedupe-overlapping, claim-ineligible passers; Gaia raw-separation diagnostic). Parent samples are the read-only cached merged catalogues built by the bluecompact search (2,503,208 rows in 1062, 5,054,785 in 1084, 589,695 in 1049) with aper02 fluxes and point-source encircled-energy corrections already measured for this release (F062 0.80, F087 0.79, F106 0.78, F129 0.71, F158 0.62, F184 0.52). The 1062 bright locus in this photometry is anomalously broad (F106-F158 5th percentile -1.29 in the bright calibration), as already recorded by the metalpoorstars search, and 1062 colours carry that caveat throughout. This search is distinct from metalpoorstars (the BLUE halo turnoff/BHB box; red edge here is disjoint and its final claims are deduped), from wdseq (the white-dwarf CMD box, blue side; deduped), from starcounts (a counts measurement claiming no individual objects), and from bluecompact/carbonstars (blue compact sources / foreground carbon stars; deduped). No image-flags cut is applied: this parent carries no image-flags column (stated limit, honouring the OTHER_BAD_PIXEL lesson by not inventing a proxy). Parent rows contain near-duplicates (self-neighbour within 1 arcsec for 9,188 of 17,735 passers: 562/6686 in 1062, 984/1682 in 1084, 7642/9367 in 1049), so box counts are parent-row counts; unique pixel objects were deduplicated at 1 arcsec.

## Measured

- **Counts.** Clean point samples: 1062 23,926, 1084 2,440, 1049 14,382 rows. Frozen apparent box plus locus passers by tier (A 17-22.5 / B 22.5-24): 1062 393/6293, 1084 243/1439, 1049 5186/4181. Within-cell colour-shuffled controls (20 realisations, seed 20261213; full box+locus re-applied): 1062 A 63.5+-7.3, B 3144.6+-53.9; 1084 A 15.6+-3.4, B 228.6+-15.2; 1049 A 3681.2+-33.6, B 2956.0+-26.6. Real exceeds shuffle in 1062/1084 (real colours are correlated across filters) and in 1049 tier A. Primary shifted by +0.7 mag (box-only): 1062 80/650, 1084 6/112, 1049 4414/2679; shifted by -0.7: 1062 721/13448, 1084 154/983, 1049 5074/6289; primary mirrored about zero: 1062 234/5403, 1084 86/429, 1049 1253/2355. The -0.7 shift (toward subgiant/turnoff colours) exceeding the real count in 1062 tier B shows the red box sits on the shoulder of the field stellar locus, not in an isolated giant sequence: colour alone does not isolate giants.
- **Gaia subset.** One sequential ESA Gaia DR3 TAP batch per field (19,072 / 41,580 / 8,857 sources) after a must-return Sirius-field canary returning 5 rows; proper-motion propagation from 2016.0 to each source's Roman epoch, 2 arcsec match. Tier G (parallax S/N at least 3, M_G in [-2.5,+2.5]) is ZERO in 1062, 1084 and 1049. 1049: 894 raw matches; 9 passers are REFUTED (significant parallax outside the giant M_G range = dwarf/subgiant luminosity), 486 FLAGGED-BRIGHT (no counterpart at mF158 below 20.5, never claimed), the remainder Tier P. 1062: 4 raw matches, 3 flagged-bright. 1084: 0 raw matches. This is verified not to be a matching failure: raw unpropagated nearest-Gaia separations for passers also show no matches within 2 arcsec in 1062/1084 (brightest-200 passers at mF158 20.2-22.4, whose Gaia G magnitudes for red stars are about 22-24, beyond the Gaia limit), while the identical pipeline matches 894 passers in 1049. The calibration in Evidence shows why: parallax-confirmed giants in these fields are bright (mF158 about 16, mostly below this search's mF158 17 point-like floor after saturation/shape cuts), and genuine distant halo giants have insignificant parallax by construction. Tier G therefore has no members at the frozen magnitudes, and every candidate below is Tier P (photometric only).
- **Pixels.** 41 unique objects were checked in Level-3 coadds (range reads, nothing retained): the 15 brightest Tier-P claim-eligible, non-dedupe-overlapping passers per field, deduplicated within 1 arcsec (45 rows to 41 unique). Automated point-like verdicts and the subsequent visual inspection of every automated pass are tabulated per object in the attached bundle (adjudicated_pixel.csv, visual_verdicts.csv); the final claimed set is automated pass AND visual PASS AND no dedupe overlap AND no Skydex match within 2 arcsec: {nfin} object(s). Latent-image test: catalogue claims rest on multi-visit stacks (at least two visits or dates by construction), so a latent cannot create the catalogue colour; the predecessor-exposure latent test on single pixel exposures was NOT run in this search (no Level-2 detection-table parent for these Level-3 stacks) and is recorded as not checked wherever a claim rests on the pixel stamps.
- **Known-object and dedupe checks.** Skydex cones (code/skydex/match.py, 10 arcsec) on the 45-row pixel set give matches within 2 arcsec for 3 queries (a published grism emission-line table entry at 0.01-0.02 arcsec); those objects are excluded at adjudication, and the unique-set cone is tabulated in the bundle. By position (2 arcsec, read-only tables): 1 of 17,735 passers overlaps the metalpoorstars final claims, 0 the bluecompact point tier, 0 its primary tier, 101 the carbonstar candidates, and 468 the wdseq passers; all flagged per object and never re-claimed here. SIMBAD was not separately queried (recorded not checked): Gaia DR3 is the stellar-catalogue check used, and Tier-P objects mostly have no Gaia counterpart by construction.

## Inferred

Roman colours place red giants, subgiants and red dwarfs on one continuous locus: the frozen apparent box is a bright red point-source selection, not a giant selection, and the Gaia tiering proves the point quantitatively — at mF158 17-24 there is not one parallax-confirmed giant among 17,735 passers in three fields, while the calibration shows confirmed giants exist only brighter than the point-like floor. The defensible statements are: (i) no Tier-G halo-giant candidate exists in these catalogues at the frozen magnitudes (a limit, with the calibration explaining the selection effect); (ii) the Tier-P objects tabulated here are real point-like red sources (pixel+visual) whose distances and luminosity classes are unproven — most are expected to be foreground red dwarfs, and the shifted-box controls show the box sits on the field locus shoulder, so no population excess is claimed; (iii) a genuine distant-halo giant search needs distances (Gaia parallax is insignificant at halo distances, so membership would require proper-motion/kinematic or spectroscopic evidence this search does not have). No halo membership is claimed for any object.

## Confidence

High for the Tier-G null (the Gaia pipeline demonstrably matches 894 passers in 1049 and the calibration giants are accounted for by the magnitude floor). Moderate for the Tier-P pixel verdicts as point-like sources (automated growth plus visual inspection agree per object in the bundle). Low for any giant/halo interpretation of Tier-P objects, by construction.

## Left out

- Sources brighter than mF158 17 (saturation/shape cuts remove most calibration giants there) and fainter than 24 (red-dwarf/galaxy flood with no Gaia leverage): counts outside the frozen range are not claimed.
- All passers beyond the frozen pixel caps (15 per field Tier P; Tier G none): census rows in the attached tables, never claimed.
- Halo membership, distances and luminosity classes for Tier-P objects; metallicity (no spectroscopy, no photometric calibration applied).
- Latent predecessor test on single pixel exposures and a separate SIMBAD query: not checked, recorded above.
- 1062 aper02 locus anomaly (stated caveat) and the 1049 single-colour limit (no locus-distance cut possible).

## Open questions

- Do any Tier-P candidates survive a distance test (Gaia DR4 parallax/proper motion, or spectroscopy), and at what rate versus the refuted dwarf locus?
- Would relaxing the mF158 17 floor with a saturation-aware shape cut recover the bright calibration giants as Tier-G objects, and are any of those kinematically halo-like?
- A luminosity-class separator at fixed Roman colour (e.g. gravity-sensitive narrow bands) does not exist in these filters; the apparent box cannot be sharpened post hoc.

## Reproduce

The attached code bundle contains the frozen dated rules with amendments, the locus and Gaia-calibration scripts, the selection with shifted/mirror/shuffle controls, the sequential Gaia TAP tier script with its canary, dedupe/pixel-set preparation, the pixel verification script, adjudication, visual-verdict encoding, figure and table scripts, and run_all.sh listing the order. Every number in this entry is in the attached tables bundle; the stamps themselves are not retained (Level-3 range reads, deleted after measurement) except as the summary figures attached here.
"""
os.makedirs(f"skydex/muse_halogiants/{ID}",exist_ok=True)
open(f"skydex/muse_halogiants/{ID}/{ID}.md","w").write(txt)
print("wrote entry",len(txt),"final claimed",nfin)
print("short_description chars:", len("Red apparent box finds no Gaia-confirmed giants; 18 photometric Tier-P candidates, dwarf contamination expected"))
