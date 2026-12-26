-- ADQL for Gaia@AIP (https://gaia.aip.de/tap), Gaia DR4. all_source_astrometry holds the pseudocolour of every source.
-- 1. Neighbours within 15 arcsec of stars brighter than G 13 that move more than 100 mas/yr
SELECT g.source_id, s.source_id AS comp, s.pseudocolour, s.pseudocolour_error, s.astrometric_params, s.astrometric_sigma5d_max,
       s.unreliable_astrometry, s.raw_g_mean_mag, s.ra, s.dec, s.parallax, s.parallax_error, s.pmra, s.pmdec
FROM gaiadr4.gaia_source AS g JOIN gaiadr4.all_source_astrometry AS s
  ON DISTANCE(POINT(g.ra,g.dec),POINT(s.ra,s.dec)) < 0.0041666667
WHERE g.phot_g_mean_mag < 13 AND g.pm > 100 AND s.source_id <> g.source_id AND s.astrometric_params > 3;

-- 2. Fainter members of Gaia's resolved pairs
SELECT p.source_id, p.solution_type, p.parallax, s.source_id AS comp, s.pseudocolour, s.pseudocolour_error, s.astrometric_params,
       s.astrometric_sigma5d_max, s.unreliable_astrometry, s.raw_g_mean_mag
FROM gaiadr4.nss_resolved_pair AS p JOIN gaiadr4.all_source_astrometry AS s ON s.source_id = p.source_id_secondary
WHERE p.parallax > 6;

-- 3. Neighbours within 5 arcsec of stars whose path Gaia found to bend
SELECT a.source_id, a.parallax, s.source_id AS comp, s.pseudocolour, s.pseudocolour_error, s.astrometric_params,
       s.astrometric_sigma5d_max, s.unreliable_astrometry, s.raw_g_mean_mag, s.ra, s.dec, s.parallax, s.pmra, s.pmdec
FROM gaiadr4.nss_acceleration_astro AS a JOIN gaiadr4.all_source_astrometry AS s
  ON DISTANCE(POINT(a.ra,a.dec),POINT(s.ra,s.dec)) < 0.0013888889
WHERE a.parallax > 6 AND s.source_id <> a.source_id AND s.parallax > 3;

-- 4. Marks elsewhere in Gaia DR4, for the listed companions (put their numbers in the brackets)
SELECT source_id, classifier_name, classifier_best_class_name, classifier_best_class_prob, prob_wd
FROM gaiadr4.vari_classifier_result WHERE source_id IN (1657296973219594496, 6095626635433789696);
SELECT source_id, dens_wd, radial_velocity, banyan_best_group_prob, banyan_best_hyp
FROM gaiadr4.gbms WHERE source_id IN (5510790353303355264, 254769286680229888);
