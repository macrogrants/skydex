# ATLAS as a third survey for the magnetic white dwarf periods: the test, written before any ATLAS data arrived

Written 2026-12-18 13:05 PST. ATLAS forced photometry (difference images) requested for the 26 listed stars, then the 8 held ones,
brightest first, one task in the queue at a time (`scripts/atlas_fp.py runs/spins/batch/atlas/targets.csv --modes diff`).

For each star, fixed now:

1. Cuts as before: duJy between 0 and 60, err == 0, chi/N < 3, mag5sig > 18.5, |uJy| < 500. Both filters kept; each filter's mean is
   subtracted inside each reference era (breaks at MJD 58417 and 58882) and inside each observing season (gaps over 60 days).
2. A sine wave at the period in `table.csv` (column P_search, minutes; times converted to barycentric) is fitted to all exposures, orange and cyan
   together, by least squares. Amplitude error from 500 shuffles of the fluxes among the times.
3. "Confirmed in ATLAS": amplitude at least 4 times its shuffle error. The position of the highest periodogram peak within
   1 part in 1,000 of the table period is reported next to it and is not used for the decision.
4. "Not seen": amplitude below 4 sigma. That is not a contradiction unless the ATLAS 3-sigma upper limit on the fractional amplitude
   is below half of the ZTF r-band amplitude (ATLAS orange is closest to ZTF r); then it is reported as a discrepancy.
5. Fractional amplitude = sine amplitude in microjansky divided by the star's mean flux from its Gaia G magnitude
   (3631e6 * 10**(-0.4 G) microjansky), so no ATLAS science-image flux is needed.

The eight held stars get the same treatment; a held star is not promoted on ATLAS alone.
