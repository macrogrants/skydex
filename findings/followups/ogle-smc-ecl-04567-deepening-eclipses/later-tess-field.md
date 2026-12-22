---
parent: ogle-smc-ecl-04567-deepening-eclipses
id: later-tess-field
title: Both expected dips recur in the OGLE-SMC-ECL-04567 field in 2025
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-21'
summary: TESS Sectors 94–96 show dimming at both expected phases after the last public OGLE-IV date. The field is crowded. The TESS data leave the source and any further change in depth unresolved.
images:
  figure: findings/followups/ogle-smc-ecl-04567-deepening-eclipses/assets/later-tess-field/fold.png
  figure_caption: TESS measurements folded at the published OGLE period in each later sector. Shaded bands mark the expected minima.
evidence:
- label: Data checked
  value: TESS Sectors 94–96, 30,005 retained image measurements and a fixed OGLE period of 0.5708799 d.
- label: Key measurement
  value: Equal-sector mean losses of 2.23 and 2.03 electrons/s at the two expected phases.
reproduce:
  command: python3 findings/followups/ogle-smc-ecl-04567-deepening-eclipses/code/later-tess-field/check.py
  data_inputs: NASA TESS via MAST TESScut, S94–96 at RA 15.688530°, Dec −71.704330°. Timing from the OGLE project and Logan Jacobs. Flux differences and amplitudes in electrons per second.
  files:
  - path: findings/followups/ogle-smc-ecl-04567-deepening-eclipses/code/later-tess-field/sectors.csv
    label: Fixed-phase measurements in the three later sectors
  - path: findings/followups/ogle-smc-ecl-04567-deepening-eclipses/code/later-tess-field/fourth.csv
    label: Fourth-harmonic amplitudes on the local frequency grid
  - path: findings/followups/ogle-smc-ecl-04567-deepening-eclipses/code/later-tess-field/check.py
    label: Recalculate the reported comparisons from the derived tables
---

## Findings

Logan Jacobs measured the depth history of this known binary in the Small Magellanic Cloud. We used HJD 2460000.4096 and a 0.5708799-day period without adjusting the phase to the new observations. The TESS field dimmed at both expected phases in all three sectors after the last point in the [public OGLE-IV I-band file](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/smc/ecl/phot/I/OGLE-SMC-ECL-04567.dat).

In a separate check we fitted independent half-day trends and harmonics 2, 4 and 6 together. The coherent fourth-harmonic amplitude at the published orbital frequency was 0.443 electrons/s. The strongest of 946 local grid alternatives separated by at least one fourth-harmonic cycle over the observations reached 0.143. A closer, unresolved frequency gave 0.445. The grid points are correlated. The two apertures displaced by three pixels gave 0.045 and 0.050 at the OGLE frequency.

The profile shape persists with different background choices. The fitted losses are sensitive to sky subtraction. A neighbor lies 2.87 arcseconds away, well below the 21-arcsecond TESS pixel scale. We cannot assign the signal uniquely, distinguish unequal depths reliably, or infer further deepening.
