J1013−0148 projection test
Run from a copy of this directory, using Python 3.12 with NumPy, Astropy, SciPy,
Matplotlib and requests. The original environment used NumPy 2.5.5, Astropy
8.0.3, SciPy 1.18.1, Matplotlib 3.11.2 and requests 2.34.2.

Offline
python3 audit.py
python3 diagram.py

The first command independently checks all three projected triangles, both
mock 3D distance sets, the exact redshift intervals and the six Monte Carlo
counts. The second writes projection.png. The included mock_geometry.csv and
mock_members.csv contain only the two groups satisfying the target cuts.
comparison.csv lists the comparison DESI IDs and redshifts used at A, B and C
in the order used by the seeded sampler. The field draws resample without
changing the position of each detected quasar. No input host distances for
the actual three objects have been inferred here.

Full reconstruction
Run these commands in a separate copy with internet access. Plan for about
2.4 GB of downloads, several GB of free space and RAM. The large FITS files
are public DESI DR1 data. Catalog versions and hashes matter.

curl -fLO https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/QSO/iron/QSO_cat_iron_cumulative_v0.fits
python3 download.py mock0/QSO_complete_NGC_clustering.dat.fits mock0/QSO_complete_SGC_clustering.dat.fits mock1/QSO_complete_NGC_clustering.dat.fits mock1/QSO_complete_SGC_clustering.dat.fits
python3 survey.py QSO_cat_iron_cumulative_v0.fits .
python3 chance.py
python3 truth.py .
python3 mock3d.py .
python3 audit.py

survey.py reconstructs the 1,395,883 selected DESI targets and the two mock
light cones. All projected separations use flat LCDM with H0=70 and Om0=0.3.
At z=0.8–3.5 a 220 kpc pair always spans less than 32 arcsec. Enumerating all
5–32 arcsec triangles gives 106 in the DESI sample, involving 316 sightlines.
chance.py excludes those sightlines from the donor pool. Matching starts at
5 degrees, using a main-dark versus other category and r magnitude within
0.5. All three target pools were large enough there. A second model also
matches floor(5z). The survey-wide trials expand sparse pools to 10 or 20
degrees or the full sample below 100 matches. For each model the random
choices preserve observed positions and vary catalog redshifts with replacement.
The fixed-pair cases use c times the absolute redshift difference divided by
one plus the pair mean. The broad-bin and unrestricted models condition on
different information. They do not provide membership probabilities.

In trials.csv the all_random statistic counts unique triangles. The
pair_opportunities statistic holds each possible observed pair fixed in turn
and replaces its third redshift. These opportunities overlap. Their union is
a sensitivity check, not a model where all those pairs are physically real.
Monte Carlo intervals measure finite-trial uncertainty only.

truth.py extracts the final QSO block by byte range in the dark v4.2 forFA
files. mock3d.py joins on realization and TARGETID, checks positions, and
uses Planck18 comoving distances at TRUEZ divided by one plus mean true
redshift to obtain proper separations. It regenerates the mock CSVs with all
eligible angular triangles. The selections use observed redshift Z, which
agrees with RSDZ for the reported examples. No halo ID is assumed.
Data credit: DESI Collaboration and DESI AbacusSummit mock teams.
