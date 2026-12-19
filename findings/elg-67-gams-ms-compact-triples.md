---
id: elg-67-gams-ms-compact-triples
name: "ELG-67: Three Gaia DR4 Main-Sequence Compact-Object Hierarchical Triple Candidates"
short_description: "3 Gaia DR4 MS compact-object triples (M2=1.21-1.34 Msun; 237 golden transits; 976-3,834 AU; full-MC vetted)"
subtitle: "ELG-67A (K0V+1.34 Msun, 976 AU) · ELG-67B (G9V+1.21 Msun, 3,834 AU, N_bg=0) · ELG-67C (F8V+1.21 Msun, 2,448 AU)"
claim: "A systematic search of 1,859 vetted Gaia DR4 GAMS Class-III compact-object binaries (391 main-sequence primaries from 4,175 Class-III systems) isolates three hierarchical triple candidates with main-sequence inner hosts and resolved co-moving outer companions at 976-3,834 AU: ELG-67A (2204857062397663872 + 2204857062400767104; K0V, 565 pc, P = 790.9 d, e = 0.184, M_2 = 1.335 M_sun MC / 1.336 M_sun catalog, 1.73 arcsec = 976 AU M2V tertiary), ELG-67B (4628704091899787776 + 4628704091899787904; G9V, 1,077 pc, P = 519.3 d, e = 0.391, M_2 = 1.213 M_sun, 3.56 arcsec = 3,834 AU G2V tertiary), and ELG-67C (5907341213417649280 + 5907341213405273216; F8V, 795 pc, P = 1,897.1 d, e = 0.260, M_2 = 1.207 M_sun MC / 1.214 M_sun catalog, 3.08 arcsec = 2,448 AU M1-2V tertiary). The inner binary of ELG-67A was previously refit as a Tier-B compact-object binary by Srivastava (2026, Zenodo 10.5281/zenodo.24886962, Table 3) without searching for wide companions; its 976 AU tertiary and both ELG-67B and ELG-67C are previously unreported. All three inner orbits are reproduced directly from 237 raw Gaia DR4 EpochAstrometryGoldenSample transits (rchi2 = 1.27-1.66 after per-CCD 3.5-sigma clipping; unclipped a_0 agrees within 0.004 mas; simultaneous 2-7psi 12-dof harmonic null dchi2 = 7.9-19.2; 5-fold CV RMSE 3.9x-17.6x lower than 3/5psi harmonics). Propagating full uncertainties over (a_0, plx, P, M_1, A_G +/- 0.15 mag) across 2,000 Monte Carlo draws excludes inner MS+MS binaries at +14.8 sigma solar / +13.1 sigma metal-rich / +12.6 sigma same-Z for ELG-67A (plus 0.60-0.85 M_sun WD+MS at +4.4 to +11.5 sigma) and +4.3 / +3.5 / +3.6 sigma for ELG-67B, whereas evolved ELG-67C drops to +2.3 sigma solar (p = 0.013) / +0.94 sigma metal-rich (p = 0.174) / +3.9 sigma same-Z. All three outer pairs match gaiadr4.nss_resolved_pair with 2.0-deg candidate-conditioned FAPs of 2.88e-7 (ELG-67A), <7.33e-7 at 95% CL (ELG-67B, N_bg = 0), and 2.93e-6 (ELG-67C). Astrometry alone cannot separate a low-mass neutron star from an ultra-massive ONe white dwarf, a tight double white dwarf, or (for ELG-67B/C) a massive WD+M-dwarf pair; multi-epoch optical spectroscopy is needed to confirm companion nature and outer-pair binding."
claim_type: new discovery
status: candidate
kind: compact-object-hierarchical-triple
uat:
- Astrometric binary stars
- Trinary stars
- Compact objects
- Multiple star evolution
moving: false
known_host: false
discoverer: '@pharaouk'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
coords:
  ra_deg: 333.383862
  dec_deg: 62.079539
  epoch_mjd: 57936.375
identifiers:
- ELG-67
- ELG-67A
- 2MASS J22133211+6204463
- Gaia DR4 2204857062397663872
- Gaia DR4 2204857062400767104
- ELG-67B
- VHS J035126.57-753918.9
- Gaia DR4 4628704091899787776
- Gaia DR4 4628704091899787904
- ELG-67C
- VHS J150217.96-451522.5
- Gaia DR4 5907341213417649280
- Gaia DR4 5907341213405273216
images:
  cutout: findings/assets/elg-67-gams-ms-compact-triples/cutout.webp
  cutout_label: "Pan-STARRS1 irg cutout (30 x 30 arcsec; north up, east left) of flagship ELG-67A (2MASS J22133211+6204463, K0V + 1.34 M_sun dark companion at 565 pc) with its resolved M2V tertiary 1.73 arcsec WSW (976 AU)."
  figure: findings/assets/elg-67-gams-ms-compact-triples/figure.webp
  figure_caption: "Four-panel offline verification of ELG-67A, ELG-67B, and ELG-67C. (a) Observed 5-parameter-subtracted along-scan orbital displacement versus 12-parameter Keplerian model across 237 raw Gaia DR4 EpochAstrometryGoldenSample transits (rchi2 = 1.27, 1.66, 1.38). (b) Contiguous 5-fold cross-validation RMSE comparing 5p, 3/5psi harmonic, cubic polynomial, and 12-parameter orbital models. (c) Astrometric mass-ratio function A (error bars include M_1 uncertainty) versus M_1 against ZAMS single-MS and inner MS+MS boundaries (solar and +0.4 mag metal-rich; per-system exclusions in the text use full MC over observed M_G0). (d) Conditional 100,000-draw Monte Carlo outer-triple survival curves P(bound | v_rec) evaluated at present-day separation for circular (solid) and thermal (dashed) pre-kick outer orbits."
summary_rows:
- label: ELG-67A (flagship K0V triple)
  value: "M_2 = 1.335 M_sun (cat 1.336) · 976 AU M2V · MC MS+MS +14.8 sigma"
  dim: "P=790.9 d, 565 pc; 82 transits (rchi2=1.27, 2-7psi dchi2=19.2/12); full-MC excludes 0.85 M_sun WD+MS (+4.4 sigma); 2-deg FAP=2.9e-7; inner binary in Srivastava (2026)"
- label: ELG-67B (zero-background triple)
  value: "M_2 = 1.213 M_sun · 3,834 AU G2V · N_bg(2 deg) = 0"
  dim: "P=519.3 d, 1,077 pc; 74 transits (rchi2=1.66; 1.18 & e=0.226 without 1 outlier); full-MC MS+MS +4.3/+3.5 sigma; VHS Ks=14.00; 95% UL FAP <7.3e-7"
- label: ELG-67C (evolved F8V triple)
  value: "M_2 = 1.207 M_sun (cat 1.214) · 2,448 AU M1-2V · DiverseJerk"
  dim: "P=1,897 d, 795 pc; 81 transits (rchi2=1.38); full-MC MS+MS +2.3/+0.94/+3.9 sigma (solar/MR/same-Z); 29-epoch RVS K_1=+10.3+/-5.23 scaled (1.97 sigma, p=0.059)"
- label: conditional recoil limits
  value: "v_rec(90%) < 1.09-2.15 km/s (present-day separation)"
  dim: "dv_tan = 0.45-1.13 km/s < v_esc = 1.20-2.20 km/s; ignores post-kick orbital expansion; NS vs ONe WD / WD+WD remains open"
reproduce:
  command: "python3 -I findings/code/elg-67-gams-ms-compact-triples/verify_elg67.py"
  files:
  - path: findings/code/elg-67-gams-ms-compact-triples/verify_elg67.py
    label: Pure-NumPy offline verifier (no SciPy required; 237-transit Keplerian refit, 2-7psi harmonic null, 5-fold CV, LOO jackknife, full RVS audit with Student-t p-values, 2,000-draw full-MC MS+MS & WD+MS exclusions, 2-deg FAP table, 100k-draw recoil MC; optional matplotlib figure rendering)
  - path: findings/code/elg-67-gams-ms-compact-triples/data_bundle.json
    label: Frozen primary archive data (237 EpochAstrometryGoldenSample transits, 67 RvsEpochParametersSingle rows, NSS/GAMS/VHS/PS1/ZTF/2-deg counts & quality flags; 34 KB)
  - path: findings/code/elg-67-gams-ms-compact-triples/results.json
    label: Full verified numerical output ledger generated by verify_elg67.py
  data_inputs: "ESA Gaia DR4 (gaia_source, nss_two_body_orbit, nss_masses, rvs_two_body_orbit, nss_resolved_pair, nss_multiplicity, all_source_astrometry, all_source_photometry, ap_xp, EpochAstrometryGoldenSample, RvsEpochParametersSingle, EpochPhotometry via TAP/CDN77); Shahaf et al. (2026) GAMS Class-III (tap.gams-triage.org); Pan-STARRS1 DR2; VISTA VHS DR5; 2MASS PSC; AllWISE; SNAD ZTF DR24; IRSA Schlafly & Finkbeiner dust maps."
credit:
  observed_by: "ESA Gaia (DPAC), Pan-STARRS1, VISTA VHS, Zwicky Transient Facility (ZTF), 2MASS, NASA WISE"
  measured_by: "Farouk Elghamry (@pharaouk)"
  found_by: "Farouk Elghamry (@pharaouk)"
data:
  survey: "Gaia DR4, GAMS Class-III, Pan-STARRS1 DR2, VISTA VHS DR5, ZTF DR24, 2MASS"
  release: "Gaia DR4 (Dec 2026), GAMS DR4 (Dec 2026), PS1 DR2, VHS DR5, ZTF DR24"
  usage_rules: "Public ESA Gaia DR4 TAP/CDN77, GAMS TAP, MAST Pan-STARRS1, Harvard VizieR VISTA VHS DR5, and SNAD ZTF."
known_check:
  date: '2026-12-20'
  sources:
  - "OpenAlex and Zenodo full-text/DOI search: identified Srivastava (6 Dec 2026, 10.5281/zenodo.24886962 / record 24886963, Table 3, p. 8) reporting an independent DR4 epoch-astrometry refit of inner binary 2204857062397663872 (Tier B, M_2^50% = 1.31 M_sun) without wide-companion search; 0 OpenAlex/Zenodo hits on tertiary 2204857062400767104 or any ELG-67B/ELG-67C IDs"
  - "macrogrants/skydex live findings directory (1,000+ entries), open PRs, and local repo (0 hits on all 6 IDs; excluded prior SkyDex finding gaia-dr4-dark-2682965155260322688)"
  - "gaiadr4.bh_two_body_orbit, gaiadr3.nss_two_body_orbit, El-Badry et al. (2021) J/MNRAS/506/2269, WDS, MSC, ROSAT 2RXS, eRASS1, NVSS, SIMBAD (0 hits)"
  result: "Inner binary ELG-67A (2204857062397663872) was previously listed as a Tier-B Gaia DR4 binary in Srivastava (2026, Zenodo 10.5281/zenodo.24886962, Table 3), and all three inner binaries appear in Shahaf et al. (2026) GAMS Class-III with outer pairs in gaiadr4.nss_resolved_pair. None of the three have been reported or vetted as compact-object hierarchical triples, and neither ELG-67B nor ELG-67C appears in prior literature or SkyDex."
reported_to: "not yet"
---

## Evidence
- **Sweep, exclusions, and prior art:** From `4,175` Gaia DR4 GAMS Class-III binaries (Shahaf et al. 2026), we filtered `1,859` vetted candidates ($p_{\rm tr}<0.01$, $p_{\rm MS}<0.01$, significance $\ge 10$, $M_{2,\min}\ge 1.20\,M_\odot$), including `391` MS/subgiant primaries, and queried Gaia DR4 within $80\,\mathrm{kAU}$ (`54` isolated MS triples). Vetting excluded `2682965155260322688` (prior SkyDex `gaia-dr4-dark-2682965155260322688`), red giant `6046605283164765312` (`ORBITAL_LIA_M1` $\beta = 0.0424\;[0.0248,0.0530]$), and `5768648438723521792` (`ampl35 = 7.27`, null RVS). Three triples survive (**ELG-67A/B/C**). Srivastava (6 Dec 2026, `10.5281/zenodo.24886962`, Table 3) independently refit the `ELG-67A` inner binary (`2204857062397663872`, Tier B, $M_2^{50\%}=1.31\,M_\odot$) without wide-companion search; novelty here is the **triple identification** (`ELG-67A + ...7104`) plus unpublished **ELG-67B/C**.

| Parameter | ELG-67A | ELG-67B | ELG-67C |
|---|---|---|---|
| Host / Tertiary ID | `2204857062397663872` / `...7104` | `4628704091899787776` / `...7904` | `5907341213417649280` / `...3216` |
| $G$ / $K_s$ / $d$ (pc) | $14.96$ / $12.72$ / $564.6$ | $15.92$ / $14.00$ (VHS) / $1{,}076.8$ | $13.66$ / $11.94$ (VHS) / $795.1$ |
| $P$ (d) / $e$ / $a_0$ (mas) | $790.9$ / $0.184$ / $2.336\pm0.021$ | $519.3$ / $0.391$ / $0.867\pm0.046$ | $1{,}897.1$ / $0.260$ / $2.649\pm0.024$ |
| $M_1$ / $M_2$ MC (cat) [$M_\odot$] | $0.870$ / $1.335$ ($1.336$) | $0.892$ / $1.213$ ($1.213$) | $1.046$ / $1.207$ ($1.214$) |
| $\mathcal{A}$ / Full-MC MS+MS | $0.825\pm0.015$ / $+14.8/+13.1/+12.6\sigma$ | $0.767\pm0.050$ / $+4.3/+3.5/+3.6\sigma$ | $0.692\pm0.021$ / $+2.3/+0.94/+3.9\sigma$ |
| AL ($N$ / $r\chi^2$ / 2–7$\psi$) | `82` / $1.27$ / $\Delta\chi^2=19.2$ | `74` / $1.66$ / $\Delta\chi^2=8.2$ | `81` / $1.38$ / $\Delta\chi^2=7.9$ |
| Outer sep / $s$ / Type | $1.73''$ / $976$ AU / M2V ($G=18.2$) | $3.56''$ / $3{,}834$ AU / G2V ($G=14.8$) | $3.08''$ / $2{,}448$ AU / M1–2V ($G=18.9$) |
| $\Delta\varpi$ / $\Delta v_{\rm tan}$ vs $v_{\rm esc}$ | $1.08\sigma$ / $1.13$ vs $2.20$ km/s | $1.17\sigma$ / $0.45$ vs $1.20$ km/s | $0.47\sigma$ / $0.54$ vs $1.40$ km/s |
| $2^\circ$ FAP (cand / $\times 391$ / 80k) | $2.9\times10^{-7}$ / $1.1\times10^{-4}$ / $0.53$ | $<7.3\times10^{-7}$ / $<2.9\times10^{-4}$ / $<0.12$ | $2.9\times10^{-6}$ / $1.1\times10^{-3}$ / $0.98$ |

- **Raw `EpochAstrometryGoldenSample` (`237` transits):** Per-CCD $3.5\sigma$ MAD clipping retains all `82/74/81` transits (`0` multipeak/blended; removing `12/2/3` gated/outlier CCDs; raw unclipped $a_0 = 2.320, 0.881, 2.648$ mas matches clipped $2.324, 0.885, 2.651$ mas; `ELG-67A` $r\chi^2: 9.67 \to 1.27$). All three pass simultaneous `2-7psi` (12 dof) and acceleration ($\Delta\chi^2 = 0.05\text{--}0.27$) nulls, LOO jackknives, and 5-fold CV (`3.9x-17.6x` better than `3/5psi`). **ELG-67B caveat:** catalog `bic = -0.77`, and dropping its $4.79\sigma$ transit ($t=2966.23$) lowers $r\chi^2$ to $1.18$ and shifts $e$ to $0.226$ ($a_0=0.871$ mas, $P=517.7$ d intact).
- **Full-MC inner-binary exclusion (`2,000` draws over $a_0,\varpi,P,M_1,A_G\pm0.15$):** Table lists solar / $+0.4$ mag metal-rich / same-Z MS+MS exclusions. **ELG-67A** also excludes `0.60/0.70/0.85 M_sun` WD+MS pairs at $+11.5/+8.5/+4.4\sigma$ (`1.00 M_sun`: $+0.70\sigma$). **ELG-67B** excludes MS+MS at $p \le 0.0005$. For evolved **ELG-67C** ($M_{G,0}=3.78$, $0.48$ mag above $1.046\,M_\odot$ ZAMS; `FLAME` $1.21\,M_\odot$), propagating $\sigma(M_1)=0.080\,M_\odot$ yields $+2.3\sigma$ ($p=0.013$, solar) and $+0.94\sigma$ ($p=0.174$, MR), reaching $+3.9\sigma$ only for same-Z pairs; `0.70-1.00 M_sun` WD+M pairs remain allowed on `ELG-67B/C`.
- **RVS, photometry, and flag disclosures:** Live `nss_two_body_orbit` has `rv_used = 1` on `ELG-67A/C` (coupling `rvs_two_body_orbit` to astrometry). On **ELG-67C**, trimming `3` $>80\,\mathrm{km\,s^{-1}}$ outliers (all `32` uncut: $K_1=-24.5\pm29.8$, $r\chi^2=89.4$) leaves `29` epochs at $K_1 = +10.32 \pm 3.22$ formal / $\pm 5.23$ scaled ($1.97\sigma$, $p=0.059$, LOO $[+7.64,+12.17]$; `20` `rv_validity_flag=True`: $+12.32\pm6.51$, $1.89\sigma$, $p=0.075$; `18` trimmed: $+9.08\pm4.21$ scaled, $2.16\sigma$, $p=0.047$, $r\chi^2=1.34$), consistent with dark $11.13\,\mathrm{km\,s^{-1}}$ at marginal significance. `ELG-67A` single-epoch RVS is uninformative (`0/32` valid; $13$ rows $+5.75\pm14.41$ scaled); `ELG-67B` has `0/40` finite rows. `ELG-67A/C` hosts carry `phot_variable_flag = VARIABLE` (`const_prob` $9\times10^{-37}$, $9\times10^{-15}$) despite `0.24-0.51` mmag harmonics and `1.3-3.9` mmag scatter (`327` ZTF DR24 epochs on `ELG-67A` show no eclipses). Proximity perturbs Gaia measurements on `ELG-67B` host (`52/61` BP/RP contaminated; `VISTA VHS DR5` resolves $K_s=14.000$), `ELG-67A` tertiary (`RUWE=1.42`, `gof_al=10.2`, `excess_noise=0.84` mas, `ipd_harm=0.48`, `29/28` BP/RP contaminated), and `ELG-67C` tertiary (`78/78` BP/RP contaminated; `VHS` $J-K_s=0.685$).

## Measured
All orbital, RVS, full-MC, FAP, and recoil outputs are recorded in `results.json` and reproduced offline by pure-NumPy `verify_elg67.py`.

## Inferred
- **Companion nature:** Masses ($1.21\text{--}1.34\,M_\odot$) span the low-mass NS / ONe WD boundary; astrometry alone leaves open an NS, ONe WD, tight WD+WD pair, massive WD+M pair (`ELG-67B/C`), or metal-rich MS+MS (`ELG-67C`).
- **Conditional recoil limits:** Evaluated at present-day separation without post-kick orbital expansion (100,000-draw MC), conditional 50th/90th-percentile $v_{\rm rec}$ limits are $< 0.78/2.15$ (circular) and $< 0.83/2.02\,\mathrm{km\,s^{-1}}$ (thermal) for `ELG-67A`; $< 0.41/1.16$ and $< 0.44/1.09$ for `ELG-67B`; and $< 0.48/1.35$ and $< 0.52/1.27$ for `ELG-67C` (zero-Blaauw natal-kick scaling $\times 1.65\text{--}1.87$: $v_{\rm kick,90} < 1.89\text{--}3.55\,\mathrm{km\,s^{-1}}$; expansion, Blaauw cancellation, or dynamical capture relax these bounds).
- **Spectroscopic test:** Two to four optical spectra ($R \sim 5{,}000\text{--}20{,}000$, $\mathrm{SNR}\sim 30$, $2\text{--}8\,\mathrm{m}$-class facilities) spanning quadrature would measure $K_1$, check for `SB2` lines, and test $|v_{\rm com} - \mathrm{RV}_3| < v_{\rm esc} = 1.20\text{--}2.20\,\mathrm{km\,s^{-1}}$.

## Confidence
High confidence in all three inner astrometric orbits (`237` golden transits, `2-7psi` nulls) and in `ELG-67A` (`+12.6` to `+14.8\sigma`) and `ELG-67B` (`+3.5` to `+4.3\sigma`) full-MC MS+MS exclusions. Disclosed caveats: `ELG-67C` full-MC MS+MS exclusion is `2.3\sigma` solar (`0.94\sigma` MR) with `flags` bits `[49, 54, 55]` at $P/T_{\rm DR4}=0.94$; `ELG-67B` has `bic = -0.77` and outlier-sensitive $e$; `ELG-67A` tertiary has `RUWE = 1.42`; full `80 kAU` FAPs ($0.12\text{--}0.98$) motivate outer-pair RV confirmation.

## Left out
- Ground spectra (none in LAMOST/APOGEE/GALAH/RAVE/DESI DR1) and UV/X-ray imaging (none in 2RXS/eRASS1/NVSS).
- Per-CCD (2,084-row) `EpochAstrometryGoldenSample` arrays are summarized as transit-level clean/raw averages in `data_bundle.json` (`34 KB`).
