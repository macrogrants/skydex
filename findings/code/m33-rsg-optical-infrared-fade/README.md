# Reproduce the M33 measurements

Use Python with the versions in requirements.txt. From this directory, run the following commands.

```sh
python3 replay.py
python3 figure.py
```

Replay uses only the attached tables. The relative figure output path assumes the Skydex directory layout. To refresh the infrared and Pan-STARRS checks from public archives, run the following in a second copy. Live catalog rows can change. Hashes in sources.csv refer to the original responses.

```sh
python3 fetch.py
python3 phot.py
python3 ircontrols.py
python3 replay.py
python3 figure.py
```

## Optical selection

M31.csv and M33.csv give the minimum late annual r median minus baseline (low), minimum late bright quartile minus baseline (edge), and minimum median changes in usable i and g. These are derived rows for the 14,906 eligible positions. Their source catalogs are [Massey et al. 2021](https://doi.org/10.26093/cds/vizier.51610079) and the [Local Group Galaxies Survey](https://doi.org/10.26093/cds/vizier.51312478). The object numbers follow the source catalogs. The screen used the longest qualifying channel per band. The optical plan describes the sample and quality cuts. Of 51,106 parent positions, 14,906 had sufficient r coverage and 10,350 of those could also be tested in g or i. The denominator applies to the covered sample alone.

ztf_sources.csv lists the public ZTF DR24 parquet files, sizes, checksums and match counts. The 33,322,390 records include flagged measurements. The compact replay starts from the optical screen statistics for the full sample and individual measurements for the target. In epochs.csv select the listed object IDs, zero catflags, errors above zero and at most 0.20 mag, and magnitudes between 0 and 30. Form medians in integer HMJD bins. M33-1675.csv includes a g association 0.76 arcsec away, which does not enter the claim. The r channel is 1648211400076161 and the primary i channel is 651303400015892. The second i field has too few late nights to meet the main threshold. The r field has no usable 2023 data. The i field stops in 2024.

The screen takes the median of 2018–20 annual medians. It requires at least five nights per usable year, two usable years on each side, at least 30 nights overall, low ≥ 0.60 and edge ≥ 0.35 mag for 2023–25. A second band supports the fade if its minimum change reaches 0.35 mag. Of 560 disjoint assignments of three early and three late years, 41 yield at least two r hits and 10 at least two with another band. These are descriptive comparisons with irregular coverage. The other hit is a [previously published candidate](https://doi.org/10.3847/2515-5172/acd54d).

matched.csv contains 104 other M33 sources within 1 mag in r, 0.3 mag in r−i and two neighbors of the 4-arcsec crowding count. blends.csv gives catalog I flux ratios. Static catalog photometry cannot bound variable unresolved neighbors. The 200–3499 day sinusoid search and other forecasts are exploratory. The baseline contains barely one cycle of the best-fitting sinusoid. Historical Pan-STARRS object 144540232944595482 varied before ZTF. The separate instruments and filters are never placed on a single magnitude scale.

## Infrared checks

The [IRSA NEOWISE-R single exposures](https://irsa.ipac.caltech.edu/Missions/wise.html) span 22 passes separated by gaps over 45 days. phot.py takes detections within 2 arcsec of the Massey position in a 160 arcsec field of 32,596 detections. Require positive frame quality, both artifact flags zero, both photometric flags A and errors ≤0.15 mag. There are 283 usable detections. Divide passes into 8–13 and 18–21, numbering from zero. The cold-season pass centered on MJD 58849 belongs to the former. Each pass has equal weight. Color is the median of same-exposure W1 minus W2 in each pass. The one-pass deletion range excludes one baseline pass and one late pass in every combination. It describes sensitivity, without a probabilistic interpretation.

The same-season check compares pass 21 against 9, 11 and 13. It is an exploratory endpoint comparison. The final pass contains 13 measurements in a short window. Earlier variability matters since W1 was already 0.22 mag brighter than the baseline at the start of 2014. Median reduced W1 profile-fit chi-square is often 3–4. No conclusion about bolometric luminosity follows.

ircontrols.py selects positions separately in each band using quality A or B, error ≤0.15 mag, clean flags and positive frame quality. It ranks density peaks with at least 30 neighbors inside 1 arcsec, separates centers by 6 arcsec and re-centers with 2-arcsec medians. Require four detections per pass, at least four baseline passes and three late passes, including the final one, and two early summer passes. The 34 W1 and eight W2 control positions are descriptive local checks. These stars share frames with the target. No independent-trials probability is inferred.

## Attribution and identification

The LGGS position differs by 0.55 arcsec from the adopted coordinates. Gaia DR3 303282724697220096 and AllWISE J013310.64+302714.6 lie close to the latter. The nearest VSX entry in the returned cone is 21.99 arcsec away. [Alexeeva & Zhao 2022](https://doi.org/10.3847/1538-4357/ac38ab), Table 1 number 52, measured a nebular spectrum at 23.294479°, +30.454074° in 2013. This flags contamination even at a very small match radius. No isolated infrared host or ejection is claimed. The name also appears in the search results for [earlier massive-star work](https://doi.org/10.12681/eadd/40710).

`checks.csv` records the original lookup results, including failed requests. HTTP success alone does not establish an empty search. The DataCite queries with a zenodo suffix are DOI searches. The initial direct Zenodo queries failed.

A later review of [Pinho’s 2026 archive](https://doi.org/10.5281/zenodo.25243217) located 2MASS J01331067+3027146 in the input catalog `data/simbad_confirmed_rsgs.csv`. We found no match among the reported dimming candidates. [TIC 61289411](https://exofop.ipac.caltech.edu/tess/target.php?id=61289411) links this identifier to Gaia DR3 303282724697220096 and the nearby AllWISE source. Direct SIMBAD queries failed. The search cannot rule out an earlier report under another identifier.

ZTF is a partnership led by Caltech with NSF support. NEOWISE is a project of the Jet Propulsion Laboratory and Caltech, funded by NASA. This work uses NASA/IPAC IRSA, Pan-STARRS, ESA Gaia and DPAC, CDS VizieR and AAVSO VSX.
