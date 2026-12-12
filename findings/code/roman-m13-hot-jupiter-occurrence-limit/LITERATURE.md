# Published results used for comparison, and where each number was read

Every number below was read on 2026-12-11/12 from the abstract returned by the arXiv listing API
(`export.arxiv.org/api/query`); the abstracts as returned are in `arxiv_abstracts.txt`. The papers themselves
were not read, so definitions (radius and period ranges, stellar samples) are only as given in the abstracts.

| Work | Sample | Result as stated in the abstract |
|---|---|---|
| Gilliland et al. 2000, arXiv:astro-ph/0009397 | about 34,000 main-sequence stars of 47 Tucanae, 8.3 days of Hubble WFPC2 time series | about 17 hot Jupiters expected at the solar-neighbourhood frequency, none found; planet frequency "at least an order of magnitude below" the solar neighbourhood |
| Weldrake et al. 2005, arXiv:astro-ph/0411233 (ApJ 620, 1043) | 21,920 main-sequence stars in the outer field of 47 Tucanae, 30.4 nights from the ground, periods 1 to 16 d | seven planets expected, none found |
| Weldrake et al. 2006 (proceedings), arXiv:astro-ph/0612215 | 54,000 stars in 47 Tucanae and omega Centauri | seven and five expected, none found |
| Wright et al. 2012, arXiv:1205.2273 | F, G, K dwarfs of the California Planet Survey (radial velocities) | hot-Jupiter rate 1.2 ± 0.38 percent |
| Zhou et al. 2019, arXiv:1906.00462 | 47,126 main-sequence A, F, G stars brighter than Tmag 10 (TESS) | 0.41 ± 0.10 percent |
| Gan et al. 2023, arXiv:2210.08313 | 60,819 early M dwarfs, 0.45 to 0.65 solar masses (TESS); 7 Earth radii to 2 Jupiter radii, 0.8 to 10 d | 0.27 ± 0.09 percent |
| Bryant et al. 2023, arXiv:2303.00659 | 91,306 low-mass stars (TESS); 0.6 to 2 Jupiter radii | 0.108 ± 0.083 percent (0.26 to 0.42 solar masses), 0.29 ± 0.15 percent (0.42 to 0.71), 0.194 ± 0.072 percent (all) |

Not retrieved (the title and author queries returned nothing; not read, not used): the reassessment of the 47 Tucanae
null result by Masuda and Winn (2017); the Hubble transit search of NGC 6397 (Nascimbeni et al. 2012); the
multi-epoch 47 Tucanae search of Wallace et al. (2020). A reader should check these before taking the comparison
further; my recollection, not verified here, is that the 2017 reassessment lowers the number of planets expected in
47 Tucanae by a large factor once the Kepler occurrence and the stellar masses are used.

No search of M13 for transiting planets was found by title queries on the arXiv API ("M13" or "NGC 6205" with
"transit"); this was a title search only and is not a literature review.
