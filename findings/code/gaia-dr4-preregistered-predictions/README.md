# Pre-registered Gaia DR4 predictions: results

Jack Wallner, 3 December 2026. Predictions frozen and deposited before the release: Zenodo
doi:10.5281/zenodo.24739415. Gaia DR4 was released 2 December 2026 at 11:00 UTC. Every verdict below comes from the
frozen check scripts, whose SHA-256 hashes still match the freeze. Every prediction is reported, hits and misses.
The scored outputs, the data-access wrappers and the ID decoding table are in results_dr4.zip, listed with their
SHA-256 in its MANIFEST.sha256.

## Summary

| Idea | What we predicted | Pre-registered verdict |
| --- | --- | --- |
| 1 | A ranked list of stars likely to host dark (compact) companions | **Not better than chance.** 1 of the top 50 was confirmed by DR4 (rank 23), p = 0.283 |
| 2 | Astrometric wobbles of 49 known radial-velocity planets, plus Proxima c | **Calibration failed.** 19 of 39 predicted detections seen (needs 70%); false alarms 5 of 198 controls (passes); Proxima c inconclusive |
| 3 | Astrometric microlensing by field stars (one single event and a 13-event stack) | **No lensing claim.** Stack amplitude 0.49 ± 0.28 (1.8σ); the control test failed, so the result is a contamination map, as committed |
| 4 | Four individual systems | **3 of 4 refuted, 1 confirmed** (details below) |

## Idea 1: dark-companion candidates

Of the top 50 ranked candidates, 1 appears in DR4 with a massive dark companion: Gaia DR3 2898663433685425024 at rank
23, with a companion mass lower bound of 9.0 solar masses. A random draw from the scored pool would do as well 28.3%
of the time (p = 0.283). The ranking did not beat chance. The DR3-to-DR4 identity map kept 2,367 unique stars and
left 46 unmapped.

## Idea 2: planet wobbles

48 of 49 target planets had DR4 epoch astrometry (1 had none). The frozen detection rule found 19 wobbles among the 39
planets we called detectable, a rate of 49% against the pre-registered pass mark of 70%. Five of 198 matched control
stars passed the same rule (2.5%, pass mark at most 5%). Of the 19 detections, 13 had amplitudes inside the predicted
range, within the expected 9 to 17 (pass). Mean log score: -0.036 for our predictions against 1.286 for the
isotropic baseline, so the baseline did better.

Proxima c: the fit finds a 0.117 ± 0.022 mas wobble (S/N 5.3, ΔBIC 10.8), passing the detection cuts, but 2 of its
11 fitted matched controls also trigger, so the frozen verdict is **inconclusive (systematics)**. Gaia's own team
reported a tentative Proxima c wobble in its release papers ([Kervella et al.](https://doi.org/10.1051/0004-6361/202662807), Sozzetti et al.; summary at [ESA DR4 exoplanets](https://www.cosmos.esa.int/web/gaia/dr4-exoplanets)). Our extra post-hoc
checks: 0 of 75 nearby red dwarfs reach Proxima's signal, but 4 of 156 stars matched in brightness and colour do
(Proxima ranks 5th of 157). These extras are labelled post-hoc and do not change the verdict.

## Idea 3: astrometric microlensing

62 events and 410 of 413 controls had usable data. The pre-registered single event was not detected. The 12-member
stack gives A = 0.49 ± 0.28 (detection needs A/σ above 5), consistent with the predicted A = 1 but not detected.
Removing its strongest member drops A to 0.03 ± 0.30. The controls give A = 0.12 ± 0.05, outside the committed 2σ
placebo band, so the controls fail. Committed meaning: no lensing claim; the product is the calibrated contamination
map for close pairs. Of 50 negative events, 3 exceeded Δχ² 25 but none met the full hit rule.

## Idea 4: four systems

| System | Verdict | Deciding numbers |
| --- | --- | --- |
| WD 0310-688 (planet claim) | **Refuted** over 89% of the prior | Blind fit failed the period, S/N (3.1) and ΔBIC (-17.2) cuts; DR4 excludes 88.7% of 20,000 prior draws (threshold 70%) |
| RR Cae (eclipse-timing companion) | **Model refuted** | Acceleration 0.065 ± 0.023 mas/yr²; even plus three errors (0.135) it is below the model's minimum 0.136 |
| QS Vir (eclipse-timing companion) | **Model refuted** | Acceleration 0.029 ± 0.032 mas/yr²; plus three errors (0.125) below the minimum 0.202 |
| Gaia DR3 2813020961166816512 | **Orbit confirmed** | DPAC period 247.7 d vs predicted 249.4 d (within 1%); amplitude 1.385 mas vs predicted 1.482 (within 10%) |

All seven predicted orbits in the wider idea 4 list were recovered with periods within 1%.

## Deviations from the frozen procedure (transport only)

The frozen scripts ran unchanged through wrappers that replace only data access:
- ESA TAP rejected anonymous and upload-join queries on release day, so queries ran logged in, with the joins turned
  into ID lists. Results are row-for-row the same queries.
- Gaia source IDs above 2^53 were rounded by a float64 step in the frozen code paths. The wrappers keep IDs as exact
  integers. For idea 2, 112 frozen control IDs had been rounded before the freeze; they were decoded to the original
  stars by matching position, magnitude, parallax and proper motion, and the decoding table is published with the code.
- Epoch astrometry came from the ESA Golden Sample and the DZA bulk mirror instead of DataLink, which kept dropping
  connections. Every file passed exact-ID and unique-transit checks.
- Idea 4 has two readings of the DPAC amplitude (Orbital vs OrbitalAlternative rows); SCORING.md does not choose, so
  both are reported.

## Acknowledgements

This work uses data from the European Space Agency mission Gaia, processed by the Gaia Data Processing and Analysis
Consortium (DPAC). AI use: Anthropic Claude and OpenAI models were used for the analysis and the drafting. The author
takes full responsibility for the content.
