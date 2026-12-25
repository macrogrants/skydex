# Marion Survey: 223 new planet candidates

`candidates.csv` has one row per candidate. Times are BJD in the TDB scale. Light curves, single dips, tests and programs are at https://github.com/ogienet/marion-survey.

- `list`: main for the smaller planets, larger for those that are probably wrapped in gas.
- `evidence`: our own grade, strong, fair or thin.
- `depth_ppm` is the square of the radius ratio, not the depth at mid-transit.
- `light_earth`: light that the planet gets, with Earth = 1. `habitable_zone` says whether it is inside or at an edge.
- `odds_false_planet` comes from TRICERATOPS and does not include noise.
- `weak_in_own_pixels`: yes for the 13 candidates that lie below 6.2 sigma in our own measurement of the raw pixels.
- `period_d` of Marion-G74 b is the shortest of 18 possible periods, because K2 saw only two transits. Marion-G76 c could have twice the period in the table.
