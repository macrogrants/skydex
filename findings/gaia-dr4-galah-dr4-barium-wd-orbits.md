---
id: gaia-dr4-galah-dr4-barium-wd-orbits
name: "Gaia DR4 3205634092177079552 (+ 248 Gaia DR4 Barium-WD Orbits)"
short_description: "Gaia DR4 astrometry weighs 249 GALAH DR4 Barium-WD donors (163 new), revealing 4 cool post-CE & 3 massive-WD systems"
claim: "Cross-matching 1,166 clean R=28,000 GALAH DR4 multi-element s-process stars ([Ba/Fe]>=+0.80 with confirmed Y, La, or Ce enhancement) against ESA Gaia DR4 (nss_two_body_orbit) and a strict 1:1 matched solar-Ba control (N=1,166) yields a 3.84x binary enrichment (457/1,166 = 39.2% vs 119/1,166 = 10.2%, Fisher p=7.76e-62), with 353/457 (77.2%) newly discovered in Gaia DR4. Under symmetric quality cuts (sig>=20, 0.30<=M2<=1.50 Msun), 249 astrometric Barium-WD binaries (163 new) peak sharply at M2=0.609 Msun (dwarfs N=130: 0.592 Msun; giants N=119: 0.634 Msun, two-sided p=3.92e-12) vs a 3.5x wider control (N=37: 0.525 Msun, KS D=0.485, p=1.79e-7), with 2.3x orbital circularization (e_med=0.100 vs 0.228, p=1.78e-5) and a model-free photocenter intercept a0/a1=1.004 confirming dark WD companions. We also expose an apparent pooled M2-[Y/Fe] trend as Simpson's paradox (r_part=-0.007) and report 11 zero-prior-art benchmarks (10 new in DR4): 4 cool post-CE Barium binaries (P=4.9-76.2 d), 3 massive dark-companion giants (M2=0.98-1.15 Msun), and 4 metal-poor CEMP-s/candidate-CH WD binaries."
claim_type: new discovery
kind: barium-white-dwarf-astrometric-orbits
uat:
  - "Chemically peculiar stars"
  - "White dwarf stars"
  - "Astrometric binary stars"
  - "Chemical abundances"
  - "Asymptotic giant branch stars"
moving: false
hunt: atypical-chemical-abundances

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-galah-dr4-barium-wd-orbits/figure.webp"
  figure_caption: "A. Symmetric [0.30, 1.50] Msun Gaia DR4 dark-companion mass distributions for 130 Barium dwarfs (0.592 Msun), 119 Barium giants (0.634 Msun), and 37 strict 1:1 solar-Ba controls (0.525 Msun; KS D=0.485, p=1.8e-7). B. Eccentricity vs orbital period showing 2.3x circularization (two-sided p=1.8e-5) and 11 zero-prior-art benchmarks (4 cool post-CE P=4.9-76.2 d, 3 massive 0.98-1.15 Msun, 4 metal-poor CEMP-s/candidate-CH). C1-C2. Gaia DR4 NSS binary enrichment (39.2% vs 10.2%, 77.2% new in DR4) and model-free photocenter ratio a0,AU/a1 (intercept 1.004 at 1/plx -> 0). D. GALAH DR4 multi-element s-process profiles (broken across unmeasured elements) and anti-slop partial-correlation Simpson's paradox audit."

coords:
  ra_deg: 67.03699
  dec_deg: -2.38181
  epoch_mjd: 57936.375

identifiers:
  - "Gaia DR4 3205634092177079552"
  - "Gaia DR4 3177827752348641152"
  - "Gaia DR4 5279460459807630208"
  - "Gaia DR4 5027956417715567616"
  - "Gaia DR4 5907306746297759104"
  - "Gaia DR4 6399634213164684928"
  - "Gaia DR4 2944861819909907072"
  - "Gaia DR4 5808566036578025600"
  - "Gaia DR4 6665489420315018624"
  - "Gaia DR4 2960646133957774080"
  - "Gaia DR4 4112670501504391168"

batch_count: 11

summary_rows:
  - label: Gaia DR4 NSS Barium yield
    value: "457 / 1,166 (39.2%; 353 NEW in DR4 = 77.2%) vs 1:1 Control 119 / 1,166 (10.2%, p = 7.76e-62)"
  - label: CO white-dwarf mass peak
    value: "M2 = 0.609 Msun (N=249, 163 NEW; Dwarfs 0.592, Giants 0.634; KS D=0.485, p=1.79e-7)"
  - label: orbital circularization
    value: "e_med = 0.100 vs 1:1 Control 0.228 at P ~ 905-940 d (two-sided MW p = 1.78e-5)"
  - label: dark-companion proof (a0/a1)
    value: "Intercept 1.004 at 1/plx -> 0 (N=65 AstroSpectroSB1; r=+0.456 vs 1/plx)"
  - label: cool post-CE discoveries
    value: "4 NEW DR4 binaries (P = 4.9-76.2 d, Teff < 6000 K, M2 = 0.61-0.71 Msun)"
  - label: massive dark companions
    value: "3 NEW DR4 Barium giants (M2 = 0.98-1.15 Msun; 5907..., 6399..., 2944...)"
  - label: archival preprint DOI
    value: "10.5281/zenodo.25418392"

links:
  - label: "Zenodo Preprint & Full Data Catalog (DOI: 10.5281/zenodo.25418392)"
    url: "https://doi.org/10.5281/zenodo.25418392"
  - label: "ESA Gaia DR4 Archive"
    url: "https://gea.esac.esa.int/archive/"
  - label: "DataCentral GALAH DR4 TAP"
    url: "https://datacentral.org.au/"

reproduce:
  command: "python3 findings/code/gaia-dr4-galah-dr4-barium-wd-orbits/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-galah-dr4-barium-wd-orbits/reproduce.py
      label: Zero-network pure-stdlib verification script
    - path: findings/code/gaia-dr4-galah-dr4-barium-wd-orbits/barium_wd_dr4_catalog.csv
      label: 249 high-significance Gaia DR4 astrometric Barium-WD binaries
    - path: findings/code/gaia-dr4-galah-dr4-barium-wd-orbits/control_1to1_dr4.csv
      label: Symmetric 1:1 matched solar-Ba control astrometric binaries (N=37)
    - path: findings/code/gaia-dr4-galah-dr4-barium-wd-orbits/headline_benchmarks.csv
      label: 11 zero-prior-art headline benchmark systems with 2,000-draw MC intervals
    - path: findings/code/gaia-dr4-galah-dr4-barium-wd-orbits/photocenter_a0_a1.csv
      label: Model-free AstroSpectroSB1 photocenter ratios a0,AU / a1
    - path: findings/code/gaia-dr4-galah-dr4-barium-wd-orbits/summary.json
      label: Full population statistics, tests, and partial-correlation audit
---

## Summary

We cross-match **1,166** clean $R = 28{,}000$ GALAH DR4 multi-element $s$-process stars ($[\mathrm{Ba/Fe}] \ge +0.80$ plus confirmed $\mathrm{Y}$, $\mathrm{La}$, or $\mathrm{Ce}$ enhancement; $3800 \le T_{\mathrm{eff}} \le 6700\text{ K}$; $\mathrm{SNR}_{\mathrm{CCD3}} \ge 35$) against ESA Gaia DR4 (`gaiadr4.nss_two_body_orbit`) and a strict 1:1 $(T_{\mathrm{eff}}, \log g, [\mathrm{Fe/H}], \varpi)$-matched solar-barium control ($N = 1{,}166$). Barium stars show a **$3.84\times$** Gaia DR4 binary enrichment ($457/1{,}166 = 39.2\%$ vs $119/1{,}166 = 10.2\%$, Fisher $p = 7.76 \times 10^{-62}$), with **$353/457$ ($77.2\%$)** newly discovered in Gaia DR4. Under symmetric quality cuts ($\mathrm{sig} \ge 20$, $0.30 \le M_2 \le 1.50\,M_\odot$), **249** astrometric Barium-WD binaries (**163 new**) peak sharply at $M_2 = 0.609\,M_\odot$ (dwarfs $N=130$: $0.592\,M_\odot$ [$0.564\text{--}0.630$]; giants $N=119$: $0.634\,M_\odot$ [$0.589\text{--}0.716$], two-sided $p = 3.92 \times 10^{-12}$) versus $0.525\,M_\odot$ ($0.433\text{--}0.792$, $N=37$, KS $D = 0.485$, $p = 1.79 \times 10^{-7}$), with $2.3\times$ eccentricity damping ($e_{\mathrm{med}} = 0.100$ vs $0.228$, two-sided $p = 1.78 \times 10^{-5}$).

## Eleven Zero-Prior-Art Benchmark Binaries (10 New in Gaia DR4)

| Class (Status) | Gaia DR4 Source ID | Solution | $P$ (d) | $e$ | $M_2$ [16–84\% MC] ($M_\odot$) | $[\mathrm{Fe/H}]$ | $[\mathrm{Ba}] / [\mathrm{Y}] / [\mathrm{La,Ce,Nd}]$ |
| :--- | :--- | :--- | ---: | ---: | :---: | ---: | :---: |
| Post-CE (NEW) | **3205634092177079552** | Orbital | 76.2 | 0.107 | **0.610** [0.561–0.654] | -0.76 | +1.38 / +0.97 / Ce +1.43 |
| Post-CE (NEW) | **3177827752348641152** | AstroSB1 | 13.4 | 0.044 | **0.657** ($M_{2,\mathrm{SB1}}(i)=0.50$) | -0.47 | +1.34 / +0.88 / Nd +1.02 |
| Post-CE (NEW) | **5279460459807630208** | SB1 | 4.9 | 0.045 | **$\ge 0.644$** ($K_1=59.3$) | -0.27 | +0.83 / +0.55 / Nd +0.22 |
| Post-CE (NEW) | **5027956417715567616** | Orbital | 50.7 | 0.340 | **0.711** [0.618–0.814] | -0.49 | +1.00 / +0.80 / — |
| Massive (NEW) | **5907306746297759104** | Orbital | 1486.4 | 0.214 | **1.145** [1.047–1.254] | -0.44 | +1.10 / +0.49 / La +0.96 |
| Massive (NEW) | **6399634213164684928** | Orbital | 1466.3 | 0.119 | **1.094** [0.997–1.195] | -0.53 | +0.93 / +0.67 / Ce +1.44 |
| Massive (NEW) | **2944861819909907072** | AstroSB1 | 1143.6 | 0.157 | **0.979** ($M_{2,\mathrm{SB1}}(i)=0.87$) | -0.75 | +0.97 / +0.76 / Ce +1.36 |
| CEMP-$s$ (DR3) | **5808566036578025600** | AstroSB1 | 990.5 | 0.161 | **0.702** [0.650–0.757] | -2.03 | +0.96 / +0.23 / La +1.07 |
| Metal-Poor (NEW) | **6665489420315018624** | Orbital | 1824.3 | 0.116 | **0.659** [0.579–0.751] | -1.36 | +0.92 / +0.32 / La +1.25 |
| Cand. CH (NEW) | **2960646133957774080** | Orbital | 2109.6 | 0.102 | **0.583** [0.546–0.624] | -1.13 | +1.18 / +0.99 / — |
| Cand. CH (NEW) | **4112670501504391168** | AstroSB1 | 1477.1 | 0.058 | **0.663** [0.610–0.718] | -0.92 | +0.89 / +1.04 / La +1.49 |

## Controls, Anti-Slop Checks & Caveats

- **Zero prior art:** $0/6$ hits across Norfolk+19, Escorza+19/23, Jorissen+19, Rekhi+24, and Shahaf+24, and $0$ OpenAlex citations on Gaia/2MASS IDs.
- **Model-free dark-companion proof & parallax ZP:** Across 65 catalog `AstroSpectroSB1` stars, $a_{0,\mathrm{AU}}/a_1 = 1.004 + (0.045\text{ mas})/\varpi$ ($r=+0.456$), confirming $l \approx 0$ while quantifying parallax-ZP sensitivity ($+0.025\text{ mas}$ lowers the 3 distant massive giants to $1.018, 0.958, 0.844\,M_\odot$).
- **Simpson's paradox & mass caveats:** Controlling for $(T_{\mathrm{eff}}, \log g, [\mathrm{Fe/H}], M_1)$ eliminates the apparent pooled $M_2$–$[\mathrm{Y/Fe}]$ anti-correlation ($t = -3.84 \to -0.11$). The $+0.042\,M_\odot$ dwarf–giant shift depends on GALAH's giant $M_1$ scale ($f_{M,0}$ medians $0.0917$ vs $0.0874$, $p=0.059$). Optical photometry alone cannot exclude inner WD+M / WD+WD triples around the 3 massive giants without UV follow-up; `2960...` and `4112...` lack measured $[\mathrm{C/Fe}]$.

**Preprint & Archive:** Zenodo DOI [`10.5281/zenodo.25418392`](https://doi.org/10.5281/zenodo.25418392) (submitted to *New Astronomy*, Subscription track).
