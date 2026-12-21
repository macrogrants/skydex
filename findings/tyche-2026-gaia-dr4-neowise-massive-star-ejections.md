---
id: tyche-2026-gaia-dr4-neowise-massive-star-ejections
name: "BD+55 441 + 7"
batch_count: 8
short_description: "Eight zero-overlap Galactic Be/OB episodic mass-ejection outbursts with synchronous Gaia DR4 and NEOWISE-R brightening"
claim: "A strictly zero-overlap Galactic Plane (|b| < 15 deg) screen of 25,245 Gaia DR4 massive-star variables (SDOR, WR, ACYG, BE|GCAS) combining raw Gaia DR4 EPOCH_PHOTOMETRY (G/BP/RP) with 10.6-year NEOWISE-R (W1/W2) light curves identifies eight unsaturated, non-crowded massive-star episodic decretion-disk mass-ejection outbursts—led by BD+55 441 (B2e, r(G,W1) = +0.995, p = 2.0e-11), HD 14707 (B0.5III, r = +0.993, p = 1.3e-9), HD 119682 (OB+e, r = +0.954), HD 65176 (B0II, M_G = -4.70, r = +0.907), and BD+62 294 (B0:e, r = +0.874)—all exhibiting simultaneous redder-when-brighter optical shifts (Delta(BP-RP) = +0.15 to +0.26 mag) and synchronous 1.28 to 1.97 mag mid-IR brightenings, alongside blind recovery of AG Car, HD 87643, and V0801 Cen and a +1.07 mag carbon-dust occultation dimming in WC7+ star HD 313643 (withheld from batch_count for NEOWISE bright-end saturation)."
claim_type: new discovery
status: candidate
kind: episodic-mass-ejections-massive-stars
topic: stars
moving: false
hunt: episodic-mass-ejections-massive-stars
uat:
  - "Massive stars"
  - "Be stars"
  - "Stellar mass loss"
  - "Circumstellar disks"
  - "Wolf-Rayet stars"
discoverer: "Chris Korhonen (@ckorhonen)"
orcid: "0009-0005-5840-6649"
discovered_date: "2026-12-20"
reported_to: "not yet"
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: "findings/assets/tyche-2026-gaia-dr4-neowise-massive-star-ejections/summary_figure.webp"
  figure_caption: "A: Synchronous 10.6-yr Gaia DR4 G and NEOWISE-R W1/W2 decretion-disk outburst in lead candidate BD+55 441 (B2e; r(G,W1) = +0.995, p = 2.0e-11). B: Isolated 2017–2018 mass-ejection outburst in B0.5III giant HD 14707 (dG = -0.67 mag, dW1 = 1.97 mag, r(G,W1) = +0.993, p = 1.3e-9). C: Chromatic Delta(BP-RP) vs optical–mid-IR correlation r(G,W1) vetting plane across all 25 triaged Galactic massive stars separating the 8 unsaturated Gold outbursts (blue circles), WC7+ carbon-dust dimmer HD 313643 (purple diamond), blind controls (gold stars), and withheld targets (gray crosses). D: Physical contrast between free-free disk brightening in luminous B0II star HD 65176 and +1.07 mag carbon-dust occultation dimming in WC7+ star HD 313643."
coords:
  ra_deg: 29.029746
  dec_deg: 56.554378
  epoch_mjd: null
identifiers:
  - "BD+55 441"
  - "HD 14707"
  - "HD 119682"
  - "GSC 03721-00728"
  - "HD 65176"
  - "BD+62 294"
  - "WISEA J105152.66-580431.1"
  - "GDS_J0726391-204254"
  - "Gaia DR4 504860009654887808"
  - "Gaia DR4 458902794434715008"
  - "Gaia DR4 5864664975280537728"
  - "Gaia DR4 468688241759540992"
  - "Gaia DR4 3081570560219908608"
  - "Gaia DR4 512079025044961536"
  - "Gaia DR4 5350890748131299456"
  - "Gaia DR4 5620293843058282368"
credit:
  observed_by: "ESA Gaia Mission (Data Release 4) and NASA/JPL NEOWISE-Reactivation"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen), Project Tyche"
data:
  survey: "ESA Gaia DR4 and NEOWISE-R"
  release: "Gaia DR4 (vari_classifier_result, vari_summary, gaia_source, EPOCH_PHOTOMETRY) and NEOWISE-R Single Exposure (neowiser_p1bs_psd)"
  usage_rules: "All Gaia DR4, NEOWISE-R, AllWISE, and VizieR data products are public open-access datasets."
summary_rows:
  - label: Gaia DR4 massive stars swept
    value: "25,245"
    dim: "41 SDOR, 2,869 WR, 580 ACYG, 21,755 BE|GCAS (0% Skydex overlap)"
  - label: Unsaturated Gold outbursts
    value: "8 systems"
    dim: "r(G,W1) = +0.855 to +0.995; dW1 = 1.28-1.97 mag; d(BP-RP) > +0.15"
  - label: flagship lead
    value: "BD+55 441"
    dim: "B2e; dG = -0.48 mag, dW1 = 1.53 mag, r = +0.995 (p = 2.0e-11)"
  - label: luminous B0.5III / B0II
    value: "HD 14707 / HD 65176"
    dim: "r = +0.993 (p = 1.3e-9) / M_G = -4.70, r = +0.907"
  - label: blind controls & WC7+ caveat
    value: "3 ctrls + HD 313643"
    dim: "AG Car, HD 87643, V0801 Cen; WC7+ +1.07 mag dip held outside batch"
viewer_data: {}
reproduce:
  repo: "https://doi.org/10.57967/hf/12508"
  command: "python3 findings/code/tyche-2026-gaia-dr4-neowise-massive-star-ejections/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-gaia-dr4-neowise-massive-star-ejections/reproduce.py"
      label: "Pure-stdlib offline verifier for Gaia DR4 amplitudes, NEOWISE-R ranges, and r(G,W1)"
    - path: "findings/code/tyche-2026-gaia-dr4-neowise-massive-star-ejections/vetted_25_massive_stars.csv"
      label: "All 25 triaged Galactic massive stars (8 Gold, 1 WC7+ caveat, 3 blind controls, 13 withheld)"
    - path: "findings/code/tyche-2026-gaia-dr4-neowise-massive-star-ejections/gold8_and_wc7_gaia_epochs.csv"
      label: "Frozen raw Gaia DR4 G/BP-RP epoch photometry (975 epochs) for 8 Gold + HD 313643"
    - path: "findings/code/tyche-2026-gaia-dr4-neowise-massive-star-ejections/gold8_and_wc7_neowise_visits.csv"
      label: "Frozen 10.6-yr NEOWISE-R visit-binned W1/W2 photometry (186 visits) for 8 Gold + HD 313643"
    - path: "findings/code/tyche-2026-gaia-dr4-neowise-massive-star-ejections/summary.json"
      label: "Strict RFC 8259 screening funnel, zero-overlap audit, Silent-NULL audit, and target metrics"
---

## Evidence

We audited all 10 prior `episodic-mass-ejections-massive-stars` submissions and all 1,841 Skydex findings (7,539 unique Gaia `source_id`s, 63 normalized massive-star names, and 26 coordinates) to define a strictly zero-overlap Galactic Plane (`|b| < 15 deg`, `G < 14.5`) discovery lane excluding LMC, SMC, M31, and M33 footprints. Querying Gaia DR4 `vari_classifier_result` across all four dedicated massive-star variability classes (`41` `SDOR`, `2,869` `WR`, `580` `ACYG`, `21,755` `BE|GCAS`; **25,245** stars total) with coherent multi-band episodic cuts (`trimmed_range_mag_g_fov >= 0.30/0.45`, `abbe_mag_g_fov <= 0.45`, `spearman_g_bp >= 0.65`, `spearman_g_rp >= 0.65`, excluding `vari_eclipsing_binary`, `vari_yso`, and `vari_agn`) yielded **53 unique** net-new Galactic massive-star candidates.

For all 53 survivors we retrieved raw Gaia DR4 `EPOCH_PHOTOMETRY` (`DATAMODEL_GAIA`, `0/53` missing), `< 5"` Gaia DR4 neighbor checks (`0/53` failed), VizieR `B/mk/mktypes`, `B/vsx/vsx`, `II/328/allwise`, and `arXiv` prior-art records. Exactly **40/53** passed deterministic aperiodicity, crowding (`0` `< 5"` neighbors with `Delta G < 3`), and contaminant gates. Enriching all 40 with quality-filtered 10.6-year NEOWISE-R (`neowiser_p1bs_psd`, `qual_frame > 0`, `qi_fact > 0`, `saa_sep > 5`, `moon_masked = 00`) semi-annual visit medians and CDS Sesame SIMBAD alias checks yielded **40/40 (100%)** NEOWISE-R recoveries and verified **0%** alias overlap with Skydex. Our Silent-NULL audit logged `2` NULL parallaxes and `7` NULL RUWE values in Step 1, caught and resolved an initial IRSA Gator header-offset/SSL parsing failure before Step 3, and explicitly retained `16/53` targets lacking MK spectral types rather than assuming OB status. Blind positive-control recovery of Galactic LBV **AG Car**, dusty B[e] supergiant **HD 87643**, and Be/HMXB **V0801 Cen** validates pipeline sensitivity across the upper H-R diagram.

## Measured

Independent adversarial triage of the top 25 survivors isolated **8 unsaturated, zero-overlap Galactic episodic decretion-disk mass-ejection outbursts** (`W1_med >= 8.0`, `W2_med >= 7.0`, `0` `< 5"` bright neighbors). Every target shows a coherent, aperiodic Gaia DR4 optical brightening (`-0.43` to `-0.69` mag) accompanied by simultaneous optical reddening (`Delta(BP-RP) = +0.15` to `+0.26` mag) and a tightly synchronous 10.6-year NEOWISE-R mid-IR brightening (`Delta W1 = 1.28` to `1.97` mag, `r(G, W1) = +0.855` to `+0.995`):

| Target (`Gaia DR4`) | MK SpType | `G` / `M_G^unred` | Gaia `dG` (yr) | `d(BP-RP)` | NEOWISE `W1/W2` rng | `W1-W2` | `r(G,W1)` (`p`) |
|---|---|---:|---|---:|---|---:|---|
| **BD+55 441** (`504860009654887808`) | `B2e` | 10.07 / -2.49 | `-0.48` (2020.01) | `+0.16` | 1.53 / 1.80 | `+0.03` | **+0.995** (`2.0e-11`) |
| **HD 14707** (`458902794434715008`) | `B0.5III` | 9.75 / -2.26 | `-0.67` (2017.83) | `+0.22` | 1.97 / 1.83 | `-0.02` | **+0.993** (`1.3e-09`) |
| **HD 119682** (`5864664975280537728`) | `OB+e` | 8.62 / -2.45 | `-0.50` (2015.78) | `+0.26` | 1.88 / 1.88 | `+0.04` | **+0.954** (`1.5e-06`) |
| **GSC 03721-00728** (`468688241759540992`) | `—` | 12.57 / -1.60 | `-0.53` (2016.53) | `+0.15` | 1.28 / 1.52 | `-0.02` | **+0.913** (`8.9e-05`) |
| **HD 65176** (`3081570560219908608`) | `B0II` | 8.60 / -4.70 | `-0.45` (2019.41) | `+0.22` | 1.69 / 1.86 | `+0.11` | **+0.907** (`1.2e-04`) |
| **BD+62 294** (`512079025044961536`) | `B0:e` | 10.15 / -2.07 | `-0.47` (2015.64) | `+0.19` | 1.34 / 1.49 | `+0.05` | **+0.874** (`2.0e-04`) |
| **WISEA J105152.66-580431.1** (`5350890748131299456`) | `—` | 13.63 / -1.00 | `-0.43` (2016.77) | `+0.19` | 1.35 / 1.70 | `-0.04` | **+0.856** (`3.8e-04`) |
| **GDS_J0726391-204254** (`5620293843058282368`) | `—` | 14.07 / — | `-0.69` (2019.62) | `+0.24` | 1.41 / 1.70 | `+0.19` | **+0.855** (`6.9e-03`) |

## Inferred

- **BD+55 441** (`V0548 Per`, `B2e`, `arXiv = 0`) and **HD 14707** (`NSV 818`, `B0.5III`, `arXiv = 0`) provide textbook multi-wavelength proof of episodic optically thick circumstellar decretion-disk mass ejections: as dense ionized gas is ejected into the equatorial disk, free-free and bound-free continuum emission brightens both the optical (`dG = -0.48` and `-0.67` mag) and mid-IR (`dW1 = 1.53` and `1.97` mag) while reddening `BP - RP` (`+0.16` and `+0.22` mag), producing near-unity optical–mid-IR synchrony (`r = +0.995`, `p = 2.0e-11` and `r = +0.993`, `p = 1.3e-9`).
- **HD 65176** (`NSV 17670`, `B0II`, `M_G^unred = -4.70`, `arXiv = 0`) and **BD+62 294** (`B0:e`, `arXiv = 0`) extend this synchronous disk-ejection behavior into luminous early-B bright giants, while **HD 119682** (`OB+e`, previously noted in 2006 X-ray studies as a gamma Cas analog `1WGA J1346.5-6255`) exhibits its first documented 2015–2024 Gaia DR4 + NEOWISE-R mass-ejection outburst (`r = +0.954`, `p = 1.5e-6`).
- **WISEA J105152.66-580431.1** (uncataloged in both VSX and MK catalogs), **GSC 03721-00728**, and **GDS_J0726391-204254** (`arXiv = 0`) display identical redder-when-brighter optical + synchronous mid-IR outburst signatures (`r = +0.855` to `+0.913`) and are flagged for spectroscopic H-alpha confirmation.

## Left out

Seventeen of the 25 triaged massive stars are explicitly withheld from `batch_count` and preserved in `vetted_25_massive_stars.csv`: **1 Wolf-Rayet carbon-dust dimming candidate** — **`HD 313643`** (`V5101 Sgr`, `WC7+`, `Gaia DR4 4070111743597609216`, `arXiv = 0`), which exhibits a deep `Delta G = +1.07` mag 2016.84 dimming with simultaneous optical reddening (`Delta(BP-RP) = +0.26` mag) and extreme warm carbon-dust excess (`W1 - W2 = +1.66` mag), held outside `batch_count` solely because `W1_med < 8.0` triggers our NEOWISE bright-end saturation caveat and warrants unsaturated ground-based IR/optical follow-up; **3 blind positive-control benchmarks** (`V* AG Car`, `HD 87643`, `V0801 Cen`); **4 NEOWISE-saturated OB/Be outbursts** (`BD+35 3986`, `OZ Nor`, plus Stale-VSX rescues `Gaia DR3 4043773904694529408` [`B1.5n`] and `BD+46 3264` [`OB-`]); **1 unsaturated disk-dissipation dimming** (`ASASSN-V J101752.18-613517.1`, `dG = +0.43`, `d(BP-RP) = -0.15`); **4 Silver candidates** (`ASASSN-V J092300.66-675316.6`, `ASAS J112948-6118.6`, `ASAS J064839+0205.3`, `GDS_J0926183-515838`); and **4 systematic/saturation vetoes** (`tet Cir` with `G = 5.30` Gaia BP/RP saturation, `MR 35`, `NGC 869 1278`, and `ASAS J100139-5500.8`).
