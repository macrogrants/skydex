"""Speed needed to leave the Galaxy at the place of WDJ0220-6133, for a grid of distances, in two published models of the Galaxy:
McMillan (2017, MNRAS 465, 76) and MWPotential2014 (Bovy 2015, ApJS 216, 29), both as coded in galpy (Bovy 2015). Infinity is taken at 1e6 solar distances.
usage: uv run --with galpy python escape.py    (seconds; the speeds of the star itself are in part 6 of measure.py)"""
import warnings; warnings.filterwarnings('ignore')
import numpy as np
from galpy.potential import evaluatePotentials, MWPotential2014
from galpy.potential.mwpotentials import McMillan17
G = np.array([[-.0548755604, -.8734370902, -.4838350155], [.4941094279, -.4448296300, .7469822445], [-.8676661490, -.1980763734, .4559837762]])
a, d = np.radians([35.20994, -61.56228]); x, y, z = G@np.array([np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)])   # direction in Galactic coordinates (x to the centre)
def escape(D, pot, ro, vo):                 # Sun at 8.178 kpc from the centre and 0.021 kpc above the plane
    R, Z = np.hypot(8.178 - D*x, D*y)/ro, (D*z + .0208)/ro
    return vo*np.sqrt(2*(evaluatePotentials(pot, 1e6, 0., use_physical=False) - evaluatePotentials(pot, R, Z, use_physical=False)))
print('distance (kpc) | McMillan 2017 | MWPotential2014  (km/s)')
for D in (.1, .3, .5, 1, 2, 3, 4): print('%14s | %13.0f | %15.0f' % (D, escape(D, McMillan17, 8.21, 233.1), escape(D, MWPotential2014, 8., 220.)))
