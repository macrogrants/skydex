# Files

- `sets.csv`: the 994 complete six-scan L-band sets of the 1,327-star survey (869 stars): star, start (MJD), star declination, class, distance of each comparison scan from the star, events seen only on the star (Price et al. 2020 event table), how many of those are labelled "Requires follow up", and the mean step between scan starts (over five steps; for 15 sets, none of them on the days of the seven, over the four steps between the first and last comparison scan).
- `scans_7_sets.csv`: the 42 scans of the seven sets: time stamp in the file name, step from the previous scan start, supported declination (catalogue value, not a measured one), star declination, the misfit of the 21-cm line at the star and at its mirror image, and how much the hydrogen of the two places differs (below 0.10 the scan cannot decide; limit set beforehand).
- `events.csv`: the 4,522 L-band events of Price et al. 2020 (star, day, frequency), with a mark for the 165 in the seven sets and the label the survey team gave each event (`HitCategory` in the release, doi:10.5281/zenodo.7600403, file `static.tar.gz`, CC BY 4.0). The label column was added after the other tables, by star, day and frequency.
- `flagged_events.csv`: the 32 L-band events labelled "Requires follow up". The list and the results were read from `paper/cases.csv` of Cold Case SETI (L. Persechini, MIT licence). On 2026-12-26 we checked the list against the label field of the survey's own release: the same 32 events.
- `check_numbers.py`: recomputes the quoted numbers from these tables (standard library only).
- `make_figure.py`: draws the figure (`uv run --with matplotlib,pillow python make_figure.py`).
- `pipeline/`: how the tables were made. For reading: these scripts need the archive listing, the event table, Hipparcos, the hydrogen survey maps (140 MB) and about 50 MB of partial downloads, and do not run from this folder. The classification and the sets were written twice, separately (`classify_all.py` and `cadences.py`; `a_class.py` and `b_sets.py`).

Classes: `ordinary`; `all_comparisons_mirrored` (star observed, all three comparison scans at the mirror place); `some_comparisons_mirrored` (one or two of them); `star_and_comparisons_mirrored` (all six scans at the mirror place).

"Seen only on the star" means: above the survey's threshold (signal-to-noise 10) in all three star scans and in none of the comparison scans. A weaker trace of the signal can still be present in the comparison scans.

Matching the published signals: the "MJD" values printed by Ma et al. (57517.08789, 57517.09628, 57522.13197) and Painter et al. (57529.33332, 57517.08789, 57514.40640) are the day and second stamps of the file names (57517_08789 and so on), so they name exact scans in `scans_7_sets.csv`. The four events of Figure 7 of Price et al. were matched by star and frequency.

Three separately written hydrogen fits were made. `scans_7_sets.csv` holds one of them. Another, over all 65 scans with a lost sign, preferred the mirror place in 62 of 63 usable scans; the exception is HIP 609 (57522_57378), with a misfit of 1.18 K at the star against 1.24 K at the mirror place. The third (2026-12-26: quadratic baseline, system temperature free between 16 and 28 K) covered the 42 scans of the seven sets and agrees with the first: 18 of 18 usable star scans fit the star, 21 of 21 comparison scans fit the mirror place, HIP 609 included (0.87 K at the star, 0.32 K at the mirror place).

Recount of 2026-12-26: a new script rebuilt the sets from the archive listing, Table 1 of the survey, Hipparcos and the event table. It found the same 994 sets with the same classes, distances and event counts, and the same 32 labelled events in 23 sets.

SETI Commons C-00098 (kriskrajnovich8-spec, 2026-12-17) compares header and catalogue positions for the star scans of the Ma et al. targets and 12 controls. It does not cover the comparison scans.

Bulutoglulari (2026) had to exclude four of the 21 comparison scans listed here: HIP 98570, HIP 99034, HIP 99221 and HIP 112504.

What the extra events look like (`check_numbers.py` prints this): 73 % of the 165 events of the seven sets lie at 1525 to 1610 MHz, against 72 % of the survey's other 4,357 L-band events; 46 % recur within 2 kHz toward another star outside the seven, against 47 %. So they resemble the survey's ordinary events; these numbers do not show where they come from. The seven sets have a larger share at 1427-1525 MHz (11 % against 2 %) and 1670-1710 MHz (12 % against 5 %), and a smaller one at 1610-1660 MHz (3 % against 15 %).

Ordinary sets with many events exist: 13 of 976 have 19 or more (maximum 37). Four of these (HIP 68469 twice, GJ 273, HIP 114233; MJD 57541 to 57544) had comparison scans 5 to 12 degrees away.

A note on the public correction table by Volynets: it moves the 65 scans with a lost sign back to the declination of the southern star. Since the hydrogen favours the mirror-image field, that correction should not be applied to these 65 scans.

Telescope records: Molty (2026) found that the NRAO archive lists the three comparison scans of HIP 56802 at 28.99, 29.40 and 29.18 degrees from the star; `sets.csv` has 29.0, 29.4 and 29.2.
