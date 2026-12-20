---
id: gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit
name: Gaia DR4 × DESI DR1 6D Cold-Stream Subhalo Audit & Calibrated Null
short_description: 'Five-model 6D Gaia DR4 x DESI DR1 audit of 5 streams: GD-1 recovered, 0/10 real FPs, 0 new kinks (< 6.1x CDM)'
claim: >-
  A unified 6D five-model competing-hypothesis audit combining ESA Gaia DR4 astrometry and RVS radial velocities with DESI DR1 Milky Way Survey spectroscopy (1,247 6D members: 1,138 DESI DR1 + 123 Gaia RVS, 14 in both) across GD-1, Orphan-Chenab, Palomar 5, Triangulum, and Ophiuchus pits compact NFW subhalo impulses and detached spurs (M3) against smooth orbits (M0), empirical Gaia scan-law/dust/bright-star/DESI-tile completeness (M1), known baryonic warps and bar fanning (M2: LMC, Galactic bar, Sgr), and epicyclic feathering (M4). On a pre-registered 28-case blinded independent-generator benchmark frozen before unblinding, the decision rule achieves 9/14 TPR (6/6 for 10^7.1-7.5 M_sun), 0/14 FPR across M1/M2/M4 impostors, ROC-AUC = 0.9490, and 0.0 data leakage across 14 folds. On real sky it recovers the GD-1 -40 deg benchmark in the baseline-matched 53 deg window [-68, -15] (dBIC = +20.56, 8.64-sigma detached spur, bidirectional Even<->Odd transfer +9.27/+16.33, 2-radius concealment pass), rejects 10/10 real negative controls and 5/5 named traps (0.0% real FPR), resolves Triangulum's prior -2.52-sigma RV lead into a null while exposing M33 proper-motion contamination, and detects zero uncatalogued 6D subhalo kinks across 50.51 kpc of combined unprobed stream arc (including the previously unprobed Northern Orphan-Chenab arm at phi1_K19 in [+60, +125] deg), setting a 95% CL upper limit of f_sub < 6.11x CDM (5.48x CDM using variable-distance transverse arcs across the 3 constraining streams) at 10^7.0 M_sun.
claim_type: null-result
status: finding
kind: tidal-stream-kink-audit
topic: galactic
moving: false
hunt: tidal-stream-kinks
uat:
- Stellar streams
- Milky Way dark matter halo
- Milky Way stellar halo
- Cold dark matter
- Radial velocity
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/figure.webp
  figure_caption: 'Five-model 6D Gaia DR4 x DESI DR1 cold-stream subhalo audit: (A) GD-1 [-68, -15] deg benchmark recovery showing Gaia DR4 dphi2, 6D DESI/RVS members, M3 detached +1.10 deg spur (dBIC = +20.56, 8.64-sigma), v_GSR residuals, and DESI tile gaps; (B) unprobed Northern Orphan-Chenab 6D tracks (N = 200 on-stream members in exact Koposov+19 phi1_K19 = phi1_frame + 15.003 deg) consistent with smooth M0/M2 LMC warp (p_global = 0.400); (C) 28-case blinded synthetic ROC (AUC = 0.949, 9/14 TP, 0/14 FP) and real-control dBIC bars (0/10 real negs, 0/5 traps FP); (D) forward-modelled p_det(M_sub) curves (showing Pal 5 M2 bar-degeneracy turnover) and combined 95% CL upper limits peaking at f_sub < 6.11x CDM (5.48x variable-d) at 10^7.0 M_sun.'
coords:
  ra_deg: 152.5
  dec_deg: 24.5
identifiers:
- Orphan-Chenab
- GD-1
- Palomar 5
- Triangulum
- Ophiuchus
summary_rows:
- label: Northern 6D streams
  value: Gaia DR4 astrometry/RVS x DESI DR1 MWS (1,247 6D members)
  dim: 5-model competing-hypothesis subhalo kink & gap audit
- label: Verdict
  value: Calibrated null (0 uncatalogued 6D kinks; < 6.11x CDM at 10^7 M_sun)
  dim: GD-1 -40 deg benchmark recovered; 0/10 real negative FPs; Triangulum M33 & RV lead resolved
reproduce:
  command: python3 findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/reproduce.py
  files:
  - path: findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/reproduce.py
    label: Pure-stdlib offline verification script (SHA-256 seals, 6D counts, ROC-AUC, real controls, 95% CL limits)
  - path: findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/streams_summary.csv
    label: Five-stream 6D catalog counts, coordinate conventions, arcs, metallicities, and systematics flags
  - path: findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/competing_models_summary.csv
    label: 5-model BIC and attribution summary across 12 real controls, 5 named traps, GD-1 benchmark, and 18 scan windows
  - path: findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/blind_challenge_unblinded.csv
    label: Unblinded 28-case independent-generator synthetic challenge table (scores, mass tiers, outcomes)
  - path: findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/subhalo_mass_limits.csv
    label: Forward-modelled per-stream p_det(M_sub) and combined 95% CL CDM upper limits
  - path: findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/modeling_experiment.json
    label: Sealed modeling-experiment/v1 audit bundle (0.0 leakage, 480 injections)
  data_inputs: ESA Gaia DR4 GaiaSource & TotalGalacticExtinctionMap (5 stream corridors, 105.4M sources, G <= 20.5); NERSC DESI DR1 MWS iron v1.0 VAC (mwsall-pix-iron.fits, 6,101 observed tiles, RVS_WARN=0); IRSA SFD98 dust; Mateu (2023) galstreams tracks.
credit:
  observed_by: ESA Gaia DR4 and DESI Collaboration DR1 Milky Way Survey (NERSC public archive)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: ESA Gaia DR4; DESI DR1 MWS
  release: Gaia DR4; DESI DR1 iron v1.0; Mateu (2023) galstreams
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources:
  - All 8 prior Skydex tidal-stream-kinks entries (ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit, ls-dr10-desi-gaia-dr4-stream-kinks-competing-models, gaia-dr4-31-untouched-streams-subhalo-audit, gaia-dr4-23-stream-kinks-and-kshir-n1, and single-stream Sylgr/Gaia-1/Gaia-6/Ylgr findings)
  - Published perturbation literature (Bonaca+19/20, Valluri+25 for GD-1; Koposov+19/23 & Lilleengen+23 for Orphan-Chenab; Erkal+17, Pearson+17, Bonaca+20 for Pal 5; Patrick+22 for Triangulum; Caldwell+20 for Ophiuchus)
  - Mateu (2023) galstreams library and SFD98 / Gaia TGE extinction maps
  result: Zero prior Skydex audits on Orphan-Chenab; first joint 6D Gaia DR4 x DESI DR1 subhalo-kink audit of Northern Orphan-Chenab (predominantly north of S5 Dec < 0), Pal 5 (prior 23-stream audit lacked DESI RVs), and GD-1 unprobed wings; explicitly credits published GD-1 -40 deg benchmark and resolves Triangulum's prior -2.52-sigma RV lead.
---

## Evidence

Prior Skydex `tidal-stream-kinks` entries used Southern DECam photometry (`ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit`), single streams (`Sylgr`, `Gaia-1`, `Gaia-6`, `Ylgr`, `Kshir`), Gaia-only 5D astrometry (23- and 31-stream audits), or a narrow GD-1 core and tentative Triangulum RV lead (`ls-dr10-desi-gaia-dr4-stream-kinks-competing-models`). None combined Gaia DR4 astrometry with DESI DR1 Milky Way Survey (`MWS`) spectroscopy across the unprobed Northern Orphan-Chenab arm (north of S5's $\delta < 0^\circ$ footprint) or Palomar 5's tidal tails.

Cross-matching Gaia DR4 (`105.4M` sources) with DESI DR1 MWS (`RVS_WARN = 0`, `< 1"`) yields **1,247 6D members** (`1,138` DESI + `123` Gaia RVS, `14` shared) across GD-1, Orphan-Chenab, Pal 5, Triangulum, and Ophiuchus. Exact frames ensure `< 0.05°` reproducibility: Orphan-Chenab uses $\phi_{1,\mathrm{K19}} = \phi_{1,\mathrm{frame}} + 15.003^\circ$ (`RMS = 0.017°`, $\Delta\phi_2 = +0.250^\circ$; Northern DESI $\phi_{1,\mathrm{frame}} \in [+45^\circ, +110^\circ] = \phi_{1,\mathrm{K19}} \in [+60^\circ, +125^\circ]$), and Pal 5 uses $\phi_{1,\mathrm{frame}} = +\phi_{1,\mathrm{E17}} = -\phi_{1,\mathrm{PW18}} - 0.045^\circ$ (trailing `> 0`, leading `< 0`).

Across counts, $\phi_2$, $\mu_{\phi_2,\mathrm{corr}}$, and $v_{\mathrm{GSR}}$, we continuously optimize five competing models: smooth orbit (`M0`), empirical Gaia scan-law/dust/bright-star/DESI-tile completeness (`M1`), baryonic LMC/bar warps (`M2`), compact NFW subhalo impulse/detached spur (`M3`), and epicyclic feathering (`M4`). Detection requires $\Delta\mathrm{BIC}(M_3\text{ vs best rival}) > +10$, $\Delta\ln\mathcal{L}_{\mathrm{phase}} > 4$, and dual-channel coherence (`dll_n > 1.5` with `dll_phase > 4`, or `dll_spatial > 4` with `SNR_vel >= 2`).

- **Blinded 28-case benchmark:** Frozen pre-unblinding, the rule scores **`9/14` TP (`64.3%`: `6/6` at $10^{7.1\text{--}7.5}\,M_\odot$, `3/5` at $10^{6.6\text{--}7.1}\,M_\odot$, `0/3` below $10^{6.6}\,M_\odot$)**, **`0/14` FP** across `M1/M2/M4`, **`ROC-AUC = 0.9490`**, and **`0.0` leakage** (14 folds). All FNs have $|\Delta\phi_2| \le 0.189^\circ$ vs TPs $\ge 0.469^\circ$.
- **Real controls (`0/10` FPs) & sim-to-real gap:** All `10/10` real negatives (`4 M2`, `4 M1`, `2 M0`) and `5/5` traps (DESI tile gap, M5, Pal 5 gaps, M33) give `0.0%` FPR. On baseline-matched GD-1 (`[-68°, -15°]`), `M3` recovers the $-40^\circ$ gap and $+1.10^\circ$ spur ($\Delta\mathrm{BIC} = +20.56$, $8.64\sigma$; Even $\leftrightarrow$ Odd `+9.27/+16.33`; 2-radius concealment passes), yielding `real TPR = 50%` (`1/2`, `ΔTPR = +14.3 pp`).
- **Uncatalogued 6D scan (`0/18` hits):** Sliding 6D permutation scans (`4°–10°`, `2,000` trials) find zero new kinks. Northern Orphan-Chenab (`N = 200` on-stream) is smooth ($p_{\mathrm{global}} = 0.400$; `N = 153`: $0.975$). Pal 5 shows no 6D kick at Erkal+17's $-3.6^\circ$ ($\Delta v_{\mathrm{GSR}} = +3.60\text{ km s}^{-1}, p = 0.150$) or $+8.4^\circ$ ($+0.49\text{ km s}^{-1}, p = 0.783$). On Triangulum (`13` verified 6D members, Gaia on/off `1.01`), M33 at $(\phi_1, \phi_2) = (-1.21^\circ, +0.86^\circ)$ holds `41.2%` of core Gaia stars within $2^\circ$; masking $r_{\mathrm{M33}} < 2^\circ$ flips the $\mu_{\phi_2}$ step (`-0.067` to `+0.089 mas yr⁻¹`), and linear RV detrending erases the prior $-2.52\sigma$ lead ($t = 0.39, p = 0.703$).

## Measured

| Stream | Role | $N_{6\mathrm{D}}$ (DESI/RVS) | Arc ($^\circ$/kpc) | $\Delta\mathrm{BIC}$ | Rival / Cause | $M_{50\%}$ |
|---|---|---:|---:|---:|---|---:|
| `GD-1` (`-40°`, $53^\circ$) | Benchmark | 394 (363/37) | 40.0/5.76 | **+20.56** | `M3` spur ($8.6\sigma$) | $10^{7.40}$ |
| `Orphan-Chenab` (N) | Unprobed 6D | 279 (249/32) | 65.0/27.50 | −41.93 | `M0/M2` LMC warp | $10^{7.17}$ |
| `Pal 5` (excl. core) | 6D kick test | 529 (513/22) | 21.8/8.17 | −44.73 | `M0/M2` bar, M5 | $10^{6.81}$ |
| `Triangulum` | Lead check | 31 (13/18) | 20.0/9.08 | −32.85 | `M0`; M33 crowding | — |
| `Ophiuchus` | `M2` control | 14 (0/14) | 0.0/0.00 | −32.28 | `M1/M2` bar fan | — |

## Inferred

From `480` forward-modelled Erkal & Belokurov (2015) NFW 6D impulse injections on real Gaia DR4 $\times$ DESI DR1 backgrounds (`24` MC $\times$ `5` mass bins $\times$ `4` streams), zero new detections across `50.51 kpc` (`49.87 kpc` true transverse arc across 3 constraining streams) bound subhalo abundance relative to fiducial CDM ($N_{\mathrm{CDM}} = 0.25\,(L/10\text{ kpc})(T/3\text{ Gyr})(M/10^7\,M_\odot)^{-0.9}$) to **`f_sub < 6.11× CDM` (`5.48×` variable-$d$)** at $10^{7.0}\,M_\odot$, `10.12×` (`11.65×`) at $10^{6.5}\,M_\odot$, `13.95×` (`11.38×`) at $10^{7.5}\,M_\odot$, and `32.33×` (`25.57×`) at $10^{8.0}\,M_\odot$ (95% CL). Northern Orphan-Chenab alone reaches `< 2.61/1.63/1.25` encounters per `10 kpc` at $10^{7.0/7.5/8.0}\,M_\odot$.

## Confidence

High confidence in the `0/10` real negative FPR, `0.0` leakage, GD-1 recovery, Triangulum M33 diagnosis, and Northern Orphan-Chenab null. Four caveats apply: (1) on Pal 5's `7.57 kpc` unmasked arc, $\ge 10^{7.5}\,M_\odot$ impacts become degenerate with `M2` bar fanning ($p_{\mathrm{det}}$ drops `0.625` to `0.25`); (2) Triangulum ($p_{\mathrm{det}} \le 0.125$) and Ophiuchus (`0` DESI core stars) are unconstraining nulls; (3) Northern Orphan's distance gradient (`18.2–52.2 kpc`) tightens the peak limit from `6.11×` to `5.48× CDM`; and (4) CDM normalization carries ~2× uncertainty from baryonic disk disruption vs 4–5 Gyr ages.

## Left out

- GD-1's tight $30^\circ$ window (`[-55°, -25°]`) gives $\Delta\mathrm{BIC} = +2.91$ (beats rivals at $-40.0^\circ$, below `+10`), and widening to $|\phi_2| < 4^\circ$ dilutes the spur (`open_lead` perturbation note).
- Galactic-plane zones (Orphan-Chenab $\phi_{1,\mathrm{frame}} \in [-29^\circ, -2^\circ]$, GD-1 $\phi_1 < -91.5^\circ$) and Pal 5's core ($|\phi_1| < 0.8^\circ$) are masked.

## Open questions

- **DESI DR2/DR3 + Gaia DR5:** Doubling 6D spectroscopy across Northern Orphan-Chenab and GD-1's leading wing will push $M_{50\%}$ below $10^{6.7}\,M_\odot$ toward `~2× CDM`.
- **Deep Triangulum spectroscopy:** Targeting $g > 20.5$ MSTO stars outside $r_{\mathrm{M33}} < 2^\circ$ will lift Triangulum out of the unconstraining regime.

## Reproduce

Run `python3 findings/code/gaia-dr4-desi-dr1-6d-stream-kinks-subhalo-audit/reproduce.py` (pure Python 3 stdlib, offline) to verify cryptographic seals, 5-stream 6D counts (`1,247`), blind ROC-AUC (`0.9490`), `0/10` real FPs, Triangulum M33/RV checks, and 95% CL mass-function limits.

## Corrections

- **2026-12-19:** Initial submission.
