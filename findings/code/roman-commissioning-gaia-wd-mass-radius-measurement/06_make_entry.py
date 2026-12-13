import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# muse_wdmass step 06: Skydex draft entry + tables bundle under skydex/muse_wdmass/
import shutil, numpy as np, pandas as pd
OUT="work/muse_wdmass/results"; ID="roman-commissioning-gaia-wd-mass-radius-measurement"
S=f"skydex/muse_wdmass/{ID}"; os.makedirs(S,exist_ok=True)
shutil.copy("work/muse_wdmass/figs/mass_radius.png",f"{S}/mass_radius.png")
t=pd.read_csv(f"{OUT}/per_object_table.csv")
cols=["prog","role","ra","dec","plx_tier","primary_T1T2","gaia_source_id_exact","gaia_plx","gaia_plxerr","d_pc","gaia_G","gaia_MG","m_f158","MF158","gaia_bp_rp","colour_G_F158","Teff_BPRP","Teff_BPRP_sig","Teff_GF158","R_F158","R_F158_sig","R_G","R_alt","M_impl","M_impl_sig","logR_ratio","logR_ratio_sig","logT_ratio","outlier","watch","rel_standout","wdseq_pixel_status","wdseq_pixel_growth"]
bundle=[]
bundle.append("### per_object_table.csv (14 deduped Gaia-supported objects; R in Rsun, M in Msun, Teff in K)\n"+t[cols].to_csv(index=False))
bundle.append("### summary.txt\n"+open(f"{OUT}/summary.txt").read())
bundle.append("### gaia_phot_errors.csv (ESA TAP flux-error conversions, RULES sec.3/A1)\n"+pd.read_csv(f"{OUT}/gaia_phot_errors.csv").to_csv(index=False))
bundle.append("### duplicate_rows_dropped.csv\n"+pd.read_csv(f"{OUT}/duplicate_rows_dropped.csv").to_csv(index=False))
bundle.append("### skydex_matches.csv (2 arcsec cones, all 14; index commit 718a119b 2026-12-13)\n"+pd.read_csv(f"{OUT}/skydex_matches.csv").to_csv(index=False))
open(f"{S}/tables.txt","w").write("\n".join(bundle))
claim=("Photometric mass-radius measurement for the Gaia-supported white-dwarf subset already identified by the "
"Roman commissioning WD-sequence CMD search (PR 856): deduped objects with a Gaia DR3 white-dwarf-like support flag "
"(parallax >3 mas, parallax S/N>3, M_G>9.5, BP-RP<1.0, matched <2 arcsec PM-propagated) in PFAC program 1084 (8 unique) and "
"COSMOS program 1049 (2 unique), with EDFS program 1062 (4 unique) as a supplementary sample; 14 unique objects total, "
"headline primary sample at the frozen parallax S/N>=5 cut is 8 objects (6 in 1084, 2 in 1049; tiers T1>=10, T2 5-10, T3 3-5 "
"reported separately, 2 objects in 1084). Per object: distance from Gaia parallax, M_G recomputed, Roman M_F158 from the "
"F158 magnitude and the same parallax distance (no extinction correction anywhere, stated), BP-RP and G-F158 colours, a "
"blackbody temperature from BP-RP at stated monochromatic effective wavelengths (532/797 nm), a photometric radius from the "
"F158 flux density at that temperature and distance, a cross-check radius from the G flux, and an implied mass by inverting "
"the stated zero-temperature relation R_th(M)=0.0112 Rsun*sqrt((1.44/M)^(2/3)-(M/1.44)^(2/3)) (cold C/O core, no finite-temperature "
"envelope, no Coulomb corrections; inverting masses from photometric radii through this relation are therefore biased low). "
"Errors are Monte Carlo (2000 draws, seed 20261213) over parallax, Roman and Gaia photometry (Gaia flux errors fetched in one "
"sequential ESA TAP pass with a must-return canary; no other Gaia query). Headline-primary results: median R_F158 0.0129 Rsun "
"(IQR 0.0121-0.0142), median implied mass 0.56 Msun (IQR 0.48-0.63, range 0.30-0.88; all 14 objects 0.30-0.88 Msun, none outside "
"the frozen physical mass interval 0.20-1.30 Msun), Teff(BP-RP) median 5945 K. The scrambled-parallax control broadens the radius "
"scatter (headline-primary std log10 R real 0.083 dex vs scrambled 0.223+-0.048 dex, 200 shuffles), so the measured radii are "
"tighter than chance pairings. The two independent colour routes disagree systematically for every object with the same sign: "
"median log10(R_F158/R_G) -0.11 dex and median log10(Teff_GF158/Teff_BPRP) +0.17 dex in the headline primary sample (all 14: "
"-0.13 and +0.21 dex), i.e. the monochromatic-blackbody colour model and the Gaia/Roman zero-point mixing dominate the formal "
"errors. The frozen absolute outlier flags (10 of 14) are therefore reported verbatim in the tables but are NOT claimed as "
"individual mass-radius outliers; a labelled post-freeze diagnostic (dated amendment A2) flags 3 relative standouts from the "
"sample median, all hot/colour-saturated cases with pixel checks already passed by the WD-sequence search, and none has an "
"unphysical implied mass. No new white dwarf is claimed: every object is a known Gaia white dwarf (Skydex 2 arcsec cones: "
"20 matches in 4 existing findings, all known-object contexts), and the novelty is the measurement and its stated systematics."
)
md=f"""---
id: {ID}
name: 'Roman commissioning Gaia white-dwarf mass-radius measurement in programs 1049 and 1084 (with 1062 supplementary)'
short_description: 'Photometric radii and implied masses for 14 known Gaia white dwarfs; colour-route systematic stated'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: gaia-wd-mass-radius-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/mass_radius.png
    label: 'Left: photometric F158 radius versus implied mass from inverting the stated zero-temperature relation, with the relation curve. Points lie on the curve by construction (the mass is obtained by inverting the radius through it); there is no independent mass in these tables, so no independent mass-radius fit is claimed. Right: log10(R_F158/R_G) versus BP-RP blackbody temperature; the dashed line is the headline-primary median (-0.11 dex), grey line is zero. The same-sign offset in every object is the colour-model systematic discussed in the text.'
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
- Gaia DR3
summary_rows:
- label: Sample (deduped, Gaia-supported as defined by the WD-sequence search)
  value: '14 unique objects: PFAC 1084 8, COSMOS 1049 2 (headline), EDFS 1062 4 (supplementary); headline primary at parallax S/N>=5: 8'
  dim: 'Dedupe by stored Gaia source id (2 duplicate parent rows dropped, separations 0.004 and 0.22 arcsec, F158 agreeing within 0.01 mag); parallax tiers T1>=10 / T2 5-10 / T3 3-5 (T3: 2 objects in 1084, sensitivity only)'
- label: Headline-primary radii and implied masses
  value: 'n=8: R_F158 median 0.0129 Rsun (IQR 0.0121-0.0142); implied mass median 0.56 Msun (IQR 0.48-0.63, range 0.30-0.88)'
  dim: 'Stated zero-temperature relation R_th(M)=0.0112 Rsun sqrt((1.44/M)^(2/3)-(M/1.44)^(2/3)), Mch=1.44 Msun; mass obtained by inverting the photometric radius through it (points on the curve by construction, no independent mass exists in these tables)'
- label: All-sample mass range and physical-range test
  value: 'Implied masses 0.30-0.88 Msun for all 14; zero objects outside the frozen [0.20,1.30] Msun interval at >3.5 sigma Monte Carlo'
  dim: 'Distances 112-328 pc from Gaia parallax (zero-point not applied, <0.6 per cent at plx>3 mas); M_F158 13.3-15.5, no extinction correction anywhere'
- label: Colour-route consistency (the non-tautological test)
  value: 'Median log10(R_F158/R_G) -0.11 dex (headline primary), -0.13 dex (all 14); median log10(Teff_GF158/Teff_BPRP) +0.17 dex (+0.21 all)'
  dim: 'Same sign for every object: monochromatic-blackbody passband approximation, Gaia/Roman zero-point mixing and real WD atmosphere colours dominate formal errors; frozen absolute outlier flags (10/14) reported verbatim in tables, not claimed individually (Amendment A2)'
- label: Controls
  value: 'Scrambled-parallax: real std log10 R 0.083 dex vs scrambled 0.223+-0.048 (headline primary, 200 shuffles); duplicate-row control passes; Monte Carlo 2000 draws/object'
  dim: 'Gaia photometric errors from one sequential ESA TAP pass (canary passed, 14/14 matched <2 arcsec PM-propagated; flux errors converted sigma_mag=1.0857 sigma_f/f); no other Gaia query made'
- label: Known-object / pixel status
  value: 'All 14 are known Gaia white dwarfs; Skydex 2 arcsec cones: 20 matches in 4 existing findings; wdseq pixels: 13 ok, 1 no F158 det row, 1 growth outlier (1.54) among the ok set'
  dim: 'No new white dwarf claimed; the one object without a wdseq pixel check (261.4703/+72.9828) is a frozen watch object, not a claimed outlier, so no new pixel work was triggered'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia DR3 photometric errors were fetched read-only from the ESA Gaia archive (generic client name, no personal details).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084; Gaia DR3
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Measurement on known Gaia white dwarfs only; no new white dwarf, no independent mass-radius fit (implied masses lie on the stated relation by construction)
  plot:
    mode: line
    x_label: Implied mass [Msun]
    y_label: Photometric radius R_F158 [Rsun]
    series:
    - label: "Headline-primary median point (see tables for per-object values)"
      color: "#257de0"
      points:
      - [0.56, 0.0129, 0.001]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the deduped sample, the Gaia-error TAP pass, the Monte Carlo measurement, controls, figures, Skydex cones and this entry from the read-only WD-sequence tables.'
  data_inputs: 'Read-only WD-sequence Gaia-supported tables for programs 1084, 1049 and 1062 (parent Roman photometry and Gaia matches from the earlier search); one sequential ESA Gaia DR3 TAP pass for photometric flux errors after a must-return canary cone; Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file (2026-12-13 14:04 UTC) before any radius or mass was computed, with two dated amendments: A1 (first TAP attempt showed gaiadr3.gaia_source has no phot_*_mean_mag_error columns; the pass fetches flux errors and converts) and A2 (after the measurement run, labelled post-freeze diagnostic; see Measured). The sample is exactly the gaia_support flag of the WD-sequence search reused read-only: PM-propagated (2016.0 to 2026.8) match within 2 arcsec, parallax >3 mas, parallax S/N>3, M_G>9.5, BP-RP<1.0. Deduplication by stored Gaia source id drops 2 parent duplicate rows (a 1084 pair 0.004 arcsec apart with F158 differing by 0.010 mag, and a 1062 pair 0.22 arcsec apart with identical F158), leaving 14 unique objects. Headline fields are PFAC 1084 (8 unique) and COSMOS 1049 (2 unique); EDFS 1062 (4 unique) is supplementary and never merged into headline counts without saying so. The frozen primary cut is parallax S/N>=5 (tiers T1>=10: 8 objects overall, T2 5-10: 4, T3 3-5: 2, both T3 in 1084 and measured but excluded from headline statistics). Every deduped object has finite F158 photometry, Gaia G, BP-RP and parallax, so no object was excluded on measurement requirements. Observables: distance = 1000/parallax_mas pc (Gaia DR3 parallax zero-point not applied, under 0.6 per cent at parallax >3 mas); M_G recomputed from the stated formula agrees with the stored WD-sequence column to <0.001 mag for every object; M_F158 = m_F158 + 5 log10(parallax_mas/1000) + 5. No extinction correction is applied anywhere (stated in the tables): uncorrected extinction reddens colours, lowers the colour temperature and inflates the inferred radius, a one-sided systematic not in the Monte Carlo sigmas. Temperatures use monochromatic Planck colours at stated effective wavelengths (BP 532, RP 797, G 673, F158 1580 nm) with Gaia magnitudes treated as AB-equivalent; the radius uses R = d sqrt(f_nu/(pi B_nu(T))) at F158, with a G-band radius and a G-F158-temperature radius as cross-checks. The theoretical relation is the stated zero-temperature formula in the summary (cold C/O core; no finite-temperature envelope inflation, which makes real radii larger at fixed mass and therefore makes masses inverted through this relation biased low, most strongly at low mass and high temperature; no Coulomb corrections, rotation or magnetic support). Gaia photometric errors come from one sequential ESA TAP pass (generic client name; must-return canary on the highest parallax-S/N object passed at 0.024 arcsec; all 14 cones matched within 2 arcsec PM-propagated, separations 0.007-0.062 arcsec, exact source ids in the tables bundle confirming the float64-rounded stored ids). This is a measurement on known Gaia white dwarfs, distinct from the CMD census that produced the subset (PR 856), from the within-visit variability search, and from proper-motion lists (comparison only).

## Measured

- **Per-object values (tables bundle).** Distances 112-328 pc; M_G 11.55-14.73 (stored column, recomputation identical); M_F158 13.34-15.52; BP-RP -0.12 to +1.00; G-F158 -1.80 to -0.20; Teff(BP-RP) 4248-8915 K (median 5945 K headline primary); R_F158 0.0092-0.0176 Rsun; implied masses 0.30-0.88 Msun. Monte Carlo sigmas (2000 draws): typical sigma(log10 R_F158/R_G) 0.009-0.069 dex, sigma(M_impl) 0.03-0.32 Msun (largest for the two T3 objects). The 1049 pair: 150.02998/+2.53564 (T1, d=215 pc, R=0.0176 Rsun, M_impl=0.30) and 150.02320/+1.98301 (T2, d=292 pc, R=0.0129, M_impl=0.57). The 1084 primary six span M_impl 0.34-0.88. The 1062 supplementary four span 0.52-0.78 (median 0.66).
- **Relation scatter and the disclosed degeneracy.** The implied mass is by construction the mass whose zero-temperature radius equals the photometric radius, so (M_impl, R_F158) lies on the stated curve exactly and no independent mass-radius fit exists or is claimed. The informative scatter is in the independent colour routes. Headline-primary sample: median log10(R_F158/R_G) = -0.109 dex with MAD-sigma 0.013 dex (mean Monte Carlo sigma 0.023 dex: the sample is tight around a nonzero offset), median log10(Teff_GF158/Teff_BPRP) = +0.173 dex. All 14 objects have R_G > R_F158 and Teff_GF158 > Teff_BPRP: a sample-wide systematic (monochromatic blackbody over broad Gaia/Roman passbands, real white-dwarf atmosphere colours including the Balmer region, and Gaia-versus-AB zero-point mixing), not per-object anomalies. The frozen absolute outlier rule (>3.5 sigma Monte Carlo and >0.15 dex in logR or >0.10 dex in logT) fires for 10 of 14 objects (6 of 8 headline primary) and a further 3 are frozen watch objects; these flags are in the tables verbatim. Because the sign is uniform, claiming them as individual mass-radius outliers would be claiming the systematic. Amendment A2 therefore adds, as a labelled diagnostic only, deviations from the headline-primary medians: 3 relative standouts (1084 263.81224/+72.94372, rel logT +0.534 dex; 1062 59.15611/-49.08083, rel logT +0.479 dex with Teff_GF158 at the 40000 K grid edge; 1062 58.59519/-49.04291, rel logR -0.145 dex). All three are pixel-checked point sources in the WD-sequence search, all have ordinary implied masses (0.53, 0.52, 0.78 Msun), and the first two are the hottest BP-RP cases where colour temperatures saturate: they are reported as colour-model standouts, not as mass-radius outliers. No object satisfies the frozen physical-range test (iii): no implied mass is outside [0.20,1.30] Msun at >3.5 sigma.
- **Controls.** Scrambled parallaxes (200 shuffles among the sample, seed 20261214, everything else fixed): headline-primary real std log10 R = 0.083 dex vs scrambled 0.223+-0.048 dex and real std M_impl 0.169 vs scrambled 0.359 Msun; all-primary (n=12) real 0.075 vs 0.228+-0.037 dex. The real radii cluster far tighter than scrambled pairings, so the parallax+photometry combination carries real information (this control says nothing about the colour systematic above, which shuffling cannot remove). Duplicate-row control: the 2 dropped rows agree with the kept rows in F158 within 0.01 mag at separations <=0.22 arcsec. Pixel status is cited from the WD-sequence search per object (no new pixel work): 13 of 14 pixel-checked ok there (growth 1.12-1.17, latent fractions <=1.3e-4), including the three relative standouts; one ok-status object (1084 265.24102/+73.73531) carries the WD-sequence growth outlier value 1.544 (blend/duplicate entry) and is flagged in the table; one object (1084 261.47030/+72.98279, T1) has no F158 detection row in the WD-sequence det table and hence no pixel check: it is a frozen watch object only (its log ratios sit below the dex floors and closest to the sample median), not a claimed outlier, so the frozen trigger for new pixel work does not fire. Skydex cones (2 arcsec, all 14 objects, index commit 718a119b of 2026-12-13): 20 matches in 4 findings - the WD-sequence limits entry itself, the white-dwarf infrared-excess tables, the blue-compact follow-up tables, and the EDFS faint proper-motion Gaia-recovery table. Every object is already a known/catalogued white dwarf in at least the Gaia sense; no position is new.

## Inferred

Under the stated assumptions (blackbody colour temperature, no extinction correction, zero-temperature relation), the Gaia-supported white dwarfs in these fields have photometric radii tightly clustered around 0.013 Rsun and implied masses around 0.56 Msun (headline primary), with the full sample spanning 0.30-0.88 Msun: an ordinary field white-dwarf mass distribution, with no object requiring an unphysical radius or mass. The measurement is limited not by parallax or photometric noise (Monte Carlo sigmas are small for most objects) but by the colour model: a uniform -0.11 dex radius-route offset (about 0.28 mag in G-F158 at fixed BP-RP temperature) that exceeds the formal errors for most objects. Consequently the defensible sensitivity statement is: radii and implied masses at the ~10-30 per cent level per object under these assumptions (dominated by Teff colour systematics, hot-object saturation, atmosphere composition and uncorrected extinction, all outside the Monte Carlo), a sample median mass good to the systematic floor rather than the formal scatter, and no basis for claiming any individual mass-radius outlier from colours alone. A sharper measurement would need atmosphere-model colours (DA/DB) instead of monochromatic blackbody, an extinction estimate per field, and ideally a spectroscopic or astrometric mass for at least one object to break the inversion degeneracy; none of that is in these tables and none is claimed.

## Confidence

Moderate for the population statement (median radius/mass and the absence of unphysical objects): the sample is small (8 headline-primary), the relation is zero-temperature by statement, and the colour systematic is uniform. High confidence in the negative statements: no implied mass is anywhere near the frozen physical-range boundary, the scramble control separates real from scrambled by a wide margin, and every position is a known Gaia white dwarf (TAP matches at <=0.062 arcsec plus Skydex cross-identifications). Low confidence in any per-object mass as an absolute value: finite-temperature envelope inflation alone moves implied masses upward by an amount that grows toward low mass, and the object at M_impl=0.30 (1049 150.02998) is the most exposed to that and to its T1 parallax error.

## Left out

- Composition and temperature systematics: DA versus DB atmosphere colours, finite-temperature envelope radii, core composition (C/O versus O/Ne), Coulomb corrections, rotation and magnetic support are all outside the stated zero-temperature blackbody model; directions are stated in Evidence/Inferred but no correction is applied and no model grid was downloaded.
- Extinction: not corrected (frozen); per-field dust would redden BP-RP and G-F158 and bias radii high by a field-dependent amount that is not measured here.
- Cool white dwarfs: the parent WD-sequence support definition (BP-RP<1.0, M_G>9.5) and the blue CMD box exclude cool/red white dwarfs; nothing here constrains them. Hot white dwarfs above roughly 15000 K are also effectively unconstrained: BP-RP colour temperatures saturate (two objects hit the G-F158 grid edge).
- The two T3 objects (1084, parallax S/N 3.0-3.2) are tabulated but excluded from headline statistics; including them changes the headline median mass by <0.01 Msun (0.56 in both cases).
- Program 1061 and any white dwarf outside the WD-sequence subset (Gaia-unsupported, faint, or outside the CMD box) are not measured here; this is a measurement of the already-supported subset only.
- SIMBAD types were not re-queried for this sample (the WD-sequence search recorded WD/WD? types for 10 of the 12 unique 1062/1084 supported sources; the 1049 pair were not SIMBAD-checked there either, and are not checked here: recorded as not checked). Gaia parallaxes beyond the single frozen TAP error pass were not re-queried.
- One object lacks any wdseq pixel check (261.47030/+72.98279, no F158 det row); it is not claimed as anything beyond a watch-flagged catalogue measurement.
- Latent-image test: not applicable as a new test here because no claim rests on a single pixel exposure; photometry is the multi-exposure WD-sequence parent photometry, pixel-vetted there (latent fractions <=1.3e-4), and cited per object. No new single-date source is claimed.

## Open questions

- With proper atmosphere-model colours (and a per-field extinction prior), does the uniform logR offset collapse, and do the three relative standouts return to the sample? The hottest objects (Teff_GF158 at the grid edge) are the discriminating cases.
- Does a spectroscopic log g for any one of these 14 (from existing archives, not queried here) agree with the implied mass, and by how much does the finite-temperature correction move the low-mass end (M_impl=0.30-0.35 objects)?
- Is the tight radius clustering (std 0.083 dex headline primary) preserved in a larger Gaia-supported sample from other fields, or is it a small-n property of these 8?

## Reproduce

The attached code bundle contains the frozen dated rules (with dated amendments A1-A2), the sample/dedupe script, the single sequential Gaia TAP error pass (canary first, generic client name), the Monte Carlo measurement with scrambled-parallax and duplicate controls, the summary/figure/Skydex-cone scripts, and this entry's generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle or in the WD-sequence tables it cites.
"""
open(f"{S}/{ID}.md","w").write(md)
print("entry chars",len(md),"tables bytes",os.path.getsize(f"{S}/tables.txt"),"fig",os.path.getsize(f"{S}/mass_radius.png"))
print("short_description len",len("Photometric radii and implied masses for 14 known Gaia white dwarfs; colour-route systematic stated"))
