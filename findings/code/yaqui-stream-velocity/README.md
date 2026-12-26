# Files for yaqui-stream-velocity

- `stars.csv`: all 161 stars with the motion of Yaqui, within 2.5 degrees of its track, that have a velocity. No cut on velocity, colour or metallicity.
- `off_track.csv`: the same selection 4 to 11 degrees off the track (stars measured with [Fe/H] above -1.2 left out).
- `counts.csv`: stars on the track with the motion and the colours of an old, metal-poor population, and the number expected from both sides. No velocities used.
- `fit_velocity.py`: fits the velocity line, blind over all velocities, and repeats it without parts of the data.
- `select_stars.py`: how `stars.csv` was made (needs the raw data, which are not attached).

Columns: `phi1_deg`, `offset_deg` position along and across the stream; `velocity`, `velocity_error` heliocentric, km/s, on the Gaia scale, mean over surveys; `metallicity` from DESI or SDSS; `probability` of belonging to the velocity line; `kind` type of star for likely members, from colour and brightness at the stream's distance. `kind` uses a looser colour limit (41 of 44 on the cluster sequence) than the count quoted in the entry (38 of 44).

Gaia velocities: all of them (17 stars in `stars.csv`, 33 in `off_track.csv`) have `rv_invalid_reason` = 0 in Gaia DR4, that is, they are flagged as valid.
