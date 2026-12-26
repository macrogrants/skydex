# Plan of the second analysis, written before any pair was looked at
Source: Gaia DR4 gaia_source Parquet files on ESA's file server, |b|>15.
WD-like star (main definition, "W5"): parallax/error > 5, BP-RP present, M_G = G+5log10(plx/100) > 6 + 5(BP-RP), M_G > 8, BP-RP < 1.8.
 Variants reported for sensitivity: parallax/error > 3 and > 10; stricter colour cut M_G > 8.5 + 3.5(BP-RP) .
Pair: any other DR4 source 0.15-0.65 arcsec away (any astrometry_origin); unordered pairs counted once. Only pairs where both have parallax and proper motion can be tested.
Agree: |dplx| < 3 sigma_dplx AND |dPM| < 3 sigma_dPM (added in quadrature over both axes) + v_max*plx/4.74 with v_max = orbital allowance:
 escape speed of 1.4 Msun total... at projected separation s: v_esc = 42.1*sqrt(1.4/s_au) km/s (s_au = sep/plx).
Control: same test with the sign of the second star's proper motion reversed (pmra,pmdec -> -pmra,-pmdec). Only meaningful when total PM >> tolerance:
 also report for pairs with |PM| > 3x tolerance. Second control: neighbours in the 1.5-5 arcsec ring scaled by area; third: shuffled partner.
WD+WD pairs: both stars have own G; M_G each (common parallax of the better star) and BP-RP (own if present) on WD side: M_G > 8.5+3.5(BP-RP), M_G 8-17. Partner without BP-RP: M_G>9.5 and combined colour WD-like.
Speed: |dPM| * 4.74/plx, noise removed (Rayleigh debias by likelihood), binned in projected s; fit v = v0 (s/30 au)^-p, Kepler expects p=0.5 and v0 about 0.8*sqrt(GM/s)=~5 km/s for 1.2 Msun at 30 au. NO cut on relative motion.
 Control: noise floor from errors; PM-reversed gives speeds of ~2x PM.
Euclid: pairs with positions propagated to the image epoch (Gaia PM from 2017.5); VIS cut-out from DR1 mosaic; fit one vs two PSF (star in tile as PSF); success = second source found within 0.1 arcsec of Gaia's place. Control: same fit at the mirrored position angle (180 degrees) and on single WDs of similar brightness.
Colour: VIS-H of the pair from the MER catalogue vs single WDs and M dwarfs; blue < ~0.
Kill: reversed-PM count similar to agreeing count => pairs are chance or artefacts.
