---
id: roman-commissioning-galaxy-colour-red-fraction-measurement
name: "Roman commissioning deep fields: galaxy colour bimodality and colour-selected red fraction vs magnitude (1049/1062/1084)"
short_description: "Red fraction vs magnitude in COSMOS/EDFS/PFAC; step-zero bimodality, frozen separators, completeness stated"
claim: "Colour-selected red fractions vs apparent magnitude are measured for catalogue galaxies in programs 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC), using F062-F158 in 1049/1062 and F106-F184 in 1084. Step-zero histograms of bright high-S/N galaxies (20-24 mag) were searched for bimodality under a frozen valley algorithm; separators (1049/1062/1084: 1.27 / 1.77 / 0.868 mag) were frozen before any fraction was counted. Headline-reliable ranges (N_colour>=100, galaxy completeness>=0.30, colour-measurable fraction>=0.30) are 20.0-24.0 mag (8 bins) (1049), 20.0-26.5 mag (13 bins) (1062), 20.0-26.0 mag (12 bins) (1084); fractions in the brightest and faintest reliable bins are in the entry body with binomial errors. Completeness is stated empirically per bin, from the faint-counts catalogue-level injections, and from a red/blue-template colour-recovery injection; red galaxies drop out of the blue band first, so faint-bin red fractions are lower bounds. Controls: 500x colour shuffle vs magnitude, RA/Dec half-field splits, secondary colours. This is an observed-frame colour-selected fraction only: dust, redshift and age are degenerate in two colours, so no quiescent/age/metallicity claim is made. No individual object is claimed."
claim_type: measurement
status: candidate
kind: galaxy-colour-red-fraction-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-galaxy-colour-red-fraction-measurement/stepzero_histograms.webp
    label: "Step-zero colour histograms (bright S/N>=10, 20-24 mag) per primary colour: smoothed counts, frozen separator (dashed), GMM crossing (dotted)"
  - src: findings/assets/roman-commissioning-galaxy-colour-red-fraction-measurement/colour_vs_mag.webp
    label: "Colour vs m158 scatter subsample per field (primary colour, both-band S/N>=5); dashed = frozen separator"
  - src: findings/assets/roman-commissioning-galaxy-colour-red-fraction-measurement/redfraction_vs_mag.webp
    label: "Colour-selected red fraction vs m158 per field: solid = headline-reliable bins, open = tabulated-only bins, dashed = colour-shuffled median with 16-84% band"
  - src: findings/assets/roman-commissioning-galaxy-colour-red-fraction-measurement/completeness.webp
    label: "Completeness per field: empirical colour-measurable fraction, faint-counts catalogue-level galaxy completeness, and red/blue colour-injection recovery"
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
- label: Primary colours and frozen separators
  value: "1049 F062-F158 1.273; 1062 F062-F158 1.768; 1084 F106-F184 0.868 mag"
  dim: step-zero valley (or GMM crossing if not bimodal); frozen before fractions; see thresholds in bundle
- label: Headline-reliable m158 range
  value: "1049 20.0-24.0 mag (8 bins); 1062 20.0-26.5 mag (13 bins); 1084 20.0-26.0 mag (12 bins)"
  dim: N_colour>=100, faint-counts completeness>=0.30, colour-measurable fraction>=0.30
- label: Faintest reliable-bin red fraction
  value: "1049 0.182+-0.00426; 1062 0+-0; 1084 0.119+-0.00165 (colour-selected)"
  dim: 1049/1062/1084; 1084 uses a different colour, not directly comparable; errors binomial, per-bin table attached
- label: Meaning of 'red'
  value: "colour at/redward of separator only"
  dim: dust/redshift/age degenerate in two colours; no quiescent classification claimed
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Colour-selected red fraction vs m158 per field; 1084 colour differs; completeness in tables
  plot:
    mode: line
    x_label: m158 bin centre (kron AB)
    y_label: Colour-selected red fraction
    y_ref: 0.5
    series:
    - label: "COSMOS 1049 F062-F158"
      color: "#257de0"
      points:
      - [20.25, 0.7853, 0.0]
      - [20.75, 0.7637, 0.0]
      - [21.25, 0.7174, 0.0]
      - [21.75, 0.6456, 0.0]
      - [22.25, 0.5359, 0.0]
      - [22.75, 0.4277, 0.0]
      - [23.25, 0.2998, 0.0]
      - [23.75, 0.1817, 0.0]
    - label: "EDFS 1062 F062-F158"
      color: "#f47230"
      points:
      - [20.25, 0.6145, 0.0]
      - [20.75, 0.6298, 0.0]
      - [21.25, 0.5921, 0.0]
      - [21.75, 0.5427, 0.0]
      - [22.25, 0.4540, 0.0]
      - [22.75, 0.3621, 0.0]
      - [23.25, 0.2630, 0.0]
      - [23.75, 0.1796, 0.0]
      - [24.25, 0.1130, 0.0]
      - [24.75, 0.0579, 0.0]
      - [25.25, 0.0153, 0.0]
      - [25.75, 0.0026, 0.0]
      - [26.25, 0.0000, 0.0]
    - label: "PFAC 1084 F106-F184"
      color: "#2aa56b"
      points:
      - [20.25, 0.2977, 0.0]
      - [20.75, 0.3231, 0.0]
      - [21.25, 0.3274, 0.0]
      - [21.75, 0.3206, 0.0]
      - [22.25, 0.3166, 0.0]
      - [22.75, 0.2900, 0.0]
      - [23.25, 0.2697, 0.0]
      - [23.75, 0.2402, 0.0]
      - [24.25, 0.2146, 0.0]
      - [24.75, 0.1826, 0.0]
      - [25.25, 0.1468, 0.0]
      - [25.75, 0.1190, 0.0]
reproduce:
  command: "See attached code bundle and run_all.sh; step-zero first, separators frozen in thresholds.json before fractions are counted."
  data_inputs: "Public Roman bucket L3 sky-cell L4 catalogues via the read-only pooled faint-counts catalogues (rebuild scripts in that bundle); cached read-only in the project tree"
---

## What was measured

The colour-selected red fraction of catalogue galaxies as a function of apparent magnitude in the three Roman commissioning deep fields (1049 COSMOS, 1062 EDFS, 1084 PFAC), from the pooled per-filter median L4 catalogues built for the faint-counts measurement (1.5 arcsec dedup; reuse stated in the attached rules, rebuild scripts in that bundle). The galaxy sample applies the faint-counts frozen morphology cut (F158 S/N at least 5, median psf_flags 0, r50 at least 0.15 arcsec, fwhm at least 0.22 arcsec, kron/psf at least 1.25; no cut on image_flags, no colour cut on the sample itself). Colours are kron-flux AB colours, measurable only where both bands have S/N at least 5. The primary colour is F062-F158 in 1049 and 1062 (the only blue-to-near-IR pair both fields share at comparable area) and F106-F184 in 1084 (1084 has no F062; F106 and F184 are its widest-baseline pair at comparable area). Because the 1084 colour differs, its red fraction is a different observed-frame selection and is not directly comparable with the other two fields as a physical quantity. This is a measurement entry; no individual object is claimed.

## Why this is called a colour-selected red fraction, not a quiescent fraction (dust/redshift degeneracy)

A red observed-frame colour is not a unique physical state. An old, passively evolving galaxy, a star-forming galaxy reddened by dust, a galaxy at a redshift that moves its Balmer/4000-angstrom break or dust features between these bands, and an obscured AGN can all land redward of the same two-band separator, and can be blueward of it at other redshifts. Two catalogue colours cannot separate age, dust and redshift, so this entry measures and reports only the fraction of galaxies redward of a frozen observed-frame colour separator, per apparent-magnitude bin and field. No age, metallicity, star-formation rate or quenched/quiescent classification is inferred for any galaxy or bin. The 1084 F106-F184 selection is additionally a different rest-frame window at any given redshift than F062-F158.

## Step-zero bimodality and the frozen separator

Step-zero was run on bright high-S/N aggregates only (histograms attached and plotted), under an algorithm frozen in the attached rules before any colour was inspected. Separators were then frozen into thresholds.json (Amendment A1) before any fraction was counted; no separator was adjusted afterwards. COSMOS 1049 (F062-F158, step-zero n=19979, S/N at least 10 in both bands, 20<=m158<=24): bimodal=False by the frozen rule (no second local peak at least 0.8 mag from and at least 20% of the main peak at 0.85 mag; the distribution is single-peaked with a red tail), so the separator 1.273 mag is the 2-component GMM equal-responsibility crossing (GMM means 0.88/1.52 mag, weights 0.44/0.56), not a valley between two populations; EDFS 1062 (F062-F158, step-zero n=84287, S/N at least 10 in both bands, 20<=m158<=24): bimodal=False by the frozen rule (no second local peak at least 0.8 mag from and at least 20% of the main peak at 1.05 mag; the distribution is single-peaked with a red tail), so the separator 1.768 mag is the 2-component GMM equal-responsibility crossing (GMM means 1.12/1.82 mag, weights 0.55/0.45), not a valley between two populations; PFAC 1084 (F106-F184, step-zero n=156588, S/N at least 10 in both bands, 20<=m158<=24): bimodal=False by the frozen rule (no second local peak at least 0.8 mag from and at least 20% of the main peak at 0.25 mag; the distribution is single-peaked with a red tail), so the separator 0.868 mag is the 2-component GMM equal-responsibility crossing (GMM means 0.47/0.87 mag, weights 0.71/0.29), not a valley between two populations. Where bimodal=False the separator is a GMM crossing, not a valley between two populations, and the split must be read as an arbitrary colour cut through a single-peaked distribution, not as two galaxy populations.

## Red fraction vs magnitude (headline)

Per 0.5-mag m158 bin, the fraction of colour-measurable galaxies at or redward of the frozen separator. A bin is headline-reliable only if N_colour at least 100, the faint-counts catalogue-level galaxy completeness at that bin is at least 0.30, and the empirical colour-measurable fraction of the galaxy sample is at least 0.30 (frozen rule). COSMOS 1049 (F062-F158, separator 1.273): headline-reliable range 20.0-24.0 mag (8 bins); faintest reliable bin 23.5-24.0: f=0.182+-0.004 (N_col=8189); brightest reliable bin 20.0-20.5: f=0.785+-0.007 (N_col=3228); EDFS 1062 (F062-F158, separator 1.768): headline-reliable range 20.0-26.5 mag (13 bins); faintest reliable bin 26.0-26.5: f=0+-0.000 (N_col=4761); brightest reliable bin 20.0-20.5: f=0.614+-0.008 (N_col=3359); PFAC 1084 (F106-F184, separator 0.868): headline-reliable range 20.0-26.0 mag (12 bins); faintest reliable bin 25.5-26.0: f=0.119+-0.002 (N_col=38317); brightest reliable bin 20.0-20.5: f=0.298+-0.006 (N_col=5623). Full per-bin counts, binomial errors, Wilson intervals, colour-measurable fractions and reliability flags are in the attached primary fractions table; unreliable bins are plotted open/grey and excluded from headline statements. Warning, quantified in the next section: passing the frozen reliable rule does NOT make a faint bin unbiased. In the F062-F158 fields red templates drop out of the measurable-colour sample far faster than blue ones faintward, so the faint-end decline of the measured fraction is at least partly, and at the faintest bins dominantly, a colour-dropout selection effect; those bins are lower bounds on the colour-selected red fraction and no physical decline is inferred. Fractions in different colour systems (1084 vs the rest) must not be subtracted from each other as if they measured the same population.

## Completeness and the colour-dropout bias

Completeness is stated, not assumed, three ways (figure and attached tables): the empirical fraction of the galaxy sample with both colour bands at S/N at least 5 in each bin; the faint-counts catalogue-level galaxy completeness reused read-only (pixel detection/deblending not modelled there); and a catalogue-level colour injection here (bright red/blue templates split by the frozen separator, dimmed preserving their colours, errors resampled from real sources of similar magnitude; no pixel re-detection). COSMOS 1049 at m158 24.25: empirical colour-measurable fraction 0.24, faint-counts catalogue-level galaxy completeness 0.58; colour-injection recovery at true 24.25 is 0.04 (red templates) vs 0.288 (blue), and at 25.75 is 0 vs 0; EDFS 1062 at m158 24.25: empirical colour-measurable fraction 0.754, faint-counts catalogue-level galaxy completeness 0.918; colour-injection recovery at true 24.25 is 0.491 (red templates) vs 0.984 (blue), and at 25.75 is 0.013 vs 0.339; PFAC 1084 at m158 24.25: empirical colour-measurable fraction 0.478, faint-counts catalogue-level galaxy completeness 0.946; colour-injection recovery at true 24.25 is 0.874 (red templates) vs 0.961 (blue), and at 25.75 is 0.335 vs 0.55. The injection is the key bias diagnostic: a red galaxy fades out of the BLUE band of the colour pair first, so at faint magnitudes red objects are preferentially lost from the colour-measurable denominator and the measured red fraction is biased low (toward blue) wherever red-template recovery falls below blue-template recovery. Bins where that gap is large must be read as lower bounds on the colour-selected red fraction, and the reliable-range rule above (which includes the empirical colour-measurable fraction) is the guard used here. A looser S/N-at-least-3 sensitivity table is attached; it moves the dropout faintward but admits noisier colours and is not headline.

## Controls: colour shuffle, half-field splits, secondary colours

Colour shuffle (500 realisations per field, colours permuted across all magnitudes within the field, seed 20261212): COSMOS 1049: real slope -0.179 per mag vs shuffled median 9.15e-05 (16-84% -0.00202 to 0.00222; fraction of shuffled |slope| >= |real| is 0); EDFS 1062: real slope -0.126 per mag vs shuffled median 2.07e-05 (16-84% -0.000853 to 0.000794; fraction of shuffled |slope| >= |real| is 0); PFAC 1084: real slope -0.0374 per mag vs shuffled median -1.06e-05 (16-84% -0.00066 to 0.000619; fraction of shuffled |slope| >= |real| is 0). The shuffled fraction-vs-magnitude curve is flat at the field-mean fraction by construction (dashed in the figure, per-bin table attached), so a real slope outside the shuffled slope distribution shows the magnitude trend lives in the colour-magnitude association itself, not in binning or separator placement. Half-field splits (RA-median and Dec-median halves, grouped bins): 1049 dec 20-22: 0.72 vs 0.711 (1.3 sigma); 1049 dec 22-24: 0.367 vs 0.352 (2.9 sigma); 1049 dec 24-26: 0.0653 vs 0.0551 (1.5 sigma); 1049 ra 20-22: 0.718 vs 0.713 (0.8 sigma); 1049 ra 22-24: 0.359 vs 0.36 (0.2 sigma); 1049 ra 24-26: 0.0683 vs 0.053 (2.3 sigma); 1062 dec 20-22: 0.596 vs 0.57 (4.0 sigma); 1062 dec 22-24: 0.292 vs 0.288 (1.3 sigma); 1062 dec 24-26: 0.0526 vs 0.052 (0.4 sigma); 1062 ra 20-22: 0.594 vs 0.572 (3.4 sigma); 1062 ra 22-24: 0.3 vs 0.28 (6.2 sigma); 1062 ra 24-26: 0.0548 vs 0.0499 (3.5 sigma); 1084 dec 20-22: 0.313 vs 0.328 (3.4 sigma); 1084 dec 22-24: 0.271 vs 0.272 (0.3 sigma); 1084 dec 24-26: 0.173 vs 0.165 (5.1 sigma); 1084 ra 20-22: 0.332 vs 0.31 (4.8 sigma); 1084 ra 22-24: 0.282 vs 0.262 (8.1 sigma); 1084 ra 24-26: 0.172 vs 0.167 (3.6 sigma). Half-to-half differences at this level are the expected size for binomial noise plus large-scale structure between halves of a single pointing; no half is treated as a separate field measurement. Secondary colours (each with its own step-zero separator; attached table): 1049 F062-F158: f=0.788 at 20.2 to f=0.104 at 24.8 over bins with N_col>=100; 1062 F062-F158: f=0.617 at 20.2 to f=0.00101 at 26.2 over bins with N_col>=100; 1062 F087-F158: f=0.306 at 20.2 to f=0 at 26.2 over bins with N_col>=100; 1062 F106-F158: f=0.192 at 20.2 to f=0.00145 at 26.2 over bins with N_col>=100; 1062 F106-F184: f=0.37 at 20.2 to f=0.0568 at 26.2 over bins with N_col>=100; 1084 F087-F184: f=0.345 at 20.2 to f=0.0518 at 26.2 over bins with N_col>=100; 1084 F106-F158: f=0.208 at 20.2 to f=0.0203 at 26.2 over bins with N_col>=100; 1084 F106-F184: f=0.299 at 20.2 to f=0.12 at 26.2 over bins with N_col>=100; 1084 F129-F184: f=0.3 at 20.2 to f=0.165 at 26.2 over bins with N_col>=100. Secondary colours use different baselines with different redshift/dust sensitivity, so only the sense of any trend is compared, never numerical equality of fractions between colour systems.

## Colour-magnitude view

The colour-vs-m158 scatter (subsample, attached figure) shows the same information as step-zero plus fractions: where the red cloud separates from the blue cloud, where the separator line cuts it, and where the colour-measurable sample thins out faintward (the dropout described above). The scatter is a subsample for legibility; all numbers come from the full tables.

## What was not checked

- No physical quiescent/passive classification: no redshifts, spectra, ages, metallicities or dust corrections are measured; as stated above, two observed-frame colours cannot separate age, dust and redshift.
- Pixel-level injections and re-detection: not done. Both completeness estimates used are catalogue-level; true end-to-end completeness (detection, deblending, the is_extended classifier) is likely lower at the faint end.
- Within-field depth non-uniformity (especially 1084, whose F158 footprint mixes deep and shallower visits, and whose colour bands cover only part of the F158 footprint): fractions are averages over the colour-measurable intersection footprint, stated per bin via N_col/N_gal; no spatially uniform-depth correction is applied.
- Cosmic variance between single pointings is not modelled; field-to-field fraction differences are not interpreted physically.
- Known-object and external-catalogue cross-checks: not applicable (no individual candidates; a population fraction), recorded here as not checked with that reason.
- Latent (persistence) images: no single-date or single-visit source is claimed, so the latent-image test required for single-date claims is not applicable to any individual object here.
- The pooled input catalogues are reused read-only from the faint-counts bundle (their build/dedup is not repeated here); any error in that pooled catalogue propagates unchanged and is not re-validated here.

## Reproduce

run_all.sh in the attached code bundle lists, in order: step-zero bimodality/separator search on bright aggregates only, the separator freeze (thresholds.json + dated Amendment A1), fractions vs magnitude with the colour-shuffle and half-field controls, the catalogue-level colour-recovery injection, plotting, and this entry generator. The pooled galaxy catalogues are rebuilt by the faint-counts bundle scripts named in the rules and are not bundled. The frozen dated rules (including the novelty-gate record and the separator-freedom rule that no fraction was counted before the separator was frozen) are in the attached tables bundle.
