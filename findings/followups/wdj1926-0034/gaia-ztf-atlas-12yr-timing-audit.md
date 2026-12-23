---
parent: wdj1926-0034
id: gaia-ztf-atlas-12yr-timing-audit
title: "Gaia DR4 + ZTF + ATLAS confirm 298.31 s spin-up (0/300 MC), but 11σ non-steady fddot disfavors clean GR DWD"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Independent ZTF, ATLAS (incl. out-of-sample 2025–2026), and Gaia DR4 timing confirm the 298.31 s shortening period (0/300 MC in each survey). However, 12-yr Gaia+ZTF+ATLAS timing breaks steady GR inspiral at ~11σ (fddot ~ 30,000x GR), favoring an accreting IP or wide triple."
images:
  figure: findings/followups/wdj1926-0034/assets/gaia-ztf-atlas-12yr-timing-audit/diagnostic.webp
  figure_caption: "Top-left: Folded ZTF g & r 2-harmonic waveforms (p2p 0.49/0.42 mag). Top-center: 2D (f, df/dt) cycle-slip ridge map cleanly isolating Pdot = -8.87e-12 s/s (Delta gain +284). Top-right & Bottom-left: 12-yr frequency drift and O-C residuals across Gaia DR4 (2014–2019), ZTF (2018–2025), and ATLAS showing ~11σ non-steady spin-up (cubic/Roemer Delta chi2 = -127). Bottom-center: Independent ATLAS & Gaia DR4 folded curves. Bottom-right: Constant-P MC null tests (N=300 each)."
evidence:
  - label: "3-survey confirmation of 298.31 s spin-up"
    value: "Verified BJD_TDB timestamps to max 0.076 s. Constant-P injection Monte Carlos (N=300 each) yield 0/300 false positives independently in ZTF (Delta gain 283.6 vs max 10.5, survives all 8 LOSO drops), Gaia DR4 alone (2014–2019, Delta gain 35.9 vs max 15.5, Pdot = −5.01e-12 s/s), and ATLAS (Delta gain 29.7 vs max 21.4; empirical 7.2σ at fixed ZTF ephemeris and 3.0σ empirical out-of-sample in 2025–2026)."
  - label: "11σ non-steady spin-up breaks clean GR DWD"
    value: "Gaia DR4 (2014–2019) spun up nearly 2x slower (−5.0e-12 s/s) than ZTF 2018–2025 (−8.9e-12 s/s), and ZTF's 8 seasonal O−C residuals show chi2 = 28.7/7 dof (RMS 11.3 s, incl. a +21.7 ± 6.6 s 2021 excursion seen in both g and r). Adding a cubic term (fddot = +2.09e-10 c/d^3, ~30,000x GR) or 15–33 yr Roemer orbit improves the joint fit by Delta chi2_scaled = 127.5–133.8 (~11σ), lifting Gaia gain from 36.2 to 131.9."
  - label: "Ultra-blue SED rules out ZZ Ceti / DBV"
    value: "While Gaia DR4 RP has low SNR (1.65), 785-epoch ZTF photometry (g − r = −0.406; dereddened (g − r)_0 ~ −0.59 to −0.71 for E(B−V) = 0.250) confirms T_eff >= 40,000 K, ruling out DAV/DBV pulsators. Combined with non-steady torque fluctuations and sharp-peaked 0.49 mag modulation, an accreting magnetic WD (Intermediate Polar) or wide triple is favored over a detached LISA DWD."
reproduce:
  command: "uv run --with astropy --with numpy --with scipy --with matplotlib --with pillow --with requests python3 findings/followups/wdj1926-0034/code/gaia-ztf-atlas-12yr-timing-audit/audit.py"
  data_inputs: "Live SNAD/IRSA ZTF DR light curves (785 epochs), live ESA Gaia DR4 TAP & EpochPhotometry (54 epochs), parent ATLAS forced photometry (2,647 epochs), Pan-STARRS1, and VizieR/SIMBAD/X-ray/UV archives."
  files:
    - path: findings/followups/wdj1926-0034/code/gaia-ztf-atlas-12yr-timing-audit/audit.py
      label: "End-to-end live-archive forensic audit and verification script"
    - path: findings/followups/wdj1926-0034/code/gaia-ztf-atlas-12yr-timing-audit/results.json
      label: "Machine-readable verified measurements, control tests, and archive outputs"
---

**Verdict: `CONFIRMED`** (core discovery of a real 298.31 s periodic variable with a robustly shortening period confirmed across ZTF, ATLAS, and Gaia DR4; however, our independent 12-year timing & SED audit **strongly disfavors a clean detached GW-inspiraling double white dwarf** and **rules out ZZ Ceti / DBV pulsations**, pointing instead toward an **accreting spinning white dwarf / Intermediate Polar** or a **hierarchical triple Roemer-delay orbit**, pending optical spectroscopy).

---

## 1. Independent Data & Timing Verification
- **Live ZTF Pull (SNAD + IRSA):** Pulled all 785 public ZTF epochs (`301 zg` across OIDs `437114300107924` & `1482105300109129`; `484 zr` across OIDs `437214300155476` & `1482205300140573`) from SNAD and cross-checked OID `1482105300109129` directly against IRSA (`catflags=0`: 19/20 rows, `exptime=30 s`; larger IRSA OIDs returned 504 timeouts).
- **Barycentric Timing Audit:** Confirmed that IRSA `hjd` is mid-exposure HJD(UTC) (`mjd_start + 15 s + ltt_helio` to `0.001 s`), SNAD `mjd` is `HMJD(UTC)` rounded to `1e-5 d` (`±0.4 s`), and the finding's `epochs.csv` properly converted all 785 ZTF timestamps to mid-exposure `BJD_TDB` (matching our independent Palomar topocentric inversion to **max `0.076 s`** across 7.5 years) and exact per-OID median-subtracted magnitudes (`max diff 0.00005 mag`).
- **Exposure-Time Smearing:** For 30 s ZTF/ATLAS exposures, `sinc(π × 30 / 298.31) = 0.9834` (only 1.7% fundamental attenuation; 6.5% at the 149.16 s 2nd harmonic).
- **Noise & Crowding Systematics:** ZTF reduced $\chi^2_\nu$ is `2.09` in `g` and `4.17` in `r` (and `2.58` in ATLAS, noise inflation `1.61×`). Pre-whitened ZTF-r residuals show a `gain = 120.2` peak at the **exact 29.53-day lunar synodic month** and `r = +0.852` correlation with `magerr` (`+0.627` in `g`), diagnosing faint-end lunar sky-background bias exacerbated by red neighbors $4.8''$ (`G=15.96`, `BP-RP=1.09`) and $5.1''$ (`G=17.69`, `BP-RP=1.44`) away. No astrophysical second period or orbital sideband is detected in pre-whitened residuals.

## 2. Period, Alias, Harmonic, and Waveform Audit
- **Unambiguous 298.31 s Period (1-Day Aliases Ruled Out):** Blind single-night periodograms on dense ZTF-r runs recover $298.33\text{ s}$ (BJD `2458348`, $n=71$, gain `38.5` vs 2nd peak `14.3`) and $299.01\text{ s}$ (BJD `2459016`, $n=76$, gain `32.9`). In full ZTF $g+r$, $f_0 = 289.631014\text{ c/d}$ ($P = 298.31059\text{ s}$ at BJD `2459000.5`, gain `382.0`) decisively beats all solar/sidereal aliases ($f_0 - 1\text{ sidereal}$: `313.2`; $f_0 + 1\text{ sidereal}$: `290.8`) and 1-year aliases (`120.1`).
- **Waveform & Color:** Peak-to-peak amplitudes are `0.489 ± 0.024 mag` in `g` and `0.422 ± 0.036 mag` in `r` ($A_g / A_r = 1.16 \pm 0.11$, slightly bluer at bright max; seasonal weighted $g - r$ phase lag `+5.6 ± 4.3 s`, `1.3σ`, consistent with zero). A significant **2nd harmonic** (`Δgain = +24.9`, $A_2/A_1 = 0.19$ in `g`, `0.30` in `r`) produces a **sharper bright peak and broader faint trough**. The **596.62 s subharmonic ($2P$)** is absent (`Δgain = +3.1`, semi-amp `0.009 mag` in `g`).

## 3. Brutal Stress-Test of $\dot{P} < 0$ & Discovery of Non-Steady Spin-Up
| Test / Dataset | Result | Significance / Verdict |
|---|---|---|
| ZTF $g+r$ quadratic vs constant $P$ | $\dot{P} = -8.87 \times 10^{-12}\text{ s/s}$, $\Delta\text{gain} = +284.2$ | Const-$P$ MC (`N=300`): `0/300` (max `10.5`, $p \ll 0.003$) |
| Adjacent cycle-slip ridges ($\pm 2.5\times 10^{-7}\text{ c/d}^2$) | Peak #1 `380.6` vs #2 `275.3` / #3 `266.7` | Separated by $\Delta\text{gain} > 105$ |
| Leave-One-Season-Out (all 8 ZTF seasons) | $\dot{P} \in [-9.45, -8.52]\times 10^{-12}\text{ s/s}$ | Min $\Delta\text{gain} = 158.4$; survives every drop |
| Drop 3 dense nights (`n=600`) / 3σ clip (`n=777`) | $\dot{P} = -9.05\times 10^{-12}$ / $-8.94\times 10^{-12}$ | $\Delta\text{gain} = 235.0$ / $356.0$ (stronger clipped!) |
| ATLAS at fixed ZTF ephemeris (`n=2647`) | `+6.74 ± 0.94 μJy` (emp), phase `+3.7 s` | **`7.2σ` empirical** (`11.5σ` formal overstated `1.61×`) |
| ATLAS post-ZTF out-of-sample (2025–2026, `n=248`) | `+8.23 μJy` in-phase with ZTF $\dot{P}$ | **`3.0σ` empirical** (`4.6σ` formal; const-$P$ off >1.3 cyc) |
| ATLAS alone 2D search | $\dot{P} = -7.7\times 10^{-12}\text{ s/s}$, $\Delta\text{gain} = +29.7$ | Const-$P$ MC (`N=300`): `0/300` (max `21.4`, $p < 0.003$) |
| **NEW: Gaia DR4 alone 2D search (2014–2019, `n=54`)** | **$\dot{P} = -5.01\times 10^{-12}\text{ s/s}$, $\Delta\text{gain} = +35.9$** | **Const-$P$ MC (`N=300`): `0/300` (max `15.5`, $p < 0.003$); $\chi^2_\nu: 3.75 \to 1.93$!** |
| **NEW: 12-Yr Joint Timing (Gaia + ZTF + ATLAS)** | **Steady $\dot{P}$ fails; Cubic $\ddot{f}=+2.09\times 10^{-10}\text{ c/d}^3$** | **$\Delta\chi^2_{\rm scaled} = -127.5$ ($\sim 11\sigma$); Gaia gain jumps `36.2 → 131.9`!** |

**Crucial Finding — The Period Change Is Strongly Non-Steady:**
1. **Gaia DR4 alone (2014–2019)** independently detects spin-up, but at a **slower rate** ($\dot{P}_{\rm Gaia} = -5.0 \times 10^{-12}\text{ s/s}$) than ZTF 2018–2025 ($-8.9 \times 10^{-12}\text{ s/s}$). Extrapolating ZTF's steady $\dot{P}$ back to 2017.5 underpredicts Gaia's frequency by `0.00031 c/d`, destroying Gaia's phase coherence (`gain = 33.1`).
2. Even within ZTF's 8 seasons alone, the O−C residuals around a steady quadratic show significant excess scatter ($\chi^2 = 28.7$ for 7 dof, $\chi^2_\nu = 4.10$, $p = 1.6\times 10^{-4}$, RMS `11.3 s`), including a `+21.7 ± 6.6 s` excursion in 2021 independently seen in both `g` (`+20.8 ± 8.1 s`) and `r` (`+23.2 ± 11.3 s`), and flat frequency in 2018–2021 (`Δgain = 1.1`) followed by steeper spin-up in 2022–2025.
3. Adding a cubic term ($\ddot{f} = +2.09 \times 10^{-10}\text{ c/d}^3$, **~30,000× larger** than GR's $\ddot{f}_{\rm GR} = 7.0 \times 10^{-15}\text{ c/d}^3$) or a Roemer sinusoid ($P_{\rm orb} \sim 15-33\text{ yr}$, $A \sim 200-857\text{ s}$) improves the joint Gaia+ZTF+ATLAS fit by **$\Delta\chi^2_{\rm scaled} = 127.5 - 133.8$** and lifts Gaia's gain from `36.2` to `131.9` (and even marginally lifts Pan-STARRS 2009–2013 gain from `6.9` to `12.1–13.6`).

## 4. Multi-Wavelength, Gaia DR4 & Astrophysical Interpretation
- **Catalogs & Non-Detections:** Listed in Gentile Fusillo et al. (2019, 2021; `Pwd = 0.997`). Not in VSX, Chen+20, Heinze+18, Culpan+22, Gaia DR4 `vari_short_timescale`, GALEX, SDSS, 2MASS, WISE, ROSAT 2RXS, 4XMM, CSC2, or 2SXPS (note: $l=36.48^\circ, b=-8.12^\circ$ lies in the Russian eROSITA hemisphere, outside public eRASS1). Gaia DR4 `vari_classifier_result` assigns no class (`prob_dsct_sxphe = 0.77`, `prob_cv = 0.04`, `prob_wd = 8e-5`). Nearby 2MASS/WISE/VHS sources are the bright $4.8''-9.3''$ red neighbors.
- **Gaia DR4 Astrometry & Extinction-Corrected SED:** `G = 19.873`, `BP = 19.931` (`SNR=19.8`), `RP = 20.400` (`SNR=1.65` — noisy!), `parallax = 0.538 ± 0.397 mas` (`1.36σ`), `pm = 4.77 mas/yr`, `RUWE = 1.002`, `astrometric_excess_noise = 0.0`. While Gaia DR4 `BP-RP = -0.469` has a noisy RP flux, **785-epoch ZTF photometry (`g = 19.926`, `r = 20.332`, `g - r = -0.406`) independently confirms an extreme blue color**. With Galactic reddening $E(B-V)_{\rm S\&F} = 0.250$ at $b = -8.12^\circ$, the dereddened color is $(g-r)_0 \approx -0.59\text{ to }-0.71$ (near the Rayleigh-Jeans limit, $T_{\rm eff} \gtrsim 40,000\text{ K}$), with $M_{G,0} \approx 7.8 - 9.5$ for $d \approx 1.0 - 1.9\text{ kpc}$.
- **Physical Classification:**
  1. **Detached GR-Driven Double White Dwarf — STRONGLY DISFAVORED:** At $P_{\rm orb} = 298.31\text{ s}$, pure GR requires $\mathcal{M}_c = 0.127 M_\odot$ (barely above the cold-WD Roche-lobe floor $M_{2,\min} = 0.138 M_\odot$, requiring extreme $0.154 + 0.138 M_\odot$ or mass transfer partially canceling $\dot{P}_{\rm GW}$). At $P_{\rm orb} = 596.62\text{ s}$, $\mathcal{M}_c = 0.385 M_\odot$ is plausible, but a smooth 0.49 mag peak-to-peak sharp-peaked waveform with zero alternate-cycle difference exceeds the physical ceiling of pure ellipsoidal modulation (~0.25 mag). Most decisively, the **$\sim 11\sigma$ non-steady $\ddot{f} \approx 30,000 \times \ddot{f}_{\rm GR}$ and $\pm 11\text{ s}$ O−C wanders** are incompatible with clockwork detached GR inspiral.
  2. **ZZ Ceti (DAV) / V777 Her (DBV) Pulsator — EFFECTIVELY RULED OUT:** Dereddened $(g-r)_0 \lesssim -0.55$ is far hotter than both instability strips ($11-13\text{ kK}$ and $22-30\text{ kK}$), and $|\dot{P}|$ is $10^2-10^4\times$ larger than evolutionary WD cooling rates (a PG 1159 / DOV pulsator would be multi-periodic and $<0.1$ mag).
  3. **Accreting Magnetic WD (Intermediate Polar / DQ Her CV) or Hierarchical Triple — FAVORED:** An IP spinning at $P_{\rm spin} = 298.3\text{ s}$ naturally explains the extreme blue continuum/disk, large 0.49 mag non-sinusoidal sharp-peaked pulse, $\dot{P} \sim -(5\text{ to }9)\times 10^{-12}\text{ s/s}$ accretion spin-up, AND the non-steady torque fluctuations ($\ddot{f}$, $\pm 11\text{ s}$ O−C wanders). Alternatively, a hot magnetic rotating WD or ultracompact binary in a $\sim 15-33\text{ yr}$ triple orbit (Roemer LTT delay) fits all 3 surveys cleanly. An optical spectrum (checking for H/He emission lines vs DA/DB/DC absorption) will immediately distinguish these hypotheses.
