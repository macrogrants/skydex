-- One line per transit from the public Gaia archive (https://gea.esac.esa.int/archive/). The entry read the same columns from ESA's file server
-- (gdr4/Solar_system/SsoObservation). The table has one line per CCD, so it is grouped by transit. Take the brightness in slices up to G 18.2: the archive limits long queries.
-- The first ten columns are those of sample.csv except number and drift; the last six, with transit_id, are those of gaia_state.csv.
SELECT source_id, transit_id, MIN(epoch) AS epoch, MIN(ra) AS ra, MIN(dec) AS dec, AVG(position_angle_scan) AS position_angle_scan,
       MAX(g_mag) AS g_mag, MAX(bp_mag) AS bp_mag, MAX(rp_mag) AS rp_mag, MAX(spectrophotometric_outcome_transit) AS flag,
       AVG(x_gaia) AS x, AVG(y_gaia) AS y, AVG(z_gaia) AS z, AVG(vx_gaia) AS vx, AVG(vy_gaia) AS vy, AVG(vz_gaia) AS vz
FROM gaiadr4.sso_observation
WHERE g_mag >= 14 AND g_mag < 14.5
GROUP BY source_id, transit_id

-- Asteroid numbers and orbits (type 3 = asteroid; (433) Eros is listed twice). h_state_vector holds x, y, z, vx, vy, vz of orbits.csv.
SELECT source_id, number_mp, denomination, epoch_state_vector, h_state_vector FROM gaiadr4.sso_source WHERE type = 3 AND number_mp > 0

-- Join the two by source_id, then run orbit_drift.py to get the column drift, then measure.py.
