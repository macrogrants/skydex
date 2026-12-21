# SRGA J174919.5−271137: short forensic report

Prepared 21 December 2026. Every timing number comes from `results.json`, written by `reproduce.py`.

## Verdict

The 626.45 s modulation is secure. The source was already known. The kind of object is not established.

## Checks that passed

| Check | Result |
|---|---|
| 2011 period, six visits | 626.448 s, power 429.8, 6,233 source-aperture photons, 447 expected background |
| First and second half of the 2011 data | powers 237.3 and 193.8, phases 0.304 and 0.302 |
| Energy bands 0.5–3, 3–5, 5–10 keV | powers 47.2, 215.3, 176.1 |
| Twice the period | power 0.3, so 1,253 s is not preferred |
| Search noise away from the signal | median power 1.46, against 1.39 for pure counting noise |
| Background annulus at the same period | power 4.3 |
| Ten other visits at the fixed period | summed power 280.6; 0, 0, 0 exceedances in 100,000 trials with 1, 2 and 4 cycle blocks |

## Each visit at the 2011 period

| ObsID | Date | Photons | Power | Semi-amplitude |
|---|---|---:|---:|---:|
| 6708 | 2007-02-10 | 216 | 21.9 | 0.50 ± 0.11 |
| 8521 | 2007-03-03 | 182 | 6.8 | 0.31 ± 0.12 |
| 16947 | 2015-05-04 | 355 | 37.5 | 0.49 ± 0.08 |
| 17651 | 2015-05-05 | 962 | 95.4 | 0.48 ± 0.05 |
| 17652 | 2015-05-09 | 219 | 15.3 | 0.40 ± 0.10 |
| 21358 | 2020-05-16 | 319 | 23.2 | 0.42 ± 0.09 |
| 21359 | 2020-05-18 | 256 | 16.9 | 0.41 ± 0.10 |
| 23055 | 2020-06-04 | 235 | 29.6 | 0.57 ± 0.10 |
| 23273 | 2020-06-05 | 207 | 14.0 | 0.41 ± 0.11 |
| 21897 | 2020-06-06 | 250 | 19.9 | 0.44 ± 0.10 |

Four short or background-heavy visits were set aside before the combined test. Their powers are 16949: 0.4, 24205: 7.2, 24071: 0.5, 0932190501: 5.2.

## Limits

- The comparison test is conditional on this source and period. The source was picked from a list of catalogued targets because of its apparent variability, so no survey-wide false-alarm rate is claimed.
- No unique cycle count connects 2011 to the other years. An earlier phase study found competing solutions near 626.4245 and 626.4338 s.
- The Chandra Source Catalog entry for ObsID 23055 has a flux far above every other visit. In the same aperture that visit has 235 photons in 35 ks, close to 256 in 34 ks for ObsID 21359. The large catalogued flux range is therefore not treated as an outburst.

## From earlier local analysis, not recomputed by this script

- Spectral fits to 17 ACIS spectra gave a photon index near 0.0, a column near 2.9 × 10²² cm⁻² and iron line equivalent widths of about 169, 177 and 37 eV. The 2–7 keV flux stayed within 2.2–2.5 × 10⁻¹³ erg cm⁻² s⁻¹.
- VVV J174919.99−271143.23 (Ks 15.63 ± 0.13) lies 0.54″ away. The chance of an unrelated faint DECaPS2 entry as close as the nearest one (0.46″) is about 4%.
